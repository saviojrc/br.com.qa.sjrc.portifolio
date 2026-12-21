"""Gerador de carga em degraus contra o SUT — biblioteca padrão apenas.

Equivalente executável e leve do plano JMeter (``jmeter/plano-performance-
avancado.jmx``): sobe degraus de usuários virtuais, registra cada resposta
em CSV no formato JTL (``timeStamp,elapsed,label,responseCode,success,
degrau``) para a mesma análise servir aos dois geradores.

Uso:
    python -m sut.app                                   # terminal 1
    python -m carga.gerar_carga --degraus 5,15,30 --requisicoes 20
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
import threading
import time
import urllib.request
import uuid


def _requisicao(base: str, endpoint: str, resultados: list, degrau: int, indice: int):
    inicio = time.time()
    try:
        if endpoint == "catalogo":
            url = f"{base}/catalogo?q=produto-{10000 + (indice % 5000):05d}"
            with urllib.request.urlopen(url, timeout=30) as resp:
                codigo, ok = resp.status, resp.status == 200
        else:  # checkout com chave de idempotência por usuário virtual
            dados = (
                '{"item_id": 42, "chave_idempotencia": "%s"}'
                % uuid.uuid5(uuid.NAMESPACE_URL, f"degrau{degrau}-usuario{indice}")
            ).encode()
            req = urllib.request.Request(
                f"{base}/checkout", data=dados,
                headers={"Content-Type": "application/json"}, method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                codigo, ok = resp.status, resp.status in (200, 201)
    except urllib.error.HTTPError as e:
        codigo, ok = e.code, False
    except Exception:
        codigo, ok = 0, False
    decorrido = (time.time() - inicio) * 1000
    resultados.append({
        "timeStamp": int(inicio * 1000), "elapsed": round(decorrido, 1),
        "label": endpoint, "responseCode": codigo,
        "success": str(ok).lower(), "degrau": degrau,
    })


def executar(base: str, degraus: list[int], requisicoes: int, endpoint: str) -> str:
    saida = io.StringIO()
    escritor = csv.DictWriter(
        saida, fieldnames=["timeStamp", "elapsed", "label", "responseCode", "success", "degrau"]
    )
    escritor.writeheader()
    for degrau in degraus:
        resultados: list[dict] = []

        def usuario_virtual(usuario: int):
            # Um usuário virtual = uma thread que faz suas requisições em
            # sequência (mesmo modelo do Thread Group do JMeter: threads x loops).
            for r in range(requisicoes):
                _requisicao(base, endpoint, resultados, degrau, usuario * 1000 + r)

        threads = [threading.Thread(target=usuario_virtual, args=(u,)) for u in range(degrau)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        for linha in resultados:
            escritor.writerow(linha)
        print(f"degrau {degrau} usuários: {len(resultados)} requisições concluídas", file=sys.stderr)
    return saida.getvalue()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Carga em degraus contra o SUT")
    parser.add_argument("--base", default="http://127.0.0.1:8090")
    parser.add_argument("--degraus", default="5,15,30")
    parser.add_argument("--requisicoes", type=int, default=10)
    parser.add_argument("--endpoint", choices=["catalogo", "checkout"], default="checkout")
    parser.add_argument("--saida", default="resultados/resultados-carga.csv")
    args = parser.parse_args(argv)

    import pathlib
    texto = executar(args.base, [int(d) for d in args.degraus.split(",")], args.requisicoes, args.endpoint)
    destino = pathlib.Path(args.saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")
    print(f"Resultados em {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
