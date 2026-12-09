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
