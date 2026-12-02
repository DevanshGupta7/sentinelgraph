# SentinelGraph — System Architecture

## 1. Project Overview

SentinelGraph is an API security gateway designed to provide a foundation for securing, monitoring, and analyzing API traffic.

The project aims to address problems commonly faced by organizations operating API-driven systems, including:

- Unauthorized API access.
- Excessive or abusive API requests.
- Difficulty tracking individual requests.
- Limited visibility into suspicious traffic patterns.
- Time-consuming security investigations.

SentinelGraph is being developed incrementally, beginning with a modular FastAPI application and evolving towards distributed rate limiting, machine-learning-based threat detection, graph intelligence, and GraphRAG-powered security analysis.

**Current implementation status:** The application currently provides basic API endpoints, request validation, request tracking, centralized logging, and configurable application settings.

## 2. High-Level Architecture

The current system follows a modular, request-driven architecture.

An API client sends an HTTP request to the FastAPI application. The request passes through custom middleware, which assigns a unique request ID, records processing time, and handles unhandled exceptions.

The request is then processed by the corresponding API router. Pydantic models validate request data where applicable. The application generates a JSON response and attaches request-tracking headers.

### Main components

| Component | Responsibility |
|---|---|
| FastAPI application | Creates and configures the application |
| API routers | Handle individual API endpoints |
| Request models | Validate incoming request data |
| Request middleware | Track requests, measure processing time and handle unhandled exceptions |
| Configuration | Load application settings |
| Logging | Record application and request events |

## 3. Application Structure

The application is organized into separate modules according to their responsibilities.

### `app/main.py`

The application entry point.

Responsibilities:

- Initialize application logging.
- Create the FastAPI application through `create_app()`.
- Configure application metadata using settings.
- Register request logging middleware.
- Register API routers.

### `app/core/config.py`

Centralized application configuration.

Responsibilities:

- Define application settings using Pydantic Settings.
- Load environment variables.
- Read configuration from `.env`.
- Cache the settings instance using `lru_cache`.

Current configuration includes:

- Application name.
- Application description.
- Application version.
- Environment.
- Logging level.
- Logging file path.

### `app/core/logging.py`

Centralized logging configuration.

Responsibilities:

- Configure the SentinelGraph logger.
- Set the logging level.
- Format log messages.
- Configure console logging.
- Configure rotating-file logging.

The rotating-file handler uses a maximum file size of 5 MB and retains three backup files.

### `app/middleware/request_logging.py`

Custom HTTP middleware responsible for request-level observability.

Responsibilities:

- Generate a unique UUID for every request.
- Store the request ID in `request.state`.
- Measure request processing time using `time.perf_counter()`.
- Record request method, path, response status, request ID, and duration.
- Handle unhandled exceptions and return an HTTP 500 response.
- Attach tracking headers to the response.

Response headers:

- `X-Request-ID`: Unique identifier for the request.
- `X-Process-Time`: Request processing duration in seconds.

### `app/api/routes/`

Contains the application's API route modules.

**Health route — `health.py`**

- Endpoint: `GET /health`
- Purpose: Check application health.
- Returns the service name and health status.

**Search route — `search.py`**

- Endpoint: `POST /api/search`
- Purpose: Provide a basic search operation.
- Validates the incoming search query.
- Logs the received request with its request ID.

**Expensive route — `expensive.py`**

- Endpoint: `POST /api/expensive`
- Purpose: Simulate a time-consuming operation.
- Uses a three-second sleep to create a predictable artificial workload.
- Logs the start and completion of the operation.

This endpoint is currently intended for controlled testing and performance experiments. It does not represent a production business operation.

### `app/models/requests.py`

Contains Pydantic request models.

Current models:

- `SearchRequest`
- `ExpensiveRequest`

Both models:

- Strip leading and trailing whitespace from string values.
- Require a non-empty query.

## 4. Request Lifecycle

The current request lifecycle follows these steps:

1. An API client sends an HTTP request.
2. FastAPI receives the request.
3. `RequestLoggingMiddleware` starts a high-resolution timer.
4. Middleware generates a unique UUID request ID.
5. The request ID is stored in `request.state.request_id`.
6. The request is passed to the relevant API router.
7. Pydantic validates the request body when the endpoint uses a request model.
8. The endpoint executes its operation.
9. The endpoint returns a response.
10. Middleware calculates the processing duration.
11. Middleware attaches `X-Request-ID` and `X-Process-Time` headers.
12. Middleware records the completed request in the application logs.
13. FastAPI returns the response to the client.

### Exception handling

If an unhandled exception occurs during request processing:

1. Middleware records the exception and request details.
2. Middleware generates a JSON response with HTTP status code `500`.
3. The response receives the request-tracking headers.
4. The request completion is logged.

Validation errors handled by FastAPI are distinct from unhandled application exceptions.

## 5. Logging Architecture

SentinelGraph uses Python's standard logging framework.

The centralized logging module configures two output destinations:

| Handler | Purpose |
|---|---|
| StreamHandler | Writes logs to the console |
| RotatingFileHandler | Writes logs to a file with rotation |

Current log format:

`timestamp | level | logger name | message`

Request-level logs include:

- Request ID.
- HTTP method.
- Request path.
- Response status.
- Processing duration.

The application uses named loggers under the `sentinelgraph` namespace.

## 6. Configuration Management

Application configuration is managed through Pydantic Settings.

Configuration values can be supplied through environment variables or a `.env` file.

Default values are provided for the application name, description, version, environment, logging level, and log file.

The settings instance is cached using `lru_cache` to avoid repeatedly loading configuration.

Sensitive configuration values should be supplied through environment variables or protected configuration files rather than committed to version control.

## 7. Current Technology Stack

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| FastAPI | API application framework |
| Pydantic | Request validation and data models |
| Pydantic Settings | Application configuration |
| Starlette | HTTP middleware foundation used by FastAPI |
| Python logging | Application and request logging |
| Docker | Application containerization |

## 8. Current Limitations

The current implementation establishes the application foundation but does not yet provide the complete security functionality planned for SentinelGraph.

Current limitations include:

- No API key authentication.
- No distributed rate limiting.
- No Redis-backed request or quota management.
- No machine-learning-based threat detection.
- No graph-based relationship analysis.
- No GraphRAG-based security investigation.
- No production-grade threat classification.

These capabilities are planned for subsequent development phases.

## 9. Planned Architectural Evolution

SentinelGraph will evolve through the following stages:

| Phase | Planned capability |
|---|---|
| Phase 0 | Project foundation, configuration, modular architecture, testing, Docker, documentation and benchmarks |
| Phase 1 | API security gateway, API key authentication, request tracking and basic rate limiting |
| Phase 2 | Distributed rate limiting, quotas and concurrency management using Redis |
| Phase 3 | Machine-learning-based anomaly and threat detection |
| Phase 4 | Graph intelligence and relationship analysis using Neo4j |
| Phase 5 | GraphRAG, grounded security explanations and production readiness |

These are planned capabilities, not features of the current implementation.

## 10. Architecture Principles

The project follows these architectural principles:

1. **Modularity:** Separate application configuration, logging, middleware, request models, and API routes.
2. **Separation of concerns:** Each module should have a clearly defined responsibility.
3. **Configurability:** Environment-specific settings should not be hardcoded into application logic.
4. **Observability:** Requests should be traceable through unique request IDs and structured log information.
5. **Incremental development:** New security capabilities should be introduced in independently testable stages.
6. **Measurability:** Performance and reliability claims should be supported by reproducible benchmarks and documented evidence.

---

**Document status:** Initial architecture documentation  
**Project:** SentinelGraph  
**Architecture scope:** Current application foundation and planned evolution
