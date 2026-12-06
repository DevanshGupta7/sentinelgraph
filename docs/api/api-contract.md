# SentinelGraph — API Contract

**Document type:** API Reference  
**Project:** SentinelGraph  
**API version:** 0.1.0  
**Status:** Initial implementation  
**Framework:** FastAPI

---

## 1. API Overview

SentinelGraph exposes HTTP endpoints for application health monitoring, basic search operations, and simulated expensive operations.

The current API provides a foundation for future security gateway capabilities.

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
| POST | `/api/search` | Execute a basic search operation |
| POST | `/api/expensive` | Execute a simulated expensive operation |

---

## 2. Common Request and Response Headers

### 2.1 Request Headers

POST endpoints accept JSON request bodies.

| Header | Required | Description |
|---|---|---|
| `Content-Type` | Yes | Should be `application/json` |
| `Accept` | No | Can specify the desired response format |

The current implementation does not require an API key or authentication token.

### 2.2 Response Headers

Every response processed by the custom request logging middleware receives the following headers:

| Header | Type | Description |
|---|---|---|
| `X-Request-ID` | String (UUID) | Unique identifier assigned to the request |
| `X-Process-Time` | Decimal string | Request processing duration in seconds |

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

**Purpose:** Verify that the SentinelGraph application is responding to HTTP requests.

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
| `service` | String | Application name |

---

### 3.2 Search API

**Endpoint:** `POST /api/search`

**Purpose:** Accept and validate a search query and return a basic successful response.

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

This endpoint currently introduces a fixed three-second delay using `time.sleep(3)`.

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

The custom request middleware handles unhandled exceptions and returns:

```json
{
  "detail": "Internal server error"
}
```

The exception is recorded in the application logs.

Internal exception details are not included in this response.

---

## 5. Request Tracking and Observability

SentinelGraph assigns a UUID to every incoming request.

The request ID is:

1. Generated by the request logging middleware.
2. Stored
