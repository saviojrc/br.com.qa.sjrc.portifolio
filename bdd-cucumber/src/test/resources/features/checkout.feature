# language: pt
Funcionalidade: Checkout de e-commerce
  Como cliente de uma loja virtual
  Quero finalizar minhas compras com seguranca
  Para receber os produtos que escolhi

  Contexto:
    Dado que estou logado na loja com um usuario valido

  Cenario: Finalizar compra com um produto no carrinho
    Quando adiciono o produto "Mochila" ao carrinho
    E inicio o checkout informando meus dados de entrega
    Entao a compra deve ser confirmada com a mensagem "Thank you for your order!"

  Cenario: Carrinho reflete a quantidade de produtos adicionados
    Quando adiciono os produtos "Mochila" e "Lanterna" ao carrinho
    Entao o contador do carrinho deve exibir 2 itens
