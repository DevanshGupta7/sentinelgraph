def test_health_endpoint_returns_200(client):
    response = client.get("/health")

    assert response.status_code == 200


def test_health_endpoint_returns_json(client):
    response = client.get("/health")

    assert response.headers["content-type"].startswith("application/json")


def test_health_endpoint_returns_expected_data(client):
    response = client.get("/health")
    data = response.json()

    assert data["status"] == "healthy"
    assert data["service"] == "SentinelGraph"


def test_health_endpoint_returns_healthy_status(client):
    response = client.get("/health")

    assert response.json()["status"] == "healthy"


def test_health_endpoint_returns_correct_service_name(client):
    response = client.get("/health")

    assert response.json()["service"] == "SentinelGraph"


def test_health_endpoint_returns_consistent_response(client):
    response1 = client.get("/health")
    response2 = client.get("/health")

    assert response1.json() == response2.json()


def test_health_endpoint_rejects_unsupported_method(client):
    response = client.post("/health")

    assert response.status_code == 405
