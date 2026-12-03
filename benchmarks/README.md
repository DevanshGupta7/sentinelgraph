# SentinelGraph — Performance Benchmarks

## Overview

This directory contains performance measurements, experimental methodologies, reference environments, baseline reports, and business KPI evaluations for SentinelGraph.

The objective is to establish reproducible engineering evidence for evaluating application performance, scalability, reliability, resource utilization, and future security and AI capabilities.

All performance claims must be supported by documented measurements and appropriately qualified experimental conditions.

## Benchmarking Standards

SentinelGraph follows a standardized performance evaluation methodology.

- [Benchmark methodology](methodology.md) — experimental protocols, workload definitions, performance metrics, and reporting requirements.
- [Benchmark environment](environment.md) — verified reference hardware, software, and execution configuration.

Historical exploratory measurements are preserved separately from newly conducted controlled benchmarks.

Performance results must identify their workload, application revision, execution environment, and relevant limitations.

Local development benchmarks must not be presented as controlled production-capacity measurements.

## Benchmarking Tools

| Tool | Purpose |
|---|---|
| Locust | HTTP workload generation |
| Uvicorn | Application serving and worker configurations |
| psutil | System resource monitoring |
| Python | Measurement processing and future automation |
| CSV and JSON | Structured result storage |

## Directory Structure

```text
benchmarks/
├── README.md
├── methodology.md
├── environment.md
├── baseline/
├── reports/
└── results/
```

| Path | Responsibility |
|---|---|
| `methodology.md` | Standard experimental methodology |
| `environment.md` | Reference benchmark environment |
| `baseline/` | Baseline benchmark definitions and related records |
| `reports/` | Analyzed benchmark reports |
| `results/` | Historical and raw benchmark measurements |

Supporting implementation files are located at:

- [`../load_tests/locustfile.py`](../load_tests/locustfile.py)
- [`../scripts/monitor.py`](../scripts/monitor.py)

The directory structure will evolve as benchmark management and automation are implemented.

## Current Workload

The current Locust implementation executes requests against the simulated expensive-operation endpoint.

| Parameter | Configuration |
|---|---|
| Endpoint | `POST /api/expensive` |
| Request payload | `{"query": "test"}` |
| User wait time | Randomized between 100 and 500 milliseconds |
| Active workload | 100% expensive-operation requests |

Historical search endpoint benchmarks may use different workload definitions.

The expensive-operation endpoint is a simulated workload and must not be represented as real LLM inference.

## Performance Metrics

Benchmark reports should record applicable metrics, including:

- Request throughput.
- Successful request throughput.
- Mean and median response times.
- P95 and P99 response latency.
- Request failures and error rates.
- System and application resource utilization where available.
- Worker or replica scaling efficiency.
- Phase-specific engineering and business KPIs.

## Result Classification

### Historical Exploratory Measurements

Measurements collected before adoption of the standardized benchmark methodology.

These results provide useful engineering observations but may lack complete experimental controls, repeatability, or environment metadata.

### Controlled Benchmark Measurements

Measurements collected using a documented workload, environment, application revision, and repeatable experimental procedure.

Controlled comparisons should isolate the primary independent variable and document deviations from the established methodology.

## Reporting Policy

- Preserve original measurements.
- Keep derived summaries separate from raw data.
- Never fabricate missing measurements or metadata.
- Distinguish measured results from acceptance targets.
- Report relevant limitations and sources of variability.
- Avoid selectively reporting favorable experiments.
- Do not claim production-level performance from local exploratory benchmarks.
- Support business impact claims with reproducible evidence.

## Current Limitations

Initial benchmarks use a local development environment.

The existing resource-monitoring script collects system-wide CPU and memory utilization rather than application-specific resource utilization.

The monitoring output file can be overwritten by subsequent runs and must be archived before reuse.

Local worker scaling is not equivalent to distributed gateway replica scaling.

## Development Status

| Component | Status |
|---|---|
| Benchmark methodology | Documented |
| Reference environment | Inventoried |
| Existing Locust workload | Available |
| System resource monitoring | Available with documented limitations |
| Historical measurement organization | Pending |
| Controlled benchmark automation | Planned |
| Initial baseline report | Pending |
| Phase 0 KPI evaluation | Pending |

---

**Engineering principle:** Measure before optimizing, preserve the evidence, and make only defensible performance claims.
