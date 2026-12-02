# ADR-004: Proposed Adoption of Redis for Distributed Rate Limiting

- **Status:** Proposed
- **Decision Area:** Distributed Rate Limiting
- **Planned Phase:** Phase 2

## 1. Context

A rate limiter implemented only in application memory maintains counters within an individual application process.

When multiple application workers or instances are running, their independent counters can lead to inconsistent request limits.

SentinelGraph requires a shared mechanism for tracking request counts and enforcing quotas across multiple workers and instances.

## 2. Proposed Decision

Adopt Redis as the shared data store for distributed rate limiting.

Redis will be evaluated for:
- Atomic request counter updates.
- Sliding-window rate limiting.
- Per-API-key quotas.
- Concurrent request tracking.
- Shared state across application workers.

The exact algorithm and data structure will be selected after implementation and benchmarking.

## 3. Alternatives Considered

| Alternative | Consideration |
|---|---|
| In-memory counters | Simple, but state is not shared between independent workers |
| Relational database | Provides persistent storage but may introduce unnecessary overhead for high-frequency counter updates |
| Redis | Provides fast shared data structures and atomic operations |

## 4. Expected Consequences

### Potential benefits
- Shared rate-limit state.
- More consistent quota enforcement.
- Support for multiple application workers.
- Ability to benchmark rate-limiter overhead and concurrency.

### Trade-offs
- Additional infrastructure dependency.
- Redis availability becomes relevant to request handling.
- Atomicity and expiration behavior must be designed carefully.
- Network latency introduces additional overhead.

## 5. Validation Requirements

Before accepting this decision, evaluate:

- Counter correctness under concurrent requests.
- Rate-limit enforcement consistency across workers.
- Redis operation latency.
- Request throughput.
- Application overhead.
- Behavior during Redis failures.

## 6. Outcome

Redis is the planned technology for Phase 2.

This ADR remains proposed until the implementation and evaluation are completed.
