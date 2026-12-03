# SentinelGraph — Historical Benchmark Records

## Overview

This directory catalogs exploratory performance measurements collected before adoption of SentinelGraph's standardized benchmark methodology.

Historical measurements are retained to preserve engineering observations and provide context for subsequent controlled experiments.

## Historical Environment

The November 1, 2026 experiments were associated with an older Windows laptop using an Intel Core i5-8300H processor.

Environment reference:

[SG-LOCAL-WIN-000](../../environments/SG-LOCAL-WIN-000/environment.md)

This environment differs from the current reference benchmark machine.

## Benchmark Catalog

The [benchmark index](index.csv) contains reconstructed records of historical experiments.

Each record identifies the available workload configuration, worker count, virtual user count, throughput, mean latency, evidence classification, and measurement source.

The catalog is derived from historical project discussions and must not be treated as an original Locust export.

## Evidence Classification

| Level | Description |
|---|---|
| E0 | Unverified historical record |
| E1 | Historical exploratory measurement with inspected supporting evidence |
| E2 | Controlled and reproducible benchmark |
| E3 | Controlled production-representative benchmark |

Evidence classifications describe the completeness and reliability of supporting experimental records, not whether a benchmark produced favorable performance results.

## Naming Convention

Benchmark identifiers follow:

```
SG-<date>-<workload>-<workers>-<users>-<run>
```

Example:

```
SG-20261101-EXP-W01-U020-R01
```

Historical identifiers are assigned for cataloging and do not establish that the original runs followed the current standardized experimental protocol.

## Historical Expensive-Endpoint Experiments

The recovered records contain nine configurations involving:

- One, two, and four Uvicorn workers.
- Twenty, fifty, and one hundred Locust virtual users.
- A simulated expensive-operation workload.
- Local execution of both the application and load generator.

The original workload definition and raw results require further inspection.

## Historical Search Experiments

Additional search workload results exist or have been identified in the repository.

These records will be inspected and registered separately from expensive-operation benchmarks.

## Missing Metadata

Where unavailable, historical records must explicitly leave the following information unknown:

- Application revision.
- Dependency versions.
- Request count.
- Failure count and error rate.
- P95 and P99 latency.
- Test duration.
- User spawn rate.
- Warm-up duration.
- Steady-state observation window.
- Resource utilization.
- Original workload implementation.
- Power and thermal conditions.

Unknown values must not be replaced with zero or inferred from the current environment.

## Preservation Policy

- Retain original measurements without modification.
- Keep reconstructed records separate from raw benchmark exports.
- Preserve unfavorable and unexpected observations.
- Document discrepancies between historical notes and original artifacts.
- Do not claim that exploratory measurements satisfy the current controlled benchmark methodology.
- Do not attribute performance differences across different hardware environments exclusively to application changes.

## Current Status

The historical benchmark catalog has been initialized from recovered project discussions.

Original benchmark artifacts and additional search measurements require inspection and reconciliation before the historical evidence inventory is considered complete.
