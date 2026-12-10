// Comando customizado: login reutilizavel em qualquer spec.
Cypress.Commands.add('login', (user = 'standard_user', password = 'secret_sauce') => {
  cy.visit('/');
  cy.get('#user-name').type(user);
  cy.get('#password').type(password);
  cy.get('#login-button').click();
  cy.get('.title').should('have.text', 'Products');
});
