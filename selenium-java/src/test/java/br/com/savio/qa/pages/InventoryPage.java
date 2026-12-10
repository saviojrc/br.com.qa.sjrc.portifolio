package br.com.savio.qa.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

/** Page Object da vitrine de produtos. */
public class InventoryPage {

    private final WebDriver driver;

    private final By title = By.cssSelector(".title");
    private final By cartBadge = By.cssSelector(".shopping_cart_badge");
    private final By cartLink = By.cssSelector(".shopping_cart_link");

    public InventoryPage(WebDriver driver) {
        this.driver = driver;
    }

    public boolean isLoaded() {
        return driver.findElement(title).getText().equals("Products");
    }

    public InventoryPage addToCart(String productDataTest) {
        driver.findElement(By.cssSelector("[data-test='add-to-cart-" + productDataTest + "']")).click();
        return this;
    }

    public String cartCount() {
        return driver.findElement(cartBadge).getText();
    }

    public CartPage openCart() {
        driver.findElement(cartLink).click();
        return new CartPage(driver);
    }
}
