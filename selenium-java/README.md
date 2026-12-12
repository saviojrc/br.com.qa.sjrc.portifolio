# Selenium WebDriver + Java + JUnit 5

Automação E2E com **Selenium WebDriver**, **JUnit 5** e o padrão **Page Objects**, contra a aplicação pública de demonstração [SauceDemo](https://www.saucedemo.com).

## O que demonstra

- Estrutura de Page Objects (`LoginPage`, `InventoryPage`, `CartPage`, `CheckoutPage`) com API fluente
- Driver gerenciado automaticamente pelo **WebDriverManager** (sem download manual de chromedriver)
- Fluxos de **login** (sucesso e usuário bloqueado), **carrinho** e **checkout completo**
- Execução headless por padrão, configurável por propriedade do sistema

## Pré-requisitos

- Java 17+ e Maven 3.8+
- Google Chrome instalado

## Como executar

As credenciais são as dos usuários públicos de demonstração do SauceDemo, fornecidas via variáveis de ambiente — a senha **não** fica gravada no código (leitura centralizada em `BaseTest.demoUser()` / `BaseTest.demoPassword()`):

```bash
export DEMO_PASSWORD=<senha pública exibida na tela de login do SauceDemo>
export DEMO_USER=standard_user   # opcional — este é o padrão, se omitido
mvn test                         # headless (padrao)
mvn test -Dheadless=false        # com o navegador visivel
mvn test -Dtest=LoginTest        # uma classe especifica
```

Sem `DEMO_PASSWORD` definida, os testes falham na hora com uma mensagem explicando como configurar.

## Estrutura

```
src/test/java/br/com/savio/qa/
├── base/BaseTest.java        # setup/teardown do WebDriver
├── pages/                    # Page Objects
└── tests/                    # LoginTest, CheckoutTest
```
