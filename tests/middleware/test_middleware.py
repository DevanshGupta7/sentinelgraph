import asyncio
import json
import math
import uuid

from starlette.requests import Request

from app.middleware.request_logging import RequestLoggingMiddleware


def test_process_time_header_exists(client):
    response = client.get("/health")

    assert "X-Process-Time" in response.headers


def test_process_time_header_is_numeric(client):
    response = client.get("/health")

    process_time = float(response.headers["X-Process-Time"])

    assert process_time >= 0


def test_process_time_header_is_finite(client):
    response = client.get("/health")

    process_time = float(response.headers["X-Process-Time"])

    assert math.isfinite(process_time)


def test_request_id_header_exists(client):
    response = client.get("/health")

    assert "X-Request-ID" in response.headers


def test_request_id_is_valid_uuid(client):
    response = client.get("/health")

    request_id = response.headers["X-Request-ID"]

    parsed_uuid = uuid.UUID(request_id)

    assert str(parsed_uuid) == request_id


def test_request_id_is_uuid4(client):
    response = client.get("/health")

    request_id = uuid.UUID(response.headers["X-Request-ID"])

    assert request_id.version == 4


def test_request_ids_are_unique(client):
    response1 = client.get("/health")
    response2 = client.get("/health")

    request_id1 = response1.headers["X-Request-ID"]
    request_id2 = response2.headers["X-Request-ID"]

    assert request_id1 != request_id2


def test_multiple_request_ids_are_unique(client):
    request_ids = set()

    for _ in range(10):
        response = client.get("/health")
        request_ids.add(response.headers["X-Request-ID"])

    assert len(request_ids) == 10


def test_middleware_headers_exist_on_404_response(client):
    response = client.get("/this-route-does-not-exist")

    assert response.status_code == 404
    assert "X-Process-Time" in response.headers
    assert "X-Request-ID" in response.headers


def test_middleware_headers_exist_on_405_response(client):
    response = client.post("/health")

    assert response.status_code == 405
    assert "X-Process-Time" in response.headers
    assert "X-Request-ID" in response.headers


def test_middleware_headers_exist_on_422_response(client):
    response = client.post("/api/search", json={})

    assert response.status_code == 422
    assert "X-Process-Time" in response.headers
    assert "X-Request-ID" in response.headers


def test_process_time_header_is_present_on_every_request(client):
    response1 = client.get("/health")
    response2 = client.get("/health")

    assert "X-Process-Time" in response1.headers
    assert "X-Process-Time" in response2.headers


def test_request_id_changes_between_requests(client):
    response1 = client.get("/health")
    response2 = client.get("/health")

    assert response1.headers["X-Request-ID"] != response2.headers["X-Request-ID"]


def test_middleware_reraises_exception():
    async def failing_call_next(request):
        raise RuntimeError("Test middleware exception")

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/test-error",
        "raw_path": b"/test-error",
        "query_string": b"",
        "headers": [],
        "server": ("testserver", 80),
        "client": ("testclient", 123),
    }

    request = Request(scope)

    middleware = RequestLoggingMiddleware(app=lambda scope, receive, send: None)

    response = asyncio.run(middleware.dispatch(request, failing_call_next))

    assert response.status_code == 500

    response_data = json.loads(response.body)

    assert response_data == {"detail": "Internal server error"}

    assert "X-Request-ID" in response.headers
    assert "X-Process-Time" in response.headers

    request_id = uuid.UUID(response.headers["X-Request-ID"])

    assert request_id.version == 4

    process_time = float(response.headers["X-Process-Time"])

    assert math.isfinite(process_time)
    assert process_time >= 0
