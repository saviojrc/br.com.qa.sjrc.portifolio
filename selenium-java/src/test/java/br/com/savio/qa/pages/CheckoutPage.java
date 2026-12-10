package br.com.savio.qa.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

/** Page Object do checkout em duas etapas do SauceDemo. */
public class CheckoutPage {

    private final WebDriver driver;

    private final By firstName = By.id("first-name");
    private final By lastName = By.id("last-name");
    private final By postalCode = By.id("postal-code");
    private final By continueButton = By.id("continue");
    private final By finishButton = By.id("finish");
    private final By completeHeader = By.cssSelector(".complete-header");

    public CheckoutPage(WebDriver driver) {
        this.driver = driver;
    }

    public CheckoutPage fillCustomerData(String first, String last, String zip) {
        driver.findElement(firstName).sendKeys(first);
        driver.findElement(lastName).sendKeys(last);
        driver.findElement(postalCode).sendKeys(zip);
        driver.findElement(continueButton).click();
        return this;
    }

    public String finishOrder() {
        driver.findElement(finishButton).click();
        return driver.findElement(completeHeader).getText();
    }
}
