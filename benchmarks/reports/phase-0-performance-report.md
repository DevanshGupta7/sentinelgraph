# Phase 0 — Controlled Performance Report

Status: accepted at summary level, 2026-12-06. Benchmark source revision: `31c81dc3f8260114dc5ecf8419cecdee6be15e0e`. Environment: `SG-LOCAL-WIN-001`.

## Scope and protocol

Local containerized FastAPI gateway with simulated search and three-second blocking operations; no real AI inference. Eight suites, three fresh repetitions each, 100 closed-loop virtual users, spawn rate 10/s, 30 s warm-up after spawning, 180 s measurement, 60 s configured cooldown, AC/Turbo. Gateway 8 CPU / 3 GiB; Locust 4 CPU / 2 GiB. Worker counts are processes, not distributed replicas. Requests are classified by completion time; ramp, warm-up and drain excluded from steady-state metrics. See [methodology](../methodology.md), [runner](../runner.md) and [workloads](../workloads.md).

## Results

| ID | Scenario | Workers | Median RPS | Median P95 ms | Median P99 ms | Measured requests | Relative RPS range % | Gateway memory MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B01 | health | 1 | 330.953 | 2.281 | 3.145 | 178,722 | 0.0842 | 61.07 |
| B02 | search | 1 | 330.431 | 3.812 | 5.265 | 178,532 | 0.1716 | 60.57 |
| B03 | expensive | 1 | 13.333 | 7828.981 | 7882.271 | 7,200 | 0.0003 | 66.65 |
| B04 | expensive | 2 | 26.011 | 4488.350 | 4567.199 | 14,163 | 2.5416 | 168.50 |
| B05 | expensive | 4 | 30.255 | 3008.798 | 3010.239 | 16,341 | 0.0919 | 227.90 |
| B06 | expensive | 8 | 30.272 | 3008.357 | 3009.593 | 16,344 | 0.0921 | 396.80 |
| B07 | mixed | 1 | 66.844 | 3849.471 | 4119.588 | 35,917 | 1.7376 | 64.91 |
| B08 | mixed | 4 | 109.527 | 3003.808 | 3005.627 | 59,567 | 2.9316 | 228.50 |

All 24 runs passed; 506,786 measurement-window requests and 606,321 across all phases, zero observed failures in either scope. Total measured time 4,320.026 s. Percentiles are medians of individual run percentiles, not pooled percentiles. Memory is median of run-level sampled peaks. Relative range = (max RPS − min RPS)/median RPS × 100. All ranges below 10%.

## Measured engineering improvements

- B03 → B05: throughput +126.92%; P99 −61.81%, under fixed resource limits.
- B06 → B05: sampled peak gateway memory −42.57%; retained 99.95% of eight-worker throughput.
- B07 → B08: mixed throughput +63.85%; search endpoint median run-level P99 from 1363.791 ms to 6.491 ms (−99.52%).

Four workers are preferred among tested configurations for the 100-user blocking workload. One worker's throughput is consistent with an assumed 40-token thread pool and 3 s service time (40/3 ≈ 13.33 RPS); four and eight approach closed-loop demand (100/(3+0.3) ≈ 30.30 RPS). Thread occupancy was not measured directly. No production capacity or cost claim follows from these results.

## Evidence and provenance

[Baseline CSV](../baseline/phase-0-baseline.csv) and [verification report](../baseline/phase-0-verification.txt). All eight suites share source revision, recorded environment, limits, Locust image and gateway dependency inventory SHA-256 (`B9F69829BE72E26C51813CFB0504BD1D0FC0EA8DAAAA28997C9DFC19C9B26778`). Gateway image IDs differ across suites. The report records clean Git state and no remaining matching benchmark containers or networks. Original B01 on earlier revision is excluded from this baseline and retained locally. Raw logs and per-request records remain under ignored `artifacts/benchmarks/`; preserve a separate backup.

## Limitations

Single local machine, fixed suite order and non-randomized trials, B01 rerun later, potential thermal/background load variation, closed-loop demand, simulated endpoints, approximate two-second resource sampling, different gateway image IDs, and summary-level rather than raw-record audit. No assertion of production SLA, tenant isolation, actual AI cost reduction or distributed scalability. Re-baseline when workload, source, topology or environment changes. Compare like-for-like; distinguish baseline revision from later documentation commit.
