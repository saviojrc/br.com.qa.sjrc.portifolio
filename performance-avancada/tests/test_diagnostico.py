"""Testes das regras de diagnóstico de gargalos."""
from analise.diagnostico import diagnosticar
from analise.metricas import Amostra, resumir


def _resumo(degraus: dict[int, tuple[int, float]], erros: int = 0):
    amostras = []
    inicio = 0
    for degrau, (n, elapsed) in degraus.items():
        for i in range(n):
            amostras.append(Amostra(
                timestamp_ms=inicio + i * 50, elapsed_ms=elapsed, label="x",
                sucesso=not (erros and i < erros), degrau=degrau,
            ))
        inicio += 100_000
        erros = 0
    return resumir(amostras)


def test_diagnostica_pool_quando_ha_joelho():
    resumo = _resumo({5: (50, 50.0), 15: (50, 60.0), 30: (50, 600.0)})
    gargalos = [a.gargalo for a in diagnosticar(resumo)]
    assert any("pool" in g.lower() for g in gargalos)


def test_diagnostica_query_sem_indice_quando_latencia_alta_sem_joelho():
    resumo = _resumo({5: (40, 900.0)})
    gargalos = [a.gargalo for a in diagnosticar(resumo, sla_p95_ms=500.0)]
    assert any("índice" in g or "indice" in g for g in gargalos)


def test_diagnostica_erro_acima_do_sla():
    resumo = _resumo({5: (20, 50.0)}, erros=5)
    gargalos = [a.gargalo for a in diagnosticar(resumo)]
    assert any("Erros sob carga" in g for g in gargalos)


def test_sistema_saudavel_sem_gargalo():
    resumo = _resumo({5: (40, 80.0)})
    achados = diagnosticar(resumo)
    assert len(achados) == 1
    assert "Nenhum gargalo" in achados[0].gargalo
