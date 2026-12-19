import json
import math
import os
import threading
import urllib.error
import urllib.request
from pathlib import Path

from flask import Flask, jsonify, request

from produto import Produto, ProdutoFisico

# A pasta public/ (index.html, style.css, script.js) é servida pela CDN da Vercel.
# Localmente, o Flask também serve esses arquivos (veja a rota "/" no final).
BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"

app = Flask(__name__, static_folder=None)
trava = threading.Lock()


# ------------------------------------------------------------------
# Armazenamento
#   - Na Vercel: Redis (Upstash) via API REST, sem dependências extras.
#   - Local (sem variáveis de ambiente): arquivo dados.json.
# ------------------------------------------------------------------
class ArmazenamentoErro(Exception):
    pass


class ArmazenamentoArquivo:
    def __init__(self, caminho):
        self.caminho = caminho

    def carregar(self):
        if not self.caminho.exists():
            return []
        try:
            return json.loads(self.caminho.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def salvar(self, registros):
        try:
            temporario = self.caminho.with_suffix(".tmp")
            temporario.write_text(
                json.dumps(registros, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            temporario.replace(self.caminho)
        except OSError:
            raise ArmazenamentoErro(
                "Não foi possível salvar os dados. Se estiver na Vercel, "
                "conecte um banco Redis (Upstash) ao projeto."
            ) from None


class ArmazenamentoRedis:
    CHAVE = "mini-product-manager:produtos"

    def __init__(self, url, token):
        self.url = url.rstrip("/")
        self.token = token

    def _comando(self, *argumentos):
        requisicao = urllib.request.Request(
            self.url,
            data=json.dumps(list(argumentos)).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(requisicao, timeout=8) as resposta:
                corpo = json.loads(resposta.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            raise ArmazenamentoErro("Não foi possível acessar o banco de dados.") from None

        if "error" in corpo:
            raise ArmazenamentoErro("O banco de dados recusou a operação.")
        return corpo.get("result")

    def carregar(self):
        bruto = self._comando("GET", self.CHAVE)
        if not bruto:
            return []
        try:
            return json.loads(bruto)
        except json.JSONDecodeError:
            return []

    def salvar(self, registros):
        self._comando("SET", self.CHAVE, json.dumps(registros, ensure_ascii=False))


def criar_armazenamento():
    # A integração da Vercel usa KV_REST_API_*; um banco Upstash próprio usa UPSTASH_REDIS_REST_*.
    url = os.environ.get("KV_REST_API_URL") or os.environ.get("UPSTASH_REDIS_REST_URL")
    token = os.environ.get("KV_REST_API_TOKEN") or os.environ.get("UPSTASH_REDIS_REST_TOKEN")
    if url and token:
        return ArmazenamentoRedis(url, token)
    return ArmazenamentoArquivo(BASE_DIR / "dados.json")


armazenamento = criar_armazenamento()


def construir_produto(dados):
    if dados.get("tipo") == "fisico":
        return ProdutoFisico(
            dados["nome"], dados["preco"], dados["estoque"], dados["peso"]
        )
    return Produto(dados["nome"], dados["preco"], dados["estoque"])


def carregar_itens():
    """Lê os registros do armazenamento a cada requisição (a Vercel não guarda memória)."""
    itens = []
    for registro in armazenamento.carregar():
        try:
            itens.append(
                {"id": int(registro["id"]), "produto": construir_produto(registro)}
            )
        except (KeyError, TypeError, ValueError):
            continue  # ignora registros corrompidos
    return itens


def salvar_itens(itens):
    armazenamento.salvar(
        [{"id": item["id"], **item["produto"].to_dict()} for item in itens]
    )


# ------------------------------------------------------------------
# Auxiliares
# ------------------------------------------------------------------
def serializar(item):
    return {"id": item["id"], **item["produto"].to_dict()}


def erro(mensagem, status=400):
    return jsonify({"erro": mensagem}), status


def converter(valor, funcao, campo):
    """Converte o valor recebido (texto ou número) e valida o formato."""
    if valor is None or str(valor).strip() == "":
        raise ValueError(f"Informe o campo {campo}.")

    try:
        numero = funcao(str(valor).strip().replace(",", "."))
    except ValueError:
        raise ValueError(f"Valor inválido no campo {campo}.") from None

    if not math.isfinite(numero):
        raise ValueError(f"Valor inválido no campo {campo}.")

    return numero


@app.errorhandler(ArmazenamentoErro)
def tratar_erro_armazenamento(e):
    return erro(str(e), 503)


# ------------------------------------------------------------------
# Rotas da API
# ------------------------------------------------------------------
@app.get("/api/produtos")
def listar_produtos():
    return jsonify([serializar(item) for item in carregar_itens()])


@app.post("/api/produtos")
def cadastrar_produto():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return erro("Envie os dados do produto em formato JSON.")

    try:
        nome = dados.get("nome", "")
        preco = converter(dados.get("preco"), float, "preço")
        estoque = converter(dados.get("estoque"), int, "estoque")

        if dados.get("tipo") == "fisico":
            peso = converter(dados.get("peso"), float, "peso")
            produto = ProdutoFisico(nome, preco, estoque, peso)
        else:
            produto = Produto(nome, preco, estoque)
    except ValueError as e:
        return erro(str(e))

    with trava:
        itens = carregar_itens()
        novo_id = max((item["id"] for item in itens), default=0) + 1
        item = {"id": novo_id, "produto": produto}
        itens.append(item)
        salvar_itens(itens)
        return jsonify(serializar(item)), 201


@app.patch("/api/produtos/<int:produto_id>")
def atualizar_produto(produto_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return erro("Envie os dados do produto em formato JSON.")

    if "preco" not in dados and "estoque" not in dados:
        return erro("Informe o preço ou o estoque para atualizar.")

    with trava:
        itens = carregar_itens()
        item = next((i for i in itens if i["id"] == produto_id), None)
        if item is None:
            return erro("Produto não encontrado.", 404)

        produto = item["produto"]
        preco_antigo, estoque_antigo = produto.preco, produto.estoque

        try:
            if "preco" in dados:
                produto.atualizar_preco(converter(dados["preco"], float, "preço"))
            if "estoque" in dados:
                produto.atualizar_estoque(converter(dados["estoque"], int, "estoque"))
        except ValueError as e:
            # desfaz qualquer alteração parcial
            produto.preco = preco_antigo
            produto.estoque = estoque_antigo
            return erro(str(e))

        salvar_itens(itens)
        return jsonify(serializar(item))


# ------------------------------------------------------------------
# Somente para rodar localmente (na Vercel, public/ é servida pela CDN)
# ------------------------------------------------------------------
@app.get("/")
def pagina_inicial():
    return app.response_class(
        (PUBLIC_DIR / "index.html").read_text(encoding="utf-8"), mimetype="text/html"
    )


@app.get("/style.css")
def css_local():
    return app.response_class(
        (PUBLIC_DIR / "style.css").read_text(encoding="utf-8"), mimetype="text/css"
    )


@app.get("/script.js")
def js_local():
    return app.response_class(
        (PUBLIC_DIR / "script.js").read_text(encoding="utf-8"),
        mimetype="text/javascript",
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
