import pytest


def test_search_endpoint_returns_200(client):
    payload = {"query": "Find suspicious API requests"}

    response = client.post("/api/search", json=payload)

    assert response.status_code == 200


def test_search_endpoint_returns_correct_query(client):
    payload = {"query": "Find suspicious API requests"}

    response = client.post("/api/search", json=payload)

    assert response.json()["query"] == payload["query"]


def test_search_endpoint_rejects_missing_query(client):
    response = client.post("/api/search", json={})

    assert response.status_code == 422


def test_search_endpoint_returns_correct_response(client):
    response = client.post(
        "/api/search", json={"query": "Find suspicious API requests"}
    )

    assert response.json() == {
        "query": "Find suspicious API requests",
        "status": "success",
    }


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"query": None},
        {"query": 123},
        {"query": ["search"]},
        {"query": {"text": "search"}},
        {"query": ""},
        {"query": "   "},
    ],
)
def test_search_endpoint_rejects_invalid_payloads(client, payload):
    response = client.post("/api/search", json=payload)

    assert response.status_code == 422


def test_search_endpoint_rejects_malformed_json(client):
    response = client.post(
        "/api/search",
        content='{"query": "search"',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422


def test_search_endpoint_rejects_missing_body(client):
    response = client.post("/api/search")

    assert response.status_code == 422
