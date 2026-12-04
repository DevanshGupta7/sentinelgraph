# SentinelGraph — Performance Benchmarks

## Overview

This directory contains performance evaluation protocols, environment records, workloads, historical measurements, baseline reports and phase-specific KPI evidence. Claims must be measurable, traceable, reproducible and appropriately qualified.

## Benchmarking Standards

- [Methodology](methodology.md): controlled experimental protocol, metrics and reporting policy.
- [Environment](environment.md): verified reference host, Docker runtime inventory and benchmark topology.
- [Workloads](workloads.md): modular Locust scenarios and smoke-test commands.
- [Automated benchmark runner](runner.md) — execution, measurement lifecycle, resource monitoring and artifact management.
- [Historical archive](results/historical/README.md): exploratory k6 evidence and limitations.
- [Historical index](results/historical/index.csv): evidence catalog.

## Tools

| Tool | Responsibility |
|---|---|
| Locust | HTTP workload generation and benchmark statistics collection |
| FastAPI and Uvicorn | Application execution |
| Docker and Compose | Fully containerized application and load-generation infrastructure |
| Docker Stats | Container-level resource monitoring |
| psutil | Existing host-wide resource monitoring |
| Python | Measurement processing and planned benchmark automation |
| CSV and JSON | Structured result storage and derived performance metrics |
| Git | Source revision tracking and benchmark provenance |

## Directory Structure

```text
benchmarks/
├── README.md
├── methodology.md
├── environment.md
├── workloads.md
├── environments/
│   ├── SG-LOCAL-WIN-000/environment.md
│   └── SG-LOCAL-WIN-001/pip-freeze-2026-12-03.txt
├── baseline/
├── reports/
└── results/
    └── historical/
        ├── README.md
        ├── index.csv
        └── k6/
```

The historical environment records incomplete provenance; the current environment records the verified reference host and container infrastructure.

Baseline definitions and analyzed reports will be added as controlled experiments are implemented.

Generated smoke-test artifacts live under the ignored `artifacts/benchmarks/` directory. Durable formal evidence storage will be established during Task 3.

Implementation:

- [`load_tests/locustfile.py`](../load_tests/locustfile.py)
- [`load_tests/scenarios/`](../load_tests/scenarios/)
- [`compose.benchmark.yml`](../compose.benchmark.yml)
- [`scripts/monitor.py`](../scripts/monitor.py)

## Current Workloads

The following modular Locust workloads are implemented:

| Workload | Purpose | Functional status |
|---|---|---|
| `HealthUser` | Lightweight health endpoint evaluation | Smoke tested |
| `SearchUser` | Simulated search workload evaluation | Smoke tested |
| `ExpensiveUser` | Simulated high-latency operation evaluation | Smoke tested |
| `MixedUser` | Concurrent heterogeneous workload evaluation | Smoke tested |

All four workloads have been discovered and exercised through Docker-based Locust execution.

Fully containerized smoke tests demonstrated successful endpoint coverage and zero reported request failures under the tested workload conditions.

The initial CSV-based smoke suite exposed a discrepancy between periodic CSV statistics and final request counts, together with a Locust CSV writer shutdown exception. A native final JSON export has been successfully evaluated as an alternative statistics source. Final automated smoke-suite validation remains pending.

The expensive endpoint simulates processing delay, not actual LLM inference. These workloads must not be interpreted as production AI inference benchmarks.

## Execution Topology

### Task 2 — Hybrid Topology (Historical)

The initial smoke-test environment used native Windows API execution and Linux-based Locust execution through Docker Desktop.

Locust accessed the API through `http://host.docker.internal:8000`.

This topology is retained as historical engineering context.

### Task 3 — Fully Containerized Topology (Current)

The SentinelGraph API and Locust run in separate Linux containers managed through `compose.benchmark.yml`.

| Component | Configuration |
|---|---|
| Compose project | `sentinelgraph-benchmark` |
| Application service | `gateway` |
| Application image | `sentinelgraph:benchmark` |
| Load generator service | `locust` |
| Locust image | `locustio/locust:2.47.0` |
| Network | Docker Compose bridge network |
| Application target | `http://gateway:8000` |
| Application host port publication | None |
| Application workers | 1 by default |
| Image provenance | Digest-pinned base image references |
| Artifact storage | Host bind mount |

The fully containerized topology has been functionally verified and is the intended reference environment for controlled Phase 0 benchmarks.

Container-level resource monitoring has been manually verified. Automated monitoring, resource allocation controls, benchmark orchestration and formal measurement-window handling remain pending.

### Task 4 — Controlled Performance Baseline (Planned)

Task 4 will establish the first controlled performance baseline using the finalized benchmark infrastructure and documented experimental methodology.

Native loopback, hybrid container-to-host networking and fully containerized bridge networking represent distinct experimental conditions. Measurements from these environments must not be treated as directly equivalent without appropriate controls.

## Evidence Classification

| Level | Meaning |
|---|---|
| E0 | Unverified historical record |
| E1 | Historical exploratory record with inspected supporting evidence |
| E2 | Controlled reproducible benchmark |
| E3 | Controlled production-representative benchmark |

Historical raw and summary k6 records disagree and remain separate. Earlier Locust exports are unavailable; screenshots, if recovered, are exploratory evidence.

Smoke tests validate infrastructure and workload functionality and are excluded from the formal controlled performance baseline.

Successful smoke testing does not establish maximum throughput, production capacity, scaling efficiency or sustained performance guarantees.

## Performance and Reporting Policy

Report total and successful throughput, latency distributions, failures, resource utilization where available, scaling efficiency and phase-specific KPIs.

Benchmark reporting must:

- Preserve raw evidence separately from derived metrics.
- Record source revisions, image identities and experimental configurations.
- Record unknown metadata explicitly.
- Verify final statistics and artifact consistency.
- Distinguish measured values from targets.
- Retain unfavorable and failed benchmark results.
- Document experimental limitations.
- Avoid unsupported performance improvement claims.

Never claim production capacity from local simulated workloads.

## Current Limitations

- Application and load-generation containers share one physical laptop and Docker VM resources.
- Containerization does not eliminate physical resource contention.
- The existing `psutil` monitor collects host-wide CPU and RAM, overwrites its CSV and does not measure containers separately.
- Container-level resource monitoring has been manually verified but is not yet automated.
- Explicit per-container resource limits and controlled worker configurations remain to be finalized.
- Worker processes are not distributed application replicas.
- Automated benchmark orchestration and measurement-window handling remain planned.
- Final benchmark artifact validation requires completion.
- No official controlled performance baseline has been established.

## Development Status

| Component | Status |
|---|---|
| Methodology and host inventory | Documented |
| Historical k6 archive | Organized |
| Modular Locust workloads | Implemented |
| Hybrid smoke testing | Historical functional verification |
| Linux API container | Verified |
| Fully containerized benchmark topology | Verified |
| Digest-pinned images | Implemented |
| Container resource monitoring | Manually verified |
| Final JSON statistics export | Diagnostic verification completed |
| Automated smoke-suite validation | In progress |
| Explicit container resource controls | Pending |
| Automated monitoring | Planned |
| Benchmark automation | Planned |
| Controlled baseline | Pending Task 4 |
| Phase 0 KPI evaluation | Pending |

**Engineering principle:** Measure before optimizing, preserve the evidence, and make only defensible performance claims.
