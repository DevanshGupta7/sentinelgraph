# SentinelGraph — API Contract

**Document type:** API Reference  
**Project:** SentinelGraph  
**API version:** 0.1.0  
**Status:** Phase 0 — source-reviewed implementation contract  
**Release:** [v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0)  
**Release revision:** `201a550d7491d4aa977c935fbcb3251d46482f5f`  
**Framework:** FastAPI

---

## 1. API Overview

SentinelGraph exposes HTTP endpoints for application health monitoring, simulated search operations, and simulated expensive operations.

Phase 0 is complete and published; Phase 1 is in progress. This contract describes the Phase 0 application interface, not the planned Phase 1 API. The current API provides a foundation for future security gateway capabilities. It is not a production security boundary and must not be exposed publicly or used to process confidential tenant data.

### 1.1 Base URL

For local development:

```text
http://localhost:8000
```

The actual base URL depends on the host and port used to run the application.

### 1.2 API Format

| Property | Value |
|---|---|
| Protocol | HTTP |
| Data format | JSON |
| Request content type | `application/json` for POST requests |
| Response content type | `application/json` |
| API version | 0.1.0 |

### 1.3 Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check application health |
| POST | `/api/search` | Execute a simulated search operation |
| POST | `/api/expensive` | Execute a simulated expensive operation |

---

## 2. Common Request and Response Headers

### 2.1 Request Headers

POST endpoints accept JSON request bodies. The requirements below describe supported client usage, not a guarantee that the server rejects every other media type.

| Header | Required | Description |
|---|---|---|
| `Content-Type` | Yes, for documented POST usage | Send `application/json` |
| `Accept` | No | Clients may send `application/json`; alternate response formats are not part of this contract |

The current implementation does not require an API key or authentication token.

### 2.2 Response Headers

Responses returned through the custom request logging middleware receive the following headers, including normal responses, framework-handled 404/405/422 responses and the middleware-generated 500 response. Responses generated outside that middleware's handling are not covered by this description.

| Header | Type | Description |
|---|---|---|
| `X-Request-ID` | String (UUIDv4) | Server-generated correlation identifier assigned to the request |
| `X-Process-Time` | Numeric string | Request processing duration in seconds, rounded to six decimal places |

Example:

```http
X-Request-ID: 550e8400-e29b-41d4-a716-446655440000
X-Process-Time: 0.004321
```

These headers help clients correlate requests with application logs and inspect processing time.

---

## 3. Endpoint Specifications

### 3.1 Health Check

**Endpoint:** `GET /health`

**Purpose:** Verify that the SentinelGraph application is responding to HTTP requests. This is a basic application health check, not a distributed dependency-readiness check.

#### Request

No request body or authentication is required.

```http
GET /health HTTP/1.1
Host: localhost:8000
```

#### Successful Response

**HTTP Status:** `200 OK`

```json
{
  "status": "healthy",
  "service": "SentinelGraph"
}
```

#### Response Fields

| Field | Type | Description |
|---|---|---|
| `status` | String | Health status of the application |
| `service` | String | Literal `SentinelGraph`; independent of the configurable `APP_NAME` setting |

---

### 3.2 Search API

**Endpoint:** `POST /api/search`

**Purpose:** Accept and validate a search query and return a basic successful response. This is a simulated workload; it does not perform actual retrieval or LLM inference.

#### Request Headers

```http
Content-Type: application/json
```

#### Request Body

```json
{
  "query": "Analyze API traffic"
}
```

#### Request Schema

| Field | Type | Required | Validation |
|---|---|---|---|
| `query` | String | Yes | Must contain at least one non-whitespace character |

Additional validation behavior:

- Leading and trailing whitespace is stripped.
- Empty strings are rejected.
- Whitespace-only strings are rejected.
- The request must contain a valid JSON object matching the model.
- Both models use `ConfigDict(str_strip_whitespace=True)` and `Field(min_length=1)`. No maximum query length or explicit extra-field policy is declared in these models. Clients should send only the documented field.
- Missing, null, numeric, array and object query values are rejected in the supplied automated test cases.

#### Successful Response

**HTTP Status:** `200 OK`

```json
{
  "query": "Analyze API traffic",
  "status": "success"
}
```

#### Response Fields

| Field | Type | Description |
|---|---|---|
| `query` | String | Validated search query |
| `status` | String | Operation result |

#### Example cURL Request

```bash
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"Analyze API traffic\"}"
```

---

### 3.3 Expensive Operation API

**Endpoint:** `POST /api/expensive`

**Purpose:** Simulate a time-consuming operation to support controlled performance and concurrency testing.

The synchronous handler calls `time.sleep(3)`. This is an intentional blocking delay, not a guaranteed end-to-end response time. The supplied test suite verifies the sleep argument using a mock rather than measuring wall-clock latency.

It is a testing workload, not a production business operation.

#### Request Headers

```http
Content-Type: application/json
```

#### Request Body

```json
{
  "query": "Simulate expensive workload"
}
```

#### Request Schema

| Field | Type | Required | Validation |
|---|---|---|---|
| `query` | String | Yes | Must contain at least one non-whitespace character |

The same whitespace-stripping and non-empty validation rules used by the Search API apply here.

#### Successful Response

**HTTP Status:** `200 OK`

```json
{
  "query": "Simulate expensive workload",
  "status": "completed"
}
```

#### Response Fields

| Field | Type | Description |
|---|---|---|
| `query` | String | Validated operation query |
| `status` | String | Operation completion status |

#### Example cURL Request

```bash
curl -X POST http://localhost:8000/api/expensive \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"Simulate expensive workload\"}"
```

---

## 4. Error Handling

The current application can return the following HTTP status codes.

| Status Code | Meaning | Scenario |
|---|---|---|
| `200` | OK | Request processed successfully |
| `404` | Not Found | Requested endpoint does not exist |
| `405` | Method Not Allowed | Unsupported HTTP method |
| `422` | Unprocessable Entity | Invalid request body or validation failure |
| `500` | Internal Server Error | Unhandled application exception |

### 4.1 Validation Error — HTTP 422

FastAPI automatically validates incoming request data using Pydantic.

Example invalid request:

```json
{
  "query": "   "
}
```

The query becomes empty after whitespace stripping and fails validation.

A typical FastAPI validation response:

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "query"
      ],
      "msg": "String should have at least 1 character",
      "input": "   ",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

The exact validation details can vary depending on the invalid input and installed Pydantic version.

### 4.2 Internal Server Error — HTTP 500

For exceptions derived from `Exception` raised by `await call_next(request)` and caught by the request logging middleware, the response is HTTP 500 with the following JSON body:

```json
{
  "detail": "Internal server error"
}
```

The exception is recorded in the application logs.

Internal exception details are not included in this response. Errors generated outside the middleware may have different response bodies or headers. Validation errors may include the submitted invalid input; never send confidential data to these endpoints.

---

## 5. Request Tracking and Observability

### 5.1 Request identifier

For each request handled by the request logging middleware, the documented lifecycle is:

1. Generate a fresh UUIDv4 request identifier using `uuid.uuid4()`. The middleware does not adopt a client-supplied `X-Request-ID`.
2. Store it in `request.state.request_id`.
3. Make it available to the endpoint handler for request correlation.
4. Include the identifier in request-level application logs.
5. Return it in the `X-Request-ID` response header for responses handled by the middleware.

Clients may record this identifier when investigating an unexpected response. It is a correlation identifier, not an authentication credential, tenant identifier, or idempotency key.

### 5.2 Processing duration

The middleware uses `time.perf_counter()` to measure elapsed request-processing time and exposes the duration in seconds through `X-Process-Time`.

This is an application-side timing measurement. It is not equivalent to client-observed round-trip latency and does not establish the time required to receive the complete response body over the network. The timer starts at middleware entry, before UUID generation. After `call_next(request)` returns (or its exception is converted to a JSON 500 response), the middleware computes elapsed time again, then sets the header using `str(round(process_time, 6))`. It does not guarantee six trailing decimal digits. Timing excludes the subsequent completion-log call and does not measure full response-body transmission.

### 5.3 Request logging

The middleware logs request ID, HTTP method, URL path, status and duration. Search logs receipt with the request ID; the expensive route logs start and completion with the request ID. The exception path uses `logger.exception`, followed by the ordinary completion log. The application configures the `sentinelgraph` logger with console output and a rotating file handler (5 MiB maximum per file, three backups). Defaults are `INFO` and `sentinelgraph.log`, configurable via `LOG_LEVEL` and `LOG_FILE`. The shown route and middleware log messages do not include the query body or query string; this is not a guarantee that all logs or exception traces are free of sensitive information.

This is local request observability, not distributed tracing or a durable security audit trail. Do not submit credentials or sensitive payloads to the Phase 0 endpoints. Review logs before sharing them.

---

## 6. Interactive API Documentation

The application factory uses FastAPI without overriding its standard documentation URLs. The following are the expected framework-default interfaces for local development:

| Interface | Local URL | Purpose |
|---|---|---|
| Swagger UI | `http://localhost:8000/docs` | Interactive API reference |
| ReDoc | `http://localhost:8000/redoc` | API reference rendering |
| OpenAPI schema | `http://localhost:8000/openapi.json` | Machine-readable OpenAPI schema |

The generated OpenAPI schema should be checked against this document whenever routes, models or error behavior change. The application supplies metadata through `APP_NAME`, `APP_DESCRIPTION` and `APP_VERSION`; the default version is `0.1.0`. The route handlers do not declare explicit response models, and custom middleware headers and error behavior are not explicitly declared in the route definitions. This review did not retrieve a live generated schema.

---

## 7. Client Integration Examples

Start the application using the [development setup guide](../development/setup.md). The following examples assume a local server on port 8000. Use synthetic payloads only.

### 7.1 PowerShell

```powershell
$baseUrl = 'http://localhost:8000'

Invoke-RestMethod -Uri "$baseUrl/health"

$body = @{ query = 'Analyze API traffic' } | ConvertTo-Json
Invoke-RestMethod -Method Post `
    -Uri "$baseUrl/api/search" `
    -ContentType 'application/json' -Body $body

Invoke-RestMethod -Method Post `
    -Uri "$baseUrl/api/expensive" `
    -ContentType 'application/json' -Body $body
```

To inspect status and request-tracking response headers:

```powershell
$response = Invoke-WebRequest -Uri "$baseUrl/health" -UseBasicParsing
$response.StatusCode
$response.Headers['X-Request-ID']
$response.Headers['X-Process-Time']
```

### 7.2 Bash

```bash
curl -i http://localhost:8000/health

curl -i -X POST http://localhost:8000/api/search \
  -H 'Content-Type: application/json' \
  -d '{"query":"Analyze API traffic"}'

curl -i -X POST http://localhost:8000/api/expensive \
  -H 'Content-Type: application/json' \
  -d '{"query":"Simulate expensive workload"}'
```

The expensive endpoint deliberately blocks for approximately three seconds during handler execution. Client timeouts should account for this delay, queuing and transport overhead. Three seconds is not an end-to-end latency guarantee.

---

## 8. Contract Verification

The following matrix maps the documented contract to the supplied release source and test assertions. “Test assertion” means the case exists in the archived tests, not that the reviewer executed it. “Source only” means the behavior follows from the inspected code or configuration without a dedicated matching assertion in the reviewed tests.

| Contract case | Expected behavior | Evidence |
|---|---|---|
| `GET /health` | 200; `healthy` and `SentinelGraph`; JSON content type | Health integration tests |
| Valid search query | 200; exact query and `success` | Search integration tests |
| Valid expensive query | 200; exact query and `completed`; JSON content type | Expensive integration tests (sleep mocked) |
| Expensive handler delay | Calls `time.sleep(3)` | `test_expensive_endpoint_calls_sleep` (argument assertion) |
| Valid query with surrounding whitespace | Stripped query returned | Source only: both request models and route return values |
| Missing query, null, number, array, object, empty or whitespace-only query | 422 on both POST routes | Parameterized search and expensive integration tests |
| Missing body or malformed JSON | 422 on both POST routes | Search and expensive integration tests |
| Unknown route | 404 with both tracking headers | Middleware integration test |
| Unsupported method | 405 | Health and expensive integration tests; middleware test for health |
| Invalid search payload | 422 with both tracking headers | Middleware integration test |
| UUID format and version | Canonical UUIDv4 | Middleware integration tests on health |
| Repeated requests | Distinct IDs across tested requests | Middleware tests (two and ten requests) |
| Processing duration | Numeric, finite and non-negative | Middleware integration tests on health |
| Exception in downstream call | 500, exact generic JSON body and both tracking headers | Direct middleware `dispatch` test with simulated exception |
| Logging initialization | Repeated setup does not duplicate handlers | Logging unit test |
| Default documentation URLs | `/docs`, `/redoc`, `/openapi.json` | Framework defaults; no dedicated test in supplied archive |

The middleware exception test is named `test_middleware_reraises_exception`, but its assertions actually verify that `dispatch` returns a handled HTTP 500 response; the name does not describe the tested behavior accurately. This is a test naming observation, not a runtime defect.

The test suite does not directly assert the exact 422 error-detail example, positive whitespace normalization, handling of incoming request-ID headers, maximum payload limits or live OpenAPI output. These are not newly completed acceptance tests. The expensive-endpoint tests do not prove measured latency or throughput.

### 8.1 Local automated validation

Run from the repository root with the development environment activated:

```powershell
python -m pytest -v --strict-markers --strict-config
python -m pytest --cov --cov-config=pyproject.toml --cov-report=term-missing
```

The configured application coverage threshold is 90% at the Phase 0 milestone. Coverage does not prove that every API contract case is tested.

Historical completion evidence is recorded in the [Phase 0 acceptance record](../quality/phase-0-acceptance.md) and [CI validation record](../quality/ci-validation.md). The application owner confirmed completion of the Phase 0 tests. This contract review inspected test source rather than executing the suite or collecting fresh coverage results.

### 8.2 Source review and verification boundary

The review used the supplied Git archive with archive comment `201a550d7491d4aa977c935fbcb3251d46482f5f`, matching the documented `v0.1.0` release revision. The archive includes application source, test source, dependency declarations and test/coverage configuration. The three route handlers, request models, middleware, application factory, configuration and logging implementation were inspected against this document. Relevant integration, middleware, model and logging test assertions were mapped above. The benchmark-runner tests are outside the API contract scope.

The source review establishes the documented application behavior and existing test assertions; it does not constitute a new runtime test result, live deployment validation, security audit or independent confirmation of historical CI outcomes. No measured coverage percentage or test pass count is inferred from configuration alone.

---

## 9. Security and Operational Limitations

Phase 0 is an engineering foundation, not a production security boundary. It does not provide the planned API-key authentication, authorization, tenant isolation, distributed rate limiting, concurrency admission control, token quotas, inference cost governance or real AI inference integration.

Do not expose the simulated API publicly or use it to process confidential tenant data. There are no production throughput, latency, availability or security guarantees associated with this contract. The accepted [Phase 0 benchmark report](../../benchmarks/reports/phase-0-performance-report.md) describes measured local synthetic workloads, not production API service levels.

---

## 10. Versioning and Compatibility

This document describes the released Phase 0 interface at default API version `0.1.0`, as defined by `APP_VERSION`. The OpenAPI metadata version is configurable; changing it alone does not change the route behavior. The implemented endpoint paths are not version-prefixed. A repository release version is not by itself a guarantee of API compatibility.

Future phases must document implemented interface changes, authentication requirements, error semantics and compatibility implications as they are introduced. Update the API contract, relevant tests and generated schema together. Do not rewrite the published `v0.1.0` tag to incorporate later documentation changes.

---

## 11. Implementation and Documentation References

| Component | Reference |
|---|---|
| Application entry point | [`app/main.py`](../../app/main.py) |
| Health endpoint | [`app/api/routes/health.py`](../../app/api/routes/health.py) |
| Search endpoint | [`app/api/routes/search.py`](../../app/api/routes/search.py) |
| Expensive endpoint | [`app/api/routes/expensive.py`](../../app/api/routes/expensive.py) |
| Request schemas | [`app/models/requests.py`](../../app/models/requests.py) |
| Request logging middleware | [`app/middleware/request_logging.py`](../../app/middleware/request_logging.py) |
| Settings | [`app/core/config.py`](../../app/core/config.py) |
| Logging configuration | [`app/core/logging.py`](../../app/core/logging.py) |
| Health integration tests | [`tests/integration/test_health.py`](../../tests/integration/test_health.py) |
| Search integration tests | [`tests/integration/test_search.py`](../../tests/integration/test_search.py) |
| Expensive integration tests | [`tests/integration/test_expensive.py`](../../tests/integration/test_expensive.py) |
| Middleware tests | [`tests/middleware/test_middleware.py`](../../tests/middleware/test_middleware.py) |
| Request model tests | [`tests/unit/test_models.py`](../../tests/unit/test_models.py) |
| Logging tests | [`tests/unit/test_logging.py`](../../tests/unit/test_logging.py) |
| Coverage and tooling | [`pyproject.toml`](../../pyproject.toml) |
| Test configuration | [`pytest.ini`](../../pytest.ini) |
| Architecture | [System architecture](../architecture/architecture.md) |
| Request flow | [Architecture diagram](../architecture/architecture-diagram.md) |
| Development setup | [Setup guide](../development/setup.md) |
| Release evidence | [Phase 0 acceptance record](../quality/phase-0-acceptance.md) |

---

**Scope:** Phase 0 implemented API foundation.  
**Verification status:** Source and test assertions reviewed against the supplied Phase 0 release archive; runtime test execution and historical CI results not independently reproduced during this review.
