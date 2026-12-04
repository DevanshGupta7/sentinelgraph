# SentinelGraph benchmark runner

The host runner (`scripts/run_benchmark.py`) uses the existing `compose.benchmark.yml` and Linux Locust workloads. No additional services or packages are required beyond the existing development requirements and Docker images. `load_tests/benchmark_worker.py` runs only in the Locust container. The previous manual UI and Locust CLI remain available, and `scripts/monitor.py` is not used by this runner.

## Running

Run from the repository root with Docker Desktop running, the Windows development environment activated, and a clean committed Git working tree. Stop unrelated benchmark/development services and avoid concurrent benchmark suites. The shared `sentinelgraph:benchmark` image tag must not be rebuilt by another process while a suite runs.

Functional validation (not a baseline):

```powershell
python scripts/run_benchmark.py --scenario expensive --workers 1 --users 5 --spawn-rate 1 --warmup 5 --duration 20 --repetitions 1 --cooldown 0 --smoke
```

Controlled protocol (record the actual AC power source and PredatorSense operating mode; replace the example mode with the verified mode):

```powershell
python scripts/run_benchmark.py --scenario expensive --workers 4 --users 100 --spawn-rate 10 --warmup 30 --duration 180 --repetitions 3 --cooldown 60 --power-source ac --power-mode "Performance"
```

The default resource limits remain gateway 8 CPUs/3 GiB and Locust 4 CPUs/2 GiB. Worker count is the independent variable. Formal runs use at least 30 seconds of warm-up after spawning, 180 seconds of measurement, three repetitions and 60 seconds of cooldown between repetitions. Shortened trials require `--smoke`. The cooldown is fixed; confirm thermal stability and extend if necessary. `--environment-id` defaults to SG-LOCAL-WIN-001; change it when the reference environment changes. A recorded power mode is a user observation, not a hardware measurement.

## Measurement rules

- One fresh gateway and one Locust process per repetition, isolated in a unique Compose project. The gateway image is built once per suite from the clean committed revision; exact image IDs, image metadata, package inventories, Docker configuration and host metadata are preserved.
- The Locust spawning-complete event starts warm-up. A monotonic clock governs the measurement duration. A completion-based window includes all HTTP request events completed inside the measurement interval, including requests begun during warm-up but completed inside it. Completions before or after the interval are excluded. A 15-second stop timeout permits in-flight tasks to finish during drain; it does not guarantee every started request completes. Counts represent observed completion events, not offered request rate.
- `requests.csv` stores full-run per-request latencies and phases. `window.json` records actual elapsed measurement duration, wall-clock boundaries, counts, failures and lifecycle validation. Only measurement-phase rows feed the official latency and throughput statistics. P50/P90/P95/P99 use nearest-rank percentiles on recorded response times, including failed completions; goodput excludes failures. Response-body correctness is not currently validated by the existing scenarios.
- `resources.csv` stores host CPU/memory and separate Docker container samples, with sampling start/end timestamps. `docker-stats.jsonl` preserves raw Docker CLI samples. The cadence targets one second but can be slower; resource summaries select intervals wholly inside the estimated measurement window. Host/VM clock offset is estimated using a gateway probe, with half-round-trip uncertainty. Clock drift, Docker CLI sample timing and rounded memory units limit precision. Host CPU percent and container CPU percent have different conventions; Docker 100% roughly corresponds to one logical CPU of execution. Linux Docker CLI memory usage excludes certain cache usage. Host memory is total minus available.
- `result.json` stores per-run request and resource summaries plus validity and pass status. `summary.json` retains every attempted repetition and medians/ranges of valid-run metrics. Median of per-run P99 values is not a pooled P99. A valid measured run with request failures is retained but fails the suite's reliability criterion. Infrastructure failures stop the suite; incomplete suites are not accepted baselines. Locust CPU warnings should be examined before making capacity claims.
- Normal cleanup removes only the suite's project containers and network. Raw artifacts remain. Abrupt termination or a Docker daemon failure may require manual cleanup. Check the project name in the suite summary before removing resources. Do not run global pruning commands.

## Artifacts

Results live under `artifacts/benchmarks/<scenario>-w<workers>-u<users>-<UTC timestamp>-<id>/`. The suite contains `summary.json`, resolved Compose configuration, image inspections, dependency snapshots and build/runtime metadata. Each `run-XX/` contains `requests.csv`, `window.json`, `resources.csv`, `docker-stats.jsonl`, `gateway.log`, `locust.log`, and `result.json` for successful runs. Failed runs may have partial files; retain them. These files replace neither the historical k6 archive nor earlier smoke-test artifacts. Do not commit generated artifacts. Review raw logs and resolved configuration for sensitive information before sharing.

The runner is a local Phase 0 tool, not a distributed production-capacity test system. Periodic gateway health checks remain enabled and affect server resource use, but are not included in Locust's own request counts. Locust itself can become CPU-bound; the four-CPU container limit does not make one local Locust process use four CPUs. Full dependency locking, distributed load generation, advanced observability, and production reliability testing are deferred.
