# ADR-001: Selection of FastAPI as the API Framework

- **Status:** Accepted
- **Date:** 2026-12-02
- **Decision Area:** Backend Framework

## 1. Context

SentinelGraph requires a backend framework capable of handling HTTP requests, validating incoming data, supporting middleware, and exposing APIs.

The framework should also support future development involving authentication, rate limiting, machine-learning inference, and distributed infrastructure.

## 2. Decision

Python FastAPI was selected as the primary backend framework.

The application uses FastAPI for:
- HTTP endpoint implementation.
- API routing.
- Request handling.
- Middleware integration.
- Automatic OpenAPI documentation.
- Integration with Pydantic request models.

## 3. Alternatives Considered

| Framework | Consideration |
|---|---|
| Flask | Lightweight framework, but more components and conventions would need to be assembled separately |
| Django | Comprehensive framework, but its broader built-in functionality is unnecessary for the current API gateway foundation |
| FastAPI | Provides API-focused functionality, Pydantic integration and automatic OpenAPI documentation |

## 4. Consequences

### Positive
- Clear API route organization.
- Automatic request validation through Pydantic.
- Interactive Swagger documentation.
- ASGI-based application architecture.
- Suitable foundation for asynchronous API development.

### Trade-offs
- Requires understanding of ASGI and asynchronous execution.
- Performance depends on application implementation and deployment configuration.
- Blocking operations require attention when used in asynchronous request-processing paths.

## 5. Outcome

FastAPI is used as the foundation of the current SentinelGraph application.

The framework choice will be revisited only if future requirements justify a change.
