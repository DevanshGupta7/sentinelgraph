# SentinelGraph — Performance Benchmarks

## Overview

This directory contains performance evaluation protocols, environment records, workloads, historical measurements, controlled baseline results, engineering analysis and phase-specific KPI evidence.

Claims must be measurable, traceable, reproducible and appropriately qualified.

The Phase 0 controlled performance baseline establishes the initial reference against which subsequent SentinelGraph implementations can be evaluated.

## Benchmarking Standards

- [Methodology](methodology.md): controlled experimental protocol, metrics and reporting policy.
- [Environment](environment.md): reference host, Docker runtime inventory and benchmark topology.
- [Workloads](workloads.md): modular Locust scenarios and smoke-test commands.
- [Automated benchmark runner](runner.md): execution, measurement lifecycle, resource monitoring and artifact management.
- [Historical archive](results/historical/README.md): exploratory k6 evidence and limitations.
- [Historical index](results/historical/index.csv): historical evidence catalog.
- [Business and engineering KPIs](../docs/kpis.md): measurable objectives for subsequent development phases.
- [Phase 0 acceptance record](../docs/quality/phase-0-acceptance.md): completed engineering acceptance requirements, release quality gates and closure evidence.

The methodology document preserves the original pre-execution protocol, including its planned topology and verification language. For the actual accepted G4 execution conditions, consult [Section 15 of the environment record](environment.md#15-phase-0-controlled-baseline--execution-record) and the [Phase 0 performance report](reports/phase-0-performance-report.md).

### Historical Workload Documentation

The workload documentation preserves the initial scenario definitions and pre-baseline verification observations.

Historical hybrid smoke-test instructions contain a topology and target-host inconsistency. Native Windows API execution uses `host.docker.internal`, whereas the fully containerized benchmark topology uses the `gateway` service name.

Tasks 3 and 4 were subsequently completed through the automated benchmark infrastructure and accepted G4 matrix.

For current benchmark execution instructions, follow [runner.md](runner.md) and the accepted execution record in [environment.md](environment.md).

### Historical Archive Context

The historical archive README preserves its original pre-baseline policy wording. The first formal controlled Locust baseline has since been established and accepted on December 6, 2026, under `SG-LOCAL-WIN-001`. The exploratory k6 records remain separate from the accepted baseline and are not used to calculate controlled performance improvements.

## Phase 0 — Controlled Performance Baseline

The formal Phase 0 baseline was accepted on December 6, 2026.

All eight experiment configurations were evaluated using three independent repetitions, producing 24 valid benchmark runs and 506,786 measurement-window requests with zero observed failures.

**Benchmark source revision:**

`31c81dc3f8260114dc5ecf8419cecdee6be15e0e`

### Baseline Summary

| Metric | Measured Result |
|---|---:|
| Experiment configurations | 8 |
| Valid benchmark repetitions | 24 |
| Virtual users per experiment | 100 |
| Warm-up duration per repetition | 30 seconds |
| Measurement duration per repetition | 180 seconds |
| Total formal measurement duration | 72 minutes |
| Measurement-window requests | 506,786 |
| Observed request failures | 0 |
| Observed measurement error rate | 0.00% |

### Performance Results

| Experiment | Workload | Workers | Median RPS | Median P95 (ms) | Median P99 (ms) |
|---|---|---:|---:|---:|---:|
| B01 | Health | 1 | 330.953 | 2.281 | 3.145 |
| B02 | Search | 1 | 330.431 | 3.812 | 5.265 |
| B03 | Expensive | 1 | 13.333 | 7828.981 | 7882.271 |
| B04 | Expensive | 2 | 26.011 | 4488.350 | 4567.199 |
| B05 | Expensive | 4 | 30.255 | 3008.798 | 3010.239 |
| B06 | Expensive | 8 | 30.272 | 3008.357 | 3009.593 |
| B07 | Mixed | 1 | 66.844 | 3849.471 | 4119.588 |
| B08 | Mixed | 4 | 109.527 | 3003.808 | 3005.627 |

Latency values represent medians of the corresponding run-level percentiles across three repetitions, rather than percentiles calculated from pooled request samples.

### Key Engineering Findings

- Scaling from one to four workers increased expensive-workload throughput by approximately 126.92%.
- Expensive-workload P99 latency decreased by approximately 61.81% when scaling from one to four workers.
- Four workers consumed approximately 42.57% less median sampled peak gateway memory than eight workers while retaining approximately 99.95% of their measured throughput.
- Mixed-workload aggregate throughput increased by approximately 63.85% when scaling from one to four workers.
- Under mixed traffic, search endpoint P99 latency decreased by approximately 99.52% when scaling from one to four workers.

Four workers represent the preferred configuration among the tested worker counts for the 100-user blocking workload.

These findings apply to the documented local benchmark environment and simulated workloads. They do not establish maximum production throughput, distributed replica scalability or actual AI inference cost savings.

### Preserved Evidence

| Artifact | Description |
|---|---|
| [Baseline CSV](baseline/phase-0-baseline.csv) | Consolidated numerical benchmark results |
| [Verification report](baseline/phase-0-verification.txt) | Detailed suite summaries and provenance |
| [Performance report](reports/phase-0-performance-report.md) | Engineering analysis, findings and limitations |

The original per-request measurements, resource samples and container logs remain in the ignored `artifacts/benchmarks/` directory.

Historical exploratory k6 measurements are preserved separately under `results/historical/` and must not be combined with the controlled Phase 0 baseline.

Future performance comparisons must identify the benchmark source revision, workload definition, environment, resource configuration and relevant methodological differences.

### Release and Benchmark Traceability

The accepted Phase 0 controlled benchmark baseline remains
the historical performance reference for subsequent
SentinelGraph implementations.

The Phase 0 engineering foundation was subsequently published
as [v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0).

| Reference | Recorded value |
| --- | --- |
| Controlled benchmark source | `31c81dc3f8260114dc5ecf8419cecdee6be15e0e` |
| Phase 0 integration | `2b0de9fa44d1b837053bf2a3accff7318a29c9d4` |
| Published release | `201a550d7491d4aa977c935fbcb3251d46482f5f` |
| Benchmark environment | `SG-LOCAL-WIN-001` |

The `benchmark/phase-0-g4` tag identifies the original
controlled benchmark source revision.

The `v0.1.0` tag identifies the published engineering
foundation, including subsequent documentation changes
and the MIT license.

Publication of the engineering milestone does not modify
the original benchmark measurements, execution environment,
workload definitions, methodology or evidence classification.

## Tools

| Tool | Responsibility |
|---|---|
| Locust | HTTP workload generation and benchmark statistics collection |
| FastAPI and Uvicorn | Application execution |
| Docker and Compose | Containerized application and load-generation infrastructure |
| Docker Stats | Container-level resource monitoring |
| psutil | Host-wide resource monitoring |
| Python | Automated benchmark orchestration, measurement processing and aggregation |
| CSV and JSON | Structured result storage and derived performance metrics |
| Git | Source revision tracking and benchmark provenance |
| SHA-256 | Dependency inventory and evidence consistency verification |

## Directory Structure

```text
benchmarks/
├── README.md
├── methodology.md
├── environment.md
├── workloads.md
├── runner.md
│
├── baseline/
│   ├── phase-0-baseline.csv
│   └── phase-0-verification.txt
│
├── environments/
│   ├── SG-LOCAL-WIN-000/
│   │   └── environment.md
│   │
│   └── SG-LOCAL-WIN-001/
│       ├── api-base-image-2026-12-04.txt
│       ├── api-container-pip-freeze-2026-12-04.txt
│       ├── locust-container-pip-freeze-2026-12-04.txt
│       ├── locust-image-2026-12-04.txt
│       └── pip-freeze-2026-12-03.txt
│
├── reports/
│   └── phase-0-performance-report.md
│
└── results/
    └── historical/
        ├── README.md
        ├── index.csv
        └── k6/
            ├── search-4workers-100users.json
            ├── search-summary.json
            └── search-summary.txt
```

The historical environment records incomplete provenance, while the current environment records the reference host and container infrastructure used for controlled benchmarking.

The `baseline/` directory preserves formal benchmark evidence. The `reports/` directory contains engineering analysis and interpretations derived from that evidence.

Generated benchmark artifacts remain under the ignored `artifacts/benchmarks/` directory. Curated baseline results and supporting verification reports are preserved separately for long-term reference.

### Implementation

- [`load_tests/locustfile.py`](../load_tests/locustfile.py): Locust workload registration.
- [`load_tests/benchmark_worker.py`](../load_tests/benchmark_worker.py): controlled workload execution and measurement-window handling.
- [`load_tests/scenarios/`](../load_tests/scenarios/): modular workload definitions.
- [`compose.benchmark.yml`](../compose.benchmark.yml): containerized benchmark infrastructure.
- [`scripts/monitor.py`](../scripts/monitor.py): standalone host resource monitoring utility.
- [`scripts/run_benchmark.py`](../scripts/run_benchmark.py): automated benchmark orchestration, resource monitoring and result aggregation.
- [`tests/unit/test_benchmark_runner.py`](../tests/unit/test_benchmark_runner.py): benchmark runner correctness tests.

## Current Workloads

The following modular Locust workloads are implemented:

| Workload | Purpose | Functional Status |
|---|---|---|
| `HealthUser` | Lightweight health endpoint evaluation | Controlled baseline completed |
| `SearchUser` | Simulated search workload evaluation | Controlled baseline completed |
| `ExpensiveUser` | Simulated high-latency operation evaluation | Controlled baseline completed |
| `MixedUser` | Concurrent heterogeneous workload evaluation | Controlled baseline completed |

All four workloads have been discovered, smoke tested and evaluated through controlled Docker-based Locust execution.

Fully containerized smoke tests demonstrated successful endpoint coverage and zero reported request failures under the tested workload conditions.

### Historical Statistics Validation

The initial CSV-based smoke suite exposed a discrepancy between periodic CSV statistics and final request counts, together with a Locust CSV writer shutdown exception.

A native final JSON export was evaluated as an alternative statistics source.

The automated benchmark runner subsequently introduced explicit request-level measurement records, measurement-window validation, request-count reconciliation and structured result aggregation.

Automated smoke-suite validation and the formal Phase 0 controlled benchmark matrix have been completed.

The expensive endpoint simulates processing delay, not actual LLM inference. These workloads must not be interpreted as production AI inference benchmarks.

## Execution Topology

### Task 2 — Hybrid Topology (Historical)

The initial smoke-test environment used native Windows API execution and Linux-based Locust execution through Docker Desktop.

Locust accessed the API through:

`http://host.docker.internal:8000`

This topology is retained as historical engineering context.

### Task 3 — Fully Containerized Topology (Current)

The SentinelGraph API and Locust run in separate Linux containers managed through `compose.benchmark.yml`.

| Component | Configuration |
|---|---|
| Default Compose project | `sentinelgraph-benchmark` |
| Automated benchmark project | Unique `sg-bench-*` identifier per suite |
| Application service | `gateway` |
| Application image | `sentinelgraph:benchmark` |
| Load generator service | `locust` |
| Locust image | `locustio/locust:2.47.0` |
| Network | Docker Compose bridge network |
| Application target | `http://gateway:8000` |
| Application host port publication | None |
| Default application workers | 1 |
| Controlled worker configurations | 1, 2, 4 and 8 |
| Gateway CPU limit | 8 CPUs |
| Gateway memory limit | 3 GiB |
| Locust CPU limit | 4 CPUs |
| Locust memory limit | 2 GiB |
| Image provenance | Digest-pinned base and Locust image references |
| Artifact storage | Host bind mount |

The fully containerized topology has been functionally verified and serves as the reference environment for the controlled Phase 0 baseline.

The benchmark infrastructure supports:

- Configurable worker counts.
- Explicit CPU and memory limits.
- Automated container lifecycle management.
- Automated host and container resource monitoring.
- Separate ramp-up, warm-up, measurement and drain phases.
- Multiple independent benchmark repetitions.
- Configurable cooldown intervals.
- Request-level evidence collection.
- Measurement-window validation.
- Automated result aggregation.
- Git revision and image provenance tracking.
- Post-execution container and network cleanup.

### Task 4 — Controlled Performance Baseline (Completed)

Task 4 established the first formal controlled performance baseline using the finalized benchmark infrastructure and documented experimental methodology.

All eight experiment configurations completed three valid repetitions under the same recorded source revision.

The accepted benchmark matrix used:

| Parameter | Configuration |
|---|---|
| Environment ID | `SG-LOCAL-WIN-001` |
| Virtual users | 100 |
| Spawn rate | 10 users/second |
| Warm-up duration | 30 seconds |
| Measurement duration | 180 seconds |
| Repetitions | 3 per configuration |
| Configured cooldown | 60 seconds |
| Power source | AC |
| Operating mode | Turbo, as recorded |
| Smoke mode | Disabled |

All eight suites recorded matching gateway dependency inventory hashes and the same Locust image identity.

Gateway image identifiers differ between suites and are retained in the verification evidence. Matching source revisions and dependency inventory hashes do not establish byte-for-byte identical gateway images.

The final results and supporting evidence are preserved in [baseline/](baseline/), with detailed engineering analysis available in [reports/](reports/).

Native loopback, hybrid container-to-host networking and fully containerized bridge networking represent distinct experimental conditions.

Measurements from these environments must not be treated as directly equivalent without appropriate controls.

## Evidence Classification

| Level | Meaning |
|---|---|
| E0 | Unverified historical record |
| E1 | Historical exploratory record with inspected supporting evidence |
| E2 | Controlled reproducible benchmark |
| E3 | Controlled production-representative benchmark |

### Current Evidence Classification

| Evidence | Classification |
|---|---|
| Historical k6 raw measurements | E1 |
| Historical k6 summary measurements | E1 |
| Earlier Locust records without complete evidence | E0 |
| Phase 0 controlled performance baseline | E2 |
| Production-representative AI inference benchmarks | Not yet established |

Historical raw and summary k6 records disagree and remain separate. Earlier Locust exports are unavailable; screenshots, if recovered, are exploratory evidence.

Smoke tests validate infrastructure and workload functionality and are excluded from the formal controlled performance baseline.

Successful smoke testing does not establish maximum throughput, production capacity, scaling efficiency or sustained performance guarantees.

The Phase 0 controlled baseline is classified as E2 because it follows a documented experimental protocol with recorded configuration, repeated measurements and supporting summary evidence.

## Performance and Reporting Policy

Report total and successful throughput, latency distributions, failures, resource utilization where available, scaling efficiency and phase-specific KPIs.

Benchmark reporting must:

- Preserve raw evidence separately from derived metrics.
- Record source revisions, image identities and experimental configurations.
- Record unknown metadata explicitly.
- Verify final statistics and artifact consistency.
- Distinguish measured values from proposed targets.
- Retain unfavorable and failed benchmark results.
- Document experimental limitations.
- Report measurement-window boundaries.
- Distinguish observed throughput from maximum system capacity.
- Distinguish application worker scaling from distributed replica scaling.
- Avoid unsupported performance improvement claims.

### Baseline Preservation Policy

The accepted Phase 0 baseline is a historical engineering reference and must not be overwritten by subsequent development phases.

Future benchmark results should be preserved separately and reference their corresponding:

- Application source revision.
- Benchmark protocol.
- Workload definition.
- Environment identifier.
- Runtime and dependency inventory.
- Worker or replica configuration.
- Resource allocation.
- Measurement and aggregation methodology.

Any methodological differences must be documented before drawing comparative conclusions.

Documentation-only commits do not invalidate the original benchmark source revision.

Never claim production capacity from local simulated workloads.

## Current Limitations

- Application and load-generation containers share one physical laptop and Docker VM resources.
- Containerization does not eliminate physical resource contention.
- The standalone `scripts/monitor.py` utility measures host-wide CPU and RAM; the automated benchmark runner provides separate host and container resource monitoring.
- Resource measurements are sampled rather than continuously instrumented. Actual sampling intervals may differ from the intended cadence.
- Worker processes are not distributed application replicas.
- The controlled workloads use closed-loop virtual users rather than a fixed external request-arrival rate.
- Gateway images were rebuilt across benchmark suites. Matching Git revisions and dependency inventories do not establish identical image contents.
- The benchmark matrix uses simulated lightweight and blocking operations rather than actual LLM inference.
- Thread-pool contention is supported by observed performance behavior but has not been independently quantified through direct thread-pool instrumentation.
- Three repetitions per configuration provide an initial repeatability assessment but do not establish comprehensive statistical confidence.
- Fixed experiment ordering may introduce thermal, scheduling or time-dependent environmental effects.
- Phase 0 evidence has undergone summary-level verification; original request records and operational logs are retained separately for deeper investigation.
- Production-scale throughput, distributed rate-limiting performance, tenant isolation, inference-cost reduction and security detection effectiveness remain to be evaluated in subsequent phases.

These limitations define the interpretation boundaries of the Phase 0 baseline and do not invalidate the accepted controlled measurements.

## Development Status

| Component | Status |
|---|---|
| Methodology and host inventory | Documented |
| Historical k6 archive | Organized |
| Modular Locust workloads | Implemented and benchmarked |
| Hybrid smoke testing | Historical functional verification |
| Linux API container | Verified |
| Fully containerized benchmark topology | Verified |
| Digest-pinned images | Implemented |
| Container resource monitoring | Automated and verified |
| Final JSON statistics export | Diagnostic verification completed |
| Automated smoke-suite validation | Completed |
| Explicit container resource controls | Implemented and verified |
| Configurable worker configurations | Implemented and verified |
| Automated host and container monitoring | Implemented and verified |
| Benchmark orchestration | Implemented and verified |
| Measurement-window handling | Implemented and verified |
| Request-count reconciliation | Summary-level verification completed |
| Controlled performance baseline | Completed and accepted |
| Formal baseline evidence | Curated baseline and verification records preserved under `baseline/` |
| Phase 0 performance analysis | Completed |
| Future business KPI specification | Defined with proposed targets |
| Phase 0 engineering acceptance | Completed |
| Phase 0 integration into `main` | Completed |
| Phase 0 release publication | [v0.1.0](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0) |
| Production-representative benchmarking | Planned for subsequent phases |

---

**Engineering principle:** Measure before optimizing, preserve the evidence, and make only defensible performance claims.
