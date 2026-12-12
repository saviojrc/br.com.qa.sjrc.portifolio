// Comando customizado: login reutilizavel em qualquer spec.
// As credenciais sao do SauceDemo, site PUBLICO de demonstracao (nao sao
// segredos reais), mas nao ficam gravadas como valor default no codigo:
// a senha deve vir de variavel de ambiente do Cypress ('demo_password'),
// via arquivo local cypress.env.json (NAO versionado) ou --env na CLI.
// O usuario pode vir de 'demo_user' (default: o usuario demo padrao).
Cypress.Commands.add('login', (user, password) => {
  const username = user || Cypress.env('demo_user') || 'standard_user';
  const secret = password || Cypress.env('demo_password');

  if (!secret) {
    throw new Error(
      "Senha demo nao configurada: defina 'demo_password' via cypress.env.json " +
      '(local, nao versionado) ou npx cypress run --env demo_password=...'
    );
  }

  cy.visit('/');
  cy.get('#user-name').type(username);
  cy.get('#password').type(secret, { log: false });
  cy.get('#login-button').click();
  cy.get('.title').should('have.text', 'Products');
});
