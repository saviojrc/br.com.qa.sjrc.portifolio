# BDD com Cucumber — Gherkin em PT-BR

Exemplos de **BDD (Behavior-Driven Development)** com features em **Gherkin (português)** e step definitions em Java, cobrindo dois domínios da minha experiência: **e-commerce** (checkout) e **pagamentos/fintech** (idempotência).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `src/test/resources/features/checkout.feature` | Login, carrinho e finalização de compra |
| `src/test/resources/features/pagamento_idempotente.feature` | Retentativa segura de pagamento sem cobrança duplicada |
| `src/test/java/br/com/savio/qa/steps/CheckoutSteps.java` | Steps do checkout (delegam aos Page Objects de `selenium-java/`) |
| `src/test/java/br/com/savio/qa/steps/PagamentoSteps.java` | Steps de idempotência com deduplicação por chave UUID |

## Por que BDD aqui

- **Linguagem ubíqua**: cenários legíveis por negócio, QA e desenvolvimento — prática que usei com Gherkin/Cucumber desde o projeto CrediAmigo (Banco do Nordeste).
- **Critérios de aceite executáveis**: cada cenário nasce do refinamento (DoR/DoD) e vira teste automatizado, alimentando a **matriz de rastreabilidade de requisitos**.
- **Reuso**: os steps de UI reutilizam os mesmos Page Objects do projeto `selenium-java/`; os de pagamento espelham o exemplo executável de `pytest-api/`.

## Como executar

Os steps são uma versão resumida e didática. Para rodar a suíte completa, adicione ao `pom.xml` as dependências `io.cucumber:cucumber-java` e `io.cucumber:cucumber-junit-platform-engine` (versão 7.x) e um runner com `@Suite` / `@IncludeEngines("cucumber")` apontando para `classpath:features`.

As credenciais de login dos cenários são as dos usuários públicos de demonstração do SauceDemo, lidas das variáveis de ambiente `DEMO_USER` / `DEMO_PASSWORD` (mesma convenção do projeto `selenium-java/` — a senha não fica gravada no código nem nos steps).
