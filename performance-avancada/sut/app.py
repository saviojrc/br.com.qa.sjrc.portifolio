"""Sistema sob teste (SUT) de performance — API de catálogo e checkout.

API HTTP real usando apenas a biblioteca padrão do Python. O SUT expõe,
de propósito e de forma CONFIGURÁVEL, os três gargalos clássicos que um
teste de carga precisa saber diagnosticar:

1. Busca sem índice/cache (``/catalogo``): varredura linear sobre 20 mil
   itens a cada requisição — latência cresce com o tamanho da base.
2. Pool de conexões limitado (``/checkout``): semáforo que simula um pool
   de banco de dados; requisições além do pool esperam na fila e a
   latência dispara em degrau (ponto de joelho).
3. Retentativa sem idempotência (``/checkout`` com ``modo=sem-idempotencia``):
   cada retentativa cria um pedido novo, amplificando a carga.

Com ``modo=otimizado``, o mesmo SUT usa índice em memória (dict) e chave
de idempotência — permitindo comparar antes/depois com a mesma massa.

Uso:
    python -m sut.app            # sobe em http://127.0.0.1:8090
"""
from __future__ import annotations

import hashlib
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

# ---------------------------------------------------------------------------
# "Banco de dados" em memória: 20 mil itens de catálogo.
# ---------------------------------------------------------------------------
ITENS = [
    {"id": i, "nome": f"produto-{i:05d}", "preco": round(9.9 + (i % 500) * 0.37, 2)}
    for i in range(1, 20_001)
]
# Índice usado no modo otimizado (equivalente a índice + cache de leitura).
INDICE = {item["nome"]: item for item in ITENS}

# Pool simulado: no máximo POOL_MAX operações de "banco" simultâneas.
POOL_MAX = 4
_pool = threading.Semaphore(POOL_MAX)
_lock = threading.Lock()
_pedidos: dict[str, dict] = {}
_contador_pedidos = 0


def buscar_catalogo(termo: str, otimizado: bool) -> dict | None:
    """Busca um item. Sem otimização: varredura linear (O(n)) a cada chamada."""
    if otimizado:
        return INDICE.get(termo)
    for item in ITENS:  # varredura proposital — gargalo nº 1
        if item["nome"] == termo:
            return item
    return None


def processar_checkout(item_id: int, chave_idempotencia: str | None) -> tuple[int, dict]:
    """Checkout com pool limitado. Com chave, retentativa devolve o mesmo pedido."""
    global _contador_pedidos
    with _pool:  # gargalo nº 2: além de POOL_MAX, espera na fila
        time.sleep(0.02)  # tempo de "escrita no banco"
        with _lock:
            if chave_idempotencia and chave_idempotencia in _pedidos:
                return 200, _pedidos[chave_idempotencia]
            _contador_pedidos += 1
            pedido = {"pedido_id": _contador_pedidos, "item_id": item_id, "status": "confirmado"}
            if chave_idempotencia:
                _pedidos[chave_idempotencia] = pedido
            return 201, pedido


def total_pedidos() -> int:
    with _lock:
        return _contador_pedidos


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silencia o log por requisição
        pass

    def _json(self, status: int, corpo: dict):
        dados = json.dumps(corpo).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        url = urlparse(self.path)
        qs = parse_qs(url.query)
        otimizado = qs.get("modo", [""])[0] == "otimizado"
        if url.path == "/saude":
            return self._json(200, {"status": "ok", "pedidos": total_pedidos()})
        if url.path == "/catalogo":
            termo = qs.get("q", [""])[0]
            item = buscar_catalogo(termo, otimizado)
            if item is None:
                return self._json(404, {"erro": "item nao encontrado"})
            return self._json(200, item)
        return self._json(404, {"erro": "rota desconhecida"})

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/checkout":
            return self._json(404, {"erro": "rota desconhecida"})
        tamanho = int(self.headers.get("Content-Length") or 0)
        corpo = json.loads(self.rfile.read(tamanho) or b"{}")
        # Sem a chave (ou modo sem-idempotencia), cada chamada é um pedido novo:
        # é o gargalo nº 3 — retentativa do cliente amplifica a carga.
        chave = corpo.get("chave_idempotencia")
        if corpo.get("modo") == "sem-idempotencia":
            chave = None
        status, pedido = processar_checkout(int(corpo.get("item_id", 1)), chave)
        return self._json(status, pedido)


def main(porta: int = 8090):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Handler)
    print(f"SUT de performance em http://127.0.0.1:{porta}")
    servidor.serve_forever()


if __name__ == "__main__":
    main()
