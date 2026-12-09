# SentinelGraph — Development Setup Guide

This guide explains how to configure, run, test, and develop SentinelGraph locally.

It is intended for developers setting up the project for the first time.

---

## 1. Prerequisites

Install the following tools before starting.

| Tool | Purpose |
|---|---|
| Python 3.12 | Application runtime |
| Git | Version control |
| Docker Desktop | Containerization |
| PowerShell | Windows command-line environment |
| Code editor | Recommended: Visual Studio Code |

Verify the installations:

```powershell
python --version
git --version
docker --version
docker compose version
```

Docker is optional when running the application directly through Python.

---

## 2. Clone the Repository

Clone the SentinelGraph repository:

```powershell
git clone https://github.com/DevanshGupta7/sentinelgraph.git
```

Navigate into the project directory:

```powershell
cd sentinelgraph
```

Check the current Git branch:

```powershell
git branch
```

Use the `main` branch as the stable starting point for local development:

```bash
git switch main
git pull --ff-only origin main
```

For contributions, create a dedicated development branch from the latest synchronized `main`:

```bash
git switch -c feature/descriptive-feature-name
```

Follow the repository's [contribution guidelines](../../CONTRIBUTING.md) for branch naming, commit conventions, local validation and pull request requirements.

### Inspecting a Published Release

Published engineering milestones are available through the
[GitHub Releases page](https://github.com/DevanshGupta7/sentinelgraph/releases).

To inspect the exact Phase 0 release snapshot in a separate checkout:

```bash
git fetch origin --tags
git worktree add --detach ../sentinelgraph-v0.1.0 v0.1.0
```

The release worktree is intended for inspection, reproduction
and historical reference. New development should originate
from the latest synchronized `main` branch.

---

## 3. Create a Python Virtual Environment

Create an isolated Python environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell prevents activation because of its execution policy, you can use the following command for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

Verify the Python executable:

```powershell
python --version
where.exe python
```

The Python executable should point to the project's virtual environment.

---

## 4. Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
```

If the repository uses a separate development dependency file, install it as well:

```powershell
python -m pip install -r requirements-dev.txt
```

Verify the installed packages:

```powershell
python -m pip list
```

---

## 5. Configure Environment Variables

SentinelGraph uses Pydantic Settings to load application configuration.

Create a local `.env` file from the example:

```powershell
Copy-Item .env.example .env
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

These values correspond to the current application settings.

The `.env` file contains local configuration and must not be committed to Git.

Use `.env.example` to document the configuration expected by other developers.

---

## 6. Run SentinelGraph Locally

Make sure the virtual environment is activated.

Start the FastAPI application:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The application should now be accessible at:

```text
http://localhost:8000
```

### Available interfaces

| URL | Purpose |
|---|---|
| `http://localhost:8000/health` | Health endpoint |
| `http://localhost:8000/docs` | Interactive Swagger UI |
| `http://localhost:8000/redoc` | ReDoc documentation |
| `http://localhost:8000/openapi.json` | OpenAPI specification |

---

## 7. Test the API

### Health endpoint

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Expected response:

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

The expensive operation introduces an artificial three-second delay.

---

## 8. Run Automated Tests

Execute the test suite:

```powershell
python -m pytest
```

Generate a coverage report:

```powershell
python -m pytest --cov=app --cov-report=term-missing
```

Generate an HTML coverage report:

```powershell
python -m pytest --cov=app --cov-report=html
```

Open the generated coverage report:

```powershell
Start-Process .\htmlcov\index.html
```

Review failing tests before making changes to the application.

---

## 9. Run SentinelGraph Using Docker

Docker provides a consistent environment for running the application.

Make sure Docker Desktop is running.

Build and start the application:

```powershell
docker compose up --build -d
```

Check running containers:

```powershell
docker compose ps
```

View application logs:

```powershell
docker compose logs -f api
```

Check the health endpoint:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Stop the containers:

```powershell
docker compose down
```

For further information about the Docker configuration, refer to the project's root-level `Dockerfile` and `docker-compose.yml`.

---

## 10. Run Load Tests

SentinelGraph includes Locust-based load-testing infrastructure.

From the project root, start Locust:

```powershell
python -m locust -f load_tests/locustfile.py --host http://localhost:8000
```

Open the Locust interface:

```text
http://localhost:8089
```

Configure the number of simulated users, spawn rate and test duration through the Locust interface.

Record the test configuration and results when conducting performance experiments.

For benchmark methodology and historical measurements, refer to:

```text
benchmarks/README.md
```

---

## 11. Project Structure

```text
sentinelgraph/
│
├── app/
│   ├── core/
│   ├── api/
│   │   └── routes/
│   ├── middleware/
│   ├── models/
│   ├── services/
│   └── utils/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   └── middleware/
│
├── load_tests/
├── benchmarks/
├── docs/
├── docker/
├── scripts/
├── .github/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
└── requirements.txt
```

---

## 12. Troubleshooting

### Python command not found

Verify that Python is installed and available through PATH.

```powershell
python --version
```

### Virtual environment activation fails

Use the current-session execution policy workaround:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Port 8000 is already in use

Find the process using the port:

```powershell
netstat -ano | findstr :8000
```

Stop the conflicting process only after identifying it.

Alternatively, run SentinelGraph on another port:

```powershell
python -m uvicorn app.main:app --port 8001 --reload
```

### Docker container is not starting

Inspect container status:

```powershell
docker compose ps
```

Inspect logs:

```powershell
docker compose logs api
```

### Dependencies are missing

Activate the virtual environment and reinstall the dependencies:

```powershell
python -m pip install -r requirements.txt
```

---

## 13. Development Guidelines

Follow these practices when contributing to SentinelGraph:

1. Work on the designated development branch.
2. Keep application configuration separate from business logic.
3. Add tests when introducing new functionality.
4. Preserve existing API behavior unless a change is intentional.
5. Avoid committing `.env`, credentials, virtual environments or generated temporary files.
6. Run tests before committing changes.
7. Document architectural decisions and API changes.
8. Record reproducible benchmark results rather than making unsupported performance claims.

---

## 14. Support and Project Documentation

Refer to the following documents for additional information:

| Document | Location |
|---|---|
| System architecture | `docs/architecture/architecture.md` |
| Architecture diagram | `docs/architecture/architecture-diagram.md` |
| API contract | `docs/api/api-contract.md` |
| Development setup | `docs/development/setup.md` |
| Architecture decisions | `docs/decisions/` |
| Benchmark methodology | `benchmarks/README.md` |

---

**Project:** SentinelGraph  
**Guide status:** Initial development setup documentation  
**API version:** 0.1.0
