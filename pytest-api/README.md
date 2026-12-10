# Testes de API — Python, Pytest e Requests

Testes de API REST contra o [JSONPlaceholder](https://jsonplaceholder.typicode.com) e um exemplo executável de **idempotência em pagamentos** — um dos temas centrais da minha atuação no Itaú Unibanco.

## O que demonstra

- **CRUD completo** (GET/POST/PUT/DELETE) com validação de status code e **schema JSON**
- Testes parametrizados e fixtures de sessão HTTP (`conftest.py`)
- **Idempotência** (`tests/test_idempotency.py` + `app/idempotent_client.py`): a chave UUID é gerada **uma vez** e reutilizada nas retentativas; o servidor deduplica pela chave. No sistema real, esse desenho usava escrita condicional no **DynamoDB com TTL** e **cache Redis** para impedir cobranças duplicadas após timeouts.

## Pré-requisitos

- Python 3.10+

## Como executar

```bash
pip install -r requirements.txt
pytest -v
pytest -v tests/test_idempotency.py   # apenas o exemplo de idempotencia
```

## Estrutura

```
├── conftest.py                  # fixtures (base_url, sessao HTTP)
├── app/idempotent_client.py     # cliente + servidor simulado com deduplicacao
└── tests/
    ├── test_posts_api.py        # CRUD e schema no JSONPlaceholder
    └── test_idempotency.py      # retentativa segura com Idempotency-Key
```
