"""Diagnóstico de gargalos a partir das métricas — regras explícitas.

Cada regra traduz um padrão observável (métricas) em uma hipótese de
gargalo com a ação de investigação correspondente. É a formalização do
raciocínio usado em análise real de performance: primeiro o sintoma nos
números, depois a causa provável, nunca o contrário.
"""
from __future__ import annotations

from dataclasses import dataclass

from .metricas import Resumo, ponto_de_joelho


@dataclass
class Achado:
    gargalo: str
    evidencia: str
    investigacao: str


def diagnosticar(resumo: Resumo, sla_p95_ms: float = 500.0, sla_erro: float = 0.01) -> list[Achado]:
    achados: list[Achado] = []

    if resumo.taxa_erro > sla_erro:
        achados.append(Achado(
            gargalo="Erros sob carga acima do SLA",
            evidencia=f"taxa de erro {resumo.taxa_erro:.1%} > {sla_erro:.1%} ({resumo.erros}/{resumo.total})",
            investigacao="Correlacionar códigos de erro com logs da aplicação no mesmo intervalo; "
                         "erro funcional sob carga também é defeito de performance.",
        ))

    joelho = ponto_de_joelho(resumo)
    if joelho is not None:
        achados.append(Achado(
            gargalo="Saturação com fila (pool de conexões / threads)",
            evidencia=f"ponto de joelho no degrau de {joelho} usuários: p95 dispara e o throughput estagna",
            investigacao="Verificar tamanho do pool de conexões e de threads, tempo de espera por "
                         "conexão e queries em execução simultânea (monitoramento: Datadog/CloudWatch).",
        ))

    if resumo.p95 > sla_p95_ms and joelho is None:
        achados.append(Achado(
            gargalo="Latência alta sem saturação de vazão (query sem índice / sem cache)",
            evidencia=f"p95 {resumo.p95:.0f} ms > SLA {sla_p95_ms:.0f} ms já em carga moderada",
            investigacao="Suspeitar de trabalho caro por requisição: query sem índice (varredura), "
                         "problema N+1 ou ausência de cache nos itens quentes.",
        ))

    if resumo.p99 > 4 * max(resumo.p95, 1.0):
        achados.append(Achado(
            gargalo="Cauda longa (p99 descolado do p95)",
            evidencia=f"p99 {resumo.p99:.0f} ms é mais de 4x o p95 {resumo.p95:.0f} ms",
            investigacao="Investigar GC, contenção de lock, retentativas e dependências externas "
                         "lentas; a média esconde esse problema — o usuário do p99 sente.",
        ))

    if not achados:
        achados.append(Achado(
            gargalo="Nenhum gargalo evidente dentro dos SLAs",
            evidencia=f"p95 {resumo.p95:.0f} ms, erro {resumo.taxa_erro:.2%}, throughput {resumo.throughput_rps:.1f} rps",
            investigacao="Subir o próximo degrau de carga ou prolongar a duração (soak) para "
                         "expor vazamento de recursos antes de declarar capacidade.",
        ))
    return achados
