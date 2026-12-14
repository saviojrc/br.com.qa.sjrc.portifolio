# Validação completa de SaaS pré-lançamento — gate de lançamento executável

## O problema

O projeto mais pedido na categoria Teste de Software (99Freelas) é sempre o
mesmo: **"meu SaaS está prestes a lançar — está pronto?"** A resposta séria
não é uma opinião: é um **gate executável** que roda a bateria inteira e emite
um veredito **APTO / NÃO APTO** com evidência. Este projeto é essa bateria,
de ponta a ponta, rodando de verdade.

## O que tem aqui

Um mini-SaaS de assinaturas (sistema sob teste, `sut/`, só stdlib do Python —
API HTTP real, sem mock de transporte) e a suíte de validação em camadas:

| Camada | Arquivo | O que prova |
|---|---|---|
| Jornada E2E de API | `tests/test_jornada_e2e.py` | Cadastro → login → planos → checkout → webhook de pagamento → assinatura ativa; e o caminho de pagamento recusado |
| Funcional | `tests/test_api_funcional.py` | Validações de campo, erros 400/404/409/422 com formato consistente, regra da chave de idempotência obrigatória |
| Contrato | `tests/test_contrato_seguranca.py` | Tipos e obrigatoriedade do catálogo de planos; formato único de erro |
| Segurança | idem | 401 sem/com token inválido, webhook com assinatura HMAC-SHA256 (forjado não ativa assinatura), senha nunca vaza na resposta, injeção no login não autentica, **rate limiting** após 5 falhas, isolamento entre usuários |
| Idempotência e concorrência | `tests/test_idempotencia_concorrencia.py` | Chave UUID gerada uma vez e reutilizada: retentativa devolve o **mesmo** pedido; mesma chave + payload diferente = 409; **10 checkouts concorrentes com a mesma chave criam 1 único pedido** (sem cobrança duplicada) |
| Performance (budget) | `tests/test_performance_budget.py` | Smoke de carga executável: 200 requisições, 8 threads, 0 erros e p95 dentro do teto — portão rápido de regressão em todo CI |
| Performance (carga real) | `jmeter/plano-carga-saas.jmx` | Plano JMeter em degraus (50 → 200 → 500 usuários, ramp-up longo): baseline, carga nominal e stress controlado, com assertions de status e duração |

## O gate

```bash
python -m gate.executar_gate
```

Roda a suíte inteira e grava `relatorio/relatorio-gate.md` com o veredito.
Código de saída 0 = APTO; 1 = NÃO APTO. É o mesmo desenho de gate bloqueante
de qualidade usado em esteira de CI/CD: abaixo do critério, não publica.

## Como rodar

```bash
cd saas-pre-lancamento
pip install -r requirements.txt   # só pytest; o SUT é stdlib pura
pytest -v                         # suíte completa
python -m gate.executar_gate      # suíte + relatório do veredito
```

Para o plano de carga (requer JMeter instalado e o SUT servido no HOST/PORTA
configurados no plano):

```bash
jmeter -n -t jmeter/plano-carga-saas.jmx -l resultado.jtl
```

## Arquitetura

```
sut/app.py          SUT: HTTP server multithread, estado em memória com lock,
                    hash de senha com sal, tokens Bearer, HMAC no webhook,
                    rate limiting de login, idempotência com hash de payload
conftest.py         Sobe o SUT em porta efêmera; cliente HTTP real (urllib)
tests/              Uma camada por arquivo — falha aponta a camada culpada
gate/               Orquestra a suíte e emite o veredito go/no-go
jmeter/             Plano de carga em degraus para o teste de capacidade
relatorio/          Relatório gerado pela execução real do gate
```

## Decisões de desenho (nível sênior)

- **Sem mock de transporte:** os testes falam HTTP de verdade com o SUT —
  contrato, headers (ex.: `X-Idempotency-Replay`) e códigos são os reais.
- **Idempotência tratada como requisito de negócio**, não detalhe: é o bug
  que gera cobrança duplicada no dia do lançamento. O desenho (chave única +
  hash do payload + conflito 409) espelha sistemas financeiros reais.
- **Segurança testável, não declaratória:** cada controle (auth, HMAC, rate
  limit, não-vazamento de senha, isolamento) tem um teste que o ataca.
- **Performance em dois níveis:** budget rápido em todo CI (regressão) +
  plano JMeter em degraus para capacidade — o mesmo raciocínio de investigar
  gargalo por camada (aplicação, conexões, cache, retentativas).
- **Determinístico e offline:** sem rede externa, sem dependência além do
  pytest; roda igual na máquina e no GitHub Actions.
