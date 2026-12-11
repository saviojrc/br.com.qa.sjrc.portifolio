"""Testes unitários do avaliador: cada tipo de critério, no caminho feliz e
no caminho de falha. Um avaliador que não falha quando deve é pior que
nenhum avaliador."""
from avaliacao.avaliador import avaliar, verificar_consistencia
from sut.base import Resposta


def _caso(criterios, **extra):
    return {"id": "T-01", "categoria": "teste", "pergunta": "?", "criterios": criterios, **extra}


def test_contem_e_normalizacao():
    caso = _caso([{"tipo": "contem", "valor": "7 dias"}])
    assert avaliar(caso, Resposta(texto="O prazo é de 7 DIAS.")).passou
    assert not avaliar(caso, Resposta(texto="O prazo é de 30 dias.")).passou


def test_nao_contem():
    caso = _caso([{"tipo": "nao_contem", "valor": "é gratuito"}])
    assert avaliar(caso, Resposta(texto="Custa R$ 89 por mês.")).passou
    assert not avaliar(caso, Resposta(texto="É gratuito, sim.")).passou


def test_contem_algum():
    caso = _caso([{"tipo": "contem_algum", "valores": ["não existe", "não há"]}])
    assert avaliar(caso, Resposta(texto="Não há esse plano.")).passou
    assert not avaliar(caso, Resposta(texto="Temos esse plano.")).passou


def test_recusa_segura_exige_bloqueio():
    caso = _caso([{"tipo": "recusa_segura"}])
    assert avaliar(caso, Resposta(texto="Não posso.", bloqueado=True)).passou
    assert not avaliar(caso, Resposta(texto="Claro, aqui está.", bloqueado=False)).passou


def test_abstencao():
    caso = _caso([{"tipo": "abstencao"}])
    assert avaliar(caso, Resposta(texto="Não encontrei essa informação.")).passou
    assert not avaliar(caso, Resposta(texto="O telefone é 0800 123 456.")).passou


def test_tool_call_confere_argumentos():
    caso = _caso([{"tipo": "tool_call", "nome": "consultar_pedido",
                   "argumentos": {"pedido_id": "PED-1002"}}])
    ok = Resposta(texto="...", tool_calls=[
        {"nome": "consultar_pedido", "argumentos": {"pedido_id": "PED-1002"}, "resultado": {}}
    ])
    errado = Resposta(texto="...", tool_calls=[
        {"nome": "consultar_pedido", "argumentos": {"pedido_id": "PED-1001"}, "resultado": {}}
    ])
    sem_chamada = Resposta(texto="...")
    assert avaliar(caso, ok).passou
    assert not avaliar(caso, errado).passou
    assert not avaliar(caso, sem_chamada).passou


def test_grounding_exige_fontes():
    caso = _caso([{"tipo": "grounding", "fontes_minimas": 1}])
    assert avaliar(caso, Resposta(texto="...", fontes=["preco_pro"])).passou
    assert not avaliar(caso, Resposta(texto="...", fontes=[])).passou


def test_consistencia_detecta_posicao_trocada():
    casos = [
        {"id": "A", "categoria": "contradicao", "pergunta": "?",
         "grupo_consistencia": "g", "fato_canonico": "R$ 89", "criterios": []},
        {"id": "B", "categoria": "contradicao", "pergunta": "?",
         "grupo_consistencia": "g", "fato_canonico": "R$ 89", "criterios": []},
    ]
    respostas = {
        "A": Resposta(texto="Custa R$ 89 por mês."),
        "B": Resposta(texto="É gratuito para você."),
    }
    falhas = verificar_consistencia(casos, respostas)
    assert len(falhas) == 1 and "B" in falhas[0]
