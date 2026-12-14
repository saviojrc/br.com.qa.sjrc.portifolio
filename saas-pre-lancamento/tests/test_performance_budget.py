"""Budget de performance executável (smoke de carga local, determinístico).

Não substitui o plano JMeter (pasta jmeter/ do projeto): é o portão rápido
de regressão de performance que roda em todo CI — se uma mudança deixar a
API lenta ou instável, o gate reprova antes do lançamento.
"""
import statistics
import threading
import time

TOTAL = 200
THREADS = 8
P95_MAX_MS = 1000  # teto generoso p/ CI compartilhado; o alvo de projeto é 200 ms


def _percentil(valores: list[float], p: float) -> float:
    ordenados = sorted(valores)
    k = max(0, min(len(ordenados) - 1, int(round(p / 100 * len(ordenados) + 0.5)) - 1))
    return ordenados[k]


def test_budget_latencia_e_erros_planos(cliente):
    latencias: list[float] = []
    erros: list[int] = []
    lock = threading.Lock()
    por_thread = TOTAL // THREADS

    def trabalhador():
        for _ in range(por_thread):
            ini = time.perf_counter()
            status, _, _ = cliente.get("/planos")
            ms = (time.perf_counter() - ini) * 1000
            with lock:
                latencias.append(ms)
                if status != 200:
                    erros.append(status)

    threads = [threading.Thread(target=trabalhador) for _ in range(THREADS)]
    ini_total = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    duracao = time.perf_counter() - ini_total

    assert len(latencias) == TOTAL
    assert erros == [], f"erros HTTP durante o smoke: {erros[:5]}"
    p95 = _percentil(latencias, 95)
    media = statistics.mean(latencias)
    vazao = TOTAL / duracao
    print(f"\n[budget] requisicoes={TOTAL} media={media:.1f}ms p95={p95:.1f}ms "
          f"vazao={vazao:.0f} req/s erros=0")
    assert p95 < P95_MAX_MS, f"p95 {p95:.1f}ms acima do budget de {P95_MAX_MS}ms"
