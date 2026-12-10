# Testes de Performance — Apache JMeter

Plano de carga (`plano-carga-api.jmx`) contra uma API pública de exemplo, acompanhado da estratégia que aplico em testes de performance.

## Como executar

```bash
# Modo nao-GUI (recomendado para carga de verdade)
jmeter -n -t plano-carga-api.jmx -l resultado.jtl -e -o relatorio-html

# Ajustando a carga pela linha de comando
jmeter -n -t plano-carga-api.jmx -Jthreads=100 -Jrampup=120 -l resultado.jtl
```

## Estratégia aplicada

| Elemento | Configuração neste plano | Por quê |
|---|---|---|
| Thread Group | 50 usuários virtuais | Ponto de partida; escalar em degraus (50 → 100 → 200...) |
| Ramp-up | 60 segundos | Subida gradual evita "thundering herd" e isola o ponto de saturação |
| Loops | 10 por usuário | Volume suficiente para percentis confiáveis (p90/p95/p99) |
| Assertions | HTTP 200 e resposta < 2.000 ms | Erro funcional sob carga também é defeito de performance |
| Listeners | Summary Report e Aggregate Report | Throughput, erro %, percentis — a base da análise |

## Como analiso os resultados

1. **Percentis, não médias** — p95/p99 revelam a experiência real do usuário; a média esconde a cauda.
2. **Ponto de joelho (knee point)** — onde o throughput para de crescer e a latência dispara: ali está o limite do sistema.
3. **Correlação com infraestrutura** — cruzo com monitoramento (no Itaú: **Datadog, CloudWatch e Splunk**) para localizar o gargalo: aplicação, banco, rede ou dependência externa.
4. **Classificação do gargalo** — os que encontrei com mais frequência: **pool de conexões do banco saturado**, **queries lentas / problema N+1**, **ausência de cache** e **retentativas sem idempotência** amplificando a carga.

## O caso real por trás deste plano

No **Itaú Unibanco**, conduzi testes de carga com JMeter e monitoramento no Datadog que identificaram exatamente esses gargalos. As melhorias implementadas (incluindo controle de idempotência) elevaram a capacidade de processamento de **~200 mil para mais de 1 milhão de operações**. Este plano reproduz, em escala didática, a mesma abordagem: carga em degraus, assertions de SLA e análise por percentis.
