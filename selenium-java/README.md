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

```bash
mvn test                      # headless (padrao)
mvn test -Dheadless=false     # com o navegador visivel
mvn test -Dtest=LoginTest     # uma classe especifica
```

## Estrutura

```
src/test/java/br/com/savio/qa/
├── base/BaseTest.java        # setup/teardown do WebDriver
├── pages/                    # Page Objects
└── tests/                    # LoginTest, CheckoutTest
```
