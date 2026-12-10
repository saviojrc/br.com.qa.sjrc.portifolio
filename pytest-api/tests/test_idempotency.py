"""Idempotencia: retentativas com a MESMA chave nao podem duplicar a cobranca.

Cenario classico de fintech: a requisicao de pagamento sofre timeout, o cliente
retenta — e, sem idempotencia, o cliente final e cobrado duas vezes.
"""
from app.idempotent_client import FakePaymentServer, IdempotentPaymentClient


def test_retentativa_com_mesma_chave_nao_duplica_cobranca():
    server = FakePaymentServer()
    server.fail_next_attempts(2)  # duas primeiras tentativas falham (timeout)
    client = IdempotentPaymentClient(server, max_retries=3)

    result = client.pay(amount=150.00)

    assert result["status"] == "approved"
    assert server.attempts == 3          # houve retentativa...
    assert len(server.charges) == 1      # ...mas uma unica cobranca


def test_operacoes_distintas_geram_cobrancas_distintas():
    server = FakePaymentServer()
    client = IdempotentPaymentClient(server)

    client.pay(amount=50.00)
    client.pay(amount=75.00)

    assert len(server.charges) == 2      # chaves diferentes => operacoes diferentes
