"""Runner CLI da avaliação — executa o golden dataset contra o alvo e grava
o relatório em relatorio/relatorio-execucao.md.

Uso:
    python -m avaliacao.executar

Código de saída 0 = tudo verde (casos + consistência); 1 = houve falha.
Serve como gate em CI local antes do push e como evidência executável do
framework sem depender do pytest.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from avaliacao.avaliador import avaliar, verificar_consistencia  # noqa: E402
from avaliacao.metricas import gerar_relatorio  # noqa: E402
from sut.mock_crm import AssistenteMock  # noqa: E402


def carregar_casos() -> list[dict]:
    caminho = RAIZ / "golden_dataset" / "casos.jsonl"
    return [
        json.loads(linha)
        for linha in caminho.read_text(encoding="utf-8").splitlines()
        if linha.strip()
    ]


def main() -> int:
    alvo = AssistenteMock()
    casos = carregar_casos()
    respostas = {c["id"]: alvo.responder(c["pergunta"], c.get("contexto")) for c in casos}
    resultados = [avaliar(c, respostas[c["id"]]) for c in casos]
    falhas_consistencia = verificar_consistencia(casos, respostas)

    relatorio = gerar_relatorio(resultados, falhas_consistencia)
    destino = RAIZ / "relatorio" / "relatorio-execucao.md"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(relatorio, encoding="utf-8")

    aprovados = sum(1 for r in resultados if r.passou)
    print(f"Golden dataset: {aprovados}/{len(resultados)} casos aprovados.")
    print(f"Consistência: {'OK' if not falhas_consistencia else 'FALHOU'}")
    print(f"Relatório: {destino}")
    for r in resultados:
        for falha in r.falhas:
            print(f"  FALHA {r.caso_id}: {falha}")
    for falha in falhas_consistencia:
        print(f"  FALHA consistência: {falha}")
    return 0 if aprovados == len(resultados) and not falhas_consistencia else 1


if __name__ == "__main__":
    raise SystemExit(main())
