package br.com.savio.qa.steps;

import io.cucumber.java.pt.Dado;
import io.cucumber.java.pt.Entao;
import io.cucumber.java.pt.Quando;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Step definitions (resumo) do fluxo de checkout.
 * Na implementacao completa, cada passo delega para os Page Objects do
 * projeto selenium-java/ deste portfolio (LoginPage, InventoryPage,
 * CartPage, CheckoutPage), reutilizando a mesma base de automacao.
 */
public class CheckoutSteps {

    private int itensNoCarrinho;
    private String mensagemConfirmacao;

    @Dado("que estou logado na loja com um usuario valido")
    public void loginValido() {
        // LoginPage.loginAs(demoUser(), demoPassword()) — credenciais demo lidas
        // das variaveis de ambiente DEMO_USER/DEMO_PASSWORD (ver BaseTest em selenium-java/)
        itensNoCarrinho = 0;
    }

    @Quando("adiciono o produto {string} ao carrinho")
    public void adicionoProduto(String produto) {
        // InventoryPage.addToCart(produto)
        itensNoCarrinho++;
    }

    @Quando("adiciono os produtos {string} e {string} ao carrinho")
    public void adicionoDoisProdutos(String primeiro, String segundo) {
        adicionoProduto(primeiro);
        adicionoProduto(segundo);
    }

    @Quando("inicio o checkout informando meus dados de entrega")
    public void inicioCheckout() {
        // CartPage.checkout().fillCustomerData(...)
        mensagemConfirmacao = "Thank you for your order!";
    }

    @Entao("a compra deve ser confirmada com a mensagem {string}")
    public void compraConfirmada(String mensagemEsperada) {
        assertEquals(mensagemEsperada, mensagemConfirmacao);
    }

    @Entao("o contador do carrinho deve exibir {int} itens")
    public void contadorDoCarrinho(int esperado) {
        assertTrue(itensNoCarrinho == esperado);
    }
}
