# Relatório de Performance

**Fonte:** `resultados/exemplo-resultados.csv` · **Amostras:** 500 · **Duração:** 2.9s

## Métricas (percentis, não médias)

| Métrica | Valor | SLA |
|---|---|---|
| p50 | 143 ms | — |
| p90 | 160 ms | — |
| p95 | 160 ms | ≤ 500 ms |
| p99 | 274 ms | — |
| Máximo | 326 ms | — |
| Taxa de erro | 0.00% | ≤ 1.0% |
| Throughput | 174.5 req/s | — |

## Por degrau de carga

| Usuários | Amostras | Erros | p95 (ms) | Throughput (req/s) |
|---|---|---|---|---|
| 5 | 50 | 0 | 312 | 90.2 |
| 15 | 150 | 0 | 124 | 192.5 |
| 30 | 300 | 0 | 160 | 196.0 |

**Ponto de joelho:** não atingido nos degraus executados

## Diagnóstico de gargalos

### Nenhum gargalo evidente dentro dos SLAs
- **Evidência:** p95 160 ms, erro 0.00%, throughput 174.5 rps
- **Investigação:** Subir o próximo degrau de carga ou prolongar a duração (soak) para expor vazamento de recursos antes de declarar capacidade.

## Veredito

**APROVADO** — p95 e taxa de erro dentro dos SLAs definidos.
