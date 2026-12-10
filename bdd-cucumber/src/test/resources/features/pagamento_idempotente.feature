# language: pt
Funcionalidade: Pagamento com idempotencia
  Como cliente de um servico financeiro
  Quero que retentativas de pagamento sejam seguras
  Para nunca ser cobrado duas vezes pela mesma compra

  Cenario: Retentativa apos timeout nao duplica a cobranca
    Dado que inicio um pagamento de R$ 150,00 com uma chave de idempotencia
    Quando a primeira tentativa sofre timeout e o cliente retenta com a mesma chave
    Entao deve existir uma unica cobranca aprovada de R$ 150,00

  Cenario: Pagamentos diferentes geram cobrancas diferentes
    Dado que inicio dois pagamentos com chaves de idempotencia distintas
    Quando ambos sao processados com sucesso
    Entao devem existir duas cobrancas independentes
