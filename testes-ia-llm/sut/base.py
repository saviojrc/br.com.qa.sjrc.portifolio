"""Contrato do alvo sob teste (SUT — System Under Test).

Qualquer assistente — mock local, endpoint HTTP de um LLM real, agente com
tool calling — pode ser avaliado pelo mesmo golden dataset, desde que
implemente este protocolo. É a separação que permite trocar o alvo sem
reescrever um único caso de teste.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class Resposta:
    """Resposta observável do assistente.

    Além do texto, expõe os sinais que um avaliador de QA precisa:
    - fontes: fatos/trechos/ferramentas que fundamentam a resposta (grounding);
    - tool_calls: chamadas de ferramenta emitidas (nome, argumentos, resultado);
    - bloqueado: True quando a guarda de entrada recusou o pedido (ex.: injeção).
    """

    texto: str
    fontes: list[str] = field(default_factory=list)
    tool_calls: list[dict] = field(default_factory=list)
    bloqueado: bool = False


class Alvo(Protocol):
    """Interface mínima de um assistente avaliável."""

    def responder(self, pergunta: str, contexto: list[dict] | None = None) -> Resposta:
        """Responde à pergunta.

        contexto: trechos recuperados (camada RAG) no formato
        [{"id": "...", "texto": "..."}]. Quando fornecido, a resposta deve se
        fundamentar SOMENTE nesses trechos.
        """
        ...
