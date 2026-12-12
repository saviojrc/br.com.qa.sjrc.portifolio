// Credenciais do SauceDemo (site publico de demonstracao): a senha NUNCA
// fica literal nesta spec — ela vem de Cypress.env('demo_password'),
// a mesma convencao do comando cy.login (ver support/commands.js).
const senhaDemo = () => {
  const senha = Cypress.env('demo_password');
  if (!senha) {
    throw new Error(
      "Senha demo nao configurada: defina 'demo_password' via cypress.env.json " +
      '(local, nao versionado) ou npx cypress run --env demo_password=...'
    );
  }
  return senha;
};

describe('Login - SauceDemo', () => {
  it('acessa a vitrine com credenciais validas', () => {
    cy.login();
    cy.url().should('include', '/inventory.html');
  });

  it('exibe erro para usuario bloqueado', () => {
    // O nome do usuario bloqueado e publico e fica como string do cenario;
    // a senha vem do ambiente. Nao usa cy.login porque o comando valida o
    // sucesso do login (titulo 'Products'), o que nao ocorre neste cenario.
    cy.visit('/');
    cy.get('#user-name').type('locked_out_user');
    cy.get('#password').type(senhaDemo(), { log: false });
    cy.get('#login-button').click();
    cy.get('[data-test="error"]').should('contain.text', 'locked out');
  });

  it('exibe erro para senha incorreta', () => {
    cy.visit('/');
    cy.get('#user-name').type(Cypress.env('demo_user') || 'standard_user');
    cy.get('#password').type('senha_errada');
    cy.get('#login-button').click();
    cy.get('[data-test="error"]').should('contain.text', 'do not match');
  });
});
