# Database Architecture

| Attribute | Value |
| --- | --- |
| Project | SentinelGraph — Distributed AI Gateway & Security Intelligence |
| Scope | Phase 1 — Section B: PostgreSQL and multi-tenant persistence (B1–B7) |
| Development branch | `feature/tenant-persistence` |
| Document date | 2026-12-24 |
| Status | Section B local implementation evidence verified; CI and maintainer approval pending |
| Supersedes | None |

## 1. Purpose and scope

PostgreSQL is SentinelGraph's authoritative relational store for tenant identity, service accounts, API-key metadata and verification digests, tenant policies, and audit events. It provides the durable foundation on which later gateway authentication, authorization, traffic protection and administrative capabilities will operate.

Section B establishes the persistence layer and its database security boundaries. It does not, by itself, establish that the complete gateway authentication pipeline or all Phase 1 business functionality is operational.

This document reconciles the 12 supplied Section B logs. The initial collector records source `05ebc55e7d69cc74c021b601c634e92bf97536a5`, PostgreSQL 18.7 and applied head `d85604afac35`. Fresh deployment exposed missing authentication and management bootstrap roles; the fix at `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` was verified from new storage with both migrations, clean drift, 23/23 B7 tests and 104/104 post-fix regression tests. No independent source checkout or test execution was performed by the documentation reviewer. See [verification](../verification/phase-1/section-b/verification.md) for actual provenance and outstanding CI/approval.

### 1.1 Architectural objectives

- Preserve business state across application restarts.
- Use a shared PostgreSQL database with logical tenant separation rather than a database per tenant.
- Enforce relational consistency, including tenant-aware resource ownership, at the database boundary.
- Support non-blocking database I/O in FastAPI through asynchronous SQLAlchemy and Psycopg.
- Bound database connection consumption and prevent session or transaction state from leaking across requests.
- Separate runtime, authentication, management, migration and administrative database privileges.
- Apply row-level security (RLS) as defense in depth alongside application-level authentication and authorization.
- Store credential verification material rather than plaintext API-key secrets.
- Introduce auditable, reproducible schema evolution through Alembic.
- Establish measurable correctness and performance evidence before making production-readiness or business-impact claims.

## 2. Architecture overview

```mermaid
flowchart TD
    API["FastAPI application"] --> DB["Async SQLAlchemy engine and session factory"]
    DB --> POOL["Bounded connection pool"]
    POOL --> DRIVER["Psycopg 3 async driver"]
    DRIVER -->|"sg_runtime"| PG["PostgreSQL: sentinelgraph database"]
    PG --> RLS["Row-level security and role permissions"]
    RLS --> DATA["Identity, policy and audit tables"]
    ALEMBIC["Alembic migration process"] -->|"sg_migrator"| PG
    ADMIN["Database bootstrap / administration"] -->|"sg_admin"| PG
    AUTH["Future authentication service"] -.->|"sg_auth: restricted lookup"| PG
    MGMT["Future management interface"] -.->|"sg_manager"| PG
```

Solid arrows represent the Section B infrastructure and database access paths. Dashed arrows represent later application integrations into database interfaces defined by Section B. The management role is already used by the isolated B7 test fixture; a production management interface is not implied.

### 2.1 System boundaries

| Component | Responsibility | Boundary |
| --- | --- | --- |
| FastAPI | Application orchestration, request lifecycle and future business authorization | Does not own database schema migration |
| PostgreSQL | Durable, transactional relational state; constraints, indexes, privileges and RLS | Not a substitute for request authentication or distributed traffic admission |
| SQLAlchemy | ORM metadata, async engine, pooled connectivity, sessions and SQL execution | Does not replace PostgreSQL's integrity or access enforcement |
| Psycopg 3 | PostgreSQL protocol, SQL execution and type adaptation | Does not make authorization decisions |
| Alembic | Ordered schema revisions and deliberate security-policy changes | Runs through the migration identity, never ordinary runtime credentials |
| Docker Compose | Local service orchestration and network/configuration boundaries | Local deployment is not evidence of production availability |

The API connects to the PostgreSQL service using the Compose service hostname `postgres` and port `5432`, using the internal database network. The application schema is `sentinelgraph`, distinct from the database of the same name. Fully qualified business-table references avoid ambiguity with the default `public` schema.

### 2.2 Dependency baseline

| Dependency | Recorded selection | Role |
| --- | --- | --- |
| Python | 3.14.11 | Application and migration runtime |
| PostgreSQL | 18.7 (`postgres:18.7-bookworm` observed) | Relational database server |
| SQLAlchemy | 2.1.10 with `asyncio` extra | Async persistence abstraction |
| Psycopg | 3.3.10 with `binary` extra | PostgreSQL driver |
| Alembic | 1.20.1 | Database migration management |

The exact installed package versions and B1 verification details belong in [database-dependencies.md](../development/database-dependencies.md). The collector records PostgreSQL 18.7, short image ID `d010eedf02d9`; the complete immutable digest was not captured.

## 3. Asynchronous database access

### 3.1 Engine and session factory

The database infrastructure is exposed through `app.db.engine.create_database`, which receives validated application settings and returns database resources used by the integration test suite:

- An asynchronous SQLAlchemy engine using the `postgresql+psycopg` dialect.
- An asynchronous session factory associated with that engine.
- The connection pool managed by the engine.
- A disposal path for releasing database connections during shutdown.

The engine is intended to be long-lived within each application process; it must not be created for every individual request. The session factory may be shared, but a session and its transaction must not be shared across concurrent asynchronous tasks.

Engine construction is not equivalent to a successful database connection. Connectivity, authenticated role identity, and database compatibility must be established by explicit database probes. Database-dependent request processing must fail closed when the required security context or connection cannot be established.

### 3.2 Configuration and pooling

| Setting | Reported local Compose default | B7 isolated configuration |
| --- | --- | --- |
| `DATABASE_URL` | Required; runtime role only | Dedicated `sg_runtime` URL |
| `DATABASE_POOL_SIZE` | 5 | 1 |
| `DATABASE_MAX_OVERFLOW` | 0 | 0 |
| `DATABASE_POOL_TIMEOUT` | 5 seconds | 5.0 seconds |
| `DATABASE_CONNECT_TIMEOUT` | 5 seconds | 5 seconds |

The Compose defaults above are configuration defaults in the previously supplied service definition; environment overrides may change their effective values.

The pool bounds simultaneous checked-out connections per engine to the configured pool size plus any permitted overflow. The pool size is not a global connection limit: each process, replica and separately instantiated engine can consume its own connections. For example, four runtime workers with size 5 and zero overflow may consume up to 20 runtime database connections, before migration, management and authentication connections are counted.

A pool timeout bounds waiting for a pooled connection; a connect timeout bounds initial connection establishment. Neither is a universal SQL statement timeout or end-to-end request deadline. Pool sizing and timeouts must be validated under representative load rather than assumed optimal.

Database URLs and passwords must be supplied through protected configuration and never committed, printed in logs, or returned in error responses. The B7 test supplies the runtime URL through a Pydantic `SecretStr`; conversion to the driver URL is a sensitive operation.

### 3.3 Session and transaction lifecycle

```mermaid
sequenceDiagram
    participant App as Application operation
    participant Context as tenant_transaction
    participant Pool as SQLAlchemy pool
    participant PG as PostgreSQL
    App->>Context: Session factory + trusted tenant UUID
    Context->>Pool: Checkout connection as needed
    Context->>PG: Begin transaction and set local tenant context
    App->>PG: Execute authorized, parameterized SQL
    PG-->>App: RLS-filtered result or rejection
    alt Operation succeeds
        Context->>PG: Commit
    else Operation fails
        Context->>PG: Rollback
    end
    Context->>Pool: Close session and return connection
    Note over Pool,PG: Transaction-local context is cleared
```

The B7 tests call `app.db.tenant_context.tenant_transaction(session_factory, tenant_id)` as the tenant-scoped asynchronous transaction boundary. The intended lifecycle is:

1. Open a short-lived session and transaction.
2. Establish the trusted tenant identifier in the same transaction as the protected queries.
3. Execute parameterized SQL using that session.
4. Commit on success or roll back on failure.
5. Release session and connection resources even when exceptions occur.

The tenant identifier must ultimately originate from a verified principal, not from an arbitrary request header, body parameter, or unverified credential identifier. That application-level integration belongs to the authentication and authorization work following Section B.

The transaction-scoped setting is `sentinelgraph.tenant_id`. A session-wide setting is not acceptable for pooled runtime connections. Do not manually commit and then continue protected queries using a new transaction without re-establishing tenant context.

## 4. Relational data model

All five business tables are located in the `sentinelgraph` schema. `alembic_version` is migration metadata, not tenant business data.

### 4.1 Entity relationship diagram

The ERD contains the five implemented entities and relationships identified by the supplied model metadata and the B7 tests. Column types are rendered as PostgreSQL logical types; formal SQL definitions are governed by migrations.

```mermaid
erDiagram
    TENANTS ||--o{ SERVICE_ACCOUNTS : owns
    TENANTS ||--o{ API_KEYS : owns
    SERVICE_ACCOUNTS ||--o{ API_KEYS : issues
    TENANTS ||--o| TENANT_POLICIES : configures
    TENANTS ||--o{ AUDIT_EVENTS : records

    TENANTS {
        uuid id PK
        varchar name
        varchar status
        timestamptz created_at
    }
    SERVICE_ACCOUNTS {
        uuid id PK
        uuid tenant_id FK
        varchar name
        varchar status
        varchar_array scopes
        timestamptz created_at
    }
    API_KEYS {
        uuid id PK
        uuid tenant_id FK
        uuid service_account_id FK
        varchar public_id UK
        bytea secret_digest
        integer pepper_version
        varchar_array scopes
        timestamptz created_at
        timestamptz expires_at
        timestamptz revoked_at
    }
    TENANT_POLICIES {
        uuid tenant_id PK, FK
        integer requests_per_minute
        integer max_concurrent_requests
        varchar_array allowed_models
        integer version
        timestamptz updated_at
    }
    AUDIT_EVENTS {
        uuid id PK
        uuid tenant_id FK
        varchar actor_id
        varchar event_type
        timestamptz created_at
    }
```

The ERD's service-account-to-key relationship represents the composite tenant-aware foreign key, not merely an independent reference to an account ID. A tenant may have zero or one policy row because `tenant_policies.tenant_id` is its primary key. Tenant onboarding should ensure a suitable policy exists before permitting operations; the relationship alone does not enforce policy existence.

### 4.2 Entity responsibilities and columns

The column inventory is based on B5 model metadata and the submitted current B5 live catalog, which lists 32 columns across the five business tables and migration metadata.

#### `tenants`

The organization-level security boundary and parent record for tenant-owned entities.

| Column | Type | Nullable | Purpose |
| --- | --- | --- | --- |
| `id` | UUID | No | Tenant primary identifier |
| `name` | VARCHAR(255) | No | Tenant display name |
| `status` | VARCHAR(16) | No | Tenant lifecycle status |
| `created_at` | TIMESTAMPTZ | No | Creation timestamp |

#### `service_accounts`

Represents a non-human service identity belonging to one tenant.

| Column | Type | Nullable | Purpose |
| --- | --- | --- | --- |
| `id` | UUID | No | Service-account primary identifier |
| `tenant_id` | UUID | No | Owning tenant |
| `name` | VARCHAR(255) | No | Service-account display name |
| `status` | VARCHAR(16) | No | Account lifecycle status |
| `scopes` | VARCHAR(64)[] | No | Account-level permission declarations |
| `created_at` | TIMESTAMPTZ | No | Creation timestamp |

#### `api_keys`

Stores the public credential identifier, verification digest, credential ownership, permissions and lifecycle metadata. It is not a plaintext credential vault.

| Column | Type | Nullable | Purpose |
| --- | --- | --- | --- |
| `id` | UUID | No | Internal credential primary identifier |
| `tenant_id` | UUID | No | Owning tenant |
| `service_account_id` | UUID | No | Owning service account |
| `public_id` | VARCHAR(64) | No | Public lookup identifier |
| `secret_digest` | BYTEA | No | Binary secret-verification digest |
| `pepper_version` | INTEGER | No | Identifies the HMAC pepper generation |
| `scopes` | VARCHAR(64)[] | No | Key-specific permission declarations |
| `created_at` | TIMESTAMPTZ | No | Issuance timestamp |
| `expires_at` | TIMESTAMPTZ | No | Mandatory expiration timestamp |
| `revoked_at` | TIMESTAMPTZ | Yes | Revocation timestamp, if revoked |

The approved credential design uses opaque keys and HMAC-SHA256 with versioned peppers held outside PostgreSQL. The digest column and pepper-version field provide the storage foundation; secure generation, constant-time verification, expiry enforcement and rotation are later application responsibilities. Neither a digest nor a pepper value should be included in normal API responses or logs.

#### `tenant_policies`

Stores the current per-tenant gateway policy. Its primary key is also a foreign key to the tenant.

| Column | Type | Nullable | Purpose |
| --- | --- | --- | --- |
| `tenant_id` | UUID | No | Tenant identity and policy primary key |
| `requests_per_minute` | INTEGER | No | Request-rate allowance |
| `max_concurrent_requests` | INTEGER | No | Concurrent-request allowance |
| `allowed_models` | VARCHAR(128)[] | No | Model eligibility declarations |
| `version` | INTEGER | No | Policy version |
| `updated_at` | TIMESTAMPTZ | No | Policy modification timestamp |

Policy persistence is not policy enforcement. Distributed rate limiting, distributed leased permits, model eligibility evaluation and reliable policy-version handling must be implemented and tested at the appropriate later stages. The meaning of an empty allow-list must be explicitly defined by the policy evaluator; it must not be assumed to grant access.

#### `audit_events`

Stores a minimal durable record of tenant-associated security and management events.

| Column | Type | Nullable | Purpose |
| --- | --- | --- | --- |
| `id` | UUID | No | Audit-event primary identifier |
| `tenant_id` | UUID | No | Tenant associated with the event |
| `actor_id` | VARCHAR(255) | No | Actor identifier |
| `event_type` | VARCHAR(128) | No | Event classification |
| `created_at` | TIMESTAMPTZ | No | Event timestamp |

`actor_id` is a textual identifier in the supplied metadata, not a declared foreign key to `service_accounts`. The minimal schema does not yet provide a comprehensive audit-event payload, tamper-evident cryptographic log, retention policy or external event delivery.

### 4.3 Keys, integrity constraints and indexes

| Table | Primary key | Relational constraints |
| --- | --- | --- |
| `tenants` | `id` | Parent of all tenant-owned business records |
| `service_accounts` | `id` | `tenant_id` references `tenants.id`; tenant/account pair is uniquely referenceable for composite ownership enforcement |
| `api_keys` | `id` | `tenant_id` references `tenants.id`; `(tenant_id, service_account_id)` references `service_accounts(tenant_id, id)`; public identifier is unique and nonempty |
| `tenant_policies` | `tenant_id` | Foreign key to `tenants.id`; at most one current policy per tenant |
| `audit_events` | `id` | `tenant_id` references `tenants.id` |

The composite API-key relationship is essential: separate foreign keys to an existing tenant and an existing account would not by themselves prove that the account belongs to that tenant. B7 explicitly expects a foreign-key violation (SQLSTATE `23503`) when the management role attempts to create a key with Tenant A's ID and Tenant B's service account.

The B5 metadata includes these explicit indexes:

| Index | Table | Ordered key columns | Intended access pattern |
| --- | --- | --- | --- |
| `ix_api_keys_tenant_service_account` | `api_keys` | `tenant_id, service_account_id` | Tenant-scoped account credential lookup |
| `ix_audit_events_tenant_created_at` | `audit_events` | `tenant_id, created_at` | Tenant-scoped chronological audit queries |

Primary-key and unique constraints also create supporting indexes in PostgreSQL. The current B5 catalog records 10 indexes in total (including migration metadata, PK/unique indexes and the two explicit indexes). Foreign keys use ON DELETE RESTRICT. Observed checks include tenant status `active`/`suspended`; account status `active`/`disabled`; scopes and allowed-model arrays limited to 128 entries without NULL elements; positive policy and pepper versions; request allowance 1–1,000,000; concurrency allowance 1–10,000; an API-key digest exactly 32 bytes; expiry later than creation; revocation NULL or at/after creation; and a nonempty unique public ID. The raw B5 catalog is authoritative for exact constraint names and expressions.

UUID defaults observed in the ORM metadata use a Python-side UUID generator; this is not evidence of a PostgreSQL-side UUID generation default. Creation timestamps in the metadata have server-side `now()` defaults. The policy update timestamp also has an ORM-side update expression, which should not be mistaken for a database trigger that automatically applies to every raw SQL update.

## 5. Transaction management

PostgreSQL transactions provide atomicity and relational consistency. Application operations that modify mutually dependent entities should use one transaction, such that failures leave no partial business state.

- A future onboarding operation should create the tenant, its initial policy and associated audit event atomically.
- A future credential issuance or revocation operation should coordinate the credential mutation and corresponding audit event within an appropriate management transaction.
- Tenant-scoped runtime reads and audit inserts must use the correct transaction context.
- Constraint or permission failures must be rolled back before reusing the session.
- Avoid holding a transaction or pooled connection open during long AI inference calls or other remote network requests.
- Retries must be bounded and appropriate to the operation's idempotency. Do not blindly retry constraint violations, permission errors or transactions with uncertain commit outcomes.
- The current design does not claim serializable isolation, distributed transactions, optimistic concurrency implementation or automatic retry behavior. Explicitly verify transaction isolation and concurrency requirements before relying on them.

## 6. Database security architecture

### 6.1 Tenant isolation

The design uses shared infrastructure with application-enforced tenant context and PostgreSQL RLS as defense in depth.

For runtime operations the B6 policy design matches the relevant tenant column against:

```sql
NULLIF(
    pg_catalog.current_setting('sentinelgraph.tenant_id', true),
    ''
)::uuid
```

The `tenants` table uses `id`; the other four business tables use `tenant_id`. The runtime policy uses both `USING` and `WITH CHECK`: existing rows must be visible to the current tenant, and applicable inserted or modified rows must satisfy the tenant predicate. SQL privileges are evaluated independently; an RLS policy does not grant an operation that the role otherwise lacks permission to perform.

A missing or empty setting produces a null predicate value and no visible tenant rows; a malformed nonempty UUID fails rather than granting access. Tenant context is transaction-local so it is cleared on both commit and rollback. The B6 catalog confirms enabled and forced RLS on all five business tables, owned by `sg_migrator`; `alembic_version` is not tenant-protected.

RLS protects against omitted filters and other defined classes of application mistakes. It is not a security sandbox against arbitrary SQL execution under a compromised runtime identity: a role capable of setting a custom session parameter can choose a different context. Therefore trusted principal derivation, parameterized queries, restricted database credentials and prevention of SQL injection remain mandatory. Administrative and migration privileges are separately trusted boundaries.

### 6.2 Database role separation

| Role | Purpose | Expected boundary |
| --- | --- | --- |
| `sg_admin` | Bootstrap and database administration | Privileged identity; never used by gateway runtime |
| `sg_migrator` | Schema ownership and Alembic migration execution | DDL and controlled migration access; owns protected tables and the B6 lookup function |
| `sg_runtime` | Ordinary gateway database operations | Tenant-scoped permitted reads and audit inserts; no schema ownership, DDL or privileged role escalation |
| `sg_auth` | Pre-authentication lookup of a presented public key ID | Restricted execution of a dedicated lookup function; no direct business-table enumeration |
| `sg_manager` | Authorized cross-tenant management operations | Explicitly permitted identity, credential and policy operations; independent management authorization; no general DDL |

The following matrix documents the B6 intended permissions. B6 live evidence confirms role flags, ownership, 15 RLS policies, displayed table/API-key column grants, the restricted lookup ACL, and nine effective privilege checks. The complete function body and every other per-column grant were not independently inspected.

| Resource | Runtime | Authentication | Management |
| --- | --- | --- | --- |
| Tenants | SELECT within tenant | No direct table access | SELECT, INSERT; UPDATE name/status |
| Service accounts | SELECT within tenant | No direct table access | SELECT, INSERT; UPDATE name/status/scopes |
| API keys | SELECT approved non-secret metadata within tenant | No direct table access | INSERT; SELECT approved metadata; UPDATE revoked_at |
| Tenant policies | SELECT within tenant | No direct table access | SELECT, INSERT; UPDATE policy attributes |
| Audit events | SELECT and INSERT within tenant | No direct table access | SELECT and INSERT |
| Restricted API-key lookup | No EXECUTE | EXECUTE | No EXECUTE |
| Alembic version table | No direct access | No direct access | No direct access |

The runtime and management identities do not have ordinary audit UPDATE, DELETE or TRUNCATE privileges in this design. This provides append-only behavior for those roles, not absolute immutability against a privileged administrator or database owner. The management policy permits controlled cross-tenant access, so management credentials must never be used for public gateway operations.

API-key column grants exclude `secret_digest` for both runtime and management SELECT. A SQLAlchemy ORM query loading the entire API-key entity can therefore be denied. Select only the permitted columns, and use the dedicated authentication interface for digest retrieval.

### 6.3 Bootstrap lookup before tenant context

Initial authentication is a special case: the tenant is unknown until a presented credential has been verified. The B6 design defines `sentinelgraph.lookup_api_key(text)` as a restricted PostgreSQL function callable by `sg_auth`. It queries a single public ID and returns the credential digest, pepper version, key/account scopes, tenant/account status, and lifecycle/ownership metadata required for verification.

The function uses a fixed trusted search path, fully qualified table names, no dynamic SQL and `SECURITY DEFINER` execution under its migration-owner identity. PUBLIC execution and runtime/management execution are revoked in the design. The migration-owner read policy permits the necessary reads despite forced RLS.

The function returns verification material; it does not itself verify the presented secret, authorize a request, handle lifecycle transitions or prevent repeated lookups. Section C and later application work must handle these responsibilities, keeping the authentication connection pool and credentials isolated from the ordinary runtime pool. A future dedicated, narrowly privileged function-owner role may further reduce the security-definer trust boundary.

## 7. Schema migration strategy

Alembic is the authoritative mechanism for creating and changing the business schema. Avoid using ORM `create_all()` as a deployment or schema-upgrade mechanism.

```mermaid
flowchart LR
    BASE["Base / bootstrapped schema"] --> B5["B5: core identity schema"]
    B5 --> B6["B6: RLS, grants and restricted lookup"]
    B6 -.-> FUTURE["Future ordered revisions"]
```

- B5 initial revision: `47555dc3a6c7` — core multi-tenant identity schema, confirmed in migration history.
- B6 security revision: `d85604afac35` (parent `47555dc3a6c7`); current, head and version-table row agree. The final drift check returned no new upgrade operations.
- The observed migration version table is in the application schema.
- B5 uses SQLAlchemy model metadata as the basis for table definitions. Review generated SQL, constraints, defaults, indexes, schema qualification and dependency ordering before applying revisions.
- B6 represents RLS, role grants and security-definer functions explicitly. Autogeneration does not establish correctness of these objects.
- The migrator must connect as the intended migration identity, not the runtime or administrator identity. Schema/search-path behavior must be explicit and safe; the reported B5 drift check succeeded with `PGOPTIONS` setting the `search_path` to `pg_catalog` (confirm exact shell and Compose configuration in repository evidence).
- Test upgrade on an isolated fresh database and on an existing compatible revision. Evaluate any downgrade on disposable data only; dropping RLS or schema objects changes the security boundary and can cause data loss.
- Maintain migration revision lineage in Git. Avoid editing already-applied revisions as a substitute for a corrective migration.

Example local verification from the project root, using the established Compose migrator service:

```powershell
docker compose run --rm migrator current
docker compose run --rm migrator heads
docker compose run --rm migrator history
docker compose run --rm migrator check
```

A clean `alembic check` is useful model/schema drift evidence, but it is not proof of RLS policy, privilege or function integrity. Check those separately.

## 8. Verification and evidence

### 8.1 Section B isolation coverage

The earlier B7 pytest log reports 23/23 in 0.87 s and its hash matches the collector. The fresh retest at `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` after migration to `d85604afac35` reports 23/23 in 0.83 s, exit 0, no failures or skips, with start/end timestamps preserved.

| Security property | B7 acceptance probe |
| --- | --- |
| Cross-tenant read isolation | Tenant A and Tenant B each see only their rows across all five protected tables, including explicitly targeted other-tenant reads |
| Missing tenant context | Reads return no rows across protected tables; audit writes are rejected |
| Unauthorized update | Runtime cannot update another tenant's service account; its original value remains unchanged |
| Cross-tenant insert | Runtime cannot write an audit event for another tenant |
| Valid tenant insert | An authorized own-tenant audit insertion commits and is visible from a subsequent transaction |
| Composite ownership | A management key insertion pairing different tenants' identities fails with SQLSTATE `23503` |
| Transaction rollback | Injected exception rolls back an audit event and clears transaction-local identity |
| Pool reuse | A one-connection pool reuses the same PostgreSQL backend PID across tenant A, tenant B and no-context transactions; no tenant data or setting may leak |
| Runtime privilege boundary | Attempts to disable/relax RLS, set privileged roles or bypass RLS fail with SQLSTATE `42501` |
| Table/role invariants | Catalog checks expect enabled and forced RLS, migration-role ownership and no runtime privileged flags |

The cross-tenant update test demonstrates least-privilege denial because the runtime role lacks UPDATE on service accounts; it is not an isolated proof of an UPDATE RLS policy for a role with UPDATE privileges.

The tests run against an explicitly enabled, isolated Compose environment and use synthetic fixtures seeded by the management identity. Keep test data and destructive environment resets separate from actual business data.

### 8.2 Catalog reconciliation

Run the following read-only SQL using an appropriate authorized database identity to record exact physical schema constraints and index definitions in Section B evidence:

```sql
SELECT current_user, session_user, current_database(), current_schema();

SELECT conrelid::regclass AS table_name,
       conname AS constraint_name,
       contype AS constraint_type,
       pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE connamespace = 'sentinelgraph'::regnamespace
ORDER BY table_name, constraint_name;

SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'sentinelgraph'
ORDER BY tablename, indexname;

SELECT c.relname AS table_name,
       c.relrowsecurity AS rls_enabled,
       c.relforcerowsecurity AS rls_forced,
       pg_get_userbyid(c.relowner) AS owner
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'sentinelgraph' AND c.relkind = 'r'
ORDER BY c.relname;

SELECT tablename, policyname, roles, cmd, qual, with_check
FROM pg_policies
WHERE schemaname = 'sentinelgraph'
ORDER BY tablename, policyname;
```

Reconcile the results with the migration history; inspect table and column grants, function ownership, execution grants and role memberships as additional security evidence.

### 8.3 Evidence and performance expectations

| Measure | Acceptance intent at this stage |
| --- | --- |
| Cross-tenant exposure | Zero successful cross-tenant accesses in the defined isolation tests |
| Unauthorized mutations | Zero successful forbidden operations in defined tests |
| Context leakage | Zero observed leakage in the controlled connection-reuse probes |
| Transaction rollback | No persisted rolled-back audit event in the defined test |
| Connection lifecycle | No checked-out connections remaining after completed B7 fixture teardown |
| Schema drift | No unexpected model/schema changes in a corrected Alembic check |
| Gateway P99 overhead | Phase 1 target of 20 ms; evaluate later under controlled benchmark conditions, not claimed by this document |

These are acceptance targets; B7's observed passes support the scoped isolation, rollback and pooling assertions, and B5/final checks support clean drift. The historical non-integration regression passed 67/67 with 90.84%; the post-fix suite passed 104/104 including lifecycle and endpoint integration, excluding the separately passed B7 suite, with 100% app statement and branch coverage. No gateway overhead result is claimed. Preserve raw outputs, migration revision IDs, source commit SHA, environment configuration without secrets, test pass/fail counts, and benchmark conditions. A 90% coverage requirement and passing lint/test suites are broader Phase 1 quality gates, not substitutes for PostgreSQL integration verification.

## 9. Current implementation versus planned functionality

| Capability | Section B architecture status |
| --- | --- |
| PostgreSQL dependency and Compose integration | Implemented; B1/B2 observed validation passed |
| Asynchronous engine/session factory and bounded pooling | Implemented; 4 engine tests, 3 lifecycle tests and B7 pool probe passed |
| Core five-table relational model | Implemented; B5 live catalog and 10 model tests passed |
| Versioned schema migration | Implemented; current/head `d85604afac35`, clean drift; fresh isolated upgrade verified after bootstrap fix |
| Runtime/management role separation and tenant transaction helper | Implemented; B6 catalog and B7 transaction tests support scoped controls |
| Forced tenant RLS, restricted grants, auth lookup | B6 catalog supports applied controls; B7 runtime bypass probes passed |
| Database isolation tests | 23/23 fresh retest passed with recorded source, head and exit code |
| Complete authenticated request principal and HMAC verification | Planned application integration; not implied by schema or lookup |
| Scope evaluation, expiration, revocation and overlapping rotation workflow | Planned application logic; schema supports foundational fields |
| Restricted management CLI/API and audit coverage | Planned; management database role and minimal audit schema already exist |
| Rate-limit and concurrency enforcement | Planned; tenant policy fields are durable configuration only |
| Usage/token/cost accounting and model pricing | Planned; not present in the five-table model |
| Redis distributed admission and caches | Planned; not Section B PostgreSQL functionality |
| pgvector retrieval and tenant-isolated semantic cache | Planned; no current vector extension/table assumed |
| Kafka event processing and Neo4j/GraphRAG | Planned; not current relational schema |

## 10. Limitations and operational considerations

- The current local Compose architecture does not establish high availability, automated failover, backup retention, point-in-time recovery, disaster recovery or production capacity.
- Authentication and management database interfaces are foundational; independent management authorization and verified runtime tenant context are required before exposing those workflows.
- Logical tenant isolation shares database resources. No per-tenant physical isolation, storage quota or resource fairness guarantee is established.
- RLS and least-privilege checks do not prove immunity to all application vulnerabilities, privileged-role misuse or database compromise.
- Full immutable PostgreSQL image digest, final CI and formal approval remain unconfirmed. B5/B6 catalog results and B7 fresh retest are recorded; full source-level grant/function inspection remains outstanding.
- The audit schema is minimal. Retention, partitioning, tamper evidence, monitoring and external audit ingestion remain future operational concerns.
- Database throughput, pool saturation, query plans, lock contention, migration duration and failure recovery have not been newly benchmarked for this document.
- Network encryption, production secrets management, backup restoration drills, resource limits and database observability must be evaluated before production use.
- Policy versions, timestamps and credential lifecycle fields provide persistence but do not establish concurrency-safe policy updates or complete lifecycle enforcement by themselves.

## 11. Source of truth and related documentation

Repository sources to consult when changing this architecture:

- `app/db/engine.py` — asynchronous engine and session-factory implementation.
- `app/db/tenant_context.py` — transaction-scoped tenant context.
- `app/core/config.py` — validated database settings.
- `alembic/env.py` and `alembic/versions/` — migration environment and ordered schema/security definitions.
- `docker-compose.yml`, `docker-compose.b7.yml`, and `Dockerfile.b7` — local orchestration and isolated integration verification.
- `test_database_isolation.py` — B7 integration acceptance probes.
- `docs/verification/phase-1/section-b/evidence/` — raw verification artifacts, including `B7-isolation-tests.txt`, `B5-migrations-schema.txt`, and `B6-rls-role-verification.txt`.

Related documents:

- [System architecture](architecture.md)
- [Architecture diagram](architecture-diagram.md)
- [Development setup](../development/setup.md)
- [Database dependency selection](../development/database-dependencies.md)
- [Threat model](../security/threat-model.md)
- [Credential management](../security/credential-management.md)
- [API contract](../api/api-contract.md)
- [Business KPIs](../kpis.md)

Update this document whenever a migration changes an entity, relationship, index, privilege or security policy; an engine/session change alters lifecycle assumptions; or a previously planned capability becomes implemented. Keep claims synchronized with version-controlled source and reproducible evidence.

## 12. Architectural conclusion

Section B establishes PostgreSQL as the durable, transactional identity and policy foundation of SentinelGraph. Its async data-access layer, relational ownership constraints, role separation and tenant-isolation mechanisms support subsequent gateway authentication and security work without conflating application features with database capabilities.

Proceeding to later sections should preserve these invariants and use the database interfaces deliberately. Section B completion alone is not Phase 1 release approval; the remaining security integrations, evidence, business KPIs and controlled performance acceptance gates must still be satisfied.

## 13. Bootstrap reproducibility

PostgreSQL initializes the administrator; `docker/postgres/init/01-bootstrap.sh` provisions all four restricted login roles with distinct passwords and no superuser, role creation, database creation, replication or bypass-RLS privileges, and creates the application schema owned by the migrator. B5/B6 then apply tables, constraints, grants, RLS and the lookup. The earlier script created only migrator and runtime roles; a fresh upgrade failed on missing `sg_auth`, with `sg_manager` also absent. The correction was verified on a new project-owned volume, not by manually patching the failed database or modifying already applied migrations. Initialization scripts do not rerun on existing volumes. See [Database Operations](../development/database-operations.md) and [fresh retest evidence](../verification/phase-1/section-b/evidence/B5-B7-fresh-validation-retest.txt).
