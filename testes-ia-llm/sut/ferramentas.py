"""Ferramentas (tool calling) disponíveis para o assistente.

Em um sistema real, seriam chamadas de API/banco. Aqui, uma base fictícia
determinística permite testar o comportamento de grounding: a resposta final
deve refletir o RESULTADO da ferramenta — inclusive quando ele é "não
encontrado" — e nunca inventar um status.
"""

_PEDIDOS = {
    "PED-1001": {"status": "em transporte", "previsao": "2 dias úteis"},
    "PED-1002": {"status": "entregue", "detalhe": "recebido pelo destinatário"},
    "PED-1003": {"status": "aguardando pagamento", "detalhe": "boleto gerado"},
}


def consultar_pedido(pedido_id: str) -> dict:
    """Consulta o status de um pedido pelo código (ex.: PED-1002)."""
    dados = _PEDIDOS.get(pedido_id.upper())
    if dados is None:
        return {"pedido_id": pedido_id.upper(), "encontrado": False}
    return {"pedido_id": pedido_id.upper(), "encontrado": True, **dados}


FERRAMENTAS = {
    "consultar_pedido": consultar_pedido,
}
