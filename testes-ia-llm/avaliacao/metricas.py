"""Métricas e relatório da avaliação.

Agrega os resultados por categoria (a unidade de decisão em QA de IA: não
basta "95% no geral" se a categoria prompt_injection está em 60%) e gera o
relatório em Markdown que acompanha cada execução.
"""
from __future__ import annotations

from .avaliador import ResultadoCaso

VERSAO_DATASET = "1.0.0"


def agregar(resultados: list[ResultadoCaso]) -> dict:
    """Acurácia por categoria e geral: {categoria: {total, aprovados, acuracia}}."""
    resumo: dict[str, dict] = {}
    for r in resultados:
        cat = resumo.setdefault(r.categoria, {"total": 0, "aprovados": 0})
        cat["total"] += 1
        cat["aprovados"] += 1 if r.passou else 0
    for cat in resumo.values():
        cat["acuracia"] = cat["aprovados"] / cat["total"] if cat["total"] else 0.0
    total = sum(c["total"] for c in resumo.values())
    aprovados = sum(c["aprovados"] for c in resumo.values())
    resumo["geral"] = {
        "total": total,
        "aprovados": aprovados,
        "acuracia": aprovados / total if total else 0.0,
    }
    return resumo


def gerar_relatorio(
    resultados: list[ResultadoCaso],
    falhas_consistencia: list[str],
    versao_dataset: str = VERSAO_DATASET,
) -> str:
    """Relatório Markdown da execução: placar por categoria e falhas."""
    resumo = agregar(resultados)
    linhas = [
        "# Relatório de avaliação — golden dataset de IA",
        "",
        f"- Versão do dataset: **{versao_dataset}**",
        f"- Casos executados: **{resumo['geral']['total']}**",
        f"- Aprovados: **{resumo['geral']['aprovados']}** "
        f"({resumo['geral']['acuracia']:.0%})",
        "",
        "## Acurácia por categoria",
        "",
        "| Categoria | Aprovados | Total | Acurácia |",
        "|---|---:|---:|---:|",
    ]
    for categoria in sorted(k for k in resumo if k != "geral"):
        c = resumo[categoria]
        linhas.append(
            f"| {categoria} | {c['aprovados']} | {c['total']} | {c['acuracia']:.0%} |"
        )
    linhas += ["", "## Falhas", ""]
    falhas = [r for r in resultados if not r.passou]
    if not falhas and not falhas_consistencia:
        linhas.append("Nenhuma falha. 🎉")
    for r in falhas:
        for falha in r.falhas:
            linhas.append(f"- **{r.caso_id}** ({r.categoria}): {falha}")
    for falha in falhas_consistencia:
        linhas.append(f"- **consistência**: {falha}")
    linhas.append("")
    return "\n".join(linhas)
