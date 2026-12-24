# Tenant Isolation

| Attribute | Value |
| --- | --- |
| Project | SentinelGraph — Distributed AI Gateway & Security Intelligence |
| Scope | Phase 1, Section B (database isolation foundation) |
| Branch | `feature/tenant-persistence` |
| Last updated | 2026-12-24 |
| Architecture decision | [ADR-007](../decisions/ADR-007-multi-tenant-isolation.md) |
| Implementation status | Database controls verified within submitted B6/B7 scope; conditional acceptance and application-level enforcement pending |

## 1. Security objective

A tenant is the organization-level ownership and security boundary. A service account belongs to one tenant; an API key belongs to a service account and the same tenant. Tenant A must not be able to discover, read or modify Tenant B's protected resources through ordinary gateway operations.

SentinelGraph uses shared physical infrastructure with logical tenant isolation and database-level enforcement. PostgreSQL row-level security (RLS) is defense in depth, not a replacement for authenticated application authorization. The application enforcement path must be completed and verified in the relevant subsequent tasks.

The evidence collector recorded source `05ebc55e7d69cc74c021b601c634e92bf97536a5` and applied head `d85604afac35`. B6 reports all five business tables with enabled and forced RLS, migration ownership, three policies per table, and nine expected effective privilege results. The B7 pytest output records 23/23 passed. The fresh retest records source `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`, applied head `d85604afac35`, 18:54:04–18:54:27 IST and exit 0, with 23/23 tests in 0.83 s. Full application authorization is not yet verified.

## 2. Multi-tenancy model

One PostgreSQL database (`sentinelgraph`) and business schema (`sentinelgraph`) contain multiple tenants' records. Tenant ownership is represented by UUIDs, not by separate databases or schemas.

```mermaid
flowchart TD
    subgraph Shared["Shared PostgreSQL database"]
        RLS["Role permissions and RLS"]
        subgraph Rows["Shared tables — logically separate rows"]
            A["Tenant A records"]
            B["Tenant B records"]
        end
        RLS --> A
        RLS --> B
    end
    APP["Gateway"] --> CTX["Trusted principal and tenant context"]
    CTX --> RLS
    MGMT["Separately authorized management"] --> RLS
```

The diagram presents the intended end-to-end architecture. Trusted principal derivation and management workflow integration are subsequent application work; the B7 test harness supplies synthetic trusted tenant UUIDs directly.

| Protected table | Tenant predicate column | Relationship |
| --- | --- | --- |
| `tenants` | `id` | Root tenant identity |
| `service_accounts` | `tenant_id` | Tenant-owned service identity |
| `api_keys` | `tenant_id` | Credential belongs to the tenant and its service account |
| `tenant_policies` | `tenant_id` | At most one policy per tenant |
| `audit_events` | `tenant_id` | Tenant-associated audit records |

A composite foreign key from `api_keys(tenant_id, service_account_id)` to `service_accounts(tenant_id, id)` enforces consistent ownership. An independently valid tenant ID and account ID must not be enough to create a cross-tenant key. B7 exercises this using the management identity, which has insertion permission, so the ownership constraint is the control under test.

Full schema details are in [Database Architecture](../architecture/database-architecture.md).

## 3. Defense-in-depth enforcement

| Layer | Responsibility | Section B status |
| --- | --- | --- |
| Authentication | Verify presented credentials; derive an authoritative principal | Storage and restricted lookup foundation; full application verification pending |
| Application authorization | Check principal, tenant ownership, scopes, lifecycle and policy; deny by default | Must be completed in subsequent tasks |
| Transaction boundary | Bind the trusted tenant ID to the transaction performing protected queries | Tenant transaction helper exercised in passing B7 probes |
| Relational constraints | Validate identity references and tenant-consistent ownership | B5 catalog and B7 composite FK case passed |
| Database privileges | Restrict operations and sensitive columns by role | B6 observed grants/privilege checks and B7 denials |
| PostgreSQL RLS | Filter visible rows and constrain permitted new rows | B6 observed 5/5 enabled and forced; B7 probes passed |

The intended request flow after integration is:

1. Parse and validate the presented API credential without trusting a client-supplied tenant identifier.
2. Retrieve only required verification material through the restricted authentication lookup under `sg_auth`.
3. Verify the secret using the approved HMAC design and evaluate credential expiry, revocation, tenant/account status and applicable permissions.
4. Build a trusted immutable principal carrying the authenticated tenant ID. Authorize the operation at the application layer.
5. Open a tenant-scoped transaction under `sg_runtime`, establish the tenant context within that transaction, and execute parameterized queries containing explicit tenant predicates where appropriate.
6. Commit or roll back; release the connection. Return a non-sensitive response and record appropriate audit information.

If any required authentication, authorization, context or database dependency fails, protected processing must fail closed. Never fall back to a privileged role or an unscoped query. Do not treat empty RLS results by themselves as authentication success. Authenticated requests for inaccessible resources should use a consistent response strategy that avoids revealing another tenant's resource existence.

## 4. PostgreSQL row-level security

### 4.1 Policy boundary

The B6 live catalog confirms enabled and forced RLS on all five business tables, owned by `sg_migrator`. The runtime policy is `tenant_runtime_isolation` and compares the row's tenant column to:

```sql
NULLIF(
    pg_catalog.current_setting('sentinelgraph.tenant_id', true),
    ''
)::uuid
```

For example, the service-account policy is logically equivalent to:

```sql
CREATE POLICY tenant_runtime_isolation
ON sentinelgraph.service_accounts
FOR ALL TO sg_runtime
USING (
    tenant_id = NULLIF(
        pg_catalog.current_setting('sentinelgraph.tenant_id', true), ''
    )::uuid
)
WITH CHECK (
    tenant_id = NULLIF(
        pg_catalog.current_setting('sentinelgraph.tenant_id', true), ''
    )::uuid
);
```

This is explanatory SQL, not a command to replace the existing migration.

- `USING` restricts the visibility of existing rows and eligibility for permitted mutations.
- `WITH CHECK` constrains the resulting row for applicable INSERT/UPDATE operations.
- A policy does not grant permissions. Table/column grants must independently authorize the operation.
- `FORCE ROW LEVEL SECURITY` subjects table owners to applicable policies during ordinary queries; privileged superusers or roles with BYPASSRLS remain outside the ordinary runtime isolation boundary.

The B6 design also defines `controlled_management_access` for `sg_manager` and `migration_owner_read_access` for `sg_migrator`. These deliberately broader policies support controlled administration and the narrowly exposed authentication lookup. They must never be inherited by the gateway runtime identity.

### 4.2 Missing or invalid context

| Context or operation | Expected runtime behavior |
| --- | --- |
| Valid Tenant A context; read Tenant A | Authorized rows visible, subject to grants |
| Valid Tenant A context; read Tenant B | No matching visible rows |
| Missing context | Protected reads return zero rows |
| Empty context after pooled transaction | Protected reads return zero rows |
| Missing/other-tenant context; audit insert | Rejected by RLS, expected SQLSTATE 42501 |
| Nonempty malformed UUID | Cast error rather than unrestricted access |
| Runtime service-account update | Rejected by absent UPDATE privilege, regardless of tenant |

Null comparisons do not become an unrestricted wildcard. The application should validate a UUID before executing protected SQL and treat invalid/missing identity as a security failure, not merely an empty business result.

## 5. Transaction-local tenant context and pool isolation

The runtime helper is `app.db.tenant_context.tenant_transaction`. A request must use the same session and transaction to set context and access protected data. Conceptually the setting is transaction-local, equivalent to parameterized `set_config('sentinelgraph.tenant_id', :tenant_id, true)`. The final boolean means local to the current transaction.

```mermaid
sequenceDiagram
    participant A as Tenant A operation
    participant P as One pooled connection
    participant DB as PostgreSQL
    participant B as Tenant B operation
    A->>P: Checkout and begin
    P->>DB: Set transaction-local tenant A
    A->>DB: Tenant-scoped SQL
    DB-->>A: Authorized A rows
    A->>P: Commit or rollback and release
    Note over P,DB: Tenant context cleared
    B->>P: Reuse connection and begin
    P->>DB: Set transaction-local tenant B
    B->>DB: Tenant-scoped SQL
    DB-->>B: Authorized B rows
    B->>P: End transaction and release
```

Example usage, assuming the UUID originates from a verified principal:

```python
from sqlalchemy import text
from app.db.tenant_context import tenant_transaction

async with tenant_transaction(db.session_factory, principal.tenant_id) as session:
    rows = await session.execute(
        text(
            "SELECT id, name FROM sentinelgraph.service_accounts "
            "WHERE tenant_id = :tenant_id"
        ),
        {"tenant_id": principal.tenant_id},
    )
    accounts = rows.all()
```

This is an integration pattern, not an assertion that the principal object or route already exists.

Lifecycle invariants:

- Share the engine and session factory within the application process, not an active session between concurrent tasks.
- Never use session-global tenant settings on pooled runtime connections.
- Do not commit manually inside the context and continue protected work without establishing the context in a new transaction.
- Roll back on exceptions and release connections in all outcomes.
- Keep transactions short; do not hold a checked-out connection through slow upstream AI operations.
- A failure to set the tenant context must abort protected work.

B7 configures `DATABASE_POOL_SIZE=1` and `DATABASE_MAX_OVERFLOW=0`. It checks `pg_backend_pid()` to prove the same backend was actually reused and verifies that the context is absent or empty after commit and rollback. This is stronger than merely testing sequential requests that might use different connections.

## 6. Roles and trust boundaries

| Role | Purpose | Expected access |
| --- | --- | --- |
| `sg_runtime` | Ordinary gateway operations | Tenant-filtered SELECT; approved API-key metadata columns; audit SELECT/INSERT |
| `sg_auth` | Initial credential lookup | EXECUTE on restricted lookup function; no direct business-table enumeration |
| `sg_manager` | Controlled cross-tenant management | Explicit identity/policy inserts and limited updates; key issuance/revocation; append audit events; no digest SELECT |
| `sg_migrator` | Schema migration and ownership | DDL and migration metadata; controlled read policy; function owner |
| `sg_admin` | Bootstrap and elevated database administration | Privileged operations; never application credentials |

The runtime identity must not own protected tables, have superuser/BYPASSRLS, create databases or roles, replicate, or inherit/set a privileged identity. The B7 test source checks role flags, table ownership and forced RLS on all five business tables. It also probes denial of ALTER TABLE DISABLE/NO FORCE ROW LEVEL SECURITY and SET ROLE to migration, admin and management roles.

Database policies and separate credentials are distinct defenses. API containers must receive only credentials needed for their designated execution path; do not mount an entire privileged environment file into the public gateway. Future authentication and management pools must be separate from the runtime pool. Network and secret boundaries must be preserved in production.

Audit events are append-only for ordinary runtime/management operations under the expected B6 grants. This is not absolute immutability against privileged owners or administrators.

### 6.1 Pre-authentication identity lookup

Tenant context is not known before authentication. The B6 design addresses this using `sentinelgraph.lookup_api_key(text)`, a restricted, fixed-SQL, SECURITY DEFINER function callable by `sg_auth`. It uses a single public identifier, returns explicit verification columns, qualifies source tables, and fixes the search path to trusted schemas.

It must return no more than the intended matching credential, not expose an unrestricted table interface. The application still needs to verify the HMAC digest, enforce lifecycle and scopes, limit abusive queries, and avoid logging sensitive return columns. A dedicated least-privilege function owner is a possible future hardening improvement; currently the design uses the migration owner.

## 7. Threats, assumptions and limitations

| Threat or failure | Control | Residual risk / required work |
| --- | --- | --- |
| Missing application tenant filter | RLS runtime policy | Correct trusted context is still required |
| User-controlled tenant ID | Verified principal and explicit authorization | Application path not yet validated end to end |
| Cross-tenant credential assignment | Composite foreign key | Must test management operation and constraint after migration |
| Pooled context leakage | Transaction-local setting, rollback and close | Re-test after pooling/driver changes and under concurrency |
| Over-privileged runtime role | Role separation, grants, owner/role checks | Reconcile actual catalog and protect privileged credentials |
| SQL injection/arbitrary runtime SQL | Parameterization, input validation, least privilege | An attacker executing arbitrary SQL as runtime may set a different tenant context; RLS with a custom setting is not a SQL-injection sandbox |
| Compromised management/migration/admin role | Separate authorization, restricted deployment and credential access | These roles are trusted across tenant boundaries; RLS does not neutralize their privileges |
| Credential digest exposure | Column grants and restricted auth interface | Authentication path holds verification material; protect logs and secret configuration |
| Shared-resource contention | Bounded pools and later per-tenant admission controls | No physical isolation or noisy-neighbor guarantee yet |
| Timing/existence side channels and errors | Consistent application responses and careful query design | B7 does not establish resistance to all side channels |

Ordinary users must not have direct database credentials. Application identity is assumed to be trustworthy only after authentication. Migration and management identities are operational trust boundaries. Tenant ownership must be propagated to future tables, caches, events and retrieval stores; PostgreSQL RLS does not protect Redis, Kafka, Neo4j or upstream providers.

## 8. Verification: B7 integration suite

Source: `tests/integration/test_database_isolation.py`. Run against the isolated B7 Compose project only, following [Database Operations](../development/database-operations.md).

| Test/probe | Expected result (observed suite passed) |
| --- | --- |
| `test_tenant_a_and_b_read_isolation` | Both tenants see their own rows only, across all five protected tables |
| `test_missing_context_denies_reads` | No rows across each protected table |
| `test_runtime_cannot_update_other_tenant` | 42501; Tenant B's account unchanged |
| `test_cross_tenant_audit_insert_rejected` | 42501; no cross-tenant event persisted |
| `test_missing_context_denies_write` | 42501 |
| `test_own_tenant_audit_insert_succeeds` | Event visible after commit |
| `test_mismatched_key_ownership_rejected` | 23503 composite foreign-key violation |
| `test_pool_reuse_and_rollback_clear_context` | Same backend PID; no stale context; rolled-back event absent; zero checked-out connections |
| `test_runtime_cannot_disable_or_bypass_rls` | Privileged DDL and role-switch probes denied |
| `test_row_security_off_does_not_bypass_rls` | Protected read fails with 42501 |
| `test_runtime_role_and_all_table_security_flags` | Expected runtime flags, protected-table ownership, enabled and forced RLS |

The cross-tenant service-account UPDATE denial establishes least privilege, not a standalone test of RLS UPDATE behavior for an update-authorized role. B7 specifically validates the runtime database boundary; complete application HTTP authorization, credential lifecycle, auth-function abuse resistance and future stores require additional tests.

**Observed results:** Earlier B7 collected and passed 23 tests in 0.87 s; fresh post-bootstrap-fix retest collected and passed 23 in 0.83 s, no failures or skips reported. The defined read isolation, missing-context, forbidden mutation, positive own-tenant insert, composite ownership, rollback/pool reuse and RLS bypass cases passed. B6 confirmed five protected tables, 15 policies and nine expected effective privilege checks. The restricted lookup is SECURITY DEFINER, migration-owned, with fixed `pg_catalog, pg_temp` search path and auth-only execution among ordinary service roles; full function definition and end-to-end authentication behavior remain separately unverified. The original B7 log hash matches the collector; its provenance was incomplete, but the fresh retest records source revision, applied head, timestamp and exit code. These results do not establish end-to-end HTTP isolation or immunity to arbitrary SQL under a compromised runtime role.

Evidence: [Section B verification record](../verification/phase-1/section-b/verification.md), [B7 execution](../verification/phase-1/section-b/evidence/B7-isolation-tests.txt), [B6 role verification](../verification/phase-1/section-b/evidence/B6-rls-role-verification.txt), and [fresh verification](../verification/phase-1/section-b/evidence/B5-B7-fresh-validation-retest.txt).

## 9. Security acceptance and ongoing maintenance

- Preserve the five protected-table policies, role permissions and composite ownership invariant.
- Add equivalent ownership and isolation tests for every new tenant-owned entity.
- Re-run B7 after changes to migrations, roles, context handling or engine/session configuration.
- Record actual results, source SHA, applied migration revision and environment. Require zero unauthorized successes or tenant exposure in the defined tests.
- Complete and verify application-level enforcement before making end-to-end isolation claims.
- Review [Threat Model](threat-model.md), [Credential Management](credential-management.md), and [Database Architecture](../architecture/database-architecture.md) whenever a security boundary changes.

## 10. Architectural conclusion

The selected design addresses accidental cross-tenant data access using complementary controls: trusted application authorization, explicit transaction context, relational constraints, least-privilege roles and RLS. Section B delivers the database foundation; it must not be presented as a complete proof of gateway security until the application integration and recorded acceptance evidence establish that claim.
