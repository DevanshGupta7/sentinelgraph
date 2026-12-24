# SentinelGraph — Phase 1 Threat Model

**Revision:** 1.1 Section B evidence update · **Original date:** 2026-12-09 · **Updated:** 2026-12-24 · **Status:** Database controls verified in defined tests; later application requirements remain prospective.

## 1. Scope and authority

Architecture v1.0 and the applicable architecture decisions govern identity, credentials, authorization, admission and provider adapters; ADR-006 and ADR-007 cover the implemented database foundation. This document operationalizes the previously approved direction: PostgreSQL tenant/service-account/key hierarchy, opaque HMAC-verified credentials, tenant policy and scopes, RLS defense in depth, local admission and a deterministic mock adapter. ADR-006 and ADR-007 document the persistence and isolation decisions. Later application-layer requirements require separate ADR/protocol reconciliation and approval. New wire names, limits and operational choices are proposals, not previously approved decisions.

Phase 0 is an unauthenticated synthetic application, not a security boundary. Section B introduces the database isolation foundation; authenticated request enforcement remains subsequent work. Phase 1 targets a bounded, non-streaming inference gateway with local admission. Redis distributed controls, distributed token accounting, Kafka, semantic cache, ML and GraphRAG remain subsequent capabilities. No production readiness or security efficacy is claimed.

## 2. Assets and actors

| Asset | Security objective |
|---|---|
| Tenant records, accounts, policies | Integrity and tenant confidentiality |
| API credentials and HMAC verification keys | Confidentiality, revocation and authenticity |
| Provider credentials and routing settings | Operator-only control and restricted egress |
| Prompts, responses and usage | Tenant confidentiality, integrity, bounded expenditure |
| Database and audit events | Integrity, availability, least privilege |
| Worker capacity and budgets | Bounded consumption and fair admission |

Actors: authorized tenant service accounts, tenant administrators (management mechanism not yet assumed), deployment operators, unauthenticated callers, compromised credentials, malicious tenants and faulty or malicious upstreams. A compromised host or database superuser is a residual privileged threat, not solved by application checks alone.

## 3. Trust boundaries and data flow

```mermaid
flowchart LR
    C[Untrusted client] -->|TLS at deployment boundary| E[Ingress and bounded request parsing]
    E --> A[Credential verification]
    A --> P[Scope and tenant policy]
    P --> L[Local admission]
    L --> M[Controlled adapter / deterministic mock]
    M --> U[Configured upstream - untrusted response]
    A --> D[(PostgreSQL)]
    P --> D
    S[Operator-controlled secret store] --> A
    S --> M
    A --> T[Redacted audit telemetry]
    P --> T
    L --> T
    M --> T
```

| Boundary | Trust rule |
|---|---|
| Client to ingress | All headers, IDs, bodies, IP claims and model names are untrusted; accept forwarded identity only from configured trusted proxies |
| Gateway to PostgreSQL | Database is authoritative for identity and policy, not a license to bypass authorization; restricted role, parameterized queries, transaction-scoped tenant context |
| Gateway to secret store | Only authorized runtime identity obtains required secrets; never return them to callers |
| Gateway to provider | Configured destinations only; provider output is untrusted data, not executable instructions |
| Gateway to logs | Structured, sanitized metadata; restricted access and bounded volume |
| Operator to management | Separate privileged control plane; no public management endpoint implied by this document |

## 4. Risk assessment

Qualitative likelihood (L/M/H) and impact (L/M/H) reflect design-stage judgment, not incident frequencies. Any H-impact authentication, isolation or uncontrolled expenditure failure blocks release. STRIDE categories are spoofing (S), tampering (T), repudiation (R), disclosure (I), denial of service (D), elevation (E).

| ID | Threat / boundary | STRIDE | L/I | Required mitigation | Test IDs |
|---|---|---|---|---|---|
| TM-01 | Missing, forged, expired or revoked key | S/E | H/H | Strict parsing, HMAC verification, active hierarchy, generic denial | ST-01,02 |
| TM-02 | Stolen credential replay | S/I | H/H | TLS, least scopes, expiry, revocation, rotation; bearer replay remains possible until invalidation | ST-02,03 |
| TM-03 | Cross-tenant object access or forged tenant header | E/I/T | H/H | Server-derived tenant, scoped queries, RLS, deny-by-default | ST-04,05 |
| TM-04 | Unauthorized operation or property mutation | E/T | M/H | Scope and policy checks, explicit schemas, no caller-owned privileged fields | ST-04,06 |
| TM-05 | Oversized, malformed or deeply nested input | D/T | H/H | Actual byte limits before parsing, strict schema, bounded nesting/tokens, sanitized errors | ST-06,07 |
| TM-06 | Request floods, expensive operations, concurrent races | D | H/H | Bounded ingress, local atomic admission, in-flight caps, deadlines, cleanup | ST-07,08 |
| TM-07 | Quota bypass across workers or retries | D/T | H/H | Explicit local-only guarantee; no distributed budget claim; no billable upstream without approved enforceable spending policy | ST-08,09 |
| TM-08 | SSRF via URLs, redirects, DNS or model routing | E/I | M/H | Server-owned destinations, no arbitrary URLs, deny redirects, egress controls | ST-10 |
| TM-09 | Credentials, prompts or internal details in logs/errors | I | H/H | Allowlisted metadata, redact before logging, bounded event fields, generic errors | ST-11 |
| TM-10 | Database, key store or admission failure | D/E | M/H | Fail closed; no upstream work on unverifiable policy; bounded retries | ST-12 |
| TM-11 | Malformed, slow or oversized upstream response | T/D/I | M/H | Response validation, time and size limits, no raw upstream error forwarding | ST-13 |
| TM-12 | Forged audit events, log injection or audit loss | R/T | M/H | Server-generated correlation ID, structured encoding, restricted storage, bounded audit failure handling | ST-11,14 |
| TM-13 | Legacy unauthenticated synthetic routes bypass admission | E/D | H/H | Disable or restrict legacy routes in Phase 1 secured profile; public health minimal | ST-15 |
| TM-14 | Stale tenant context or privileged DB bypass | E/I | M/H | Transaction-scoped context, rollback cleanup, non-owner/NOBYPASSRLS runtime role, pool reuse tests | ST-05 |

## 5. Security invariants

1. No inference dispatch without verified active credential, service account and tenant, allowed scope, tenant policy and successful admission.
2. Tenant identity comes from authoritative authentication, never a client-supplied tenant ID. Object lookup and mutation include tenant ownership; RLS supplements, never replaces, application authorization.
3. Set tenant context inside the transaction; missing context denies tenant data. Bootstrap credential lookup uses a narrowly privileged path that returns only verification metadata. Verify RLS behavior with the actual runtime role, including connection reuse and rollback; table owners ordinarily bypass RLS unless it is forced; superusers and BYPASSRLS roles bypass it. Migration and administration identities are trusted boundaries.
4. Local rate/concurrency operations are atomic within their documented scope. Multi-worker or multi-replica tests must expose scope limitations; deployment must not imply a shared limit. Release profile uses a single admission authority until distributed enforcement exists.
5. Release local permits on success, failure, timeout and cancellation; bound queued work. Do not release capacity while uncancelled underlying work still consumes it.
6. Reject unsupported input and route/model combinations. Never accept caller provider URLs, credentials, arbitrary headers, redirects or tools. Mock adapter performs no network access. A future network adapter must enforce destination allowlists and deny private, loopback, link-local and metadata targets unless a specific trusted service is explicitly configured; validate resolved destinations and prevent DNS rebinding via connection/egress controls.
7. No credentials, HMAC digests, prompts, responses, database URLs or stack traces in client errors or routine logs. Replace Phase 0 raw query logging in the secured profile before release.
8. Critical failures deny dispatch; no silent fallback to permissive policy, stale credentials or unlimited admission.

## 6. Failure policy

| Condition | Proposed response | Security behavior |
|---|---|---|
| Invalid credentials | 401 | Generic failure; no provider dispatch |
| Valid identity, prohibited operation | 403 | No provider dispatch |
| Local admission denied | 429 | No dispatch; Retry-After when known |
| PostgreSQL / verifier key / critical policy unavailable | 503 | Fail closed, bounded timeout |
| Admission subsystem unavailable | 503 | Never bypass admission |
| Upstream bad response / timeout | 502 / 504 | Sanitize, release resources safely, no automatic replay of billable work |
| Audit sink failure | 503 for credential mutations if mandatory audit cannot persist; bounded alert/degraded behavior for noncritical telemetry | No unbounded buffer; never leak sensitive payloads; define durable audit transaction before implementation |

Health is liveness only, not proof of readiness. Readiness semantics must be separately specified if introduced. No external paid provider by default. Critical audit handling and exact limits require A3 reconciliation.

## 7. Security verification plan

All tests below are planned, not passed. Use synthetic tenants, fake keys and the deterministic mock; never test against third-party targets without authorization. Record source revision, environment, test IDs, counts and failure evidence. Instrument mock invocation count and database changes to prove denial has no side effect.

| ID | Test | Pass criterion |
|---|---|---|
| ST-01 | Missing, malformed, duplicate, wrong-secret and unknown credentials | 401; generic body; zero dispatch |
| ST-02 | Expiry, revocation, disabled account/tenant, verifier-key loss | Denial after committed invalidation for new requests; dependency failure 503; zero dispatch |
| ST-03 | Rotation and concurrent revocation | New credential works; retired one denied after cutoff; no accidental scope expansion |
| ST-04 | Two tenants, wrong object IDs, forged headers, insufficient scopes | Zero cross-tenant reads/writes; zero unauthorized dispatch |
| ST-05 | Runtime DB role, absent context, pooled connection reuse, rollback | RLS and app controls deny; no context bleed |
| ST-06 | Invalid JSON, wrong types, unknown fields, unsupported models/features | Sanitized 4xx; no dispatch |
| ST-07 | Body size, nesting, token limits, slow bodies and unauthenticated floods | Bounded memory/time; reject over-limit inputs; no unbounded queues |
| ST-08 | Deterministic concurrent arrivals, exact boundaries, cancel/error/timeout | No local policy overshoot; permits recovered only when work ends |
| ST-09 | Multiple workers and replicas | Document local scope; secured configuration rejects unsupported topology or explicitly restricts deployment |
| ST-10 | Caller URL/header/model routing, redirect and DNS cases using controlled fixtures | No unauthorized outbound destination; mock has zero egress |
| ST-11 | Canary secrets, prompts, malformed control characters in logs/errors | Zero canary leaks; structured events remain parseable |
| ST-12 | DB/verifier/policy failure during admission | 503 within configured deadline; zero dispatch |
| ST-13 | Mock malformed/oversized/slow output | Bounded failure; safe error; no raw upstream data |
| ST-14 | Audit failure, event injection and flood | Required mutations fail safely; bounded telemetry; observable degradation |
| ST-15 | Legacy endpoints and docs exposure in secured profile | No unauthenticated expensive or inference operation; minimal health response |

### Acceptance gates

- [ ] A3 ADRs reconciled and risk owners approve requirements.
- [ ] All applicable ST cases implemented and passing with recorded evidence.
- [ ] Zero unauthorized dispatches, cross-tenant exposures or local admission overshoots in defined tests.
- [ ] No secret or prompt canary leaks in tested outputs.
- [ ] Critical outage and cancellation behavior validated.
- [ ] Residual risks and deployment limitations explicitly accepted.

A4 documentation approval is distinct from these future implementation gates. KPI thresholds belong to A5; see [KPI specification](../kpis.md).

## 8. Residual risks and review triggers

Bearer theft remains possible until revocation/expiry; requests authorized before revocation may complete. Local admission does not guarantee distributed fairness or global budgets. A privileged host compromise may expose runtime keys. RLS requires correct role and policy configuration. Mock tests cannot establish real provider cost, availability or safety. Revisit before introducing real upstreams, distributed controls, streaming, tenant administration APIs, caching, graph retrieval or public deployment.

## 9. References

- [OWASP API Security Top 10 — 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/): API1 object authorization, API2 authentication, API3 property authorization, API4 resource consumption, API5 function authorization, API7 SSRF, API8 configuration, API9 inventory and API10 upstream consumption. Mapping is not a compliance certification.
- [OWASP Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Credential management](credential-management.md) · [API contract](../api/api-contract.md) · [Architecture](../architecture/architecture.md) · [ADRs](../decisions/)

## 10. Section B database security evidence and residual risks

| Threat | Implemented control / observed result | Limitation |
| --- | --- | --- |
| Cross-tenant exposure (TM-03) | Five scoped read cases and five missing-context read cases passed. Runtime cross-tenant writes denied. | Trusted application identity derivation and HTTP authorization remain pending. |
| Pooled context leakage (TM-14) | B7 controlled single-connection reuse and rollback passed; no stale context or persisted rolled-back event in tested case. | Does not establish isolation under arbitrary SQL or every concurrency pattern. |
| Privileged role escalation and RLS bypass | Four restricted roles have none of the five elevated flags; runtime role-switch, DDL and row_security bypass cases denied. | Admin, migration and authorized management are distinct trust boundaries. |
| Cross-tenant credential ownership | Composite FK rejected mismatched account/tenant in B7. | Scope escalation and credential workflows remain untested. |
| Sensitive verifier exposure | Earlier B6 catalog confirms restricted lookup EXECUTE and withheld digest SELECT for runtime/manager, along with forced RLS and nine expected privilege checks. | Full security-definer function body, all column grants and end-to-end auth not independently reviewed. |
| Incomplete bootstrap | Initial fresh deployment lacked `sg_auth` and `sg_manager`; migration failed closed. Corrected provisioning verified all five roles and both migrations on fresh storage. | Existing initialized volumes need planned administrative role updates, not a destructive reset. |

Fresh retest at `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` passed 23/23 B7 probes (0.83 s); local post-fix suite passed 104/104 with 100% measured application coverage. These scoped database results contribute to ST-04 and ST-05 but do not close the complete application scenarios. RLS is not a SQL-injection sandbox: arbitrary runtime SQL can potentially change the custom tenant setting. Prevent arbitrary SQL, protect credentials, keep role pools separate and derive tenant IDs only from verified principals.

See [Tenant Isolation](tenant-isolation.md) and [Section B verification](../verification/phase-1/section-b/verification.md). No production assurance, credential-canary, full application fail-closed or actual provider-cost result is claimed.
