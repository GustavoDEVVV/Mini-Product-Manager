import math


class Produto:
    tipo = "comum"

    def __init__(self, nome, preco, estoque):
        self.nome = nome
        self.preco = preco
        self.estoque = estoque

    # ---------- nome ----------
    @property
    def nome(self):
        return self.__nome

    @nome.setter
    def nome(self, novo_nome):
        if not isinstance(novo_nome, str) or not novo_nome.strip():
            raise ValueError("O nome do produto não pode ficar vazio.")

        novo_nome = novo_nome.strip()

        if len(novo_nome) > 80:
            raise ValueError("O nome deve ter no máximo 80 caracteres.")

        self.__nome = novo_nome

    # ---------- preço ----------
    @property
    def preco(self):
        return self.__preco

    @preco.setter
    def preco(self, novo_preco):
        if isinstance(novo_preco, bool) or not isinstance(novo_preco, (int, float)):
            raise ValueError("O preço deve ser um número.")

        if not math.isfinite(novo_preco) or novo_preco <= 0:
            raise ValueError("O preço deve ser maior que zero.")

        self.__preco = float(novo_preco)

    # ---------- estoque ----------
    @property
    def estoque(self):
        return self.__estoque

    @estoque.setter
    def estoque(self, novo_estoque):
        if isinstance(novo_estoque, bool) or not isinstance(novo_estoque, int):
            raise ValueError("O estoque deve ser um número inteiro.")

        if novo_estoque < 0:
            raise ValueError("O estoque não pode ser negativo.")

        self.__estoque = novo_estoque

    # ---------- ações ----------
    def atualizar_preco(self, novo_preco):
        self.preco = novo_preco

    def atualizar_estoque(self, novo_estoque):
        self.estoque = novo_estoque

    def exibir_informacoes(self):
        print(f"Nome: {self.nome}")
        print(f"Preço: R$ {self.preco:.2f}")
        print(f"Estoque: {self.estoque}")

    def to_dict(self):
        """Representação usada pela API (JSON)."""
        return {
            "tipo": self.tipo,
            "nome": self.nome,
            "preco": self.preco,
            "estoque": self.estoque,
        }


class ProdutoFisico(Produto):
    tipo = "fisico"

    def __init__(self, nome, preco, estoque, peso):
        super().__init__(nome, preco, estoque)
        self.peso = peso

    @property
    def peso(self):
        return self.__peso

    @peso.setter
    def peso(self, novo_peso):
        if isinstance(novo_peso, bool) or not isinstance(novo_peso, (int, float)):
            raise ValueError("O peso deve ser um número.")

        if not math.isfinite(novo_peso) or novo_peso <= 0:
            raise ValueError("O peso deve ser maior que zero.")

        self.__peso = float(novo_peso)

    def exibir_informacoes(self):
        super().exibir_informacoes()
        print(f"Peso: {self.peso} kg")

    def to_dict(self):
        dados = super().to_dict()
        dados["peso"] = self.peso
        return dados


# Os testes abaixo só rodam com `python produto.py`,
# não quando o módulo é importado pelo main.py ou pela API.
if __name__ == "__main__":
    produto1 = Produto("Teclado", 250.00, 10)
    produto1.exibir_informacoes()
    produto1.atualizar_preco(300.00)
    produto1.exibir_informacoes()

    produto2 = ProdutoFisico("Notebook", 3500.00, 5, 2.5)
    produto2.exibir_informacoes()
