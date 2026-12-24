# SentinelGraph — KPI specification

Status: proposed future targets, not achieved results, except the linked Phase 0 baseline. Targets are initial engineering hypotheses and may be revised prospectively with justification before evaluations. Never backfill success claims. See [Phase 0 report](../benchmarks/reports/phase-0-performance-report.md).

The phase allocations below retain the original high-level roadmap. They indicate intended evaluation milestones rather than exclusive ownership of a control or permission to defer a mandatory earlier-phase gate. The approved detailed phase acceptance criteria govern each implementation increment.

| KPI | Baseline / comparator | Measurement | Proposed acceptance target | Indicative phase |
|---|---|---|---|---|
| Gateway overhead | Same upstream, direct vs gateway, same traffic | Difference between separately reported run-level P99s; throughput and errors alongside | P99 overhead ≤ 20 ms at 100 users on lightweight controlled workload | 1 |
| Rate limiter correctness | Reference policy and deterministic concurrent test cases | Unexpected admissions / requests that should be denied; false denials separately | 0 unexpected admissions or denials in defined test suite | 2 |
| Distributed throughput | One replica vs N replicas, fixed policy and traffic, same dependency topology | Successful admitted RPS, P99, expected 429 and unexpected errors separately; report N and resources | Establish saturation curve; provisional ≥ 500 admitted RPS at P99 ≤ 50 ms on named lightweight test configuration | 2, 9 |
| Tenant and token isolation | Reference ledger and tenant policy | Cross-tenant exposure count; quota overshoot vs reserved/settled token budget, reconciled under concurrency and failures | 0 cross-tenant exposures and 0 overshoot in defined cases | 3 |
| Event delivery | Known event IDs and failure/recovery scenarios | Unique persisted events / produced events; duplicate effects; recovery lag | 100% eventual delivery within 60 s after recovery in defined tests; 0 duplicate effects | 4 |
| Inference calls avoided | Cache disabled, same labeled query replay | (baseline provider calls − candidate calls)/baseline calls × 100; count all attempts, including fallback | ≥ 30% fewer calls with ≥ 95% accepted cached answers and no cross-tenant leaks | 5 |
| Net inference cost | Same model, prices, query trace and quality gate | Provider input/output token cost + embedding/cache infrastructure cost; report assumptions | ≥ 20% lower modeled net cost per accepted answer | 5 |
| Threat detection | Labeled held-out benign/attack traffic split by time or entity | Recall = TP/(TP+FN); FPR = FP/(FP+TN); report precision, counts and threshold | Recall ≥ 90%, FPR ≤ 5% | 6 |
| Investigation effectiveness | Keyword/vector baseline, same labeled cases and fixed evaluation rubric | Median time to correct evidence-backed finding, accuracy and citation support; failures tracked separately | ≥ 30% lower median time with ≥ 90% correct findings and no accuracy regression | 7 |
| Security policy | Defined threat model and adversarial regression suite | Unauthorized access / attempted unauthorized access; report coverage by scenario | 0 successful unauthorized actions in defined suite | 8 |
| Observability and recovery | Injected incidents with known start times | Detection/recovery time and telemetry coverage; alert false positives | Detect within 60 s and recover within 120 s for defined recoverable scenarios | 9–10 |

## Phase 1 applicability

Apply the approved Phase 1 acceptance requirements to the capabilities delivered in Phase 1, including gateway overhead, local admission-control correctness, authentication and authorization, tenant isolation, credential protection and failure handling. Evaluate the applicable defined test suites for zero successful unauthorized actions, zero cross-tenant exposures and zero raw credential leaks. Report the 20 ms P99 overhead target under its documented comparator and workload. Do not defer a Phase 1 gate merely because the original KPI allocation names a later phase. Distributed enforcement, token-accounting and other later capability claims require their own implementation and evidence; local tests do not establish distributed correctness.

## Evaluation rules

Use fixed, versioned workloads, data splits, seed where appropriate, model/provider versions, prices, environment, source revision and run IDs. Predeclare denominators, failure handling and thresholds. Use at least three repetitions for performance; report median and range, raw counts and workload mix. Use held-out labeled datasets (initial goal ≥ 200 cases for cache and investigation, representative benign and attack cases for ML); disclose sample limitations and uncertainty. Do not silently exclude failures or expected rate-limit responses. Evaluate quality jointly with cost; include embedding and operational overhead rather than treating avoided calls as cash savings. Protect tenant data in all logs and benchmark fixtures.

No future KPI is marked achieved until its feature, evaluation protocol and evidence are available. Phase 0 worker scaling is not distributed replica scaling.

---

## Phase 1 — Prospective acceptance protocol (A5)

**Protocol ID:** SG-P1-KPI-v1.0  
**Date:** 2026-12-09  
**Status:** Proposed freeze for owner approval before implementation/evaluation; no Phase 1 results recorded.

The original KPI table above is retained unchanged. This section makes the Phase 1 gates operational without replacing later distributed or business KPI requirements. The [threat model](security/threat-model.md), [credential management](security/credential-management.md), [API contract](api/api-contract.md) and ADR-006–010 govern behavior. The exact merged ADRs and any post-draft A4 edits must be checked before approval. Where an algorithm, scope, limit or response code is not yet settled, freeze the approved value in the run manifest before testing; do not select it from observed results. A conflict blocks acceptance until resolved prospectively.

### 1. Acceptance metrics

For every row, report raw numerator and denominator, case IDs, expected and observed outcomes, and status. Zero means zero observed violations in the defined suite, not zero risk in production. All applicable planned cases must execute; a missing case, unexpected skip, missing evidence or zero denominator is not a pass. Positive controls must demonstrate that valid authorized operations actually work.

| ID | Metric and comparator | Mandatory Phase 1 target | Evidence mapping |
|---|---|---|---|
| P1-01 | Authentication decisions vs approved identity-state oracle; count invalid admissions and valid rejections separately | 0 invalid admissions; 0 unexpected valid rejections | ST-01/02; CM-01/03 |
| P1-02 | Credential lifecycle vs committed state and authoritative expiry clock | 0 successful new authentications using expired, revoked or disabled credentials after applicable cutoff; 0 unexpected rejection of valid replacement credentials | ST-02/03; CM-03/05/06 |
| P1-03 | Authorization decisions vs tenant/account/key scope and model policy matrix | 0 unauthorized actions; 0 unexpected denials of permitted actions | ST-04; CM-04 |
| P1-04 | Tenant isolation vs two-tenant ownership oracle; inspect reads, writes and side effects independently | 0 cross-tenant exposures, 0 unauthorized mutations and 0 pooled connection context leaks | ST-04/05; CM-04/08 |
| P1-05 | Credential and sensitive-data handling vs synthetic canary inventory and storage inspection | 0 raw credential, verifier-key, provider-secret or protected prompt leaks in prohibited sinks; 0 plaintext API keys persisted | ST-11; CM-02/07 |
| P1-06 | Single-process request admission vs independently implemented reference policy | 0 unexpected admissions, 0 unexpected denials, 0 policy overshoots in defined deterministic cases | ST-08/09 |
| P1-07 | Local concurrency vs configured cap and actual outstanding work | 0 peak-cap violations; 0 premature permit releases; 0 orphaned permits after bounded cleanup | ST-08 |
| P1-08 | Invalid input, routing and output cases vs approved API contract | 0 unexpected response-contract mismatches; 0 unauthorized outbound destinations; 0 dispatches for pre-dispatch rejected cases | ST-06/07/10/13/15 |
| P1-09 | Critical dependency faults vs fail-closed oracle | 0 unauthorized dispatches or unsafe successful mutations; all defined failures return approved bounded failure outcome | ST-12/14; CM-05/06/08 |
| P1-10 | Valid inference responses vs deterministic mock fixture and response schema | 100% of defined successful cases match expected normalized response and synthetic usage; no unexpected errors | ST-13; API contract |
| P1-11 | Gateway latency overhead vs direct same mock adapter, paired controlled runs at 100 users | Median paired run-level P99 difference ≤ 20 ms; zero unexpected failures and zero admission denials in overhead trial | Original gateway overhead KPI |
| P1-12 | Test and evidence completeness vs predeclared manifest | 100% applicable cases executed and passed; configured combined application coverage ≥ 90%; required CI checks pass | CI, test reports, security test registry |

The 20 ms target and 90% configured coverage gate are retained from prior documentation. The additional zero-violation and completeness gates are proposed operational definitions for approval. No new latency, throughput, real-cost or production SLA targets are implied.

### 2. Deterministic security and single-process protection protocol

- Use at least two synthetic tenants, two service accounts per tenant and credentials with differing scopes, active/inactive states and expiry/revocation states. Use real PostgreSQL with migrations, runtime least-privilege role and RLS enabled for integration tests; isolated unit mocks alone cannot establish RLS correctness. Use synthetic secrets and no paid upstream.
- Freeze a versioned manifest containing ST-01–15 and CM-01–08 case mapping, positive controls, expected response/status, policy, expected provider invocation delta, database side effects, fault injection and cleanup deadline. Expand cases for each implemented operation; no blanket pass based on a single successful request.
- Test credential issuance, invalid formats, wrong/unknown secret, duplicated headers, expired boundary, committed revocation, disabled hierarchy, scoped access, rotation overlap, retired verifier version and unavailable verification material. Requests authorized before revocation may finish under the approved contract; test new requests after committed invalidation separately.
- Test tenant A accessing B and vice versa, forged context, foreign IDs, unauthorized scope escalation, absent tenant context and transaction rollback/connection reuse. Assert both application decisions and persisted state. Verify the actual runtime role cannot bypass RLS. Test required audit mutation atomicity and idempotent revocation.
- For local admission use an independently specified reference policy, injected monotonic clock where applicable, fixed arrival schedule and a synchronization barrier. Exercise empty state, below limit, at limit, above limit, exact boundary, burst, rollover, concurrent arrival, separate tenants, cancellation, adapter error and timeout. Proposed minimum concurrency stress fixture: cap C=8 and 32 simultaneous contenders, with rate limiting isolated or configured nonbinding for this fixture; repeat 10 times. For rate fixture use the approved algorithm with a declared limit (suggest 10 per 1 s) and at least 2× limit simultaneous contenders, repeat 10 times. Fixture values are test parameters, not production policy. For combined enforcement test both policies together and reconcile actual charging semantics with ADR-009. Use deterministic ordering or compare legal aggregate outcomes when order is nondeterministic.
- Track outstanding actual work, not just HTTP responses. Assert permit count never exceeds C, release exactly once, and return to baseline after all work ends within the predeclared cleanup deadline. A timed-out client does not justify releasing a permit while work continues. Test unsupported multi-worker/replica secured configuration according to approved deployment policy; do not aggregate per-process limits as a global guarantee.
- Exercise actual byte limits including missing Content-Length, invalid media types, deep/duplicate JSON, invalid types, unsupported features, slow input, malformed/oversized mock output and deadlines using bounded local fixtures. Record peak memory, maximum active/queued work and elapsed time against approved bounds; if bounds or instrumentation are absent, the resource gate remains incomplete. No real external targets: controlled egress fixtures and mock invocation counters only.
- Inject database, verifier, policy, admission and required audit failures using reproducible fixtures. Assert no bypass, expected safe error and completion within the configured applicable deadline (including cleanup where required). Inspect sanitized logs, traces, response bodies, metrics labels, persisted records and generated test artifacts for synthetic canaries; never publish raw secrets.

### 3. Controlled gateway overhead experiment

**Question:** What latency does the secured Phase 1 gateway add compared with invoking the same deterministic mock workload directly?

| Control | Frozen protocol |
|---|---|
| Comparator | Direct HTTP harness wrapping the same mock adapter and equivalent serialization/response workload; no gateway auth/policy/admission on direct path |
| Candidate | Secured gateway with actual PostgreSQL identity checks, authorization, local admission, validation and logging enabled; same mock fixture and output |
| Topology | Separate load generator and one serving process per path, same documented network path class and resource limits; database topology held available and documented for both arms; no multi-worker secured claims |
| Workload | 100 closed-loop users, 10 users/s spawn, uniform wait 0.1–0.5 s, fixed valid text requests, fixed model/output limits, synthetic authorized identities; version payload corpus and seed/schedule |
| Admission | Explicit finite test policy configured before trial to avoid expected rejections at this workload; never disable admission code. Separate saturation tests measure policy denials |
| Timing | 30 s warm-up after target users reached, 180 s measurement, 60 s minimum cooldown and stable conditions; completion-window convention from Phase 0 runner |
| Repetition | Minimum 3 valid paired repetitions (6 runs); alternate direct/gateway order AB, BA, AB; record actual order and all attempted runs |
| Resource control | Reference Phase 0 gateway 8 CPUs/3 GiB and Locust 4 CPUs/2 GiB where feasible; predeclare any change and DB allocation, record host/VM contention and environment ID |
| Measurement | Client-observed HTTP latency, nearest-rank P50/P95/P99, actual measurement duration, total and successful RPS, response status counts, CPU/memory and mock invocation counts |

A dedicated versioned direct comparator and Phase 1 workload/harness must be implemented later. The existing Phase 0 `expensive` scenario and runner alone cannot evaluate this KPI. Do not use the Phase 0 health or search P99 as a substitute for the direct mock comparator.

For pair i, calculate `delta_i_ms = P99_gateway_i_ms - P99_direct_i_ms`. Primary statistic is `median(delta_i_ms)` across all predeclared valid pairs. Preserve negative differences, report individual P99s, signed differences, minimum/maximum and both arms' throughput. This is a difference of run-level percentiles, not the percentile of individual request overhead. Closed-loop throughput can differ between arms; report that limitation, do not claim fixed offered RPS. The existing ≤20 ms target applies to this statistic (aggregation choice proposed for freeze). Report per-pair variation even if the median passes.

Pass only if the median is ≤20 ms, all required valid pairs are present, both arms have zero unexpected failures and zero policy denials in the measurement window, and successful response checks pass. A measured failure or denial is a failed trial, not an excuse to discard it. Infrastructure invalidity (e.g., missing evidence, load generator failing to reach target users, corrupted window) must be separately recorded and justified; preserve attempts, rerun a complete affected pair only under the predeclared protocol. Do not selectively rerun slow valid pairs. Report load-generator saturation, resource warnings, response-validation method and any comparability limitations; unresolved comparability issues prevent acceptance. Report separate saturation curves and expected 429s as characterization, not the overhead comparator or distributed throughput gate.

### 4. Evidence and reporting

Before execution record protocol revision, Git commit, clean state, workload/harness revision, fixture hashes, environment ID, dependencies/images, hardware and resource limits, topology, identity fixture counts, policy values, clock/timeouts, test IDs, expected outcomes, repetition order and validity rules. Do not include secrets. Preserve raw artifacts privately under ignored `artifacts/`; curate sanitized evidence under a distinct Phase 1 benchmark/report location when available. Never overwrite Phase 0 baseline CSV, verification, report or tags.

Suggested result record columns: `metric_id, case_or_pair_id, source_revision, environment_id, expected, observed, numerator, denominator, unit, evidence_path, status, limitation`. Status vocabulary: NOT_RUN, PASS, FAIL, INVALID, NOT_APPLICABLE (requires documented scope justification). Record exact test counts, coverage, CI run URL and test artifact provenance. For zero-violation metrics report attempted cases and positive controls as well as violation counts. A missing measurement is NOT_RUN or INVALID, never a measured zero.

### 5. Phase 1 acceptance checklist (future implementation)

- [ ] Approved A5 protocol revision and case manifest recorded before evaluation; ADR/A4 consistency confirmed.
- [ ] P1-01–05 identity, lifecycle, authorization, isolation and secret handling gates pass.
- [ ] P1-06–07 local rate and concurrency gates pass with bounded cleanup.
- [ ] P1-08–10 API, controlled adapter and failure handling gates pass.
- [ ] P1-11 paired overhead experiment passes with preserved evidence.
- [ ] P1-12 CI, coverage and applicable case completeness pass.
- [ ] Phase 1 report records residual limitations and accepted results; original Phase 0 evidence unchanged.

These are implementation exit gates, not A5 documentation completion checkboxes. A5 freezes the evaluation definition after owner approval, not its results. Distributed Redis enforcement, distributed token accounting, real provider cost savings, ML and GraphRAG remain future independently evaluated capabilities. No distributed KPI threshold in the original table is removed or relaxed.

### 6. Change control

After approval, record the protocol version and approval in the A5 PR. Any change to a threshold, comparator, denominator, workload, aggregation, case scope or failure rule requires a new protocol revision with justification before the affected evaluation. Preserve earlier protocols/results and label noncomparable runs. Never lower a gate retrospectively to convert a failed result into a pass. If a mandatory gate fails, correct the implementation or obtain explicit prospective design revision and rerun under the new protocol.

---

## Phase 1 — Section B measurement status (2026-12-24)

This addendum preserves the approved KPI thresholds, historical results and prospective A5 protocol. The initial collector identifies `feature/tenant-persistence`, source `05ebc55e7d69cc74c021b601c634e92bf97536a5` and head `d85604afac35`. Fresh retest and post-fix validation identify corrected source `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`; results apply to the observed suites, not the complete gateway.

### 1. Applicable Section B KPI evidence

| Metric | Parent KPI | Measured evidence and scoped disposition |
| --- | --- | --- |
| Cross-tenant read exposure | P1-04 | 0 observed unauthorized successes in 5 passing parameterized cross-tenant read cases across five tables; database scope only |
| Missing context | P1-04 | 5 read cases and 1 write denial passed; no unauthorized access in defined cases |
| Unauthorized data mutation | P1-03, P1-04 | Other-tenant service account update, cross-tenant audit insert and missing-context write probes passed; no unauthorized persisted mutation in defined cases |
| Tenant-aware credential ownership | P1-03, P1-04 | 1 mismatched ownership case passed; insertion rejected |
| Pooled context leakage and rollback | P1-04 | 1 controlled pool reuse/rollback case passed; no stale tenant context, no rolled-back audit row, zero checked-out connections at assertion |
| Runtime privilege bypass | P1-03, P1-09 | Defined B7 DDL/role-switch and row_security bypass probes passed; B6 role flags and 9 effective privilege checks match expectations |
| Own-tenant operation | P1-04 | Positive audit insertion/visibility case passed |
| Schema and migration consistency | Supporting quality | Earlier current=head=version table; 10 model tests passed; corrected fresh upgrade to head and no unexpected upgrade operations |
| Regression and application coverage | P1-12 | 104/104 post-fix tests passed, 100% app statement and branch coverage (235 statements, 16 branches, zero misses/partials); existing ≥90% minimum met; CI pending |
| B7 targeted suite | Supporting security gate | 23/23 fresh retest passed in 0.83 s, no failures/skips, exit 0; source, timestamps and migration head recorded |

Counts refer to test cases, not all attempts or possible attack paths. B7 runtime UPDATE denial demonstrates lack of UPDATE privileges rather than an independent update-authorized RLS test. P1-03/04/09 remain partial at Phase 1 level; database probes cannot establish application authorization or dependency failure behavior. Do not add overlapping focused and regression counts, or combine coverage percentages. No full Phase 1 KPI is declared achieved solely from these logs.

### 2. Historical measurements retained

The 2026-12-12 B1 record (revision `33c9074e66c6d1da76d1a67d06e942afda708323`) records 68/68 tests passing, 2.04 s, 100% measured coverage of the then-current scope (104 statements, two branches), and passing Ruff. An earlier B4 engine/session failure was reported; four engine tests passed in the collector; all three lifecycle tests passed in the subsequent 104-test regression. An earlier B5 drift failure and corrected result are preserved; current drift check is clean.

### 3. Outstanding Phase 1 gates

| Gate | Outstanding evaluation |
| --- | --- |
| P1-01/02 | Credential verification, lifecycle, rotation, expiration and revocation |
| P1-03/04 | Application-layer scopes/tenant policies, HTTP-level authorization and remaining isolation cases |
| P1-05 | Canary-based raw credential leak checks and actual storage/verification handling |
| P1-06/07 | Local admission correctness, bounded concurrency and cleanup |
| P1-08/09/10 | API contract, controlled adapter and critical dependency fault behavior |
| P1-11 | Paired direct-vs-gateway controlled overhead at 100 users; median paired run-level P99 difference ≤ 20 ms |
| P1-12 | Full applicable test suite, coverage ≥90%, required CI and reproducible evidence |

Distributed admission, token accounting, semantic caching, cost reduction, threat detection and graph intelligence metrics remain independently evaluated later. Section B does not establish cost savings, throughput gains or production security assurance.

### 4. Disposition and evidence

**Section B: evidence reviewed; conditional, not unconditionally accepted.** Fresh upgrade, B7 provenance and lifecycle tests are now established; final CI, documentation commit and maintainer approval remain outstanding. Phase 1 approval is separate.

Sources: [Section B verification](verification/phase-1/section-b/verification.md), [B6](verification/phase-1/section-b/evidence/B6-rls-role-verification.txt), [B7](verification/phase-1/section-b/evidence/B7-isolation-tests.txt), [final validation](verification/phase-1/section-b/evidence/section-b-final-validation.txt).

The original 90% approved minimum is unchanged; 100% is the observed post-fix result and the explicit stricter local threshold used. A permanent change to acceptance criteria must be separately approved and reflected in actual CI configuration. The earlier 67/67 and 90.84% scope excluded all integration tests; the fresh B7-only 21% is not a failure and not a combined coverage measurement.

Additional evidence: [fresh retest](verification/phase-1/section-b/evidence/B5-B7-fresh-validation-retest.txt) and [post-fix validation](verification/phase-1/section-b/evidence/section-b-post-fix-validation.txt).
