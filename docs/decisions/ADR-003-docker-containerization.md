# ADR-003: Adoption of Docker for Application Containerization

- **Status:** Accepted
- **Date:** 2026-12-02
- **Decision Area:** Deployment and Environment Management

## 1. Context

SentinelGraph needs a reproducible execution environment for development, testing and future deployment.

Running applications directly on different machines can introduce inconsistencies involving Python versions, dependencies and operating-system configuration.

## 2. Decision

Docker was selected to containerize the SentinelGraph application.

The project uses:
- A Dockerfile to define the application image.
- Docker Compose to manage application startup and configuration.
- A containerized Python runtime.
- Environment variables for application configuration.

## 3. Alternatives Considered

| Alternative | Consideration |
|---|---|
| Direct local execution | Simple for development but depends on the host environment |
| Virtual environments | Isolate Python dependencies but do not fully isolate the operating environment |
| Docker | Packages the application and its runtime dependencies into a reproducible container |

## 4. Consequences

### Positive
- More consistent execution environments.
- Easier application setup across machines.
- Reproducible container builds.
- Foundation for multi-container infrastructure.
- Simplified deployment workflows.

### Trade-offs
- Requires Docker runtime resources.
- Introduces container networking and volume-management considerations.
- Container performance must be benchmarked separately from native execution.

## 5. Outcome

Docker containerization has been implemented for SentinelGraph.

Docker will also provide the foundation for introducing additional infrastructure components, such as Redis and Neo4j, when those phases are implemented.
