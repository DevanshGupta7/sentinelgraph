# SentinelGraph — Performance Benchmarks

## Overview

This directory contains performance evaluation protocols, environment records, workloads, historical measurements, baseline reports and phase-specific KPI evidence. Claims must be measurable, traceable and appropriately qualified.

## Benchmarking Standards

- [Methodology](methodology.md): controlled experimental protocol, metrics and reporting policy.
- [Environment](environment.md): verified reference host and Docker runtime inventory.
- [Workloads](workloads.md): modular Locust scenarios and smoke-test commands.
- [Historical archive](results/historical/README.md): exploratory k6 evidence and limitations.
- [Historical index](results/historical/index.csv): evidence catalog.

## Tools

| Tool | Responsibility |
|---|---|
| Locust | HTTP workload generation |
| FastAPI and Uvicorn | Application execution |
| Docker and Compose | Containerized load generation and planned controlled topology |
| psutil | Existing host-wide monitoring |
| Python | Measurement processing and planned automation |
| CSV and JSON | Structured result storage |
| Git | Revision tracking |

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

The historical environment records incomplete provenance; the current environment records the verified host. Baseline definitions and analyzed reports will be added as controlled experiments are implemented. Generated smoke-test artifacts live under the ignored `artifacts/benchmarks/` directory; durable formal evidence storage will be established in Task 3.

Implementation: [`load_tests/locustfile.py`](../load_tests/locustfile.py), [`load_tests/scenarios/`](../load_tests/scenarios/), [`compose.benchmark.yml`](../compose.benchmark.yml), and [`scripts/monitor.py`](../scripts/monitor.py).

## Current Workloads

HealthUser, SearchUser, ExpensiveUser and MixedUser are implemented. All four have been discovered in Docker. The supplied ExpensiveUser smoke-test CSV records 43 requests and zero failures; remaining runtime evidence is pending review. The expensive endpoint simulates delay, not LLM inference.

## Execution Topology

Task 2 uses native Windows API execution and Linux Locust through Docker Desktop. Task 3 will establish fully containerized API and Locust execution on a dedicated Compose network. Task 4 will establish the first controlled baseline. These topologies must not be treated as equivalent experimental conditions.

## Evidence Classification

| Level | Meaning |
|---|---|
| E0 | Unverified historical record |
| E1 | Historical exploratory record with inspected supporting evidence |
| E2 | Controlled reproducible benchmark |
| E3 | Controlled production-representative benchmark |

Historical raw and summary k6 records disagree and remain separate. Earlier Locust exports are unavailable; screenshots, if recovered, are exploratory evidence. Smoke tests validate functionality and are excluded from the formal baseline.

## Performance and Reporting Policy

Report total and successful throughput, latency distributions, failures, resource utilization where available, scaling efficiency and phase-specific KPIs. Preserve raw evidence separately from derived metrics, record unknown metadata explicitly, distinguish measured values from targets, and retain unfavorable results. Never claim production capacity from local simulated workloads.

## Current Limitations

Both services share one physical laptop. The existing monitor collects host-wide CPU and RAM, overwrites its CSV and does not measure containers separately. Worker processes are not distributed replicas. Container monitoring and measurement-window automation are planned, not implemented.

## Development Status

| Component | Status |
|---|---|
| Methodology and host inventory | Documented |
| Historical k6 archive | Organized |
| Modular Locust scenarios | Implemented; class discovery verified |
| Hybrid smoke testing | ExpensiveUser evidence supplied; other evidence pending |
| Fully containerized benchmark infrastructure | Planned for Task 3 |
| Controlled baseline | Pending Task 4 |
| Phase 0 KPI evaluation | Pending |

**Engineering principle:** Measure before optimizing, preserve the evidence, and make only defensible performance claims.
