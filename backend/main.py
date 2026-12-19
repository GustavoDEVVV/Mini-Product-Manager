from produto import Produto

produtos = []

while True:
    print("\n===== MINI PRODUCT MANAGER =====")
    print("1. - Cadastrar Produto")
    print("2. - Listar Produto")
    print("3. - Atualizar Preço")
    print("0. - Sair")

    opcao = input("Escolha uma das opções:")

    if opcao == "1":
        nome = input("Nome do produto:")

        try:
            preco = float(input("Preço do produto: "))
            estoque = int(input("Quantidade em estoque: "))

            novo_produto = Produto(nome, preco, estoque)
            produtos.append(novo_produto)

            print("produto cadastrado com sucesso!")
 
        except ValueError as erro:
            print(f"Erro ao cadastrar produto: {erro}")
    elif opcao == "2":
        if not produtos:
            print("Nenhum produto cadastrado.")
        else:
            print("\n===== PRODUTOS CADASTRADOS =====")

            for indice, produto in enumerate(produtos, start=1):
                print(f"\nProduto #{indice}")
                produto.exibir_informacoes()
    elif opcao == "3":
        if not produtos:
            print("Nenhum produto cadastrado.")
        else:
            print("\n===== ATUALIZAR PREÇO =====")

            for indice, produto in enumerate(produtos, start=1):
                print(f"{indice} - {produto.nome} | R$ {produto.preco:.2f}")

            try:
                escolha = int(input("Escolha o número do produto: "))

                if escolha < 1 or escolha > len(produtos):
                    print("Produto não encontrado.")
                else:
                    novo_preco = float(input("Digite o novo preço: R$ "))

                    produtos[escolha - 1].atualizar_preco(novo_preco)

                    print("Preço atualizado com sucesso!")

            except ValueError as erro:
                print(f"Erro: {erro}")
    elif opcao == "0":
        print("Encerrando...")
        break

    else:
        print("Opção inválida. Tente novamente.")
 