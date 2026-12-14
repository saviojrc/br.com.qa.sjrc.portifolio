"""Camada funcional da API: validações, erros e regras de negócio."""
import uuid


def test_health(cliente):
    status, corpo, headers = cliente.get("/health")
    assert status == 200 and corpo["status"] == "ok"
    assert "application/json" in headers.get("Content-Type", "")


def test_cadastro_validacoes(cliente):
    for corpo_invalido in (
        {"nome": "", "email": "a@b.com", "senha": "SenhaForte123"},
        {"nome": "X", "email": "sem-arroba", "senha": "SenhaForte123"},
        {"nome": "X", "email": "a@b.com", "senha": "curta"},
    ):
        status, corpo, _ = cliente.post("/usuarios", corpo_invalido)
        assert status == 422, corpo
        assert corpo["erro"]["codigo"] == "VALIDACAO"
        assert corpo["erro"]["campos"]


def test_cadastro_duplicado_409(cliente, usuario):
    status, corpo, _ = cliente.post(
        "/usuarios", {"nome": "Outra", "email": usuario["email"], "senha": "SenhaForte123"})
    assert status == 409 and corpo["erro"]["codigo"] == "EMAIL_JA_CADASTRADO"


def test_login_senha_errada_401(cliente, usuario):
    status, corpo, _ = cliente.post(
        "/login", {"email": usuario["email"], "senha": "Errada12345"})
    assert status == 401 and corpo["erro"]["codigo"] == "CREDENCIAIS_INVALIDAS"


def test_checkout_sem_chave_idempotencia_400(cliente, usuario):
    status, corpo, _ = cliente.post("/checkout", {"plano": "pro"}, token=usuario["token"])
    assert status == 400 and corpo["erro"]["codigo"] == "CHAVE_IDEMPOTENCIA_AUSENTE"


def test_checkout_plano_invalido_422(cliente, usuario):
    status, corpo, _ = cliente.post("/checkout", {"plano": "gold"},
                                    token=usuario["token"],
                                    headers={"Idempotency-Key": str(uuid.uuid4())})
    assert status == 422 and corpo["erro"]["codigo"] == "PLANO_INVALIDO"


def test_rota_desconhecida_404(cliente):
    status, corpo, _ = cliente.get("/nao-existe")
    assert status == 404 and corpo["erro"]["codigo"] == "ROTA_NAO_ENCONTRADA"
