import json
import math
import threading
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from produto import Produto, ProdutoFisico

BASE_DIR = Path(__file__).resolve().parent
ARQUIVO_DADOS = BASE_DIR / "dados.json"

app = Flask(__name__, static_folder="static", static_url_path="/static")
trava = threading.Lock()


# ------------------------------------------------------------------
# Persistência simples em JSON
# ------------------------------------------------------------------
def construir_produto(dados):
    if dados.get("tipo") == "fisico":
        return ProdutoFisico(
            dados["nome"], dados["preco"], dados["estoque"], dados["peso"]
        )
    return Produto(dados["nome"], dados["preco"], dados["estoque"])


def carregar_itens():
    if not ARQUIVO_DADOS.exists():
        return []

    try:
        bruto = json.loads(ARQUIVO_DADOS.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

    itens = []
    for registro in bruto:
        try:
            itens.append(
                {"id": int(registro["id"]), "produto": construir_produto(registro)}
            )
        except (KeyError, TypeError, ValueError):
            continue  # ignora registros corrompidos
    return itens


def salvar_itens():
    dados = [{"id": item["id"], **item["produto"].to_dict()} for item in itens]
    temporario = ARQUIVO_DADOS.with_suffix(".tmp")
    temporario.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporario.replace(ARQUIVO_DADOS)


itens = carregar_itens()
proximo_id = max((item["id"] for item in itens), default=0) + 1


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


def buscar(produto_id):
    return next((item for item in itens if item["id"] == produto_id), None)


# ------------------------------------------------------------------
# Rotas
# ------------------------------------------------------------------
@app.get("/")
def pagina_inicial():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/produtos")
def listar_produtos():
    with trava:
        return jsonify([serializar(item) for item in itens])


@app.post("/api/produtos")
def cadastrar_produto():
    global proximo_id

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
        item = {"id": proximo_id, "produto": produto}
        proximo_id += 1
        itens.append(item)
        salvar_itens()
        return jsonify(serializar(item)), 201


@app.patch("/api/produtos/<int:produto_id>")
def atualizar_produto(produto_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return erro("Envie os dados do produto em formato JSON.")

    if "preco" not in dados and "estoque" not in dados:
        return erro("Informe o preço ou o estoque para atualizar.")

    with trava:
        item = buscar(produto_id)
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

        salvar_itens()
        return jsonify(serializar(item))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
