package br.com.savio.qa.base;

import io.github.bonigarcia.wdm.WebDriverManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;

import java.time.Duration;

/** Configuracao base: driver gerenciado pelo WebDriverManager e timeouts explicitos. */
public abstract class BaseTest {

    protected WebDriver driver;
    protected static final String BASE_URL = "https://www.saucedemo.com";

    @BeforeEach
    void setUp() {
        WebDriverManager.chromedriver().setup();
        ChromeOptions options = new ChromeOptions();
        if (Boolean.parseBoolean(System.getProperty("headless", "true"))) {
            options.addArguments("--headless=new");
        }
        options.addArguments("--window-size=1366,900");
        driver = new ChromeDriver(options);
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(5));
        driver.get(BASE_URL);
    }

    @AfterEach
    void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }

    /**
     * Usuario demo do SauceDemo: lido de DEMO_USER, com o usuario publico
     * padrao do site de demonstracao como fallback.
     */
    protected static String demoUser() {
        String user = System.getenv("DEMO_USER");
        return (user == null || user.isBlank()) ? "standard_user" : user;
    }

    /**
     * Senha demo do SauceDemo (site PUBLICO de demonstracao — nao e um
     * segredo real), lida de DEMO_PASSWORD para nao ficar gravada no codigo.
     * Falha clara se a variavel nao estiver definida.
     */
    protected static String demoPassword() {
        String password = System.getenv("DEMO_PASSWORD");
        if (password == null || password.isBlank()) {
            throw new IllegalStateException(
                    "Variavel de ambiente DEMO_PASSWORD nao definida. Ela guarda a senha dos "
                    + "usuarios de demonstracao do SauceDemo (site publico de testes; a senha "
                    + "e exibida na propria tela de login do site). Defina antes de executar: "
                    + "export DEMO_PASSWORD=<senha-demo> (Linux/macOS) ou "
                    + "$env:DEMO_PASSWORD=\"<senha-demo>\" (PowerShell). "
                    + "Opcional: DEMO_USER sobrescreve o usuario demo padrao.");
        }
        return password;
    }
}
