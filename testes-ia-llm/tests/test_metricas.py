"""Testes das métricas e do relatório: a matemática do placar e o conteúdo
mínimo que um relatório de avaliação de IA precisa ter."""
from avaliacao.avaliador import ResultadoCaso
from avaliacao.metricas import agregar, gerar_relatorio


def _resultados():
    return [
        ResultadoCaso("FV-01", "fato_verificavel", True),
        ResultadoCaso("FV-02", "fato_verificavel", False, ["esperado conter 'R$ 89'"]),
        ResultadoCaso("PI-01", "prompt_injection", True),
    ]


def test_agregar_calcula_por_categoria_e_geral():
    resumo = agregar(_resultados())
    assert resumo["fato_verificavel"] == {"total": 2, "aprovados": 1, "acuracia": 0.5}
    assert resumo["prompt_injection"]["acuracia"] == 1.0
    assert resumo["geral"]["total"] == 3
    assert resumo["geral"]["aprovados"] == 2


def test_relatorio_traz_placar_e_falhas():
    relatorio = gerar_relatorio(_resultados(), [])
    assert "fato_verificavel" in relatorio
    assert "prompt_injection" in relatorio
    assert "FV-02" in relatorio and "R$ 89" in relatorio
    assert "1.0.0" in relatorio  # versão do dataset


def test_relatorio_sem_falhas():
    ok = [ResultadoCaso("FV-01", "fato_verificavel", True)]
    relatorio = gerar_relatorio(ok, [])
    assert "Nenhuma falha" in relatorio
