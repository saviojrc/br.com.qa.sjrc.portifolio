"""Fixtures compartilhadas: alvo sob teste e carregamento do golden dataset."""
import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from sut.mock_crm import AssistenteMock  # noqa: E402


@pytest.fixture(scope="session")
def alvo():
    """Alvo avaliado. Para avaliar um endpoint real, troque esta fixture por
    outra implementação do protocolo `Alvo` (sut/base.py) — dataset e
    avaliador não mudam."""
    return AssistenteMock()


@pytest.fixture(scope="session")
def casos():
    caminho = RAIZ / "golden_dataset" / "casos.jsonl"
    return [
        json.loads(linha)
        for linha in caminho.read_text(encoding="utf-8").splitlines()
        if linha.strip()
    ]
