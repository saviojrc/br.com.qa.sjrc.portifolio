import threading

import pytest

from sut.app import Handler
from http.server import ThreadingHTTPServer


@pytest.fixture(scope="module")
def sut_url():
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    porta = servidor.server_address[1]
    thread = threading.Thread(target=servidor.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{porta}"
    servidor.shutdown()
