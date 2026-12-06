# SentinelGraph — Historical Benchmark Archive

## Overview

This directory preserves exploratory benchmark measurements collected before the adoption of SentinelGraph's standardized benchmarking methodology.

These records provide historical engineering context but are not the official controlled performance baseline.

## Available Evidence

| Record | Source | Tool |
|---|---|---|
| HIST-K6-001 | `k6/search-4workers-100users.json` | k6 |
| HIST-K6-002 | `k6/search-summary.json` | k6 |
| Supporting summary | `k6/search-summary.txt` | k6 |

The original filenames are preserved for traceability.

## Raw Benchmark Record

Inspection of the raw JSON measurements established the following:

| Metric | Value |
|---|---|
| Execution date | 2026-11-02 |
| HTTP method | POST |
| Endpoint | `/api/expensive` |
| Maximum configured virtual users | 100 |
| Worker count | 4, inferred from filename |
| Total requests | 6033 |
| HTTP 200 responses | 6032 |
| Failed requests | 1 |
| Mean latency | 3175.67 ms |
| Maximum latency | 59999.99 ms |
| Evidence classification | E1 — Historical exploratory evidence |

Despite the original filename containing the word `search`, the raw HTTP request tags identify the expensive-operation endpoint.

## Summary Benchmark Record

| Metric | Value |
|---|---|
| Total requests | 6186 |
| Failed requests | 1 |
| Throughput | 30.50544 requests/second |
| Mean latency | 3095.93 ms |
| Median latency | 3007.56 ms |
| P95 latency | 3038.98 ms |
| P99 latency | 3073.11 ms |
| Maximum latency | 59998.60 ms |
| Recorded execution duration | 202.78348 seconds |
| Evidence classification | E1 — Historical exploratory evidence |

## Evidence Discrepancies

The raw JSON and summary JSON contain different request counts and latency measurements.

Their association with the same benchmark execution has not been established. They must therefore remain separate evidence records until their provenance can be verified.

## Historical Locust Experiments

Original Locust exports from earlier exploratory experiments are unavailable.

Consequently, reconstructed Locust measurements are excluded from the official benchmark dataset.

Missing historical measurements must not be fabricated or substituted with estimates.

## Limitations

- Historical application revision is not established.
- Exact dependency versions are unknown.
- Benchmark hardware and power conditions are not fully verified for these artifacts.
- Repeated controlled measurements are unavailable.
- Resource-utilization measurements are unavailable.
- Workload configuration is incomplete.
- The simulated expensive-operation workload does not represent real LLM inference.

## Baseline Policy

SentinelGraph will establish its first formal controlled performance baseline using Locust and the verified reference environment SG-LOCAL-WIN-001.

Historical k6 measurements will remain archived separately and will not be used to calculate application performance improvement claims.

## Catalog

See [index.csv](index.csv) for the historical evidence inventory.
