class Produto:


    def __init__(self, nome, preco, estoque):
        self.nome = nome
        self.preco = preco
        self.estoque = estoque

    def exibir_informacoes(self):
        print(f"nome: {self.nome}")
        print(f"preco: {self.preco}")
        print(f"estoque: {self.estoque}")

    @property
    def preco(self):
        return self.__preco

    @preco.setter
    def preco(self, novo_preco):
        if novo_preco <= 0:
            raise ValueError("O preço deve ser maior que zero.")
        
        self.__preco = novo_preco

    def atualizar_preco(self, novo_preco):
        self.preco = novo_preco

produto1 = Produto("Teclado", 250.00, 10)

produto1.exibir_informacoes() 
produto1.atualizar_preco(300.00)
produto1.exibir_informacoes()

class ProdutoFisico(Produto):

    def __init__(self, nome, preco, estoque, peso):
        super().__init__(nome, preco, estoque)
        self.peso = peso

    def exibir_informacoes(self):
        super().exibir_informacoes()
        print(f"peso: {self.peso}")

produto2 = ProdutoFisico("Notebook", 3500.00, 5, 2.5)

produto2.exibir_informacoes()