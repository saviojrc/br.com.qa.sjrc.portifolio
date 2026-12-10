"""Testes de API REST contra o JSONPlaceholder: CRUD, status codes e schema."""
import pytest
from jsonschema import validate

POST_SCHEMA = {
    "type": "object",
    "properties": {
        "userId": {"type": "integer"},
        "id": {"type": "integer"},
        "title": {"type": "string"},
        "body": {"type": "string"},
    },
    "required": ["userId", "id", "title", "body"],
}


def test_get_post_retorna_200_e_schema_valido(http, base_url):
    resp = http.get(f"{base_url}/posts/1")
    assert resp.status_code == 200
    validate(instance=resp.json(), schema=POST_SCHEMA)


def test_get_lista_de_posts(http, base_url):
    resp = http.get(f"{base_url}/posts")
    assert resp.status_code == 200
    assert len(resp.json()) == 100


def test_get_post_inexistente_retorna_404(http, base_url):
    resp = http.get(f"{base_url}/posts/99999")
    assert resp.status_code == 404


def test_post_cria_recurso(http, base_url):
    payload = {"title": "qa portfolio", "body": "teste de criacao", "userId": 1}
    resp = http.post(f"{base_url}/posts", json=payload)
    assert resp.status_code == 201
    assert resp.json()["title"] == payload["title"]
    assert "id" in resp.json()


def test_put_atualiza_recurso(http, base_url):
    payload = {"id": 1, "title": "titulo atualizado", "body": "corpo", "userId": 1}
    resp = http.put(f"{base_url}/posts/1", json=payload)
    assert resp.status_code == 200
    assert resp.json()["title"] == "titulo atualizado"


def test_delete_remove_recurso(http, base_url):
    resp = http.delete(f"{base_url}/posts/1")
    assert resp.status_code == 200


@pytest.mark.parametrize("post_id", [1, 2, 3, 10, 50])
def test_get_posts_parametrizado(http, base_url, post_id):
    resp = http.get(f"{base_url}/posts/{post_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == post_id
