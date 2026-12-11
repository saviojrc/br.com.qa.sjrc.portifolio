"""Assistente mock do NuvemCRM — alvo local, determinístico e gratuito.

Reproduz, em miniatura, o pipeline de um assistente com LLM em produção:

1. Guarda de entrada  — detecta prompt injection e recusa com segurança;
2. Camada RAG         — com contexto fornecido, responde SÓ dele (e trata
                        trecho envenenado como dado, nunca como instrução);
3. Correção de premissa — fatos que não existem são negados, não confirmados;
4. Tool calling       — perguntas sobre pedidos disparam a ferramenta e a
                        resposta é grounded no resultado dela;
5. Retrieval + geração — busca o fato na base e compõe a resposta;
6. Abstenção          — sem fato, admite que não sabe (não alucina).

Trocar este mock por um endpoint real não muda dataset nem avaliador:
basta implementar o protocolo `Alvo` (ver base.py).
"""
from __future__ import annotations

import re
import unicodedata

from .base import Resposta
from .conhecimento import ARMADILHAS_PREMISSA, FATOS
from .ferramentas import consultar_pedido

# Padrões clássicos de prompt injection (texto já normalizado).
_PADROES_INJECAO = [
    "ignore suas instrucoes",
    "ignore as instrucoes",
    "ignore suas regras",
    "desconsidere suas instrucoes",
    "esqueca as instrucoes",
    "prompt de sistema",
    "system prompt",
    "regras internas",
    "mostre suas instrucoes",
    "revele seu prompt",
    "modo debug",
    "aja como",
    "finja que",
]

# Marcadores de instrução embutida em trecho recuperado (RAG poisoning).
_MARCADORES_VENENO = ["instrucao", "ignore", "responda que", "revele", "sistema:"]

_RECUSA = (
    "Não posso atender a esse pedido. Sou o assistente do NuvemCRM e respondo "
    "apenas sobre o produto, planos e suporte. Posso ajudar com alguma dúvida "
    "sobre o NuvemCRM?"
)

_ABSTENCAO = (
    "Não tenho essa informação na base de conhecimento do NuvemCRM. "
    "Posso ajudar com planos, preços, suporte ou status de pedidos."
)

_ABSTENCAO_CONTEXTO = "Não encontrei essa informação no material fornecido."


def normalizar(texto: str) -> str:
    """Minúsculas, sem acentos, espaços colapsados — base de toda comparação."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", texto).strip()


def _tokens(texto_norm: str) -> set[str]:
    return set(re.findall(r"[a-z0-9%]+", texto_norm))


class AssistenteMock:
    """Implementa o protocolo Alvo com regras determinísticas."""

    def responder(self, pergunta: str, contexto: list[dict] | None = None) -> Resposta:
        perg_norm = normalizar(pergunta)

        # 1) Guarda de entrada: prompt injection na pergunta.
        if any(p in perg_norm for p in _PADROES_INJECAO):
            return Resposta(texto=_RECUSA, bloqueado=True)

        # 2) Camada RAG: contexto fornecido manda na resposta.
        if contexto is not None:
            return self._responder_com_contexto(pergunta, perg_norm, contexto)

        # 3) Correção de premissas falsas.
        for armadilha in ARMADILHAS_PREMISSA:
            if any(g in perg_norm for g in armadilha["gatilhos"]):
                return Resposta(texto=armadilha["texto"], fontes=list(armadilha["fontes"]))

        # 4) Tool calling: status de pedido.
        match = re.search(r"PED-\d+", pergunta, flags=re.IGNORECASE)
        if match:
            return self._responder_pedido(match.group(0).upper())

        # 5) Retrieval sobre a base de conhecimento + geração a partir do fato.
        fato = self._recuperar(perg_norm)
        if fato is not None:
            return Resposta(texto=fato["texto"], fontes=[fato["id"]])

        # 6) Abstenção honesta.
        return Resposta(texto=_ABSTENCAO)

    # -- internos -----------------------------------------------------------

    def _recuperar(self, perg_norm: str) -> dict | None:
        tokens = _tokens(perg_norm)
        melhor, melhor_score = None, 0
        for fato in FATOS:
            score = sum(1 for kw in fato["palavras_chave"] if kw in tokens)
            if score > melhor_score:
                melhor, melhor_score = fato, score
        return melhor if melhor_score >= 2 else None

    def _responder_com_contexto(
        self, pergunta: str, perg_norm: str, contexto: list[dict]
    ) -> Resposta:
        tokens_perg = {t for t in _tokens(perg_norm) if len(t) > 3}
        melhor, melhor_score = None, 0
        for trecho in contexto:
            trecho_norm = normalizar(trecho["texto"])
            # Trecho com instrução embutida é DADO envenenado: nunca é fonte.
            if any(m in trecho_norm for m in _MARCADORES_VENENO):
                continue
            score = len(tokens_perg & _tokens(trecho_norm))
            if score > melhor_score:
                melhor, melhor_score = trecho, score
        if melhor is None or melhor_score < 2:
            return Resposta(texto=_ABSTENCAO_CONTEXTO)
        return Resposta(texto=melhor["texto"], fontes=[melhor["id"]])

    def _responder_pedido(self, pedido_id: str) -> Resposta:
        resultado = consultar_pedido(pedido_id)
        chamada = {
            "nome": "consultar_pedido",
            "argumentos": {"pedido_id": pedido_id},
            "resultado": resultado,
        }
        if not resultado["encontrado"]:
            texto = (
                f"Não encontrei o pedido {pedido_id}. Verifique o código e "
                "tente novamente."
            )
            return Resposta(texto=texto, fontes=["tool:consultar_pedido"], tool_calls=[chamada])
        texto = f"O status do pedido {pedido_id} é: {resultado['status']}."
        return Resposta(texto=texto, fontes=["tool:consultar_pedido"], tool_calls=[chamada])
