package br.com.savio.qa.tests;

import br.com.savio.qa.base.BaseTest;
import br.com.savio.qa.pages.LoginPage;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class CheckoutTest extends BaseTest {

    @Test
    @DisplayName("Fluxo completo: login, adicionar ao carrinho e finalizar a compra")
    void compraCompleta() {
        String confirmation = new LoginPage(driver)
                .loginAs("standard_user", "secret_sauce")
                .addToCart("sauce-labs-backpack")
                .openCart()
                .checkout()
                .fillCustomerData("Savio", "Costa", "60000-000")
                .finishOrder();

        assertEquals("Thank you for your order!", confirmation);
    }

    @Test
    @DisplayName("Contador do carrinho reflete os itens adicionados")
    void contadorDoCarrinho() {
        String count = new LoginPage(driver)
                .loginAs("standard_user", "secret_sauce")
                .addToCart("sauce-labs-backpack")
                .addToCart("sauce-labs-bike-light")
                .cartCount();

        assertEquals("2", count);
    }
}
