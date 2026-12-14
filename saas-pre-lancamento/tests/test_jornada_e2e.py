"""Jornada crítica completa: é o fluxo que decide o lançamento."""
import uuid

from conftest import assinar_webhook


def test_jornada_cadastro_ate_assinatura_ativa(cliente, usuario):
    status, corpo, _ = cliente.get("/planos")
    assert status == 200
    assert {p["id"] for p in corpo["planos"]} >= {"starter", "pro", "enterprise"}

    chave = str(uuid.uuid4())  # gerada UMA vez; retentativas reusam a mesma
    status, corpo, _ = cliente.post("/checkout", {"plano": "pro"},
                                    token=usuario["token"],
                                    headers={"Idempotency-Key": chave})
    assert status == 201, corpo
    pedido = corpo["pedido"]
    assert pedido["status"] == "aguardando_pagamento"
    assert pedido["valor_centavos"] == 14900

    bruto, assinatura = assinar_webhook({"pedido_id": pedido["id"], "status": "aprovado"})
    status, corpo, _ = cliente.post("/webhooks/pagamento", bruto=bruto,
                                    headers={"X-Assinatura": assinatura})
    assert status == 200 and corpo["pedido_status"] == "pago"

    status, corpo, _ = cliente.get("/assinaturas/minha", token=usuario["token"])
    assert status == 200
    assert corpo["assinatura"]["plano"] == "pro"
    assert corpo["assinatura"]["status"] == "ativa"


def test_pagamento_recusado_nao_ativa_assinatura(cliente, usuario):
    chave = str(uuid.uuid4())
    status, corpo, _ = cliente.post("/checkout", {"plano": "starter"},
                                    token=usuario["token"],
                                    headers={"Idempotency-Key": chave})
    pedido = corpo["pedido"]
    bruto, assinatura = assinar_webhook({"pedido_id": pedido["id"], "status": "recusado"})
    status, corpo, _ = cliente.post("/webhooks/pagamento", bruto=bruto,
                                    headers={"X-Assinatura": assinatura})
    assert status == 200 and corpo["pedido_status"] == "recusado"
    status, corpo, _ = cliente.get("/assinaturas/minha", token=usuario["token"])
    assert status == 404 and corpo["erro"]["codigo"] == "SEM_ASSINATURA"
