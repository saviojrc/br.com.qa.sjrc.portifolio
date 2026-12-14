"""Sistema sob teste (SUT): mini-SaaS de assinaturas, só com a stdlib do Python.

API HTTP real (http.server) com as superfícies que um QA pré-lançamento
precisa validar de verdade:

- cadastro/login com token Bearer e rate limiting de tentativas de login;
- catálogo de planos;
- checkout com idempotência (chave UUID gerada uma vez e reutilizada nas
  retentativas; mesma chave + payload diferente = conflito 409);
- webhook de pagamento com assinatura HMAC-SHA256;
- assinatura ativa derivada do pagamento aprovado.

Nenhum dado real: usuários, preços e segredo do webhook são de demonstração
(o segredo vem da variável SAAS_WEBHOOK_SECRET, com padrão local de demo).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WEBHOOK_SECRET = os.environ.get("SAAS_WEBHOOK_SECRET", "demo-secret-local")

PLANOS = {
    "starter": {"id": "starter", "nome": "Starter", "preco_centavos": 4900,
                "limites": {"usuarios": 5, "projetos": 10}},
    "pro": {"id": "pro", "nome": "Pro", "preco_centavos": 14900,
            "limites": {"usuarios": 25, "projetos": 100}},
    "enterprise": {"id": "enterprise", "nome": "Enterprise", "preco_centavos": 49900,
                   "limites": {"usuarios": 999, "projetos": 999}},
}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
JANELA_RATE_LIMIT_S = 60
MAX_FALHAS_LOGIN = 5


class Loja:
    """Estado em memória, protegido por lock (servidor é multithread)."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.usuarios: dict[str, dict] = {}       # email -> usuario
        self.tokens: dict[str, str] = {}          # token -> email
        self.pedidos: dict[str, dict] = {}        # id -> pedido
        self.idempotencia: dict[str, dict] = {}   # chave -> registro
        self.assinaturas: dict[str, dict] = {}    # email -> assinatura
        self.falhas_login: dict[str, list[float]] = {}


def _hash_senha(senha: str, sal: str) -> str:
    return hashlib.sha256(f"{sal}:{senha}".encode()).hexdigest()


class Handler(BaseHTTPRequestHandler):
    loja: Loja = Loja()
    protocol_version = "HTTP/1.1"

    # ---------- utilidades ----------
    def log_message(self, *args):  # silencia o log do servidor nos testes
        pass

    def _json(self, status: int, corpo: dict, headers: dict | None = None) -> None:
        dados = json.dumps(corpo).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(dados)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(dados)

    def _erro(self, status: int, codigo: str, mensagem: str) -> None:
        self._json(status, {"erro": {"codigo": codigo, "mensagem": mensagem}})

    def _corpo(self) -> dict:
        tamanho = int(self.headers.get("Content-Length") or 0)
        if tamanho == 0:
            return {}
        try:
            return json.loads(self.rfile.read(tamanho) or b"{}")
        except json.JSONDecodeError:
            return {}

    def _email_autenticado(self) -> str | None:
        auth = self.headers.get("Authorization") or ""
        if not auth.startswith("Bearer "):
            return None
        return self.loja.tokens.get(auth.removeprefix("Bearer ").strip())

    def _exige_auth(self) -> str | None:
        email = self._email_autenticado()
        if email is None:
            self._erro(401, "NAO_AUTENTICADO", "Token ausente ou inválido.")
        return email

    # ---------- rotas ----------
    def do_GET(self):
        if self.path == "/health":
            self._json(200, {"status": "ok", "servico": "saas-demo", "versao": "1.0.0"})
        elif self.path == "/planos":
            self._json(200, {"planos": list(PLANOS.values())})
        elif self.path == "/assinaturas/minha":
            email = self._exige_auth()
            if email is None:
                return
            assinatura = self.loja.assinaturas.get(email)
            if assinatura is None:
                self._erro(404, "SEM_ASSINATURA", "Usuário não tem assinatura ativa.")
            else:
                self._json(200, {"assinatura": assinatura})
        else:
            self._erro(404, "ROTA_NAO_ENCONTRADA", "Rota não encontrada.")

    def do_POST(self):
        if self.path == "/usuarios":
            self._cadastrar()
        elif self.path == "/login":
            self._login()
        elif self.path == "/checkout":
            self._checkout()
        elif self.path == "/webhooks/pagamento":
            self._webhook_pagamento()
        else:
            self._erro(404, "ROTA_NAO_ENCONTRADA", "Rota não encontrada.")

    # ---------- casos de uso ----------
    def _cadastrar(self):
        corpo = self._corpo()
        erros = []
        nome = (corpo.get("nome") or "").strip()
        email = (corpo.get("email") or "").strip().lower()
        senha = corpo.get("senha") or ""
        if not nome:
            erros.append({"campo": "nome", "mensagem": "obrigatório"})
        if not EMAIL_RE.match(email):
            erros.append({"campo": "email", "mensagem": "formato inválido"})
        if len(senha) < 8:
            erros.append({"campo": "senha", "mensagem": "mínimo de 8 caracteres"})
        if erros:
            self._json(422, {"erro": {"codigo": "VALIDACAO", "mensagem": "Dados inválidos.",
                                      "campos": erros}})
            return
        with self.loja.lock:
            if email in self.loja.usuarios:
                self._erro(409, "EMAIL_JA_CADASTRADO", "E-mail já cadastrado.")
                return
            sal = secrets.token_hex(8)
            self.loja.usuarios[email] = {
                "id": uuid.uuid4().hex, "nome": nome, "email": email,
                "sal": sal, "senha_hash": _hash_senha(senha, sal),
            }
            usuario = self.loja.usuarios[email]
        self._json(201, {"usuario": {"id": usuario["id"], "nome": nome, "email": email}})

    def _login(self):
        corpo = self._corpo()
        email = (corpo.get("email") or "").strip().lower()
        senha = corpo.get("senha") or ""
        agora = time.time()
        with self.loja.lock:
            falhas = [t for t in self.loja.falhas_login.get(email, [])
                      if agora - t < JANELA_RATE_LIMIT_S]
            self.loja.falhas_login[email] = falhas
            if len(falhas) >= MAX_FALHAS_LOGIN:
                self._erro(429, "MUITAS_TENTATIVAS",
                           "Muitas tentativas de login. Tente mais tarde.")
                return
            usuario = self.loja.usuarios.get(email)
            ok = usuario is not None and hmac.compare_digest(
                usuario["senha_hash"], _hash_senha(senha, usuario["sal"]))
            if not ok:
                falhas.append(agora)
                self._erro(401, "CREDENCIAIS_INVALIDAS", "E-mail ou senha inválidos.")
                return
            self.loja.falhas_login.pop(email, None)
            token = secrets.token_hex(24)
            self.loja.tokens[token] = email
        self._json(200, {"token": token, "tipo": "Bearer"})

    def _checkout(self):
        email = self._exige_auth()
        if email is None:
            return
        chave = self.headers.get("Idempotency-Key")
        if not chave:
            self._erro(400, "CHAVE_IDEMPOTENCIA_AUSENTE",
                       "Header Idempotency-Key é obrigatório no checkout.")
            return
        corpo = self._corpo()
        plano_id = corpo.get("plano")
        if plano_id not in PLANOS:
            self._erro(422, "PLANO_INVALIDO", "Plano inexistente.")
            return
        hash_payload = hashlib.sha256(
            json.dumps({"email": email, "plano": plano_id}, sort_keys=True).encode()
        ).hexdigest()
        with self.loja.lock:
            registro = self.loja.idempotencia.get(chave)
            if registro is not None:
                if registro["hash_payload"] != hash_payload:
                    self._erro(409, "CHAVE_EM_CONFLITO",
                               "Mesma chave de idempotência com payload diferente.")
                    return
                self._json(200, {"pedido": registro["pedido"]},
                           {"X-Idempotency-Replay": "true"})
                return
            pedido = {
                "id": uuid.uuid4().hex, "email": email, "plano": plano_id,
                "valor_centavos": PLANOS[plano_id]["preco_centavos"],
                "status": "aguardando_pagamento",
            }
            self.loja.pedidos[pedido["id"]] = pedido
            self.loja.idempotencia[chave] = {"hash_payload": hash_payload, "pedido": pedido}
        self._json(201, {"pedido": pedido})

    def _webhook_pagamento(self):
        tamanho = int(self.headers.get("Content-Length") or 0)
        bruto = self.rfile.read(tamanho) if tamanho else b"{}"
        esperada = hmac.new(WEBHOOK_SECRET.encode(), bruto, hashlib.sha256).hexdigest()
        recebida = self.headers.get("X-Assinatura") or ""
        if not hmac.compare_digest(esperada, recebida):
            self._erro(401, "ASSINATURA_INVALIDA", "Assinatura do webhook inválida.")
            return
        try:
            corpo = json.loads(bruto or b"{}")
        except json.JSONDecodeError:
            self._erro(422, "VALIDACAO", "JSON inválido.")
            return
        with self.loja.lock:
            pedido = self.loja.pedidos.get(corpo.get("pedido_id") or "")
            if pedido is None:
                self._erro(404, "PEDIDO_NAO_ENCONTRADO", "Pedido não encontrado.")
                return
            if corpo.get("status") == "aprovado":
                pedido["status"] = "pago"
                self.loja.assinaturas[pedido["email"]] = {
                    "plano": pedido["plano"], "status": "ativa",
                    "pedido_id": pedido["id"],
                }
            elif corpo.get("status") == "recusado":
                pedido["status"] = "recusado"
            else:
                self._erro(422, "STATUS_INVALIDO", "Status de webhook inválido.")
                return
        self._json(200, {"recebido": True, "pedido_status": pedido["status"]})


def criar_servidor(porta: int = 0) -> ThreadingHTTPServer:
    Handler.loja = Loja()
    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)
