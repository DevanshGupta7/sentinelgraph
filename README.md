# SentinelGraph

**Distributed AI Gateway & Security Intelligence**

[![CI workflow](https://github.com/DevanshGupta7/sentinelgraph/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DevanshGupta7/sentinelgraph/actions/workflows/ci.yml?query=branch%3Amain)
![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-Gateway-009688)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![Phase 0](https://img.shields.io/badge/Phase%200-Completed-brightgreen)
![Phase 1](https://img.shields.io/badge/Phase%201-In%20progress-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Release](https://img.shields.io/github/v/release/DevanshGupta7/sentinelgraph)](https://github.com/DevanshGupta7/sentinelgraph/releases/latest)

An engineering-first platform designed to protect AI APIs, control inference expenditure, isolate tenant workloads, and turn security telemetry into actionable, evidence-backed investigations.

> **Development status:** Phase 0 engineering foundation and controlled performance benchmark baseline are complete. The foundation has been integrated into `main` and published as [v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0). Phase 1 is in progress on `feature/tenant-persistence`. Section B introduces PostgreSQL-backed identity, policy and audit persistence, and database-level tenant isolation. Local verification of the corrected implementation is complete; CI confirmation, final maintainer approval and integration into `main` remain separate gates. API-key authentication, application authorization, distributed security, multi-tenant inference, AI caching, threat detection and GraphRAG remain planned capabilities.

## Contents

- [Problem and objective](#problem-and-objective)
- [Current capabilities](#current-capabilities)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Quick start](#quick-start)
- [API reference](#api-reference)
- [Verified performance baseline](#verified-performance-baseline)
- [Reproduce the benchmarks](#reproduce-the-benchmarks)
- [Testing and quality](#testing-and-quality)
- [Business and engineering KPIs](#business-and-engineering-kpis)
- [Development roadmap](#development-roadmap)
- [Repository structure](#repository-structure)
- [Documentation](#documentation)
- [Security and limitations](#security-and-limitations)
- [Contributing](#contributing)
- [License](#license)
- [Author](#author)

## Problem and objective

AI-backed applications face a combination of operational and security challenges:

| Challenge | Intended SentinelGraph response |
|---|---|
| Bursty or abusive traffic exhausts shared capacity | Atomic distributed admission control and rate limiting |
| Unbounded inference requests increase expenditure | Per-tenant token budgets and quota enforcement |
| Repeated semantically similar requests incur unnecessary provider calls | Quality-gated, tenant-scoped semantic caching |
| Expensive requests delay lightweight operations | Measured concurrency tuning and workload protection |
| Coordinated abuse spans accounts, IPs and API keys | Graph-based relationships and ML-assisted detection |
| Fragmented security events slow investigation | Evidence-backed GraphRAG investigations |

The objective is to build a single gateway and security intelligence platform whose benefits can be evaluated against explicit baselines. Cost reduction, detection accuracy and investigation speed will be measured as the corresponding features are implemented, not assumed from architectural choices.

## Current capabilities

### Implemented in Phase 0

- Modular FastAPI application with separate routes, settings, models and middleware.
- Centralized environment configuration and request logging with request IDs and durations.
- Health, simulated lightweight search and simulated blocking-workload endpoints.
- Containerized development and isolated benchmark environments.
- Automated unit, integration and middleware tests, Ruff and coverage reporting.
- GitHub Actions CI and documented contribution workflow.
- Locust workload scenarios, automated benchmark lifecycle management and host/container resource sampling.
- Preserved historical experiments and a verified controlled performance baseline.

### Implemented in Phase 1 — Section B (feature branch)

- PostgreSQL 18.7 relational persistence with five business tables: tenants, service accounts, API keys, tenant policies and audit events.
- Asynchronous SQLAlchemy and Psycopg 3 integration, bounded pooling, session/transaction lifecycle and version-controlled Alembic migrations.
- Five distinct database roles for bootstrap administration, migrations, runtime, restricted authentication lookup and management.
- Tenant ownership constraints, transaction-local tenant context and forced PostgreSQL row-level security (RLS) as defense in depth.
- Fresh database verification, including correction of a bootstrap defect where authentication and management roles were missing.

**Local verification (2026-12-24):** corrected implementation revision `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`, migration head `d85604afac35`.

| Check | Observed result |
|---|---|
| Application regression (including lifecycle and endpoint integration) | 104/104 tests passed, 1.02 s |
| Measured application statement and branch coverage | 100.00% (235 statements, 16 branch destinations) |
| Fresh PostgreSQL isolation suite | 23/23 passed, 0.83 s |
| Fresh upgrade and schema drift | Both revisions applied; current=head; no new upgrade operations |
| Ruff and dependency consistency | Passed |

The test scopes are separate; B7 alone measures 21% app coverage because it targets the database boundary. The post-fix application run used a stricter local 100% threshold; the current approved default is 90%. No GitHub Actions result is inferred from these local logs. See [Section B verification](docs/verification/phase-1/section-b/verification.md) and [tenant isolation](docs/security/tenant-isolation.md).

### Planned functionality

API-key authentication and application-level authorization, distributed Redis rate limiting, token isolation, Kafka event delivery, semantic caching, ML anomaly detection, Neo4j graph intelligence, GraphRAG, production observability and deployment. These are roadmap items, not current API capabilities.

## Architecture

### Implemented request flow

```mermaid
flowchart LR
    C[Client / Locust] --> U[Uvicorn workers]
    U --> F[FastAPI application]
    F --> M[Request logging middleware]
    M --> H[GET /health]
    M --> S[POST /api/search]
    M --> E[POST /api/expensive]
    H --> R[HTTP response]
    S --> R
    E --> R
    M -. request telemetry .-> L[Application logs]
```

### Implemented Section B persistence boundary

```mermaid
flowchart LR
    API["FastAPI"] --> SQL["Async SQLAlchemy / Psycopg 3"]
    SQL -->|"sg_runtime / pooled sessions"| PG[("PostgreSQL")]
    Boot["Bootstrap / sg_admin"] -->|"Roles and schema"| PG
    Migrate["Alembic / sg_migrator"] -->|"Versioned migrations"| PG
    PG --> RLS["Constraints and forced RLS"]
    RLS --> Rows["Identity, policy and audit data"]
    Auth["Future authentication"] -.->|"sg_auth / restricted lookup"| PG
    Manager["Future management"] -.->|"sg_manager"| PG
```

The normal API receives only its runtime URL; migration and administrative privileges stay separate. The auth and management roles are provisioned, but their application workflows are not implemented. B7 validates real PostgreSQL behavior using synthetic trusted tenant context. See [Database Architecture](docs/architecture/database-architecture.md).

### Target architecture — planned

```mermaid
flowchart TD
    C[AI application / tenant] --> G[API gateway]
    G --> A[Authentication and tenant context]
    A --> Q[Admission control and token budgets]
    Q <--> R[(Redis)]
    Q --> K[Semantic cache and AI routing]
    K --> P[AI provider]
    K --> O[Response]
    P --> O
    G -. security events .-> B[Kafka]
    B --> D[ML threat detection]
    B --> N[(Neo4j security graph)]
    D --> N
    N --> I[GraphRAG investigation]
    I --> X[Evidence-backed findings]
```

The target diagram is conceptual; external distributed and AI services shown are not implemented. PostgreSQL persistence is described separately above. See the [architecture overview](docs/architecture/architecture.md), [architecture diagram](docs/architecture/architecture-diagram.md) and [architecture decisions](docs/decisions/).

## Technology stack

| Layer | Implemented | Planned |
|---|---|---|
| API runtime | Python 3.14, FastAPI, Uvicorn, Pydantic | AI provider adapters |
| Durable persistence | PostgreSQL 18.7, SQLAlchemy 2.1.10, Psycopg 3.3.10, Alembic 1.20.1 | Usage/accounting and later retrieval state |
| Traffic and tenant protection | Simulated workloads, request telemetry, DB constraints and forced tenant RLS | API-key auth, application authorization, Redis, atomic rate limiting, quotas |
| Event processing | Application logs | Kafka and resilient consumers |
| Intelligence | — | Semantic cache, ML detection, Neo4j, GraphRAG |
| Engineering | Docker, Docker Compose, GitHub Actions | Production deployment and observability |
| Quality and performance | pytest, pytest-cov, Ruff, Locust, psutil | Feature-specific security and quality evaluations |

## Quick start

### Prerequisites

- Git and Python 3.14 (use the version in CI for clean-environment validation).
- Docker Desktop with Linux containers and Docker Compose for container workflows and benchmarks.
- PowerShell for the Windows examples below.

See [development setup](docs/development/setup.md) for the repository's detailed setup requirements and [benchmark environment](benchmarks/environment.md) for the recorded test machine.

### Run locally — stable Phase 0 baseline

```powershell
git clone https://github.com/DevanshGupta7/sentinelgraph.git
cd sentinelgraph
# Use the stable integration branch:
git switch main
git pull --ff-only origin main
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

For development contributions, create a dedicated branch
from the latest synchronized `main` and follow the
[contribution guidelines](CONTRIBUTING.md).

The `main` branch represents the stable, integrated project state. The copy command above creates `.env` only if it does not already exist. Never commit real secrets. `--reload` is for development, not controlled benchmarks.

- API: http://127.0.0.1:8000
- Interactive OpenAPI docs: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Run with Docker — Section B feature branch

For Section B use the existing `feature/tenant-persistence` branch, not a new branch from `main`. For a new private local setup, copy `.env.example` only if `.env` does not already exist:

```powershell
git switch feature/tenant-persistence
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Replace placeholders with five distinct development role passwords and matching URL-encoded password components in the private environment file. PostgreSQL URLs target `postgres:5432` inside the Compose network. Do not print or commit real values. Review [Database Operations](docs/development/database-operations.md) before upgrading any valuable existing database.

```powershell
docker compose config --quiet
docker compose up -d --wait postgres
docker compose run --rm migrator upgrade head
docker compose run --rm migrator current
docker compose run --rm migrator check
docker compose up -d --build --wait api
Invoke-RestMethod http://127.0.0.1:8000/health
```

Check each exit code before proceeding. The bootstrap runs on empty database storage only. PostgreSQL has no published host port; invoke online Alembic commands using the migrator container. The API health response is not a proof of DB authentication or tenant authorization.

Stop the development environment when finished:

```powershell
docker compose -f docker-compose.yml down
```

### Configuration

Use `.env.example` as the source of supported settings. Application configuration is centralized in `app/core/config.py`. The development Compose file and benchmark Compose file serve different purposes; do not use the development reload server for controlled performance measurements.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Basic application health |
| POST | `/api/search` | Simulated lightweight search request |
| POST | `/api/expensive` | Simulated three-second blocking operation |

Example requests (PowerShell):

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health

$body = @{ query = 'test' } | ConvertTo-Json
Invoke-RestMethod -Method Post `
    -Uri http://127.0.0.1:8000/api/search `
    -ContentType 'application/json' -Body $body

Invoke-RestMethod -Method Post `
    -Uri http://127.0.0.1:8000/api/expensive `
    -ContentType 'application/json' -Body $body
```

The search endpoint does not perform real retrieval or LLM inference. The health endpoint is not a distributed dependency-readiness check. See the [API contract](docs/api/api-contract.md) and running OpenAPI schema for request and response details.

## Verified performance baseline

**Benchmark source:** `31c81dc3f8260114dc5ecf8419cecdee6be15e0e` · **Evidence accepted:** 2026-12-06 · **Environment:** `SG-LOCAL-WIN-001`

| Metric | Observed result |
|---|---:|
| Controlled configurations | 8 |
| Valid repetitions | 24/24 |
| Virtual users per repetition | 100 |
| Measurement-window requests | 506,786 |
| Total recorded requests, all phases | 606,321 |
| Recorded request failures | 0 |
| Formal measurement duration | 72 minutes |

### Benchmark matrix

| ID | Workload | Workers | Median RPS | Median P95 (ms) | Median P99 (ms) |
|---|---|---:|---:|---:|---:|
| B01 | Health | 1 | 330.953 | 2.281 | 3.145 |
| B02 | Search | 1 | 330.431 | 3.812 | 5.265 |
| B03 | Expensive | 1 | 13.333 | 7828.981 | 7882.271 |
| B04 | Expensive | 2 | 26.011 | 4488.350 | 4567.199 |
| B05 | Expensive | 4 | 30.255 | 3008.798 | 3010.239 |
| B06 | Expensive | 8 | 30.272 | 3008.357 | 3009.593 |
| B07 | Mixed | 1 | 66.844 | 3849.471 | 4119.588 |
| B08 | Mixed | 4 | 109.527 | 3003.808 | 3005.627 |

All 24 repetitions recorded zero failures. Latency percentiles in this table are medians of run-level percentiles, not pooled percentiles. RPS means completed requests per second during the measurement window.

### Measured engineering improvements

| Comparison | Before | After | Observed change |
|---|---:|---:|---:|
| Blocking throughput, 1 → 4 workers | 13.333 RPS | 30.255 RPS | +126.92% |
| Blocking P99, 1 → 4 workers | 7882.271 ms | 3010.239 ms | −61.81% |
| Gateway memory, 8 → 4 workers | 396.80 MiB | 227.90 MiB | −42.57% |
| Mixed throughput, 1 → 4 workers | 66.844 RPS | 109.527 RPS | +63.85% |
| Mixed search endpoint P99, 1 → 4 workers | 1363.791 ms | 6.491 ms | −99.52% |

Memory values are medians of per-run sampled peaks. Four workers retained approximately 99.95% of eight-worker throughput for the tested blocking workload while reducing sampled memory consumption. This supports choosing four workers among the tested configurations for that workload, not a universal production worker count.

### Experimental design and interpretation

The benchmark uses 100 closed-loop virtual users, a spawn rate of 10 users/s, 30 seconds of warm-up after spawning, 180 seconds of measurement, three repetitions and a configured 60-second cooldown. Gateway limits are 8 CPUs / 3 GiB and Locust limits are 4 CPUs / 2 GiB. Runs use fresh containers on a local Docker environment with recorded AC power and Turbo mode. The eight suites share the recorded Git revision, dependency inventory hash and Locust image identity; gateway image IDs differ across suites.

The one-worker blocking throughput is consistent with a thread-pool capacity bottleneck; direct thread occupancy was not measured. Four and eight workers approach the demand limit of this particular closed-loop workload. The mixed test illustrates contention between lightweight and blocking operations, not proven multi-tenant isolation.

These results characterize local simulated workloads. They do not establish maximum production capacity, real AI inference latency, business cost savings or distributed replica scaling. Zero observed failures is not a guarantee of future reliability.

### Evidence

- [Consolidated baseline CSV](benchmarks/baseline/phase-0-baseline.csv)
- [Detailed suite verification](benchmarks/baseline/phase-0-verification.txt)
- [Performance analysis and limitations](benchmarks/reports/phase-0-performance-report.md)
- [Methodology](benchmarks/methodology.md) · [Environment](benchmarks/environment.md) · [Workloads](benchmarks/workloads.md)

## Reproduce the benchmarks

Start Docker Desktop, activate the development virtual environment and run from a clean committed Git working tree. Stop unrelated development/benchmark services. Execute suites sequentially; do not rebuild the shared benchmark image concurrently. Use the original source revision in a separate clean checkout if exact Phase 0 source reproduction is required.

### Functional smoke trial

```powershell
python scripts/run_benchmark.py --scenario expensive --workers 1 --users 5 --spawn-rate 1 --warmup 5 --duration 20 --repetitions 1 --cooldown 0 --smoke
```

### Controlled trial

```powershell
python scripts/run_benchmark.py `
    --scenario expensive `
    --workers 4 `
    --users 100 `
    --spawn-rate 10 `
    --warmup 30 `
    --duration 180 `
    --repetitions 3 `
    --cooldown 60 `
    --environment-id SG-LOCAL-WIN-001 `
    --power-mode Turbo `
    --power-source ac
```

Use the actual environment identifier, power mode and power source; the example reproduces the recorded configuration only when those conditions match. Shortened trials require `--smoke` and are not formal baselines. Repeat using the workload/worker combinations in the matrix for full characterization.

The host runner orchestrates isolated gateway and Locust containers, records request completions and resource samples, aggregates valid repetitions and cleans up suite resources. Original results are written under ignored `artifacts/benchmarks/`; keep a private backup. The tracked `benchmarks/` directory contains curated evidence and methodology. See [runner documentation](benchmarks/runner.md) for commands, artifact schema and measurement rules.

## Testing and quality

Run from the repository root with development dependencies installed:

```powershell
python -m pip check
python -m ruff check .
python -m ruff format --check .
python -m pytest tests --ignore=tests/integration/test_database_isolation.py --cov=app --cov-branch --cov-report=term-missing --cov-report=xml --cov-report=html --cov-fail-under=100
docker compose -f docker-compose.yml config --quiet
docker compose -f compose.benchmark.yml config --quiet
git diff --check
```

Tests are separated into unit, integration and middleware suites. Run the B7 suite separately with a fresh isolated Compose project, dedicated synthetic credentials, applied migrations and no shared volumes, following [Database Operations](docs/development/database-operations.md). An exit code of zero with skipped B7 tests is not a pass. The configured coverage minimum is 90% in `pyproject.toml`; the command above reproduces the stricter Section B local 100% gate. The proposed CI update excludes B7 from the general coverage job and adds a separate fresh PostgreSQL isolation job; CI success requires actual runner evidence.

The [CI workflow](.github/workflows/ci.yml) and [CI validation guide](docs/quality/ci-validation.md) describe automated quality checks.

The CI badge reflects the live workflow status and does not replace the historical Phase 0 acceptance evidence.

The [Phase 0 acceptance record](docs/quality/phase-0-acceptance.md) documents the engineering closure and associated release evidence.

## Business and engineering KPIs

Future features are evaluated using explicit comparators, fixed workloads, quality gates and reproducible evidence. The following are proposed targets, **not achieved results or production SLAs**.

| KPI | Proposed target | Evaluation |
|---|---|---|
| Inference calls avoided | ≥30%, with ≥95% accepted cached answers | Same labeled query replay, cache disabled vs enabled |
| Net inference cost | ≥20% lower modeled cost per accepted answer | Provider, embedding and cache costs together |
| Distributed throughput | ≥500 admitted RPS at P99 ≤50 ms, provisional | Documented replica count, resources and workload; report 429s separately |
| Tenant/token isolation | Zero cross-tenant exposures or quota overshoots in defined tests | Reference ledger and concurrent policy cases |
| Threat detection | Recall ≥90%, FPR ≤5% | Held-out labeled benign and attack traffic |
| Security investigation | ≥30% lower median time, ≥90% correct findings and no accuracy regression | Same labeled cases against keyword/vector comparator |

The complete [KPI specification](docs/kpis.md) defines additional targets, denominators, failure handling and evaluation rules. No target becomes an achievement until evidence is collected.

## Development roadmap

| Phase | Scope | Status |
|---|---|---|
| 0 | Engineering foundation, CI, Docker and reproducible benchmarks | Completed — [v0.1.0](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0) |
| 1 | Core gateway, durable tenant persistence, API-key authentication and local request admission | In progress — Section B locally verified; official acceptance pending |
| 2 | Redis-backed distributed traffic protection | Planned |
| 3 | Distributed multi-tenant token quotas and usage control | Planned |
| 4 | Kafka event pipeline and resilience | Planned |
| 5 | Semantic caching and inference efficiency | Planned |
| 6 | ML-powered threat detection | Planned |
| 7 | Neo4j graph intelligence and GraphRAG | Planned |
| 8 | Security hardening | Planned |
| 9 | Observability and performance | Planned |
| 10 | Production deployment | Planned |

Each phase should deliver working functionality, relevant tests, acceptance criteria and measured results where applicable. Development proceeds incrementally rather than introducing unused infrastructure upfront.

## Repository structure

Abbreviated repository structure including the Section B feature branch:

```text
sentinelgraph/
├── .github/workflows/ci.yml
├── app/
│   ├── api/routes/               # Health, search and blocking endpoints
│   ├── core/                     # Configuration and logging
│   ├── db/                       # Models, engine, lifecycle, tenant context
│   ├── middleware/               # Request telemetry
│   ├── models/                   # Request schemas
│   ├── services/                 # Business logic package
│   ├── utils/                    # Shared utilities package
│   └── main.py                   # Application factory and entry point
├── alembic/versions/             # Versioned schema and security migrations
├── alembic.ini
├── docker/postgres/init/         # Role and schema bootstrap
├── benchmarks/
│   ├── baseline/                 # Controlled baseline and verification
│   ├── environments/             # Environment inventories
│   ├── reports/                  # Performance analysis
│   ├── results/historical/       # Earlier exploratory k6 evidence
│   ├── methodology.md
│   ├── environment.md
│   ├── workloads.md
│   └── runner.md
├── docs/
│   ├── api/
│   ├── architecture/
│   ├── decisions/                # Architecture Decision Records
│   ├── development/
│   ├── quality/
│   ├── security/
│   ├── verification/phase-1/section-b/
│   └── kpis.md
├── load_tests/
│   ├── scenarios/
│   ├── locustfile.py
│   └── benchmark_worker.py
├── scripts/
│   ├── monitor.py
│   └── run_benchmark.py
├── tests/
│   ├── integration/
│   ├── middleware/
│   ├── unit/
│   └── conftest.py
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── docker-compose.b7.yml
├── Dockerfile.b7
├── compose.benchmark.yml
├── pyproject.toml
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

Generated `artifacts/`, local `.env`, caches, logs, virtual environments and personal task-tracking files are excluded from this abbreviated tree and should remain untracked.

Package initializer files and other supporting implementation files are omitted for readability.

## Documentation

| Area | Reference |
|---|---|
| Developer onboarding | [Setup](docs/development/setup.md) |
| Application interface | [API contract](docs/api/api-contract.md) |
| System design | [Architecture](docs/architecture/architecture.md) · [Diagram](docs/architecture/architecture-diagram.md) |
| Design rationale | [ADR directory](docs/decisions/) |
| Engineering standards | [Contribution guide](CONTRIBUTING.md) · [CI validation](docs/quality/ci-validation.md) |
| Benchmarks | [Benchmark index](benchmarks/README.md) · [Performance report](benchmarks/reports/phase-0-performance-report.md) |
| Business evaluation | [KPI specification](docs/kpis.md) |
| Persistence and isolation | [Database architecture](docs/architecture/database-architecture.md) · [Database operations](docs/development/database-operations.md) · [Tenant isolation](docs/security/tenant-isolation.md) |
| Engineering acceptance | [Phase 0 acceptance record](docs/quality/phase-0-acceptance.md) · [Section B verification](docs/verification/phase-1/section-b/verification.md) |
| Published milestones | [GitHub Releases](https://github.com/DevanshGupta7/sentinelgraph/releases) |

## Security and limitations

SentinelGraph is a development foundation, not a production security boundary. Do not expose the simulated API publicly or process confidential tenant data. Section B verifies database-level tenant isolation in defined PostgreSQL cases; authenticated request-level enforcement, credential lifecycle, application authorization, rate limiting and production hardening remain future work. RLS is defense in depth, not a SQL-injection sandbox; privileged roles and arbitrary runtime SQL remain trust-boundary concerns.

Keep secrets out of Git, review logs and curated evidence before sharing, and use synthetic benchmark payloads. The benchmark runs on a single local machine, with closed-loop load, simulated endpoints, approximate resource sampling and a summary-level evidence audit. Different gateway image IDs and execution-order effects are documented in the performance report. Response-body correctness is not evaluated by the current load scenarios.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for branching conventions, Conventional Commits, testing standards and pull-request workflow. Keep changes focused, add tests for new behavior, and report measured performance with the relevant workload and source revision. Do not commit secrets or raw generated artifacts.

## License

This project is licensed under the [MIT License](LICENSE).

Copyright © 2026 DevanshGupta7.

You are free to use, modify, and distribute this software under the terms of the license. The software is provided as is, without warranty.

## Author

**[Devansh Gupta](https://github.com/DevanshGupta7)**

B.Tech Computer Science and Engineering — AI/ML

Interests: AI infrastructure, backend engineering, distributed systems and applied machine learning.

---

<p align="center">
  <strong>SentinelGraph</strong><br>
  Intelligent security infrastructure for the AI era.
</p>
