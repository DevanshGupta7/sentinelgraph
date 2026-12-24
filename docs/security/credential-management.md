# SentinelGraph — Credential Management

**Revision:** 1.1 Section B evidence update · **Original date:** 2026-12-09 · **Updated:** 2026-12-24 · **Status:** Database storage and role foundation implemented; application credential workflows prospective.

## 1. Decision boundary

The approved architectural direction is scoped opaque API keys, HMAC-SHA256 verification and PostgreSQL-backed Tenant → Service account → API key identity, with scope/policy enforcement and RLS defense in depth. ADR-006 and ADR-007 document persistence and isolation. This specification adds proposed application operational details requiring further reconciliation and approval. No public credential administration API is assumed.

## 2. Credential representation

Proposed format: `sg_<public-id>.<secret>` where the public ID is a random 128-bit identifier encoded as 32 lowercase hex characters, and the secret is 32 cryptographically random bytes encoded as unpadded base64url (43 characters). Use a cryptographic RNG, not UUID timestamps, user passwords or predictable seeds. Accept exactly the canonical format, bounded length, one Authorization header and Bearer scheme. Reject alternate encodings and malformed inputs. Public ID is a lookup selector, not proof of identity. Examples use placeholders, never usable keys.

Transport: `Authorization: Bearer <opaque-key>` over TLS outside isolated local development. Never accept credentials through URLs, query strings, cookies or request bodies. Do not trust client-provided tenant or scope headers.

## 3. Persistence and verification

| Field | Purpose |
|---|---|
| public_id | Unique public lookup identifier (separate from internal UUID primary key id) |
| tenant_id, service_account_id | Authoritative ownership; enforce relationship consistency |
| secret_digest | 32-byte binary verification digest storage; HMAC computation/verification remains subsequent application work |
| pepper_version | Select the versioned external HMAC pepper |
| scopes | Explicit allowlist; no implicit wildcard |
| created_at, expires_at | UTC lifecycle timestamps; proposed finite expiry required |
| revoked_at | Terminal invalidation timestamp |
| created_by, label | Proposed metadata only, not columns of the Section B api_keys table |

Use relational constraints to prevent cross-tenant account/key references. Do not expose digest or secret-manager metadata in public responses. Keep HMAC keys outside PostgreSQL and source control, separate from provider credentials. Use a random 256-bit or stronger dedicated HMAC key. Proposed canonical message: ASCII `sentinelgraph-api-key-v1:` followed by the exact canonical full opaque credential. Use constant-time digest comparison; no ordinary string equality for secret verification. HMAC protects stored verifiers against direct reuse and limits offline validation after database-only compromise; it does not protect stolen bearer tokens or a compromised runtime holding the HMAC key.

Verification sequence:

1. Apply bounded unauthenticated ingress controls; parse credential without logging it.
2. Resolve public ID via narrowly authorized bootstrap lookup; do not expose tenant data before authentication.
3. Obtain verifier key by version; compute HMAC on canonical bytes; compare in constant time. Consider dummy work for unknown IDs to reduce observable timing differences; do not promise perfect timing indistinguishability.
4. Check committed key, account and tenant state and expiry using authoritative time. Deny missing/disabled/expired/revoked identities with a generic 401; unavailable critical dependencies return 503.
5. Construct immutable request principal from database metadata only. Enforce required operation scope and tenant policy, then local admission. Deny by default.
6. Use transaction-scoped tenant context for tenant data operations and reset on completion/rollback. RLS runtime role must not bypass policy.

No positive authentication cache is proposed for Phase 1; new requests must observe committed revocation. An in-flight operation authorized before revocation may complete; stronger cancellation is future work. Do not hold database transactions open across provider calls solely for authentication.

## 4. Lifecycle

| Operation | Requirement |
|---|---|
| Issue | Authorized operator or future tenant admin; validate tenant/account, scope subset and expiry; persist verifier; deliver secret once via protected channel |
| Store | Client uses secret storage or protected local environment; no Git, logs, shell history or tickets |
| Inspect | Return public ID, status, scopes, expiry and audit metadata only |
| Rotate API key | Issue replacement with no wider scopes; bounded overlap approved by operator; revoke old key after client migration; immediate revoke if compromised |
| Revoke | Atomically set terminal revocation and persist required audit; idempotent; deny subsequent authentications after commit |
| Expire | Deny at or after expiry; do not reactivate by changing an expired key; issue new key |
| Disable account/tenant | Deny all descendant credentials on subsequent authentication |
| Delete | Retain nonsecret audit/provenance according to approved retention policy; do not reuse public ID |

Suggested initial expiry maximum 90 days and rotation overlap maximum 24 hours are proposals, not approved policy. Emergency revocation has no overlap. Exact scope names and issuance mechanism must match A3; proposed inference scope `inference:write` appears in the API contract. Do not expose an administration endpoint until its authorization and audit contract is defined.

## 5. HMAC verification key rotation

Maintain a versioned key ring with one active issuance version and explicitly permitted verification-only versions. Never silently fall back to arbitrary keys when version lookup fails. Existing digests cannot be re-HMACed under a new key without the original credential; migrate by issuing replacement API keys and revoking old ones, then retire old verifier material after all dependent active credentials are gone. A compromised HMAC key requires incident-driven invalidation/reissuance, not routine overlap. Missing verifier version or key-store outage fails closed. Document backup/restore and version inventory without secret values.

## 6. Secret separation and logging

Separate API key verifiers, verifier master keys, PostgreSQL credentials, provider credentials and deployment secrets. Use dedicated least-privilege runtime identities. Local `.env` is only for protected development; `.env.example` contains placeholders. CI uses scoped secret injection when required; tests use synthetic secrets. Never include full keys, digests, prompts, provider authorization headers or database connection strings in logs, metrics labels, trace attributes or exception bodies. Log key public ID only where authorized and useful; never include raw unknown credential material. Audit issuance, rotation, revocation, scope changes and authentication outcomes with actor, target identifier, tenant, request ID, timestamp and outcome. Limit event size and access; persist required credential mutation audit atomically with the mutation or fail it.

## 7. Incident response

On suspected credential exposure: revoke the affected credential, restrict its account if scope is uncertain, investigate sanitized audit/usage records, rotate related credentials if evidence warrants, notify the responsible tenant/operator, and reissue only after containment. Preserve incident evidence securely. Removing a secret from Git does not invalidate it; revoke and rotate before any history remediation. If verifier keys or provider credentials are exposed, follow their independent rotation and containment procedures. Record recovery and corrective tests without copying secrets into the incident record.

## 8. Verification and acceptance

| ID | Evidence required |
|---|---|
| CM-01 | RNG/format and canonical parser tests; malformed and duplicate header cases |
| CM-02 | Stored database rows contain verifier only; constant-time comparison path reviewed |
| CM-03 | Wrong key, expiry boundary, revocation and inactive hierarchy rejected |
| CM-04 | Cross-tenant relationships and scope escalation denied |
| CM-05 | API key rotation and HMAC version migration; unavailable version fails closed |
| CM-06 | Concurrent issuance/revocation, idempotent revoke and audit transaction tests |
| CM-07 | Canary scan of logs, errors, test reports and configuration artifacts |
| CM-08 | Runtime DB role and tenant-context isolation; dependency outage no-dispatch tests |

- [ ] Confirm exact credential format, scope names, expiry, rotation and management policy against ADRs.
- [ ] Implement and pass CM-01–08 with synthetic credentials and recorded evidence.
- [ ] Review deployment secret access and incident recovery procedures.

These are future implementation gates, not completed A4 documentation checks.

## 9. References

[Threat model](threat-model.md) · [API contract](../api/api-contract.md) · [Architecture decisions](../decisions/) · [OWASP Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 10. Section B implemented storage and privilege boundary

The physical schema is `sentinelgraph.api_keys` with internal UUID `id`, unique nonempty `public_id`, `tenant_id`, `service_account_id`, `secret_digest`, `pepper_version`, `scopes`, `created_at`, `expires_at`, and nullable `revoked_at`. The composite foreign key prevents cross-tenant account ownership mismatches. This schema supports later HMAC credential workflows; it does not yet generate, verify, deliver, rotate or revoke credentials through an authenticated application interface.

The five database identities are provisioned by the corrected local bootstrap before Alembic applies grants and RLS. Observed B6 catalog evidence confirms that `sg_auth` has restricted execution of the migration-owned SECURITY DEFINER lookup, while the ordinary runtime and management roles lack digest SELECT and lookup EXECUTE. The authentication URL must not be injected into ordinary runtime processing; the future authentication path requires its own narrowly scoped service/connection boundary. `sg_manager` requires independent authorization. Raw API secrets and peppers must not be stored in PostgreSQL or logs.

The initial fresh upgrade failed because authentication and management roles were absent. The corrected bootstrap provisions both before migration; fresh B7 retest passed 23/23 including composite ownership, runtime roles and isolation. This supports the database portions of CM-04/CM-08, but does not satisfy CM-02's constant-time verification, credential-canary testing, lifecycle, independent management authorization or complete auth-function abuse tests. See [Database Architecture](../architecture/database-architecture.md), [Tenant Isolation](tenant-isolation.md), and [Section B verification](../verification/phase-1/section-b/verification.md).
