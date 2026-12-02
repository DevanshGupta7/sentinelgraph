# ADR-002: Adoption of a Modular Application Architecture

- **Status:** Accepted
- **Date:** 2026-12-02
- **Decision Area:** Application Architecture

## 1. Context

As SentinelGraph evolves, its functionality will expand beyond basic API endpoints into authentication, distributed rate limiting, anomaly detection, graph intelligence and AI-powered investigation.

Keeping all application functionality inside a single Python module would make the system increasingly difficult to maintain, test and extend.

## 2. Decision

Adopt a modular architecture that separates application responsibilities.

The current structure separates:

| Module | Responsibility |
|---|---|
| `app/main.py` | Application creation and router registration |
| `app/core/config.py` | Application configuration |
| `app/core/logging.py` | Centralized logging |
| `app/middleware/` | HTTP middleware |
| `app/api/routes/` | API endpoint implementations |
| `app/models/` | Request and data models |
| `app/services/` | Future application service logic |
| `app/utils/` | Reusable utility functionality |

The application uses a `create_app()` factory to initialize and configure the FastAPI application.

## 3. Alternatives Considered

### Monolithic application
All routes, configuration, logging and business logic could be maintained in one module.

Rejected because responsibilities would become tightly coupled as functionality expands.

### Modular monolith
Separate application components into modules while keeping them within one deployable application.

Selected because it provides separation of concerns without introducing unnecessary distributed-system complexity.

### Microservices architecture
Independent services could be deployed for authentication, rate limiting, threat detection and graph intelligence.

Not selected for the current implementation because the operational complexity would be premature.

## 4. Consequences

### Positive
- Easier code navigation and maintenance.
- Better separation of responsibilities.
- More straightforward unit and integration testing.
- New functionality can be introduced incrementally.
- Supports future architectural evolution.

### Trade-offs
- Requires maintaining clear module boundaries.
- Additional modules introduce some organizational overhead.
- Poorly defined boundaries can create unnecessary dependencies.

## 5. Outcome

SentinelGraph currently follows a modular monolithic architecture.

A distributed or microservices architecture will be considered only when justified by actual scaling, isolation or operational requirements.
