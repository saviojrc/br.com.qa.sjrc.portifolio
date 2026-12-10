describe('Checkout - SauceDemo', () => {
  beforeEach(() => {
    cy.login();
  });

  it('finaliza a compra de um produto', () => {
    cy.get('[data-test="add-to-cart-sauce-labs-backpack"]').click();
    cy.get('.shopping_cart_badge').should('have.text', '1');
    cy.get('.shopping_cart_link').click();
    cy.get('.inventory_item_name').should('contain.text', 'Sauce Labs Backpack');

    cy.get('#checkout').click();
    cy.get('#first-name').type('Savio');
    cy.get('#last-name').type('Costa');
    cy.get('#postal-code').type('60000-000');
    cy.get('#continue').click();
    cy.get('#finish').click();

    cy.get('.complete-header').should('have.text', 'Thank you for your order!');
  });

  it('adiciona dois produtos e reflete no contador do carrinho', () => {
    cy.get('[data-test="add-to-cart-sauce-labs-backpack"]').click();
    cy.get('[data-test="add-to-cart-sauce-labs-bike-light"]').click();
    cy.get('.shopping_cart_badge').should('have.text', '2');
  });
});
