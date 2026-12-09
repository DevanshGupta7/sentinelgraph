# ADR-004: Adoption of Redis for Distributed Rate Limiting

- **Status:** Accepted
- **Decision approval date:** 2026-12-08
- **Implementation status:** Planned; implementation and validation pending
- **Decision Area:** Distributed Rate Limiting
- **Planned Phase:** Phase 2 — distributed traffic protection

## 1. Context

A rate limiter implemented only in application memory maintains counters within an individual application process.

When multiple application workers or instances are running, their independent counters can lead to inconsistent request limits.

SentinelGraph requires a shared mechanism for tracking request counts and enforcing quotas across multiple workers and instances.

## 2. Decision

Adopt Redis as the shared admission-control state store for distributed rate limiting across gateway workers and instances.

The approved architectural direction is:

- Atomic distributed sliding-window rate limiting.
- Shared rate-limit state across application workers and gateway replicas.
- Rate-limit enforcement using the applicable authenticated identity and tenant policy.
- Distributed leased concurrency permits with expiration and recovery.
- Fail-closed behavior when a critical admission-control dependency is unavailable.

Redis is not the authoritative identity store; PostgreSQL is the approved persistence layer for tenants, service accounts and API keys.

The exact Redis data structures, key namespace, atomic execution mechanism, time source and operational configuration remain implementation decisions to be documented and evaluated. Token reservation and settlement are related admission-control concerns, but their detailed design is outside the scope of this ADR.

The distributed design does not imply that Redis-based controls are already implemented in the Phase 0 foundation or that Phase 1 local traffic controls are distributed.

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

Before accepting the distributed implementation, evaluate:

- Counter correctness under concurrent requests.
- Rate-limit enforcement consistency across workers.
- Redis operation latency.
- Request throughput.
- Application overhead.
- Behavior during Redis failures, including fail-closed admission decisions.
- Sliding-window boundary behavior, expiration and concurrent enforcement against a reference policy.
- Isolation of rate-limit state across tenants and applicable identities.
- Concurrency permit acquisition, release, expiration and recovery after worker failures.
- Comparable multi-worker and multi-replica benchmark results, with latency, throughput, policy rejections and unexpected errors reported separately.

Use the applicable phase acceptance criteria and [KPI specification](../kpis.md). These are validation requirements, not completed test results.

## 6. Outcome

Redis is the accepted technology for distributed admission control, with the atomic distributed sliding-window algorithm approved on December 8, 2026.

Implementation and evaluation remain pending. No distributed performance, quota correctness or production-readiness claims are established by accepting this ADR.

## 7. Decision History

- Original record: proposed Redis adoption for Phase 2; exact algorithm and data structures were undecided.
- 2026-12-08: architectural selection and sliding-window direction approved; detailed implementation and evaluation remain pending.
- Phase 0 historical implementation and benchmark evidence remain unchanged.
