# SentinelGraph — Benchmark Workloads

## Scope

The Phase 0 workloads are synthetic HTTP scenarios, not production traffic or real LLM inference. The source is in [`../load_tests/scenarios/`](../load_tests/scenarios/) and the entry point is [`../load_tests/locustfile.py`](../load_tests/locustfile.py).

## Shared Configuration

| Parameter | Value |
|---|---|
| User type | HttpUser |
| Model | Closed-loop, sequential request and wait |
| Wait time | Uniform random 0.1–0.5 seconds |
| Expected mean wait | 0.3 seconds |
| HTTP client timeout | 10 seconds; not a guaranteed total wall-clock deadline |
| POST payload | `{"query": "test"}` |
| Response validation | Default Locust HTTP success/failure handling; no explicit response-body assertions |

## Scenarios

| Class | Endpoint | Purpose |
|---|---|---|
| HealthUser | GET /health | Lightweight HTTP handling |
| SearchUser | POST /api/search | Simulated search and request logging |
| ExpensiveUser | POST /api/expensive | Synchronous handler with intentional three-second sleep; concurrency and queuing |
| MixedUser | All three endpoints | Synthetic mixed traffic |

MixedUser selects health, search and expensive tasks with weights 1, 7 and 2 respectively (expected selection probabilities 10%, 70%, 20%). Observed completion proportions may differ. These weights are not customer-derived.

## Task 2: Hybrid Smoke Tests

Start the Windows API separately. With Docker Desktop running, execute from the repository root:

```powershell
docker compose -f compose.benchmark.yml run --rm locust -f load_tests/locustfile.py --list

docker compose -f compose.benchmark.yml run --rm locust -f load_tests/locustfile.py --headless --host http://host.docker.internal:8000 -u 5 -r 1 -t 30s --stop-timeout 15 HealthUser
```

Repeat independently for SearchUser, ExpensiveUser and MixedUser. Verify positive request counts, zero unexpected failures and exceptions, and all intended endpoints exercised. Check payload and response contracts separately. Smoke tests are not formal performance benchmarks.

## Verification Status (2026-12-04)

All four scenario classes were discovered in the Linux Locust container (2.47.0). The supplied ExpensiveUser CSV records 43 requests, zero failures and 1.378565 requests/s. Other scenario execution summaries and the complete report inventory were not supplied. The search and expensive route source accesses `request.query`; the model constraints were not included in the review bundle.

## Formal Baseline

Task 3 will establish separate Linux API and Locust containers, configurable workers, resource monitoring and automated measurement-window handling. Task 4 will execute controlled runs under [methodology.md](methodology.md) using the recorded [environment](environment.md). Do not treat smoke-test statistics or historical k6 records as the formal baseline.
