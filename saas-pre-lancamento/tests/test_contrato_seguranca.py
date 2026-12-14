"""Contrato da API + segurança básica de pré-lançamento."""
import uuid

from conftest import assinar_webhook


def test_contrato_planos(cliente):
    status, corpo, _ = cliente.get("/planos")
    assert status == 200
    for plano in corpo["planos"]:
        assert isinstance(plano["id"], str)
        assert isinstance(plano["nome"], str)
        assert isinstance(plano["preco_centavos"], int) and plano["preco_centavos"] > 0
        assert isinstance(plano["limites"]["usuarios"], int)


def test_contrato_formato_de_erro_consistente(cliente):
    for status, corpo, _ in (cliente.get("/nao-existe"),
                             cliente.post("/login", {"email": "x@y.com", "senha": "z" * 9})):
        assert set(corpo["erro"]) >= {"codigo", "mensagem"}


def test_endpoint_protegido_sem_token_401(cliente):
    status, corpo, _ = cliente.get("/assinaturas/minha")
    assert status == 401 and corpo["erro"]["codigo"] == "NAO_AUTENTICADO"


def test_endpoint_protegido_token_invalido_401(cliente):
    status, _, _ = cliente.get("/assinaturas/minha", token="token-lixo")
    assert status == 401


def test_senha_nunca_vaza_nas_respostas(cliente):
    email = f"vaza-{uuid.uuid4().hex[:8]}@exemplo.com"
    status, corpo, _ = cliente.post(
        "/usuarios", {"nome": "Teste", "email": email, "senha": "SenhaForte123"})
    assert status == 201
    texto = str(corpo).lower()
    assert "senhaforte123" not in texto and "senha_hash" not in texto and "sal" not in texto


def test_webhook_sem_assinatura_valida_401(cliente, usuario):
    chave = str(uuid.uuid4())
    _, corpo, _ = cliente.post("/checkout", {"plano": "pro"}, token=usuario["token"],
                               headers={"Idempotency-Key": chave})
    bruto, _ = assinar_webhook({"pedido_id": corpo["pedido"]["id"], "status": "aprovado"})
    status, corpo2, _ = cliente.post("/webhooks/pagamento", bruto=bruto,
                                     headers={"X-Assinatura": "0" * 64})
    assert status == 401 and corpo2["erro"]["codigo"] == "ASSINATURA_INVALIDA"
    # E a assinatura NÃO foi ativada pelo webhook forjado
    status, _, _ = cliente.get("/assinaturas/minha", token=usuario["token"])
    assert status == 404


def test_injecao_no_login_nao_derruba_nem_autentica(cliente):
    status, corpo, _ = cliente.post(
        "/login", {"email": "' OR '1'='1", "senha": "' OR '1'='1"})
    assert status in (401, 422)
    assert "token" not in corpo


def test_rate_limit_login_apos_5_falhas(cliente):
    email = f"rl-{uuid.uuid4().hex[:8]}@exemplo.com"
    cliente.post("/usuarios", {"nome": "RL", "email": email, "senha": "SenhaForte123"})
    for _ in range(5):
        status, _, _ = cliente.post("/login", {"email": email, "senha": "Errada12345"})
        assert status == 401
    status, corpo, _ = cliente.post("/login", {"email": email, "senha": "SenhaForte123"})
    assert status == 429 and corpo["erro"]["codigo"] == "MUITAS_TENTATIVAS"


def test_isolamento_entre_usuarios(cliente, usuario):
    # Outro usuário não enxerga assinatura de ninguém além da própria (não tem)
    email2 = f"outro-{uuid.uuid4().hex[:8]}@exemplo.com"
    cliente.post("/usuarios", {"nome": "Outro", "email": email2, "senha": "SenhaForte123"})
    _, login, _ = cliente.post("/login", {"email": email2, "senha": "SenhaForte123"})
    status, corpo, _ = cliente.get("/assinaturas/minha", token=login["token"])
    assert status == 404 and corpo["erro"]["codigo"] == "SEM_ASSINATURA"
