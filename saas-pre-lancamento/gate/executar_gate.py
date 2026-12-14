"""Gate de lançamento (go/no-go): roda a suíte completa e emite o veredito.

Uso:  python -m gate.executar_gate
Saída: relatorio/relatorio-gate.md + código de saída 0 (APTO) ou 1 (NÃO APTO).
Critérios: 100% da suíte verde (funcional, contrato, segurança, idempotência,
jornada) E budget de performance aprovado (o teste de budget faz parte da suíte).
"""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RELATORIO = RAIZ / "relatorio" / "relatorio-gate.md"


def main() -> int:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=RAIZ, capture_output=True, text=True)
    saida = proc.stdout + proc.stderr
    m = re.search(r"(\d+) passed", saida)
    aprovados = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) failed", saida)
    reprovados = int(m.group(1)) if m else 0
    apto = proc.returncode == 0 and reprovados == 0 and aprovados > 0
    veredito = "APTO PARA LANÇAMENTO" if apto else "NÃO APTO — corrigir e retestar"
    agora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    RELATORIO.parent.mkdir(parents=True, exist_ok=True)
    RELATORIO.write_text(f"""# Relatório do gate de lançamento — SaaS pré-lançamento

Gerado em: {agora} (execução real de `python -m gate.executar_gate`)

## Veredito: **{veredito}**

| Critério | Resultado |
|---|---|
| Suíte completa aprovada | {aprovados} testes aprovados, {reprovados} reprovados |
| Jornada crítica (cadastro → checkout → webhook → assinatura ativa) | incluída na suíte |
| Idempotência/concorrência no checkout | incluída na suíte |
| Contrato + segurança (auth, HMAC, rate limit, vazamento) | incluída na suíte |
| Budget de performance (200 req, p95 dentro do teto, 0 erros) | incluído na suíte |

## Resumo da execução (pytest)

```
{saida.strip().splitlines()[-1] if saida.strip() else 'sem saída'}
```
""", encoding="utf-8")
    print(f"Gate: {veredito} ({aprovados} aprovados, {reprovados} reprovados)")
    print(f"Relatório: {RELATORIO}")
    return 0 if apto else 1


if __name__ == "__main__":
    raise SystemExit(main())
