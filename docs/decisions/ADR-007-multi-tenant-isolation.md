# ADR-007: Shared PostgreSQL Infrastructure with Logical Tenant Isolation

## 1. Status

- **Status:** Accepted
- **Decision approval date:** 2026-12-08 (Phase 1 architecture approval)
- **Record prepared:** 2026-12-24
- **Decision area:** Multi-tenancy, authorization and database security
- **Implementation:** Section B database foundation; database controls verified in defined tests; application authorization, CI and final owner acceptance remain subsequent work
- **Related decision:** ADR-006 — PostgreSQL persistence

## 2. Context

SentinelGraph must serve multiple organizations using a scalable gateway architecture without allowing one tenant to access another's identity, credentials, policies or audit records.

The design must balance strong isolation with operational simplicity, efficient shared connection management, maintainable schema evolution and future expansion to distributed traffic control and AI workloads. Tenant identity is unknown during initial credential lookup, so authentication needs a restricted path before tenant-scoped runtime access.

## 3. Decision

Adopt one shared PostgreSQL database and business schema, with logically tenant-owned rows and defense-in-depth enforcement:

1. Explicit tenant ownership and relational constraints, including a composite key-to-account ownership relationship.
2. Application authentication and authorization deriving tenant context from a verified principal; the application layer remains the primary authorization control.
3. PostgreSQL RLS enabled and forced on protected business tables.
4. Transaction-local tenant context, scoped to the same transaction as protected operations.
5. Separate least-privilege runtime and migration roles with distinct credentials; separate restricted authentication and management identities, plus a privileged bootstrap/admin identity.
6. Fail-closed handling of absent/invalid tenant context and prohibited operations.
7. Integration testing against the real PostgreSQL database, including reuse of a pooled connection across tenants.

The database foundation is not equivalent to end-to-end application isolation. The latter must be completed and verified in subsequent tasks.

## 4. Alternatives considered

| Alternative | Advantages | Why not selected at the current stage |
| --- | --- | --- |
| Dedicated database per tenant | Stronger operational separation, independent restore and tuning | Database provisioning, connection pools, migrations, monitoring and credential management scale with tenants; not justified by current requirements |
| Separate schema per tenant | Namespace separation within a shared server/database | Per-schema migration/version management, dynamic namespace resolution and operational complexity; shared server contention remains |
| Shared tables with application-only filters | Simplest data model, portable SQL | A missed tenant predicate or application logic error has no independent row-level enforcement |
| Shared tables with RLS only | Centralized relational row access policy | Does not establish a verified principal, enforce business scopes or prevent arbitrary SQL from setting another context under the runtime identity |
| Shared database with complementary application authorization and RLS | Shared operations with independent row-level guardrails | Selected; requires disciplined context, grants and integration testing |
| Hybrid dedicated databases for selected customers | Accommodates regulatory or specialized isolation needs | Future option if verified compliance, noisy-neighbor or contractual requirements justify added cost |

These are architectural trade-offs, not quantified commercial or performance results. Dedicated databases can still share infrastructure depending on deployment; none of the options eliminates the need for application authorization.

## 5. Rationale

- **Operational efficiency:** One schema revision history, centrally managed infrastructure and shared pools avoid per-tenant provisioning overhead at the current project scale.
- **Independent defenses:** An omitted WHERE predicate is constrained by RLS when trusted context is correct. Relational constraints prevent inconsistent cross-tenant ownership.
- **Pool safety:** Transaction-local state is bounded by commit/rollback rather than the lifetime of a pooled connection.
- **Least privilege:** The gateway has no ordinary schema ownership or migration privileges. Sensitive authentication material is restricted to its verification path.
- **Practical authentication:** A narrowly scoped lookup by public API-key ID allows pre-authentication verification material retrieval without granting unrestricted table access.
- **Evidence-driven assurance:** Real PostgreSQL tests can distinguish row visibility, permissions, composite constraints, rollback and connection reuse rather than relying solely on mocked behavior.
- **Extensibility:** Tenant identity can be propagated into future cache keys, event schemas and graph/vector storage, although each requires separate isolation controls.

## 6. Positive consequences

- Tenant records coexist without per-tenant database or schema creation.
- The data layer can independently reject or filter unauthorized operations when the runtime context and role are correct.
- Ownership consistency is enforced relationally, not just through Python validation.
- Migration privileges are separated from the public request execution path.
- Transaction-local context reduces pooled-connection leakage risk.
- Explicit role and policy invariants can be continuously tested and reviewed.
- A consistent tenant identifier provides a foundation for future policy and usage accounting.

## 7. Negative consequences and trade-offs

- Shared CPU, memory, I/O and storage create potential noisy-neighbor effects; physical isolation is not provided.
- Context is only as trustworthy as the authentication and authorization path. Arbitrary SQL execution under a role able to set the custom parameter can undermine tenant binding.
- RLS must be correctly enabled, forced, reviewed and applied to every relevant new table. It cannot replace table/column grants.
- Management and migration roles deliberately carry broader trust; their credentials and authorization require separate operational controls.
- SECURITY DEFINER functions introduce a sensitive privilege boundary requiring fixed search path, restricted execution and narrow result sets.
- Per-tenant backup/restore or legal segregation is more complex in a shared relational store.
- Errors, uniqueness constraints and execution timing may create indirect side channels; B7 is not a complete security assessment.
- PostgreSQL-specific security mechanisms reduce portability.
- Future distributed systems and semantic caches need independent tenant isolation; RLS does not extend beyond PostgreSQL.

Revisit this decision if contractual isolation requirements, regulated data residency, measured noisy-neighbor impact, independently managed restore requirements or operational scale make the shared model insufficient.

## 8. Validation

The approved B6 design defines runtime tenant policies, forced RLS, migration-owner read access, controlled management access, restricted grants and the authentication lookup. The B7 source defines positive and negative PostgreSQL probes.

| Required evidence | Acceptance expectation |
| --- | --- |
| RLS catalog | Five protected tables enabled and forced; migration-role ownership |
| Runtime privileges | No privileged attributes or unauthorized DDL/role switching |
| Tenant A/B reads | Only matching tenant rows across protected tables |
| Unauthorized writes | Denied, with no unauthorized persisted changes |
| Composite ownership | Mismatched tenant and service account rejected |
| Missing context | No protected reads; protected insert denied |
| One-connection pool | Same backend reused; no stale tenant context on commit or rollback |
| Application authorization | Verified principal and policy/scope enforcement; subsequent tasks |
| Regression and security KPIs | Zero unauthorized successful actions and zero cross-tenant exposures in defined tests, backed by actual results |

The observed B6 catalog records five enabled/forced RLS tables, fifteen policies, expected restricted role flags and nine effective privilege checks. A fresh deployment initially failed on missing bootstrap roles; the corrected bootstrap provisions all four restricted login roles before migration. Fresh retest at `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`, head `d85604afac35`, collected and passed 23/23 B7 cases in 0.83 s with exit 0. The post-fix local regression passed 104/104, with 100% measured app coverage. These results establish defined database behavior, not end-to-end application authorization or a broad production security guarantee. See the acceptance record for scope and pending CI/owner approval.

## 9. Related documents

- [ADR-006 — PostgreSQL persistence](ADR-006-postgresql-persistence.md)
- [Tenant Isolation — implementation and trust boundaries](../security/tenant-isolation.md)
- [Threat Model](../security/threat-model.md)
- [Credential Management](../security/credential-management.md)
- [Database Architecture](../architecture/database-architecture.md)
- [Database Operations](../development/database-operations.md)
- [Section B Verification](../verification/phase-1/section-b/verification.md)
