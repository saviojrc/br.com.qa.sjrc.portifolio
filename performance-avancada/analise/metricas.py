"""Métricas de performance: percentis, throughput e ponto de joelho.

Lê resultados no formato JTL/CSV do JMeter (colunas ``timeStamp,elapsed,
label,responseCode,success``) ou no formato gerado por ``carga/gerar_carga.py``
(mesmas colunas). Nenhuma dependência além da biblioteca padrão.
"""
from __future__ import annotations

import csv
import io
import math
from dataclasses import dataclass, field


@dataclass
class Amostra:
    timestamp_ms: int
    elapsed_ms: float
    label: str
    sucesso: bool
    degrau: int = 0  # nível de carga (usuários) que gerou a amostra, se houver


@dataclass
class Resumo:
    total: int
    erros: int
    taxa_erro: float
    p50: float
    p90: float
    p95: float
    p99: float
    maximo: float
    throughput_rps: float
    duracao_s: float
    por_degrau: dict[int, dict] = field(default_factory=dict)


def percentil(valores: list[float], p: float) -> float:
    """Percentil por interpolação linear (mesmo método do Aggregate Report)."""
    if not valores:
        return 0.0
    ordenados = sorted(valores)
    if len(ordenados) == 1:
        return ordenados[0]
    pos = (p / 100.0) * (len(ordenados) - 1)
    base = math.floor(pos)
    resto = pos - base
    if base + 1 >= len(ordenados):
        return ordenados[-1]
    return ordenados[base] + resto * (ordenados[base + 1] - ordenados[base])


def carregar_csv(texto: str) -> list[Amostra]:
    amostras = []
    leitor = csv.DictReader(io.StringIO(texto))
    for linha in leitor:
        try:
            amostras.append(
                Amostra(
                    timestamp_ms=int(float(linha["timeStamp"])),
                    elapsed_ms=float(linha["elapsed"]),
                    label=linha.get("label", ""),
                    sucesso=str(linha.get("success", "true")).lower() == "true",
                    degrau=int(linha.get("degrau") or 0),
                )
            )
        except (KeyError, TypeError, ValueError):
            continue  # linha malformada não derruba a análise
    return amostras


def resumir(amostras: list[Amostra]) -> Resumo:
    if not amostras:
        return Resumo(0, 0, 0.0, 0, 0, 0, 0, 0, 0.0, 0.0)
    tempos = [a.elapsed_ms for a in amostras]
    erros = sum(1 for a in amostras if not a.sucesso)
    inicio = min(a.timestamp_ms for a in amostras)
    fim = max(a.timestamp_ms + a.elapsed_ms for a in amostras)
    duracao = max((fim - inicio) / 1000.0, 0.001)

    por_degrau: dict[int, dict] = {}
    for degrau in sorted({a.degrau for a in amostras}):
        sub = [a for a in amostras if a.degrau == degrau]
        tempos_d = [a.elapsed_ms for a in sub]
        ini_d = min(a.timestamp_ms for a in sub)
        fim_d = max(a.timestamp_ms + a.elapsed_ms for a in sub)
        dur_d = max((fim_d - ini_d) / 1000.0, 0.001)
        por_degrau[degrau] = {
            "total": len(sub),
            "erros": sum(1 for a in sub if not a.sucesso),
            "p95": percentil(tempos_d, 95),
            "throughput_rps": len(sub) / dur_d,
        }

    return Resumo(
        total=len(amostras),
        erros=erros,
        taxa_erro=erros / len(amostras),
        p50=percentil(tempos, 50),
        p90=percentil(tempos, 90),
        p95=percentil(tempos, 95),
        p99=percentil(tempos, 99),
        maximo=max(tempos),
        throughput_rps=len(amostras) / duracao,
        duracao_s=duracao,
        por_degrau=por_degrau,
    )


def ponto_de_joelho(resumo: Resumo, fator_latencia: float = 3.0) -> int | None:
    """Degrau onde o sistema satura: p95 explode sem o throughput acompanhar.

    Critério: primeiro degrau cujo p95 é >= ``fator_latencia`` x o p95 do
    menor degrau E cujo throughput cresce menos de 20% sobre o degrau
    anterior. É o 'knee point' clássico: a partir dele, mais carga só
    gera fila, não vazão.
    """
    degraus = sorted(d for d in resumo.por_degrau if d > 0)
    if len(degraus) < 2:
        return None
    base = resumo.por_degrau[degraus[0]]["p95"] or 1.0
    anterior = None
    for d in degraus:
        atual = resumo.por_degrau[d]
        if anterior is not None:
            crescimento = atual["throughput_rps"] / max(anterior["throughput_rps"], 0.001)
            if atual["p95"] >= fator_latencia * base and crescimento < 1.20:
                return d
        anterior = atual
    return None
