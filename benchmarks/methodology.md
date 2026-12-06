# SentinelGraph — Benchmark Methodology

## 1. Purpose

This document establishes a standardized performance evaluation methodology for SentinelGraph, a distributed AI gateway and security intelligence platform.

The objectives are to:

- Establish reproducible application performance baselines.
- Evaluate throughput, latency, reliability, and resource utilization.
- Identify application and infrastructure bottlenecks.
- Evaluate scalability across application workers and future gateway replicas.
- Quantify engineering and business improvements.
- Support performance claims with reproducible experimental evidence.

Benchmark results must distinguish observed measurements from targets, estimates, and hypotheses.

## 2. Scope

Phase 0 benchmarking focuses on the existing FastAPI application, Uvicorn worker configurations, request-processing behavior, and local resource utilization.

Future phases will extend benchmarking to distributed rate limiting, token quotas, multi-tenant isolation, event processing, semantic caching, machine learning, graph intelligence, and GraphRAG.

Local baseline measurements must not be represented as production capacity measurements.

## 3. Benchmarking Tools

| Tool | Responsibility |
|---|---|
| Locust | HTTP workload generation and request statistics |
| Uvicorn | ASGI application serving |
| FastAPI | Application request processing |
| psutil | Host resource monitoring; process monitoring where implemented |
| Docker and Docker Compose | Container runtime and benchmark topology orchestration (planned for controlled runs) |
| Python | Benchmark automation and result processing |
| CSV and JSON | Structured measurement storage |
| Git | Application and benchmark revision tracking |

Additional tools may be introduced when justified by future architectural requirements.

## 4. Experimental Environment

Every controlled benchmark must record the hardware, operating system, software dependencies, application configuration, power configuration, and deployment topology.

Environment information is maintained in [environment.md](environment.md).

Each benchmark must additionally identify the exact environment used for that run.

## 5. Benchmark Categories

### 5.1 Baseline Testing

Establish the initial application performance against which subsequent changes can be evaluated.

### 5.2 Load Testing

Evaluate application behavior under defined expected workloads.

### 5.3 Stress Testing

Increase workload intensity to investigate saturation, latency degradation, and resource constraints.

### 5.4 Spike Testing

Evaluate application behavior during sudden changes in traffic intensity.

### 5.5 Soak Testing

Evaluate sustained resource utilization, stability, and possible memory growth over extended execution periods.

### 5.6 Failure Recovery Testing

Evaluate application and infrastructure behavior during dependency failures, service interruptions, and recovery.

Only benchmark categories relevant to the current implementation are required.

## 6. Workload Specification

Each benchmark scenario must document:

- Scenario identifier and description.
- HTTP endpoints and methods.
- Request payloads and representative payload sizes.
- Request headers where relevant, excluding secrets.
- Target virtual user count.
- User spawn rate.
- User wait-time configuration.
- Task weights and workload distribution.
- Request timeout behavior.
- Connection reuse configuration where relevant.
- Warm-up duration.
- Measurement duration.
- Cool-down conditions.
- Number of independent repetitions.
- Server worker or replica count.
- Load-generation topology.

Locust virtual user count, spawn rate, and request throughput are distinct metrics.

The spawn rate represents users started per second and must not be reported as HTTP requests per second.

## 7. Standard Experimental Protocol

The following configuration is the proposed default for new controlled Phase 0 benchmarks.

| Parameter | Default |
|---|---|
| Warm-up | 30 seconds after reaching target users |
| Measurement window | 180 seconds |
| Independent repetitions | 3 |
| Cool-down | At least 60 seconds or until stable |
| Resource monitoring interval | 1 second |
| Application reload | Disabled |
| Power source | AC power |
| Load generator | Locust |
| Initial topology | Separate Linux API and Locust containers on a local Compose network (planned; verify in Task 3) |
| Result aggregation | Median and range across independent runs |

Deviations from these defaults must be documented with an engineering justification.

Hybrid Windows API / Linux Locust smoke tests validate workload compatibility only. Formal baseline runs will use the verified fully containerized topology. Record image digests, runtime versions, Docker VM resources, container limits and network topology. Do not compare results across different topologies as controlled improvements.

Start the measurement window only after target users are reached and warm-up completes. Define how statistics are reset or filtered, how in-flight requests at boundaries are counted, and how shutdown/drain observations are separated. Full-run cumulative statistics must not be mislabeled as steady-state results. Use actual elapsed measurement time for throughput. Record failed or interrupted runs and any exclusion rationale; do not silently discard them.

### Execution Procedure

1. Verify the benchmark configuration and application revision.
2. Record the experimental environment.
3. Minimize unrelated background workload.
4. Start the application with the intended configuration.
5. Verify application health.
6. Start resource monitoring.
7. Ramp up the load generator to the target user count.
8. Complete the defined warm-up period.
9. Collect measurements during the observation window.
10. Export raw measurements and relevant logs.
11. Stop the workload and allow the system to recover.
12. Repeat the experiment according to the defined repetition count.
13. Analyze representative results and run-to-run variability.

Preserve observations from ramp-up, warm-up, steady-state measurement, and cool-down where available. Identify the primary measurement window explicitly.

## 8. Controlled Experimental Variables

A controlled comparison should isolate the effect of the primary independent variable.

Examples of independent variables include:

- Uvicorn worker count.
- Gateway replica count.
- Rate limiter implementation.
- Cache implementation.
- Event processing configuration.

Dependent variables include throughput, latency, error rates, and resource utilization.

Controlled variables should include hardware, application configuration, workload characteristics, dependency versions, measurement duration, and relevant infrastructure settings.

Comparisons involving multiple changed variables must document those differences and avoid attributing improvements to a single component without supporting evidence.

## 9. Technical Metrics

### 9.1 Throughput

Completed requests divided by the measurement duration in seconds.

Report both total completed request throughput and successful request throughput where relevant.

### 9.2 Latency

Record:

- Mean response time.
- Median response time (P50).
- P90 latency.
- P95 latency.
- P99 latency.
- Maximum observed latency.

Client-observed HTTP latency and application-internal processing duration must be distinguished.

### 9.3 Reliability

Record:

- Total requests.
- Successful requests.
- Failed requests.
- Error rate.
- Timeouts.
- HTTP response status distribution where available.

Expected security policy rejections must be distinguished from unexpected application or infrastructure failures.

### 9.4 Resource Utilization

Record where available:

- System-wide CPU utilization.
- Application-process CPU utilization.
- Load-generator CPU utilization.
- System memory utilization.
- Application process memory utilization.
- Peak resource consumption.

Document CPU percentage conventions, container CPU limits, sampling scope, memory measurement methods and units. Distinguish host-wide usage from container-specific usage; process-level measurements are not yet implemented in the existing monitor.

### 9.5 Scaling

For comparable workloads:

Speedup = Multi-worker throughput / Single-worker throughput

Scaling efficiency (%) = Multi-worker throughput / (Worker count × Single-worker throughput) × 100

Local worker scaling must not be represented as distributed replica scaling.

## 10. Business KPI Evaluation

Business KPI definitions and acceptance criteria will be maintained separately for each development phase.

Future business metrics may include:

- Unauthorized or abusive requests prevented.
- Inference calls avoided through caching.
- Token consumption and estimated inference costs.
- Threat detection recall and false-positive rate.
- Security investigation efficiency.

Metrics must use documented baselines, clearly defined denominators, comparable evaluation conditions, and reproducible evidence.

Phase 0 establishes foundational measurements. It does not yet demonstrate the effectiveness of unimplemented security or AI functionality.

## 11. Result Management

Benchmark results should preserve:

- Unique run identifier.
- Benchmark scenario identifier.
- Application commit hash.
- Load-test configuration or revision.
- Timestamp and environment reference.
- Raw workload statistics.
- Resource utilization measurements.
- Relevant errors and logs.
- Derived summary metrics.
- Known limitations.

Raw measurements must not be overwritten by derived summaries.

Multiple independent runs should remain distinguishable.

Percentiles should be calculated from appropriate request distributions. Percentiles from separate runs must not be averaged and presented as a pooled request percentile.

## 12. Historical Measurements

Historical exploratory benchmarks will be retained as engineering evidence.

Historical results may lack complete environment metadata, controlled workloads, repeated measurements, or raw request distributions.

Missing information must be explicitly identified as unknown or not recorded.

Historical measurements must not be retroactively described as controlled experiments. Existing k6 raw and summary records have differing request counts and must remain separate unless their provenance is reconciled. Original historical Locust exports are unavailable; reconstructed values are excluded from the official baseline. Smoke-test outputs are not controlled benchmark results.

## 13. Validity and Limitations

Initial benchmarks are performed in a local development environment.

Potential limitations include:

- Shared application and load-generator resources.
- Host operating system and Docker VM/container scheduling.
- Laptop CPU frequency and thermal variation.
- Background application activity.
- Differences between native, hybrid and fully containerized execution.
- Simulated application workloads.
- Load-generator throughput limitations and closed-loop workload pacing; fixed virtual users do not imply fixed offered RPS.
- Limited experiment duration.
- Absence of production network conditions.

The expensive-operation endpoint contains an intentional execution delay and does not represent real LLM inference or production computational complexity.

These limitations must accompany relevant performance claims.

## 14. Reproducibility

A benchmark should be reproducible using:

- A known application revision.
- Documented software dependencies.
- A versioned workload configuration.
- Explicit application startup commands.
- Defined benchmark parameters.
- Recorded environment characteristics.
- Accessible raw measurements or reproducible result-generation procedures.

Uncontrolled historical measurements should be preserved but labeled appropriately.

## 15. Reporting Principles

All benchmark reports must:

- Distinguish measured values from acceptance targets.
- Identify the experiment configuration.
- Document relevant limitations.
- Retain the connection between summaries and source measurements.
- Report repeated-run variability when available.
- Avoid unsupported performance and business claims.
- Explain unexpected outcomes and potential bottlenecks.
- Avoid selectively reporting only favorable measurements.

## References

- [Locust Documentation](https://docs.locust.io/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [psutil Documentation](https://psutil.readthedocs.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Engineering principle:** Every performance claim must be measurable, traceable, reproducible, and appropriately qualified.
