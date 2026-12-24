# ADR-006: Adoption of PostgreSQL and Asynchronous Relational Persistence

## 1. Status

- **Status:** Accepted
- **Decision approval date:** 2026-12-08 (Phase 1 architecture approval)
- **Record prepared:** 2026-12-24
- **Decision area:** Durable persistence, database access and schema evolution
- **Implementation:** Phase 1, Section B; local implementation verified in defined tests; CI and Section B approval pending
- **Related decision:** ADR-007 — Multi-tenant isolation

## 2. Context

SentinelGraph is evolving from a gateway prototype into a multi-tenant AI gateway and security intelligence system. Identity, API-key verification metadata, tenant policies and audit events must survive process restarts and remain consistent across application instances.

The persistence foundation requires transactional operations, tenant-aware relationships, database-level integrity controls, repeatable schema changes and integration with FastAPI's asynchronous execution model. The choice must also fit the existing Python, Docker Compose and CI development workflow.

Redis is selected for future distributed admission control, not as the authoritative relational identity store. Neo4j is selected for later graph intelligence, not as a replacement for transactional identity persistence.

## 3. Decision

Adopt PostgreSQL as the authoritative relational database, SQLAlchemy for database access, Psycopg 3 for PostgreSQL connectivity, and Alembic for version-controlled migrations. Use asynchronous SQLAlchemy engines and short-lived asynchronous sessions for ordinary application database I/O.

| Component | Selected baseline | Responsibility |
| --- | --- | --- |
| PostgreSQL | Major version 18; observed 18.7, postgres:18.7-bookworm | Durable relational state, constraints, transactions, permissions and RLS |
| SQLAlchemy | 2.1.10, asyncio extra | ORM metadata, query execution, async session factory, connection pooling |
| Psycopg 3 | 3.3.10, binary extra | PostgreSQL protocol and driver implementation |
| Alembic | 1.20.1 | Controlled migration revision history |
| Async sessions | SQLAlchemy AsyncSession pattern | Transaction-scoped non-blocking database operations |

The selected versions reflect the B1 dependency record and reported Compose configuration, not a new runtime inspection. PostgreSQL's patch version and image digest are environment evidence rather than architectural commitments.

The database initially stores tenants, service accounts, API-key metadata and digests, tenant policies, and audit events. Separate migration and runtime credentials and tenant security policies are defined further in ADR-007.

## 4. Alternatives considered

| Alternative | Benefits | Reason not selected for the current foundation |
| --- | --- | --- |
| In-memory dictionaries or files | Minimal setup, useful for prototypes | No adequate multi-process durable transaction or integrity model |
| SQLite | Simple local database, low setup cost | Does not provide the selected PostgreSQL RLS/role model or representative multi-worker server deployment |
| MySQL/MariaDB | Mature relational ecosystem | PostgreSQL provides the selected tenant RLS mechanism and planned pgvector ecosystem with fewer architectural substitutions |
| MongoDB/document database | Flexible document model | Core data has explicit relationships and transactional/constraint requirements suited to a relational model |
| Redis as system of record | Fast shared access and atomic primitives | Admission/cache workloads differ from durable relational business-state requirements |
| Direct Psycopg SQL everywhere | Fine-grained SQL control and fewer abstraction layers | More repetitive persistence/session plumbing and less unified model metadata; explicit SQL remains available through SQLAlchemy |
| Alternative async driver such as asyncpg | Native async PostgreSQL access | Psycopg 3 supplies the selected synchronous and asynchronous driver paths; dependency/runtime compatibility was validated for the chosen stack |
| Synchronous database sessions | Straightforward control flow | Blocking database I/O in an async request path can occupy execution resources; async better matches the architecture, subject to measurement |
| Manual SQL scripts without a migration framework | Full explicit control of SQL | Weaker standard revision tracking and drift workflow; manual SQL can still be included in reviewed Alembic revisions |

No comparative performance benchmark between these alternatives has been performed; selection rests on functional fit, operational requirements and the available validation.

## 5. Rationale

1. **Relational consistency:** Foreign keys, uniqueness, transactional mutation and explicit schema structure map naturally to tenant, account, credential and policy ownership.
2. **Durability:** PostgreSQL is the long-lived source of truth rather than an in-process cache.
3. **Security fit:** RLS, roles and granular privileges support defense in depth; database isolation is complementary to application authorization.
4. **Maintainability:** SQLAlchemy provides reusable connection and session abstractions and model metadata while supporting explicit parameterized SQL.
5. **Driver fit:** Psycopg 3 supports the chosen SQLAlchemy PostgreSQL dialect. B1 verified native binary imports in the tested Windows and Docker environments.
6. **Controlled evolution:** Alembic versions schema changes; reviewed manual migrations express RLS policies, grants and functions that model autogeneration does not adequately represent.
7. **Async compatibility:** Async database I/O aligns with FastAPI and future concurrent upstream operations. It does not make database queries intrinsically faster or remove database connection limits.
8. **Future extensibility:** PostgreSQL plus pgvector is the approved future retrieval direction unless evidence justifies an alternative. No existing vector extension or retrieval capability is claimed.

## 6. Positive consequences

- Durable tenant and credential identity across application restarts.
- Enforceable relational ownership and database security boundaries.
- One supported persistence abstraction and driver path.
- Explicit migration history and reproducible schema evolution.
- Bounded connection-pool configuration and testable session lifecycle.
- Ability to exercise the actual PostgreSQL security model in integration tests.
- Clear separation of durable state from future Redis, Kafka and Neo4j workloads.

## 7. Negative consequences and trade-offs

- Adds a stateful database service, credential administration, storage and operational complexity.
- Async transaction and session ownership require disciplined lifecycle management; a session cannot be shared freely across concurrent requests.
- Pool sizing is per engine/process and can exhaust server limits if replicas and auxiliary pools are not included in capacity planning.
- ORM abstraction may obscure expensive queries or inadvertently select disallowed columns; explicit projections, query plans and measurement remain necessary.
- Alembic revisions require review, fresh and existing-schema upgrade tests, and responsible rollback planning. Autogeneration is not a complete security-object verification.
- PostgreSQL-specific RLS and arrays increase portability costs.
- Backup, recovery, replication, availability, observability and production tuning are separate operational work.
- No latency, throughput, cost reduction or availability gain is claimed without measured evidence.

## 8. Validation

### Available evidence

The B1 dependency evidence dated 2026-12-12 records successful package consistency and import checks in the tested Windows/Docker environments, Psycopg binary implementation, and async engine initialization. It records 68/68 regression tests passing in 2.04 seconds, 100% measured coverage of the then-current application scope, and passing Ruff checks. CI success was maintainer-reported. Those results predate the full persistence implementation and do not certify Section B isolation.

B5 revision `47555dc3a6c7` and B6 security revision `d85604afac35` applied from a fresh volume at corrected source `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`; Alembic current/head matched and drift check passed. Initial fresh upgrade failed because the bootstrap omitted auth and manager roles; the correction provisions them before migration without elevating the migrator. The failed and corrected logs are preserved. The fresh retest passed 23/23 B7 cases. Post-fix local regression passed 104/104 with 100% statement/branch coverage of app. Final CI and owner approval are not recorded.

### Continuing acceptance

- Verify selected dependencies and image identity against the locked environment.
- Validate connections using the intended database identity and reject invalid credentials.
- Confirm async session commit, rollback, pool release and disposal.
- Apply migrations to an isolated fresh database; compare model/schema and security catalog.
- Run actual PostgreSQL integration and B7 isolation tests.
- Evaluate pool saturation, connection behavior and gateway P99 overhead against Phase 1's 20 ms target in a controlled benchmark.
- Preserve source revisions, environment details and raw outputs without secrets.

Decision acceptance does not imply that all implementation evidence has passed or that SentinelGraph is production-ready.

## 9. Related documents

- [ADR-001 — FastAPI](ADR-001-fastapi-framework.md)
- [ADR-002 — Modular architecture](ADR-002-modular-application-architecture.md)
- [ADR-003 — Docker](ADR-003-docker-containerization.md)
- [ADR-004 — Redis](ADR-004-redis-distributed-rate-limiting.md)
- [ADR-005 — Neo4j](ADR-005-neo4j-graph-intelligence.md)
- [ADR-007 — Tenant isolation](ADR-007-multi-tenant-isolation.md)
- [Database Architecture](../architecture/database-architecture.md)
- [Database Dependencies](../development/database-dependencies.md)
- [Database Operations](../development/database-operations.md)
- [Section B Verification](../verification/phase-1/section-b/verification.md)
