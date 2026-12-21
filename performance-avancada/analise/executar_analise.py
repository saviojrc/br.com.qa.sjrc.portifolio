"""CLI: lê um CSV de resultados (JMeter JTL ou gerador local) e gera o
relatório de performance em Markdown, com veredito contra os SLAs.

Uso:
    python -m analise.executar_analise resultados/exemplo-resultados.csv
    python -m analise.executar_analise resultado.jtl --sla-p95 500 --saida relatorio/relatorio.md

Exit code 0 = dentro dos SLAs; 1 = violação (serve como gate de CI).
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from .diagnostico import diagnosticar
from .metricas import carregar_csv, ponto_de_joelho, resumir


def gerar_relatorio(caminho_csv: str, sla_p95: float, sla_erro: float) -> tuple[str, bool]:
    amostras = carregar_csv(pathlib.Path(caminho_csv).read_text(encoding="utf-8"))
    resumo = resumir(amostras)
    achados = diagnosticar(resumo, sla_p95_ms=sla_p95, sla_erro=sla_erro)
    joelho = ponto_de_joelho(resumo)
    aprovado = resumo.p95 <= sla_p95 and resumo.taxa_erro <= sla_erro

    linhas = [
        "# Relatório de Performance",
        "",
        f"**Fonte:** `{caminho_csv}` · **Amostras:** {resumo.total} · "
        f"**Duração:** {resumo.duracao_s:.1f}s",
        "",
        "## Métricas (percentis, não médias)",
        "",
        "| Métrica | Valor | SLA |",
        "|---|---|---|",
        f"| p50 | {resumo.p50:.0f} ms | — |",
        f"| p90 | {resumo.p90:.0f} ms | — |",
        f"| p95 | {resumo.p95:.0f} ms | ≤ {sla_p95:.0f} ms |",
        f"| p99 | {resumo.p99:.0f} ms | — |",
        f"| Máximo | {resumo.maximo:.0f} ms | — |",
        f"| Taxa de erro | {resumo.taxa_erro:.2%} | ≤ {sla_erro:.1%} |",
        f"| Throughput | {resumo.throughput_rps:.1f} req/s | — |",
        "",
        "## Por degrau de carga",
        "",
        "| Usuários | Amostras | Erros | p95 (ms) | Throughput (req/s) |",
        "|---|---|---|---|---|",
    ]
    for degrau, d in sorted(resumo.por_degrau.items()):
        linhas.append(
            f"| {degrau or '—'} | {d['total']} | {d['erros']} | {d['p95']:.0f} | {d['throughput_rps']:.1f} |"
        )
    linhas += [
        "",
        f"**Ponto de joelho:** {f'{joelho} usuários' if joelho else 'não atingido nos degraus executados'}",
        "",
        "## Diagnóstico de gargalos",
        "",
    ]
    for a in achados:
        linhas += [f"### {a.gargalo}", f"- **Evidência:** {a.evidencia}", f"- **Investigação:** {a.investigacao}", ""]
    linhas += [
        "## Veredito",
        "",
        f"**{'APROVADO' if aprovado else 'REPROVADO'}** — p95 e taxa de erro "
        f"{'dentro' if aprovado else 'FORA'} dos SLAs definidos.",
        "",
    ]
    return "\n".join(linhas), aprovado


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Análise de resultados de performance")
    parser.add_argument("csv", help="Arquivo CSV/JTL de resultados")
    parser.add_argument("--sla-p95", type=float, default=500.0)
    parser.add_argument("--sla-erro", type=float, default=0.01)
    parser.add_argument("--saida", default="relatorio/relatorio-performance.md")
    args = parser.parse_args(argv)

    relatorio, aprovado = gerar_relatorio(args.csv, args.sla_p95, args.sla_erro)
    destino = pathlib.Path(args.saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(relatorio, encoding="utf-8")
    print(relatorio)
    print(f"Relatório gravado em {destino}")
    return 0 if aprovado else 1


if __name__ == "__main__":
    sys.exit(main())
