# Portfólio de QA / SDET — Sávio Jailson Rodrigues Costa

**Engenheiro de QA Sênior | SDET | Automação de Testes | Testes de Performance | Testes de API**

Profissional com **13+ anos em tecnologia** e **8+ anos em testes de software, automação de testes e desenvolvimento**, com atuação em sistemas de missão crítica do setor financeiro (**Itaú Unibanco** e **Banco do Nordeste — CrediAmigo**), em ambiente **AWS** com **CI/CD**.

## Resultados que resumem minha atuação

- **Testes de carga com Apache JMeter no Itaú Unibanco**: identificação de gargalos (pool de conexões, queries lentas, ausência de cache e retentativas sem idempotência) e melhorias que elevaram a capacidade de processamento de **~200 mil para mais de 1 milhão de operações**.
- **Qualidade como governança**: cobertura mínima de **96%** em testes unitários e de componente, com **gate bloqueante no SonarQube** integrado à esteira de CI/CD — abaixo disso, não publicava.
- **Idempotência em integrações financeiras**: chave **UUID gerada uma vez e reutilizada nas retentativas**, escrita condicional no **DynamoDB com TTL** e **cache Redis** — desenho reproduzido em exemplo executável neste portfólio (`pytest-api/`).
- **Liderança de QA**: supervisão de time de QA de empresa terceirizada (Adtalem), com acompanhamento de entregas e indicadores de risco, prioridade, defeitos e falhas.
- **QA para sistemas com IA**: framework de avaliação de assistentes LLM com **golden dataset versionado** — testes por camada (API determinística, retrieval/RAG e geração), bateria de perguntas contra alucinação, premissa falsa, contradição e prompt injection, com métricas por categoria e gates de qualidade (`testes-ia-llm/`).
- **Performance avançada com diagnóstico de gargalos**: carga em degraus (JMeter + gerador Python), percentis, detecção do ponto de joelho e regras de diagnóstico sintoma → gargalo → investigação, com SUT que reproduz os gargalos clássicos (query sem índice, pool limitado, retentativa sem idempotência) e relatório com veredito contra SLAs (`performance-avancada/`).
- **Validação pré-lançamento de SaaS**: bateria completa executável (jornada, contrato, segurança, idempotência sob concorrência e budget de performance) com **veredito go/no-go** — o entregável de quem precisa decidir se lança (`saas-pre-lancamento/`).

## Projetos deste portfólio

| Projeto | Stack | O que demonstra |
|---|---|---|
| [`selenium-java/`](selenium-java/) | Selenium WebDriver, Java, JUnit 5, Maven | Automação E2E com Page Objects (login, carrinho e checkout no SauceDemo) |
| [`cypress/`](cypress/) | Cypress, JavaScript | Testes E2E modernos com seletores `data-test` e comandos customizados |
| [`pytest-api/`](pytest-api/) | Python, Pytest, Requests | Testes de API REST (GET/POST/PUT/DELETE), validação de schema e **idempotência** |
| [`testes-ia-llm/`](testes-ia-llm/) | Python, Pytest | **Framework de testes para sistemas com IA/LLM**: golden dataset versionado (26 casos), avaliação por camadas (API, RAG, geração), prompt injection, grounding e tool calling, métricas por categoria |
| [`saas-pre-lancamento/`](saas-pre-lancamento/) | Python, Pytest, JMeter | **Validação completa de SaaS pré-lançamento**: gate executável go/no-go com jornada E2E de API, contrato, segurança (HMAC, rate limit), idempotência sob concorrência e budget de performance + plano de carga em degraus |
| [`jmeter/`](jmeter/) | Apache JMeter | Plano de carga e estratégia de testes de performance (threads, ramp-up, gargalos) |
| [`performance-avancada/`](performance-avancada/) | Python, Pytest, Apache JMeter | **Performance avançada**: SUT com gargalos configuráveis, carga em degraus, análise com percentis e ponto de joelho, diagnóstico programático de gargalos e gate contra SLAs |
| [`bdd-cucumber/`](bdd-cucumber/) | Cucumber, Gherkin (PT-BR), Java | BDD aplicado a fluxos de e-commerce e pagamentos |
| [`docs/`](docs/) | HTML/CSS | Página de apresentação (GitHub Pages) |

## Tecnologias

**Automação e testes:** Selenium WebDriver · Cypress · Pytest · JUnit · Rest Assured · Postman · Cucumber / Gherkin (BDD) · Apache JMeter
**Linguagens:** Java · Python · JavaScript · SQL
**Cloud e DevOps:** AWS (Lambda, Step Functions, Glue, API Gateway, ECS, EKS, RDS, DynamoDB, SQS, Athena) · CI/CD · GitHub Actions · Jenkins · Docker · SonarQube
**Práticas:** testes de API e de contrato · testes de performance/carga/stress · testes de microsserviços · matriz de rastreabilidade de requisitos · teste baseado em risco · shift-left · TDD · Scrum · Kanban

## Como executar

Cada pasta de projeto tem seu próprio `README.md` com pré-requisitos e comandos. Resumo:

```bash
# Testes de API (Python)
cd pytest-api && pip install -r requirements.txt && pytest -v

# Testes de IA / LLM (Python)
cd testes-ia-llm && pip install -r requirements.txt && pytest -v

# Performance avançada: carga em degraus + diagnóstico de gargalos (Python)
cd performance-avancada && pip install -r requirements.txt && pytest -v

# Validação de SaaS pré-lançamento + gate go/no-go (Python)
cd saas-pre-lancamento && pip install -r requirements.txt && pytest -v && python -m gate.executar_gate

# Automação Selenium (Java/Maven)
cd selenium-java && mvn test

# Testes E2E (Cypress)
cd cypress && npm install && npx cypress run

# Carga (JMeter)
cd jmeter && jmeter -n -t plano-carga-api.jmx -l resultado.jtl
```

O repositório possui **CI no GitHub Actions** (`.github/workflows/ci.yml`) executando as suítes de API e de IA/LLM a cada push.

## Contato

- LinkedIn: https://www.linkedin.com/in/sávio-jailson-rodrigues-costa
- E-mail: saviojrc.1988@gmail.com
- Localização: Pacatuba/CE, Brasil — atuação remota
- Idiomas: Português nativo · Inglês técnico
