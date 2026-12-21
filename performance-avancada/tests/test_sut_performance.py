"""Testes do SUT: os gargalos configuráveis se comportam como o anunciado
e o modo otimizado/idempotente corrige o comportamento."""
import json
import urllib.request

from sut.app import buscar_catalogo


def _post(url, corpo):
    req = urllib.request.Request(
        url, data=json.dumps(corpo).encode(),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_busca_otimizada_e_linear_encontram_o_mesmo_item():
    lento = buscar_catalogo("produto-19999", otimizado=False)
    rapido = buscar_catalogo("produto-19999", otimizado=True)
    assert lento == rapido == {"id": 19999, "nome": "produto-19999", "preco": lento["preco"]}
    assert buscar_catalogo("inexistente", otimizado=True) is None


def test_checkout_idempotente_nao_duplica_pedido(sut_url):
    corpo = {"item_id": 7, "chave_idempotencia": "teste-perf-001"}
    s1, p1 = _post(f"{sut_url}/checkout", corpo)
    s2, p2 = _post(f"{sut_url}/checkout", corpo)
    assert s1 == 201 and s2 == 200
    assert p1["pedido_id"] == p2["pedido_id"]


def test_checkout_sem_idempotencia_duplica_pedido(sut_url):
    corpo = {"item_id": 7, "modo": "sem-idempotencia"}
    _, p1 = _post(f"{sut_url}/checkout", corpo)
    _, p2 = _post(f"{sut_url}/checkout", corpo)
    assert p1["pedido_id"] != p2["pedido_id"]  # retentativa amplifica: 2 pedidos


def test_catalogo_via_http(sut_url):
    with urllib.request.urlopen(f"{sut_url}/catalogo?q=produto-00042", timeout=10) as resp:
        assert resp.status == 200
        assert json.loads(resp.read())["id"] == 42
