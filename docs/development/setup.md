# SentinelGraph — Development Setup Guide

This guide explains how to configure, run, test, and develop SentinelGraph locally. It is intended for developers setting up the project for the first time.

**Reference milestone:** [v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0). Phase 0 is complete; Phase 1 Section B introduces PostgreSQL persistence on the feature branch. General instructions retain the Phase 0 baseline; follow the Section B supplement and database runbook for the database-aware branch. Check the configuration of the revision you are using.

---

## 1. Prerequisites

Install the following tools before starting.

| Tool | Purpose |
|---|---|
| Python 3.14 | Application runtime; Phase 0 CI reference version: 3.14.11 |
| Git | Version control |
| Docker Desktop with Linux containers and Docker Compose | Containerized development and benchmarking |
| PowerShell | Windows command-line environment |
| Code editor | Recommended: Visual Studio Code |

Verify the installations:

```powershell
python --version
git --version
docker --version
docker compose version
```

Docker is optional when running the application directly through Python, but required for the documented containerized benchmark workflow. Use the Python version configured in CI for clean-environment validation. Historical benchmark runtime versions are recorded separately in the [benchmark environment](../../benchmarks/environment.md).

---

## 2. Clone the Repository

Clone the SentinelGraph repository:

```powershell
git clone https://github.com/DevanshGupta7/sentinelgraph.git
cd sentinelgraph
```

Check the current Git branch:

```powershell
git branch --show-current
```

Use the `main` branch as the stable starting point for local development. Synchronize it from a clean working tree:

```powershell
git switch main
git pull --ff-only origin main
```

For contributions, create a dedicated development branch from the latest synchronized `main`:

```powershell
git switch -c feature/descriptive-feature-name
```

Choose the branch prefix appropriate to the change. Follow the [contribution guidelines](../../CONTRIBUTING.md) for branch naming, commit conventions, local validation and pull request requirements. Do not commit directly to protected `main`.

### Inspecting a Published Release

Published engineering milestones are available through the [GitHub Releases page](https://github.com/DevanshGupta7/sentinelgraph/releases).

To inspect the exact Phase 0 release snapshot in a separate checkout:

```powershell
git fetch origin --tags
git worktree add --detach ../sentinelgraph-v0.1.0 v0.1.0
```

The release worktree is intended for inspection, reproduction and historical reference. New development should originate from the latest synchronized `main` branch. The release revision is distinct from the original controlled benchmark source revision. For exact G4 source reproduction, consult the [benchmark index](../../benchmarks/README.md).

---

## 3. Create a Python Virtual Environment

Create an isolated Python environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents activation because of its execution policy, and local policy permits it, use the following command for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Do not override organization-managed security policies. Activation is optional; you can instead invoke `.\.venv\Scripts\python.exe` directly.

Verify the Python executable:

```powershell
python --version
where.exe python
python -c "import sys; print(sys.executable); print(sys.prefix != sys.base_prefix)"
```

The Python executable should point to the project's virtual environment, and the final line should be `True`.

---

## 4. Install Dependencies

With the virtual environment activated, install development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
python -m pip check
```

`requirements-dev.txt` includes `requirements.txt`. For application-only installation, use `python -m pip install -r requirements.txt` instead. Do not depend on packages installed outside the virtual environment.

Verify the installed packages:

```powershell
python -m pip list
```

Upgrade pip if required for local setup, but do not change the tooling or dependencies of a controlled experiment without recording the change. Installed dependency inventories are not equivalent to complete transitive dependency locks.

---

## 5. Configure Environment Variables

SentinelGraph uses Pydantic Settings to load application configuration.

Create a local `.env` file from the example only if it does not already exist:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Review the configuration values:

```env
APP_NAME=SentinelGraph
APP_DESCRIPTION=An intelligent API security gateway
APP_VERSION=0.1.0

ENVIRONMENT=development

LOG_LEVEL=INFO
LOG_FILE=sentinelgraph.log
```

These are the Phase 0 application defaults in `app/core/config.py`. Environment variables may override settings; see the checked-out configuration for supported values. Restart the application after configuration changes because the settings instance is cached.

The `.env` file contains local configuration and must not be committed to Git. Use `.env.example` to document the configuration expected by other developers. Never include real credentials in example files.

---

## 6. Run SentinelGraph Locally

Make sure the virtual environment is activated.

Start the FastAPI application:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The application should now be accessible at `http://127.0.0.1:8000` (or `http://localhost:8000`).

### Available interfaces

| URL | Purpose |
|---|---|
| `http://localhost:8000/health` | Health endpoint |
| `http://localhost:8000/docs` | Interactive Swagger UI |
| `http://localhost:8000/redoc` | ReDoc documentation |
| `http://localhost:8000/openapi.json` | OpenAPI specification |

`--reload` is for local development, not controlled benchmarks. The Phase 0 application does not implement API-key authentication or rate limiting. Section B adds database-level tenant isolation, not authenticated application enforcement. Do not expose it publicly or submit confidential tenant data. The health endpoint is not a distributed dependency-readiness check.

---

## 7. Test the API

### Health endpoint

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Expected JSON response:

```json
{
  "status": "healthy",
  "service": "SentinelGraph"
}
```

### Search endpoint

```powershell
Invoke-RestMethod `
    -Uri http://localhost:8000/api/search `
    -Method POST `
    -ContentType "application/json" `
    -Body '{"query":"Analyze API traffic"}'
```

### Expensive operation endpoint

```powershell
Invoke-RestMethod `
    -Uri http://localhost:8000/api/expensive `
    -Method POST `
    -ContentType "application/json" `
    -Body '{"query":"Test workload"}'
```

The search endpoint is simulated and performs no real retrieval or LLM inference. The expensive operation introduces an artificial three-second delay; total observed latency also includes processing and queueing overhead. See the [API contract](../api/api-contract.md) for request schemas, response bodies and errors.

---

## 8. Run Automated Tests

For the current Section B branch, use the explicitly scoped post-fix command in Section 15 and the separate isolated B7 procedure; examples below preserve the original application-only workflow.

Execute the test suite:

```powershell
python -m pytest -q
```

Generate a coverage report using the repository configuration:

```powershell
python -m pytest --cov --cov-config=pyproject.toml --cov-report=term-missing
```

Generate terminal, XML and HTML coverage reports:

```powershell
python -m pytest --cov --cov-config=pyproject.toml --cov-report=term-missing --cov-report=xml --cov-report=html
```

Open the generated HTML report:

```powershell
Start-Process .\artifacts\coverage\html\index.html
```

The Phase 0 configuration measures statement and branch coverage for `app` and enforces a minimum combined coverage of 90%. XML output is configured at `artifacts/coverage/coverage.xml`. Generated reports must remain untracked.

Run the other local quality checks:

```powershell
python -m pip check
python -m ruff check .
python -m ruff format --check .
git diff --check
```

Review failing tests and resolve quality-gate failures before integration. See [CONTRIBUTING.md](../../CONTRIBUTING.md) for the complete validation policy.

---

## 9. Run SentinelGraph Using Docker

Docker provides a consistent environment for running the application. Make sure Docker Desktop is running with Linux containers.

Validate the development and benchmark Compose configurations:

```powershell
docker compose -f docker-compose.yml config --quiet
docker compose -f compose.benchmark.yml config --quiet
```

Build and start the original Phase 0 development application. On the Section B branch, first follow Section 15 to configure the bootstrap roles and apply migrations; do not start the API as a substitute for migration verification.

```powershell
docker compose -f docker-compose.yml up --build -d
```

Check running containers:

```powershell
docker compose -f docker-compose.yml ps
```

View application logs:

```powershell
docker compose -f docker-compose.yml logs -f
```

Use `docker compose -f docker-compose.yml config --services` to identify a service when filtering logs.

Check the health endpoint:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Stop the development containers:

```powershell
docker compose -f docker-compose.yml down
```

Refer to the root-level [Dockerfile](../../Dockerfile) and [docker-compose.yml](../../docker-compose.yml) for configuration. The development Compose environment is separate from the benchmark environment; do not use a development reload server for controlled performance measurements.

---

## 10. Run Load Tests

SentinelGraph includes modular Locust workloads and an automated benchmark runner. Prefer the containerized workflow for reproducible execution.

### Functional smoke trial

From the repository root, with Docker Desktop running and development dependencies installed:

```powershell
python scripts/run_benchmark.py --scenario expensive --workers 1 --users 5 --spawn-rate 1 --warmup 5 --duration 20 --repetitions 1 --cooldown 0 --smoke
```

This is functional validation only, not a formal performance baseline. Follow the runner's clean committed working-tree requirement and stop unrelated benchmark/development services before execution.

### Controlled benchmark execution

Use [runner.md](../../benchmarks/runner.md), [methodology.md](../../benchmarks/methodology.md) and the [benchmark index](../../benchmarks/README.md) for the controlled protocol, source revision, environment, power mode and resource requirements. Use the actual verified operating mode and environment identifier. Do not rerun the accepted G4 matrix solely for documentation changes.

### Optional native Locust exploration

When the native Python and Locust dependencies are compatible, start the local API and run:

```powershell
python -m locust -f load_tests/locustfile.py --host http://localhost:8000
```

Open `http://localhost:8089`. Configure the simulated users, spawn rate and duration through the interface. Record the configuration and results when exploring performance. Native Windows Locust previously encountered an Application Control restriction during gevent initialization; use the Linux container workflow rather than weakening system protections. Native exploratory results are not directly comparable to the controlled containerized baseline.

---

## 11. Project Structure

Abbreviated Phase 0 repository structure:

```text
sentinelgraph/
├── app/
│   ├── core/
│   ├── api/routes/
│   ├── middleware/
│   ├── models/
│   ├── services/
│   ├── utils/
│   └── main.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── middleware/
├── load_tests/
├── benchmarks/
├── docs/
├── scripts/
├── .github/workflows/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── compose.benchmark.yml
├── pyproject.toml
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

Generated artifacts, local configuration, caches and virtual environments are omitted. Package initializers and other supporting files are omitted for readability. See the [project README](../../README.md) for the broader structure and development status.

---

## 12. Troubleshooting

### Python command not found

Verify that Python is installed and available through PATH:

```powershell
python --version
where.exe python
```

### Virtual environment activation fails

If local policy permits, use the current-session execution policy described in Section 3:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Alternatively, invoke `.\.venv\Scripts\python.exe` directly.

### Port 8000 is already in use

Find the process using the port:

```powershell
netstat -ano | findstr :8000
```

Stop the conflicting process only after identifying it. Alternatively, run SentinelGraph on another port:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

Update client and exploratory load-test URLs accordingly.

### Docker container is not starting

Inspect container status and logs:

```powershell
docker compose -f docker-compose.yml ps
docker compose -f docker-compose.yml logs
```

### Dependencies are missing

Activate the virtual environment and reinstall the declared development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
python -m pip check
```

For application-only installation use `requirements.txt`. Do not install undeclared packages simply to conceal a dependency issue.

---

## 13. Development Guidelines

1. Work on a dedicated development branch created from synchronized `main`.
2. Keep application configuration separate from business logic.
3. Add tests when introducing new functionality.
4. Preserve existing API behavior unless a change is intentional and documented.
5. Avoid committing `.env`, credentials, virtual environments or generated temporary files.
6. Run applicable quality checks and tests before integration.
7. Document architectural decisions and API changes.
8. Record reproducible benchmark results rather than making unsupported performance claims.
9. Integrate changes through pull requests and satisfy required CI and branch protection checks.
10. Preserve published release tags and original benchmark evidence.

---

## 14. Support and Project Documentation

| Document | Location |
|---|---|
| System architecture | [architecture.md](../architecture/architecture.md) |
| Architecture diagram | [architecture-diagram.md](../architecture/architecture-diagram.md) |
| API contract | [api-contract.md](../api/api-contract.md) |
| Development setup | [setup.md](setup.md) |
| Architecture decisions | [ADR directory](../decisions/) |
| Benchmark methodology | [Benchmark index](../../benchmarks/README.md) |
| Engineering standards | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Phase 0 acceptance | [Acceptance record](../quality/phase-0-acceptance.md) |

---

**Project:** SentinelGraph  
**Guide status:** Phase 0 foundation setup; Phase 1 development in progress  
**Reference API version:** 0.1.0

## 15. Phase 1 Section B — database-aware setup

For current Section B work, retain `feature/tenant-persistence` rather than creating a new branch from the Phase 0 release. Use Python 3.14.11 and Docker Desktop with Linux containers. Copy the current `.env.example` into a private local `.env`; use five distinct private passwords and keep them out of Git.

The corrected bootstrap requires `POSTGRES_USER` / `POSTGRES_PASSWORD`, plus the `POSTGRES_MIGRATOR_*`, `POSTGRES_RUNTIME_*`, `POSTGRES_AUTH_*` and `POSTGRES_MANAGER_*` username/password inputs. `DATABASE_URL` is runtime-only, `MIGRATION_DATABASE_URL` is migrator-only, and `AUTH_DATABASE_URL` / `MANAGEMENT_DATABASE_URL` are restricted to their intended paths. All local Compose database URLs use host `postgres`, not the Windows host. See [Database Operations](database-operations.md) for the exact configuration and migration prerequisites.

```powershell
docker compose config --quiet
docker compose up -d --wait postgres
docker compose run --rm migrator upgrade head
docker compose run --rm migrator current
docker compose run --rm migrator check
docker compose up -d --build --wait api
```

Check each native exit code. On valuable existing data, review and back up before upgrades. Initial bootstrap only runs for an empty data directory; do not delete volumes to apply role changes on existing systems.

The local post-fix application verification command is:

```powershell
python -m pytest tests --ignore=tests/integration/test_database_isolation.py --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=100
python -m ruff check .
python -m ruff format --check .
python -m pip check
```

Run B7 separately using the isolated procedure in [Database Operations](database-operations.md); never enable B7 against ordinary development data. 100% is the achieved and explicitly tested Section B coverage result, not a claim that the historical 90% approved Phase 1 threshold or current GitHub Actions configuration has changed. Final workflow/run evidence and formal approval remain pending. See [Section B verification](../verification/phase-1/section-b/verification.md).
