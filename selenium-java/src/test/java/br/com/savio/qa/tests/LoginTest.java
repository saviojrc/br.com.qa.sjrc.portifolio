package br.com.savio.qa.tests;

import br.com.savio.qa.base.BaseTest;
import br.com.savio.qa.pages.LoginPage;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertTrue;

class LoginTest extends BaseTest {

    @Test
    @DisplayName("Login com usuario valido acessa a vitrine de produtos")
    void loginComSucesso() {
        boolean loaded = new LoginPage(driver)
                .loginAs("standard_user", "secret_sauce")
                .isLoaded();
        assertTrue(loaded);
    }

    @Test
    @DisplayName("Login com usuario bloqueado exibe mensagem de erro")
    void loginUsuarioBloqueado() {
        LoginPage page = new LoginPage(driver);
        page.loginAs("locked_out_user", "secret_sauce");
        assertTrue(page.errorText().contains("locked out"));
    }
}
