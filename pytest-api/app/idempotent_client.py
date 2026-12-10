"""Cliente de pagamentos com idempotencia — reproduz o desenho que usei no Itau:
a chave de idempotencia (UUID) e gerada UMA vez e reutilizada em todas as
retentativas; o servidor deduplica pela chave (no caso real: escrita condicional
no DynamoDB com TTL + cache Redis).
"""
import uuid


class FakePaymentServer:
    """Simula um servico de pagamentos que deduplica pela Idempotency-Key."""

    def __init__(self):
        self.charges = {}          # idempotency_key -> charge
        self.attempts = 0          # total de requisicoes recebidas
        self._fail_next = 0        # falhas transientes simuladas (timeout/5xx)

    def fail_next_attempts(self, n):
        self._fail_next = n

    def charge(self, idempotency_key, amount):
        self.attempts += 1
        if self._fail_next > 0:
            self._fail_next -= 1
            raise TimeoutError("falha transiente simulada")
        # Deduplicacao: mesma chave => mesma cobranca, sem duplicar.
        if idempotency_key not in self.charges:
            self.charges[idempotency_key] = {"amount": amount, "status": "approved"}
        return self.charges[idempotency_key]


class IdempotentPaymentClient:
    """Gera a chave uma unica vez e a reutiliza nas retentativas com backoff simples."""

    def __init__(self, server, max_retries=3):
        self.server = server
        self.max_retries = max_retries

    def pay(self, amount):
        idempotency_key = str(uuid.uuid4())  # gerada UMA vez por operacao
        last_error = None
        for _ in range(self.max_retries):
            try:
                return self.server.charge(idempotency_key, amount)
            except TimeoutError as exc:  # retentativa segura: mesma chave
                last_error = exc
        raise RuntimeError("retentativas esgotadas") from last_error
