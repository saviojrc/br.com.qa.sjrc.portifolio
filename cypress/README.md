# Cypress — Testes E2E

Testes end-to-end com **Cypress** (JavaScript) contra o [SauceDemo](https://www.saucedemo.com).

## O que demonstra

- Specs de **login** (sucesso, usuário bloqueado, senha incorreta) e **checkout completo**
- Seletores estáveis por `data-test`, prática recomendada para automação
- Comando customizado `cy.login()` em `cypress/support/commands.js`
- Estrutura padrão do Cypress (`e2e/`, `support/`)

## Pré-requisitos

- Node.js 18+

## Como executar

```bash
npm install
npx cypress run     # modo headless (CI)
npm run cy:open     # modo interativo
```

## Credenciais de demonstração

O `cy.login()` usa as credenciais públicas do SauceDemo, fornecidas via variáveis de ambiente do Cypress (`demo_user` / `demo_password`) — a senha não fica gravada no código. Configure de uma das formas:

- Arquivo local `cypress.env.json` (**não versionar**): `{ "demo_user": "standard_user", "demo_password": "<senha pública exibida na tela de login do SauceDemo>" }`
- Ou direto na CLI: `npx cypress run --env demo_user=standard_user,demo_password=<senha-demo>`
