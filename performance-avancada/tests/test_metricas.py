"""Testes das métricas: percentis, resumo e ponto de joelho."""
from analise.metricas import Amostra, percentil, ponto_de_joelho, resumir


def test_percentil_interpolacao():
    valores = list(range(1, 101))  # 1..100
    assert percentil(valores, 50) == 50.5
    assert percentil(valores, 95) == 95.05
    assert percentil([], 95) == 0.0
    assert percentil([42.0], 99) == 42.0


def _amostras(degrau, n, elapsed, inicio=0):
    return [
        Amostra(timestamp_ms=inicio + i * 100, elapsed_ms=elapsed, label="checkout",
                sucesso=True, degrau=degrau)
        for i in range(n)
    ]


def test_resumo_calcula_erros_e_throughput():
    amostras = _amostras(5, 10, 100.0)
    amostras[0].sucesso = False
    resumo = resumir(amostras)
    assert resumo.total == 10
    assert resumo.erros == 1
    assert resumo.taxa_erro == 0.1
    assert resumo.p95 == 100.0
    assert resumo.throughput_rps > 0


def test_ponto_de_joelho_detecta_saturacao():
    # Degraus 5 e 15 rápidos; degrau 30 com p95 10x e throughput estagnado.
    amostras = []
    amostras += _amostras(5, 50, 50.0, inicio=0)
    amostras += _amostras(15, 50, 60.0, inicio=10_000)
    amostras += _amostras(30, 50, 600.0, inicio=20_000)
    resumo = resumir(amostras)
    assert ponto_de_joelho(resumo) == 30


def test_sem_joelho_quando_vazao_acompanha():
    amostras = []
    amostras += _amostras(5, 20, 50.0, inicio=0)
    amostras += _amostras(15, 60, 55.0, inicio=10_000)  # 3x amostras no mesmo tempo
    resumo = resumir(amostras)
    assert ponto_de_joelho(resumo) is None
