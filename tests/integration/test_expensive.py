import pytest

import app.api.routes.expensive as expensive_module


def test_expensive_endpoint_returns_200(client, monkeypatch):
    monkeypatch.setattr(expensive_module.time, "sleep", lambda seconds: None)

    response = client.post("/api/expensive", json={"query": "Test expensive operation"})

    assert response.status_code == 200


def test_expensive_endpoint_returns_json(client, monkeypatch):
    monkeypatch.setattr(expensive_module.time, "sleep", lambda seconds: None)

    response = client.post("/api/expensive", json={"query": "Test expensive operation"})

    assert response.headers["content-type"].startswith("application/json")


def test_expensive_endpoint_returns_correct_response(client, monkeypatch):
    monkeypatch.setattr(expensive_module.time, "sleep", lambda seconds: None)

    response = client.post("/api/expensive", json={"query": "Test expensive operation"})

    assert response.json() == {
        "query": "Test expensive operation",
        "status": "completed",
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
def test_expensive_endpoint_rejects_invalid_payloads(client, monkeypatch, payload):
    monkeypatch.setattr(expensive_module.time, "sleep", lambda seconds: None)

    response = client.post("/api/expensive", json=payload)

    assert response.status_code == 422


def test_expensive_endpoint_rejects_malformed_json(client):
    response = client.post(
        "/api/expensive",
        content='{"query": "search"',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422


def test_expensive_endpoint_rejects_missing_body(client):
    response = client.post("/api/expensive")

    assert response.status_code == 422


def test_expensive_endpoint_rejects_unsupported_method(client):
    response = client.get("/api/expensive")

    assert response.status_code == 405


def test_expensive_endpoint_calls_sleep(client, monkeypatch):
    called = []

    def mock_sleep(seconds):
        called.append(seconds)

    monkeypatch.setattr(expensive_module.time, "sleep", mock_sleep)

    client.post("/api/expensive", json={"query": "Test expensive operation"})

    assert called == [3]
