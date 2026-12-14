"""Fixtures: sobe o SUT em porta efêmera e oferece um cliente HTTP real."""
import hashlib
import hmac
import json
import threading
import urllib.request
import urllib.error
import uuid

import pytest

from sut.app import criar_servidor, WEBHOOK_SECRET


class Cliente:
    def __init__(self, base: str):
        self.base = base

    def _req(self, metodo: str, caminho: str, corpo=None, headers=None, bruto=None):
        dados = bruto if bruto is not None else (
            json.dumps(corpo).encode() if corpo is not None else None)
        req = urllib.request.Request(self.base + caminho, data=dados, method=metodo)
        req.add_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status, json.loads(resp.read() or b"{}"), dict(resp.headers)
        except urllib.error.HTTPError as e:
            corpo_resp = e.read()
            try:
                parsed = json.loads(corpo_resp or b"{}")
            except json.JSONDecodeError:
                parsed = {}
            return e.code, parsed, dict(e.headers)

    def get(self, caminho, token=None):
        h = {"Authorization": f"Bearer {token}"} if token else None
        return self._req("GET", caminho, headers=h)

    def post(self, caminho, corpo=None, token=None, headers=None, bruto=None):
        h = dict(headers or {})
        if token:
            h["Authorization"] = f"Bearer {token}"
        return self._req("POST", caminho, corpo=corpo, headers=h, bruto=bruto)


@pytest.fixture(scope="session")
def cliente():
    servidor = criar_servidor(0)
    porta = servidor.server_address[1]
    thread = threading.Thread(target=servidor.serve_forever, daemon=True)
    thread.start()
    yield Cliente(f"http://127.0.0.1:{porta}")
    servidor.shutdown()


@pytest.fixture()
def usuario(cliente):
    """Usuário único por teste (isolamento sem precisar reiniciar o SUT)."""
    email = f"user-{uuid.uuid4().hex[:10]}@exemplo.com"
    senha = "SenhaForte123"
    status, corpo, _ = cliente.post("/usuarios",
                                    {"nome": "Usuária Teste", "email": email, "senha": senha})
    assert status == 201, corpo
    status, corpo, _ = cliente.post("/login", {"email": email, "senha": senha})
    assert status == 200, corpo
    return {"email": email, "senha": senha, "token": corpo["token"]}


def assinar_webhook(payload: dict) -> tuple[bytes, str]:
    bruto = json.dumps(payload).encode()
    assinatura = hmac.new(WEBHOOK_SECRET.encode(), bruto, hashlib.sha256).hexdigest()
    return bruto, assinatura
