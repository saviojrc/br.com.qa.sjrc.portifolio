package br.com.savio.qa.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

/** Page Object da tela de login do SauceDemo. */
public class LoginPage {

    private final WebDriver driver;

    private final By username = By.id("user-name");
    private final By password = By.id("password");
    private final By loginButton = By.id("login-button");
    private final By errorMessage = By.cssSelector("[data-test='error']");

    public LoginPage(WebDriver driver) {
        this.driver = driver;
    }

    public InventoryPage loginAs(String user, String pass) {
        driver.findElement(username).sendKeys(user);
        driver.findElement(password).sendKeys(pass);
        driver.findElement(loginButton).click();
        return new InventoryPage(driver);
    }

    public String errorText() {
        return driver.findElement(errorMessage).getText();
    }
}
