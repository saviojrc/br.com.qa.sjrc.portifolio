describe('Login - SauceDemo', () => {
  it('acessa a vitrine com credenciais validas', () => {
    cy.login();
    cy.url().should('include', '/inventory.html');
  });

  it('exibe erro para usuario bloqueado', () => {
    cy.visit('/');
    cy.get('#user-name').type('locked_out_user');
    cy.get('#password').type('secret_sauce');
    cy.get('#login-button').click();
    cy.get('[data-test="error"]').should('contain.text', 'locked out');
  });

  it('exibe erro para senha incorreta', () => {
    cy.visit('/');
    cy.get('#user-name').type('standard_user');
    cy.get('#password').type('senha_errada');
    cy.get('#login-button').click();
    cy.get('[data-test="error"]').should('contain.text', 'do not match');
  });
});
