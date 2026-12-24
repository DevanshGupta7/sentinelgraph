# SentinelGraph — System Architecture

## 1. Project Overview

SentinelGraph is a distributed AI gateway and security intelligence platform under development, designed to provide a foundation for securing, monitoring, and analyzing API traffic and governing AI inference consumption.

The project aims to address problems commonly faced by organizations operating API-driven systems, including:

- Unauthorized API access.
- Excessive or abusive API requests.
- Difficulty tracking individual requests.
- Limited visibility into suspicious traffic patterns.
- Time-consuming security investigations.
- Unbounded AI inference expenditure and inefficient repeated requests.

SentinelGraph is being developed incrementally, beginning with a modular FastAPI application and evolving towards multi-tenant AI gateway controls, distributed rate limiting, machine-learning-based threat detection, graph intelligence, and GraphRAG-powered security analysis.

**Current implementation status:** Phase 0 is completed and published as [v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0). The application provides basic API endpoints, request validation, request tracking, centralized logging configuration, and configurable application settings. Phase 1 Section B adds a PostgreSQL persistence and database isolation foundation. Fresh migration and B7 verification passed on the corrected feature-branch revision; final CI and owner acceptance remain open. Authentication, application authorization, inference and distributed controls remain future work.

This document describes the implemented Phase 0 architecture. See the [Phase 0 acceptance record](../quality/phase-0-acceptance.md) for engineering closure and release evidence.

## 2. High-Level Architecture

The Phase 0 system follows a modular, request-driven architecture.

An API client sends an HTTP request to the FastAPI application. The request passes through custom middleware, which assigns a unique request ID, records processing time, and handles unhandled exceptions within its request-processing scope.

The request is then routed to the corresponding endpoint. Pydantic models validate request data where applicable before the endpoint handler executes. The application generates a JSON response and the middleware attaches request-tracking headers to responses it handles.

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

- Generate a unique UUID for each request processed by the middleware.
- Store the request ID in `request.state`.
- Measure request processing time using `time.perf_counter()`.
- Record request method, path, response status, request ID, and duration.
- Handle unhandled exceptions within the middleware's request-processing scope and return an HTTP 500 response.
- Attach tracking headers to the response.

Response headers:

- `X-Request-ID`: Unique identifier for the request.
- `X-Process-Time`: Request processing duration in seconds.

### `app/api/routes/`

Contains the application's API route modules.

**Health route — `health.py`**

- Endpoint: `GET /health`
- Purpose: Check basic application health and HTTP responsiveness.
- Returns the service name and health status.
- Does not establish distributed dependency readiness.

**Search route — `search.py`**

- Endpoint: `POST /api/search`
- Purpose: Provide a simulated search operation.
- Validates the incoming search query.
- Logs the received request with its request ID.

This endpoint does not perform real retrieval or LLM inference.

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

The Phase 0 request lifecycle follows these steps:

1. An API client sends an HTTP request.
2. FastAPI receives the request.
3. `RequestLoggingMiddleware` starts a high-resolution timer.
4. Middleware generates a unique UUID request ID.
5. The request ID is stored in `request.state.request_id`.
6. The request is routed to the relevant endpoint.
7. Pydantic validates the request body when the endpoint uses a request model.
8. The endpoint executes its operation.
9. The endpoint returns a response.
10. Middleware calculates the processing duration.
11. Middleware attaches `X-Request-ID` and `X-Process-Time` headers.
12. Middleware records the completed request in the application logs.
13. FastAPI returns the response to the client.

### Exception handling

If an unhandled exception is caught by the request logging middleware:

1. Middleware records the exception and request details.
2. Middleware generates a JSON response with HTTP status code `500`.
3. The response receives the request-tracking headers.
4. The request completion is logged.

Validation errors handled by FastAPI are distinct from unhandled application exceptions. Failures outside the middleware's handling scope are not covered by these guarantees.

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

The application uses named loggers under the `sentinelgraph` namespace. Centralized logging refers to shared application logging configuration, not a distributed log aggregation or audit service.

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
| PostgreSQL | Durable relational identity, policy and audit state (Section B) |
| SQLAlchemy / Psycopg 3 | Asynchronous database access and pooling (Section B) |
| Alembic | Version-controlled schema and security migrations (Section B) |

## 8. Current Limitations

The Phase 0 implementation establishes the application foundation but does not yet provide the complete security functionality planned for SentinelGraph.

Current limitations include:

- No API key authentication.
- No distributed rate limiting.
- No Redis-backed request or quota management.
- No implemented multi-tenant inference governance or end-to-end application tenant authorization. Section B database-level isolation is verified within the B7 test scope.
- No real LLM provider integration or semantic caching.
- No machine-learning-based threat detection.
- No graph-based relationship analysis.
- No GraphRAG-based security investigation.
- No production-grade threat classification.

The remaining capabilities are planned for subsequent development phases. The existing gateway is not a production security boundary and must not be exposed publicly or used to process confidential tenant data.

## 9. Planned Architectural Evolution

Phase 0 established the engineering foundation, configuration, modular architecture, testing, Docker, documentation and reproducible benchmarks. It is complete. Phase 1 is in progress.

The following capability areas describe the intended architectural evolution, not a separate numbered phase schedule:

- API security gateway, API-key authentication and request admission.
- Multi-tenant identity, authorization, isolation, token budgets and inference cost governance.
- Redis-backed distributed rate limiting, quotas and concurrency management.
- Provider-independent AI inference integration and tenant-isolated caching.
- Event processing and resilient security telemetry delivery.
- Machine-learning-based anomaly and threat detection.
- Graph intelligence and relationship analysis using Neo4j.
- GraphRAG and grounded security explanations.
- Security hardening, observability, performance evaluation and production readiness.

These are planned capabilities, not features of the Phase 0 implementation. Phase allocation, implementation details and acceptance criteria are governed by the approved development roadmap and corresponding architecture decisions. The [project README](../../README.md#development-roadmap) provides a high-level roadmap overview; detailed phase plans govern execution.

This status update does not approve new architecture decisions or change phase boundaries.

## 10. Architecture Principles

The project follows these architectural principles:

1. **Modularity:** Separate application configuration, logging, middleware, request models, and API routes.
2. **Separation of concerns:** Each module should have a clearly defined responsibility.
3. **Configurability:** Environment-specific settings should not be hardcoded into application logic.
4. **Observability:** Requests should be traceable through unique request IDs and structured log information.
5. **Incremental development:** New security capabilities should be introduced in independently testable stages.
6. **Measurability:** Performance and reliability claims should be supported by reproducible benchmarks and documented evidence.

---

**Document status:** Phase 0 architecture baseline; Phase 1 in progress  
**Project:** SentinelGraph  
**Architecture scope:** Implemented Phase 0 application foundation and planned capability areas

## 11. Phase 1 Section B — persistence architecture (2026-12-24)

PostgreSQL 18.7 is the observed relational store. SQLAlchemy 2.1.10, Psycopg 3.3.10 and Alembic 1.20.1 provide async access, pooled connections and versioned schema changes. The five business tables are tenants, service accounts, API keys, tenant policies and audit events. See [Database Architecture](database-architecture.md) for the ERD, constraints and transaction lifecycle.

The API receives only the runtime URL. A transaction-local tenant context plus forced RLS filters tenant data under `sg_runtime`; application authentication must derive this context from a verified principal in subsequent tasks. `sg_auth` is the restricted pre-authentication lookup role, `sg_manager` the controlled cross-tenant management role, `sg_migrator` the schema owner and migration identity, and `sg_admin` the bootstrap/administrative identity. The bootstrap provisions all five identities (administrator initialized by PostgreSQL; four restricted login roles created by the bootstrap script). Normal requests must never use the privileged roles.

The initial fresh deployment exposed missing auth and manager roles. The corrected bootstrap was committed at `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`. On a new project-owned volume, the two existing migrations applied to head `d85604afac35`, drift check passed and all 23 B7 cases passed. The local post-fix suite passed 104/104 with 100% measured statement and branch coverage of `app`; independent CI confirmation and owner acceptance remain pending. These are database and regression test outcomes, not an end-to-end security, availability or business-impact claim.

See [architecture diagram](architecture-diagram.md), [tenant isolation](../security/tenant-isolation.md), [database operations](../development/database-operations.md), and [Section B verification](../verification/phase-1/section-b/verification.md).
