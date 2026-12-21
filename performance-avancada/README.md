# Performance Avançada — Carga em Degraus, Ponto de Joelho e Diagnóstico de Gargalos

## O problema

Rodar um teste de carga é a parte fácil. O trabalho sênior de performance
é **diagnosticar**: dizer onde o sistema satura, qual é o gargalo, qual a
evidência nos números e qual a próxima investigação. Este projeto
demonstra o ciclo completo de forma executável:

1. Um **sistema sob teste (SUT)** com três gargalos clássicos
   configuráveis (query sem índice, pool de conexões limitado,
   retentativa sem idempotência).
2. **Carga em degraus** por dois geradores equivalentes: plano
   **Apache JMeter** avançado e um gerador Python de biblioteca padrão.
3. Uma **análise programática** dos resultados: percentis (não médias),
   throughput por degrau, **detecção do ponto de joelho** e **regras de
   diagnóstico** que transformam métrica em hipótese de gargalo —
   gerando um relatório Markdown com veredito contra SLAs (gate de CI).

É a mesma abordagem do trabalho de performance no Itaú Unibanco
(JMeter + monitoramento), onde a identificação de gargalos — pool de
conexões, queries lentas, ausência de cache e retentativas sem
idempotência — levou um sistema de ~200 mil para mais de 1 milhão de
operações. Aqui, os gargalos são reproduzidos em escala local e o
diagnóstico é código, não opinião.

## Arquitetura

```
performance-avancada/
├── sut/app.py                  # API sob teste (stdlib): catálogo + checkout
│                               #   gargalos configuráveis: varredura linear,
│                               #   pool de 4 (semáforo), sem-idempotencia
├── carga/gerar_carga.py        # gerador em degraus (threads = usuários,
│                               #   loops = requisições), saída CSV/JTL
├── jmeter/
│   └── plano-performance-avancado.jmx   # 3 Thread Groups sequenciais
│                               #   (10/30/60 usuários), assertions de SLA
├── analise/
│   ├── metricas.py             # percentis, throughput, ponto de joelho
│   ├── diagnostico.py          # regras sintoma → gargalo → investigação
│   └── executar_analise.py     # CLI: CSV/JTL → relatório .md + exit code
├── resultados/exemplo-resultados.csv    # execução real local (500 amostras)
├── relatorio/relatorio-exemplo.md       # relatório gerado dessa execução
└── tests/                      # 12 testes (métricas, diagnóstico, SUT)
```

## Como rodar

```bash
pip install -r requirements.txt   # só o pytest; o resto é biblioteca padrão

# Testes do projeto
pytest -v

# Ciclo completo de performance (dois terminais)
python -m sut.app                                              # terminal 1
python -m carga.gerar_carga --degraus 5,15,30 --requisicoes 10 # terminal 2
python -m analise.executar_analise resultados/resultados-carga.csv
# exit 0 = dentro dos SLAs; exit 1 = violação (gate)

# Ou com JMeter (SUT no ar)
jmeter -n -t jmeter/plano-performance-avancado.jmx -l resultado.jtl
python -m analise.executar_analise resultado.jtl
```

## O que demonstra

- **Modelagem de carga em degraus** com ramp-up e grupos sequenciais
  para isolar cada nível de carga (JMeter e Python equivalentes).
- **Análise por percentis** (p50/p90/p95/p99) — a média esconde a cauda
  que o usuário realmente sente.
- **Ponto de joelho (knee point)**: o degrau onde o p95 dispara e o
  throughput para de acompanhar — ali está o limite do sistema.
- **Diagnóstico por regras**: erro sob carga, saturação com fila (pool),
  trabalho caro por requisição (query sem índice/sem cache) e cauda
  longa (p99 descolado) — cada achado com evidência numérica e a
  investigação correspondente (pool, índice, cache, GC/locks).
- **Antes/depois mensurável**: o mesmo SUT com `?modo=otimizado`
  (índice em memória) e checkout com chave de idempotência permite
  provar a correção com a mesma massa de carga.

## Limites honestos

A execução de exemplo é local (loopback, SUT em memória, pool simulado
de 4 conexões): ela valida o método e o ferramental, não a capacidade
de um sistema real. Em produção, os degraus, a duração (incluindo soak)
e a correlação com monitoramento (Datadog, CloudWatch, Splunk) são o
que transformam o mesmo método em veredito de capacidade.
