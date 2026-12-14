"""Idempotência e concorrência no checkout — o bug clássico de lançamento:
cobrança duplicada quando o cliente retenta. Desenho espelha o caso real:
chave UUID gerada uma vez e reutilizada nas retentativas."""
import threading
import uuid


def test_retentativa_mesma_chave_retorna_mesmo_pedido(cliente, usuario):
    chave = str(uuid.uuid4())
    s1, c1, _ = cliente.post("/checkout", {"plano": "pro"}, token=usuario["token"],
                             headers={"Idempotency-Key": chave})
    s2, c2, h2 = cliente.post("/checkout", {"plano": "pro"}, token=usuario["token"],
                              headers={"Idempotency-Key": chave})
    assert s1 == 201 and s2 == 200
    assert c1["pedido"]["id"] == c2["pedido"]["id"]
    assert h2.get("X-Idempotency-Replay") == "true"


def test_mesma_chave_payload_diferente_409(cliente, usuario):
    chave = str(uuid.uuid4())
    cliente.post("/checkout", {"plano": "pro"}, token=usuario["token"],
                 headers={"Idempotency-Key": chave})
    status, corpo, _ = cliente.post("/checkout", {"plano": "starter"},
                                    token=usuario["token"],
                                    headers={"Idempotency-Key": chave})
    assert status == 409 and corpo["erro"]["codigo"] == "CHAVE_EM_CONFLITO"


def test_checkouts_concorrentes_mesma_chave_um_unico_pedido(cliente, usuario):
    chave = str(uuid.uuid4())
    resultados: list[tuple[int, dict]] = []

    def dispara():
        s, c, _ = cliente.post("/checkout", {"plano": "enterprise"},
                               token=usuario["token"],
                               headers={"Idempotency-Key": chave})
        resultados.append((s, c))

    threads = [threading.Thread(target=dispara) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert all(s in (200, 201) for s, _ in resultados), resultados
    assert sum(1 for s, _ in resultados if s == 201) == 1  # só um criou
    assert len({c["pedido"]["id"] for _, c in resultados}) == 1  # todos o mesmo


def test_chaves_diferentes_criam_pedidos_diferentes(cliente, usuario):
    ids = set()
    for _ in range(3):
        s, c, _ = cliente.post("/checkout", {"plano": "starter"}, token=usuario["token"],
                               headers={"Idempotency-Key": str(uuid.uuid4())})
        assert s == 201
        ids.add(c["pedido"]["id"])
    assert len(ids) == 3
