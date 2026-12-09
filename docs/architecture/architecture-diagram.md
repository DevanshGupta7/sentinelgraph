# SentinelGraph — Architecture Diagram

## 1. Current System Architecture

The following diagram represents the implemented Phase 0 SentinelGraph application architecture, published as [v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0).

```mermaid
flowchart LR
    A["API Client"] --> B["FastAPI Application<br/>app/main.py"]
    B --> C["Request Logging Middleware<br/>Request ID<br/>Processing Time"]

    C --> D{"API Router"}

    D --> E["Health<br/>GET /health"]
    D --> F["Search<br/>POST /api/search"]
    D --> G["Expensive<br/>POST /api/expensive"]

    F --> H["SearchRequest<br/>Pydantic Model"]
    G --> I["ExpensiveRequest<br/>Pydantic Model"]

    E --> J["Endpoint Response"]
    H --> J
    I --> J

    J --> K["Middleware Response Processing<br/>X-Request-ID<br/>X-Process-Time"]
    K --> A

    C -.-> L["Centralized Logging"]
    E -.-> L
    F -.-> L
    G -.-> L

    M["Configuration<br/>app/core/config.py"] -.-> B
    M -.-> L

    L --> N["Console"]
    L --> O["Rotating Log File"]

    subgraph Supporting["Supporting Components"]
        M
        L
        N
        O
    end

    style A fill:#2563eb,color:#fff
    style K fill:#0f766e,color:#fff
    style L fill:#7c3aed,color:#fff
```

## 2. Diagram Explanation

- **API Client:** Sends HTTP requests to SentinelGraph.
- **FastAPI Application:** Initializes the application and registers middleware and routers.
- **Request Logging Middleware:** Generates request IDs, measures processing time, handles unhandled exceptions and adds response headers.
- **API Routers:** Direct requests to the corresponding endpoint.
- **Pydantic Models:** Validate incoming request bodies for applicable endpoints.
- **Configuration:** Supplies application and logging settings.
- **Centralized Logging:** Records application and request events to the console and rotating log file. Centralized here means shared logging configuration within the application, not a distributed log aggregation service.

The diagram is a conceptual request-flow illustration, not an exact framework execution sequence. Request-model validation occurs before the endpoint handler executes. Error paths and worker-process boundaries are omitted for readability.

## 3. Scope

This diagram describes the Phase 0 application foundation,
which serves as the initial architectural baseline for
subsequent SentinelGraph development.

It does not represent future capabilities such as API key authentication, Redis-based rate limiting, machine-learning threat detection, Neo4j graph intelligence or GraphRAG.

See the [system architecture](architecture.md) for implementation details and the [Phase 0 acceptance record](../quality/phase-0-acceptance.md) for closure evidence.
