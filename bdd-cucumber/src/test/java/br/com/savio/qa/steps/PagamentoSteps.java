package br.com.savio.qa.steps;

import io.cucumber.java.pt.Dado;
import io.cucumber.java.pt.Entao;
import io.cucumber.java.pt.Quando;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * Steps de pagamento idempotente: a chave (UUID) e gerada uma vez e
 * reutilizada na retentativa; o "servidor" deduplica pela chave —
 * mesmo desenho do exemplo executavel em pytest-api/ e do caso real
 * no Itau (DynamoDB com TTL + cache Redis).
 */
public class PagamentoSteps {

    private final Map<String, Double> cobrancas = new HashMap<>();
    private String chaveAtual;
    private double valorAtual;
    private boolean falharProximaTentativa;

    private void processar(String chave, double valor) {
        if (falharProximaTentativa) {
            falharProximaTentativa = false;
            throw new RuntimeException("timeout simulado");
        }
        cobrancas.putIfAbsent(chave, valor); // deduplicacao pela chave
    }

    @Dado("que inicio um pagamento de R$ {double} com uma chave de idempotencia")
    public void inicioPagamento(double valor) {
        chaveAtual = UUID.randomUUID().toString();
        valorAtual = valor;
    }

    @Quando("a primeira tentativa sofre timeout e o cliente retenta com a mesma chave")
    public void retentaComMesmaChave() {
        falharProximaTentativa = true;
        try {
            processar(chaveAtual, valorAtual);
        } catch (RuntimeException timeout) {
            processar(chaveAtual, valorAtual); // retentativa segura: mesma chave
        }
    }

    @Entao("deve existir uma unica cobranca aprovada de R$ {double}")
    public void unicaCobranca(double valor) {
        assertEquals(1, cobrancas.size());
        assertEquals(valor, cobrancas.get(chaveAtual));
    }

    @Dado("que inicio dois pagamentos com chaves de idempotencia distintas")
    public void doisPagamentos() {
        processar(UUID.randomUUID().toString(), 50.0);
        processar(UUID.randomUUID().toString(), 75.0);
    }

    @Quando("ambos sao processados com sucesso")
    public void ambosProcessados() {
        // processamento ja ocorreu no passo Dado deste cenario resumido
    }

    @Entao("devem existir duas cobrancas independentes")
    public void duasCobrancas() {
        assertEquals(2, cobrancas.size());
    }
}
