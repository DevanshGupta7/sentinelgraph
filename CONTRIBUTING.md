# Contributing to SentinelGraph

Thank you for contributing to SentinelGraph — a distributed AI gateway and security intelligence project. These guidelines establish a consistent development workflow, maintainable code, reproducible validation, and evidence-backed engineering decisions.

## Table of Contents

- [Development Workflow](#development-workflow)
- [Branching Strategy](#branching-strategy)
  - [Release and Historical Reference Integrity](#release-and-historical-reference-integrity)
- [Commit Message Conventions](#commit-message-conventions)
- [Python Code Quality Standards](#python-code-quality-standards)
- [Database Development](#database-development)
- [Testing and Validation](#testing-and-validation)
  - [Coverage Policy](#coverage-policy)
- [Continuous Integration](#continuous-integration)
- [Pull Request Guidelines](#pull-request-guidelines)
- [Security Requirements](#security-requirements)
- [Performance and Benchmarking](#performance-and-benchmarking)
- [Documentation Standards](#documentation-standards)
- [References](#references)

## Development Workflow

SentinelGraph follows a lightweight, feature-oriented Git branching strategy designed to maintain a stable `main` branch while supporting incremental development and continuous integration.

### Local Development Setup

Follow the [development setup guide](docs/development/setup.md) to configure Python, create an isolated virtual environment, and install the required dependencies.

Install development dependencies from the repository root with the virtual environment activated:

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
```

The development requirements include the production requirements. Do not rely on undeclared packages installed in a local environment.

### Code Quality Requirements

All contributions should:

- Follow the existing project architecture and established conventions.
- Maintain clear, modular, and maintainable code.
- Include appropriate automated tests.
- Pass linting, formatting, and testing checks.
- Avoid introducing security vulnerabilities or exposing secrets.
- Document significant architectural and API changes.
- Support performance claims with reproducible benchmark evidence.

## Branching Strategy

| Branch | Purpose |
|---|---|
| `main` | Protected, stable and validated integration branch |
| `feature/*` | New functionality |
| `fix/*` | Bug fixes |
| `docs/*` | Documentation changes |
| `chore/*` | Maintenance and configuration |
| `perf/*` | Performance improvements |
| `test/*` | Testing and benchmarking |

### Historical Phase 0 Development

The `starting` branch was used as a temporary integration branch during Phase 0.

Following Phase 0 closure, `main` serves as the protected, stable integration branch. All subsequent development must follow the short-lived branch and pull request workflow.

The original Phase 0 development history is preserved through the `archive/phase-0-development` tag.

### Creating a Development Branch

For ongoing Section B verification and documentation, remain on the authorized `feature/tenant-persistence` branch. Do not merge solely because a section is locally verified; required CI, review and maintainer approval remain separate. For new authorized work, create new development branches from the latest synchronized `main` as follows:

```bash
git switch main
git pull --ff-only origin main
git switch -c feature/descriptive-feature-name
```

Use the branch prefix appropriate to the intended change.

Use descriptive, lowercase branch names, such as
`feature/redis-rate-limiter`, `fix/quota-race-condition`,
or `docs/phase-zero-closure-status`.

### Branch Lifecycle

1. Synchronize the local `main` branch with the remote repository.
2. Create a dedicated branch for the intended change.
3. Implement the functionality.
4. Add or update relevant tests and documentation.
5. Run applicable local code-quality and testing checks.
6. Review staged changes and commit using Conventional Commits.
7. Push the branch to GitHub.
8. Open a pull request against `main`.
9. Review the complete change set.
10. Ensure all required CI checks pass.
11. Satisfy configured review and branch protection requirements.
12. Resolve applicable review conversations.
13. Merge the pull request using a repository-approved merge strategy.
14. Synchronize the local `main` branch.
15. Delete the temporary development branch when appropriate.

### Protected Branch Integration

The `main` branch represents the stable, integrated state of SentinelGraph.

All changes must be developed on dedicated branches and integrated through pull requests.

The following rules apply:

- Do not commit changes directly to `main`.
- Do not force-push to `main` or rewrite shared history without explicit coordination.
- Ensure all required CI checks pass before merging.
- Satisfy configured review and branch protection requirements.
- Resolve applicable review conversations before integration.
- Use a repository-approved merge strategy.
- Do not bypass branch protection or required quality gates as part of the standard development workflow.

Follow the branch lifecycle and pull request guidelines for validation, integration, synchronization, and branch cleanup.

### Release and Historical Reference Integrity

Published version tags identify specific released source
revisions and must be treated as immutable.

Do not move, delete or recreate published version tags to
incorporate subsequent changes. Publish a new version when
a released snapshot requires corrections.

Historical benchmark and archive tags must remain unchanged
to preserve reproducibility and engineering provenance.

GitHub Releases must clearly describe implemented functionality,
known limitations and the evidence supporting engineering claims.

A published release does not establish production readiness
unless the corresponding production acceptance criteria have
been satisfied.

## Commit Message Conventions

SentinelGraph follows the Conventional Commits 1.0.0 specification to maintain a consistent, descriptive, and machine-readable Git history.

### Commit Format

```text
<type>(<optional-scope>): <description>

[optional body]

[optional footer]
```

Omit the parentheses when no scope is needed.

### Supported Commit Types

| Type | Description |
|---|---|
| `feat` | Introduces new functionality |
| `fix` | Corrects an existing bug |
| `docs` | Updates documentation |
| `style` | Changes formatting without affecting behavior |
| `refactor` | Restructures code without changing functionality |
| `perf` | Improves application performance |
| `test` | Adds or updates tests |
| `build` | Modifies dependencies, packaging, or build configuration |
| `ci` | Modifies continuous integration or deployment workflows |
| `chore` | Performs repository maintenance |
| `revert` | Reverses a previous change |

### Commit Scopes

Scopes identify the affected subsystem where applicable. Common scopes include:

| Area | Suggested scopes |
|---|---|
| Gateway and API | `gateway`, `api`, `auth`, `middleware` |
| Distributed infrastructure | `redis`, `ratelimit`, `tenancy`, `quota`, `kafka` |
| AI and intelligence | `cache`, `ml`, `graph`, `graphrag` |
| Security and operations | `security`, `logging`, `metrics`, `observability` |
| Engineering tooling | `benchmark`, `config`, `docker`, `deps`, `ruff` |
| Documentation | `architecture`, `contributing` |

Additional scopes may be introduced as the architecture evolves. These scopes describe intended project areas and do not imply that every subsystem has been implemented.

### Commit Examples

```text
feat(auth): implement API key authentication
fix(ratelimit): prevent concurrent quota violations
docs(architecture): document gateway request flow
refactor(gateway): extract request processing services
perf(cache): optimize semantic similarity retrieval
test(tenancy): verify cross-tenant isolation
build(docker): configure multi-stage container image
ci: configure automated pytest execution
chore: update gitignore rules
```

### Commit Message Guidelines

- Use lowercase commit types and scopes.
- Use the imperative mood in descriptions.
- Keep commit subjects concise, preferably within 72 characters.
- Do not end the subject with a period.
- Keep each commit focused on one logical change.
- Include a descriptive body for significant architectural changes.
- Explain why a change was necessary when the reasoning is not obvious.
- Reference related GitHub issues where applicable.
- Include reproducible benchmark evidence for significant performance improvements.
- Never include credentials, API keys, tokens, or other secrets in commit messages.
- Avoid vague messages such as `fix`, `update`, `changes`, or `final version`.

### Breaking Changes

Breaking changes must be identified using an exclamation mark in the commit header or a `BREAKING CHANGE:` footer.

```text
feat(auth)!: change API authentication header

BREAKING CHANGE: Clients must migrate to bearer authentication.
```

Document the compatibility impact and migration requirements for affected clients.

### Historical Commits

Commits created before adoption of this convention remain unchanged to preserve repository history. All new commits should follow this convention.

## Python Code Quality Standards

SentinelGraph uses Ruff for static code analysis, import organization, and consistent Python formatting. Ruff settings are centralized in `pyproject.toml`; pytest configuration remains in `pytest.ini`.

### Linting

Detect code-quality violations:

```bash
python -m ruff check .
```

Preview available automatic fixes:

```bash
python -m ruff check . --diff
```

Apply available safe fixes:

```bash
python -m ruff check . --fix
```

Review all automatic fixes before committing. Do not apply potentially behavior-changing fixes indiscriminately.

### Formatting

Check formatting without modifying files:

```bash
python -m ruff format --check .
```

Apply the project formatting standards:

```bash
python -m ruff format .
```

### Formatting Standards

- Four-space indentation.
- Preferred line width of 88 characters, not a strict maximum.
- Double-quoted strings where applicable.
- LF line endings for Python files.
- Consistent import organization.
- Stable Ruff formatting and linting rules.

### Rule Suppression

Lint rules should not be disabled merely to make checks pass. When a suppression is necessary, prefer the narrowest applicable suppression and document the technical justification. Project-wide exclusions require a clear engineering reason.

## Database Development

PostgreSQL is the durable relational store. SQLAlchemy/Psycopg provide asynchronous database access, and Alembic is authoritative for schema/security evolution. Follow [Database Operations](docs/development/database-operations.md), [Database Architecture](docs/architecture/database-architecture.md) and [Tenant Isolation](docs/security/tenant-isolation.md).

- Supply five distinct local database identities: `sg_admin` for bootstrap, `sg_migrator` for schema ownership/migrations, `sg_runtime` for ordinary application queries, `sg_auth` for restricted lookup, and `sg_manager` for controlled management.
- Use the runtime URL only in the API. Never grant privileged role attributes to the runtime or migrations role as a workaround. Keep privileged credentials and connection/session boundaries separate.
- Keep each session/transaction scoped to the operation. Set trusted tenant context transaction-locally; never derive it from an unverified client tenant ID. Explicitly test missing context and connection-pool reuse.
- Provision the roles on a fresh database before applying migrations. Run online Alembic commands through the Compose migrator; the hostname `postgres` is internal. Never create a new migration solely to mask an introspection/search-path issue.
- Review migration SQL, model metadata, indexes, foreign keys, RLS enabled/forced flags, grants and security-definer functions. Do not use ORM create_all, manual revision stamping or editing applied historical migrations to conceal drift.
- For new database work, test upgrade from fresh isolated storage and the intended prior revision. Initialization scripts run only on empty storage; existing environments need reviewed administrative changes. Never delete valuable development data to repair initialization.
- Re-run B7 for relevant bootstrap, roles, grants, RLS, migration, lifecycle or pool changes. Use a separate Compose project with its own non-external volume and network, synthetic test credentials, and no host publication of PostgreSQL.

For a synchronized disposable database, inspect `current`, `heads`, apply reviewed migrations through `docker compose run --rm migrator upgrade head`, and run `docker compose run --rm migrator check`. Verify actual catalog controls separately: an Alembic drift check does not certify grants or RLS.

## Testing and Validation

SentinelGraph uses pytest for automated unit, integration, and middleware testing. New functionality should include relevant positive, negative, and boundary-case tests.

### Pre-Commit Validation

Before committing Python code, run the following commands from the repository root:

```bash
python -m pip check
python -m ruff check .
python -m ruff format --check .
python -m pytest tests --ignore=tests/integration/test_database_isolation.py -q
git diff --check
```

Resolve failures before committing. Stage only intended files, then review the exact staged changes:

```bash
git status --short
git diff --cached
git diff --cached --check
```

Use an appropriate Conventional Commit message. For documentation-only changes, run relevant documentation and whitespace checks rather than unnecessarily repeating expensive tests.

### Clean Environment Validation

A fresh virtual environment is not required manually for every commit. Perform clean-environment installation checks when dependencies, Python versions, packaging, or environment configuration change, when diagnosing environment-specific failures, and at major phase boundaries.

CI is designed to install declared dependencies into an isolated environment for each run. Dependency download caching must not replace clean installation.

### Coverage Policy

SentinelGraph uses pytest-cov and Coverage.py to measure executable statements and branch destinations in application source code. Coverage settings are centralized in `pyproject.toml`.

- Minimum combined application coverage: 90%.
- Section B achieved 100% measured statement and branch coverage in the general regression suite; use 100% as the local target. Changing the repository-wide minimum requires explicit approval and corresponding tooling/CI changes.
- All mandatory automated tests must pass.
- Security-critical modules should aim for comprehensive statement and branch coverage, with meaningful tests for authentication, authorization, rate limiting, quotas, and tenant isolation as these capabilities are implemented.

Run the general regression suite excluding B7 explicitly. To reproduce the stricter Section B local gate:

```bash
python -m pytest tests --ignore=tests/integration/test_database_isolation.py --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=100
```

To generate all coverage reports:

```bash
python -m pytest tests --ignore=tests/integration/test_database_isolation.py --cov=app --cov-branch --cov-report=term-missing --cov-report=xml --cov-report=html --cov-fail-under=100
```

B7 executes independently in its dedicated Docker test runner; its targeted coverage (21% in the corrected fresh verification) must not be averaged with or compared as a failure of the general coverage gate. Require a real test run, no failures/errors/skips in mandatory B7 cases, and actual migration/role verification. The [Section B verification record](docs/verification/phase-1/section-b/verification.md) preserves observed tests and their separate scopes. Coverage percentages do not establish test correctness or security. Threshold changes and exclusions require documented engineering justification; do not lower the threshold merely to bypass a failure. Module-specific coverage targets are goals, not separately enforced gates.

### Validation Frequency

| Checkpoint | Expected validation |
|---|---|
| Before code commits | Review changes, dependency compatibility, Ruff, pytest, staged diff |
| Push | General clean-install regression/coverage plus independent fresh PostgreSQL isolation job after updated workflow is adopted |
| Pull request | Passing CI, regression tests, compatibility, security and documentation review |
| Phase completion | Clean-environment audit, applicable integration and failure tests, coverage, benchmark evidence, documentation review |
| Scheduled checks (planned) | Dependency vulnerability scanning, extended integration tests, and performance regression testing |

Introduce additional checks as the relevant infrastructure is implemented.

Maintain phase-specific acceptance criteria and verification evidence
in the corresponding engineering acceptance records.

See the [Phase 0 acceptance record](docs/quality/phase-0-acceptance.md)
for the completed foundation milestone.

## Continuous Integration

The GitHub Actions workflow is defined in [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

### Configured Validation Pipeline

The workflow is designed to run on branch pushes and pull requests and includes:

1. Repository checkout and Python configuration, with pip download caching.
2. Clean virtual environment creation and interpreter isolation verification.
3. Installation of declared production and development dependencies.
4. Dependency compatibility verification using `pip check`.
5. Ruff linting and formatting verification.
6. Application initialization and in-process `/health` smoke test using FastAPI TestClient.
7. General pytest regression excluding the dedicated B7 suite, with configured 90% minimum combined coverage (the 100% local Section B target is tested separately).
8. JUnit XML, coverage XML and HTML report generation and artifact upload when available.
9. A separate database-isolation job in the proposed updated workflow: fresh project-scoped PostgreSQL, generated disposable credentials, role checks, upgrade to head, clean drift, actual B7 execution with at least the 23 baseline cases and zero skips/failures/errors, then isolated cleanup. The hosted run must confirm this job actually works.

Require both the existing general validation check and the separate database isolation check for integration where branch protection is configured. Verify the actual workflow run and SHA; a skipped B7 suite is not successful isolation validation. CI must validate committed source code without silently modifying it. Required check failures must remain genuine workflow failures. The smoke test does not verify a live network server.

### Workflow Validation

Actionlint is an optional standalone development tool for static GitHub Actions validation. On Windows, install it using `winget install --id rhysd.actionlint --exact`. Run the following from the repository root when workflow files change:

```bash
actionlint
```

Static validation does not replace execution on GitHub-hosted runners.

### Reports and Artifacts

Generated reports belong under `artifacts/` and should not be committed:

```text
artifacts/
├── test-results/pytest.xml
└── coverage/
    ├── coverage.xml
    └── html/index.html
```

CI uploads available test and coverage reports, including reports from failed tests, with a requested retention period of 14 days. Selected reproducible benchmark evidence may be tracked separately under `benchmarks/`.

### Implementation Status

The original CI workflow includes automated quality checks, coverage enforcement and report uploads. The revised workflow adds a separate database-isolation job; do not record it as passing before observing a run for the committed revision.

All subsequent pull requests must satisfy the applicable CI checks and configured branch protection requirements before integration into `main`.

Historical Phase 0 engineering evidence is documented in the
[CI validation record](docs/quality/ci-validation.md) and
[Phase 0 acceptance record](docs/quality/phase-0-acceptance.md).

Additional security scanning, extended integration, container, benchmark and release workflows remain future improvements.

## Pull Request Guidelines

Keep pull requests focused and reasonably sized. A pull request should explain:

- What changed and why.
- How the changes were tested.
- Any API, dependency, or configuration changes.
- Relevant security or compatibility considerations.
- Benchmark evidence for performance-sensitive changes.
- Related issues and documentation updates.

Before merging, confirm that applicable tests pass, required CI checks succeed, new behavior is adequately tested, and no unintended changes are included.

## Security Requirements

- Never commit secrets, credentials, private keys, or real environment files.
- Use `.env.example` only for safe placeholders and documented configuration names.
- Review changes for accidental disclosure of sensitive information, including logs and test artifacts.
- Apply least-privilege access and validate untrusted inputs.
- Review authentication, authorization, and tenant isolation whenever relevant. RLS is defense in depth, not a guarantee against compromised privileged roles or arbitrary SQL. Keep separate bootstrap, migration, runtime, authentication and management credentials. Do not expose PostgreSQL merely to make a host-side migration command work.
- Do not disclose sensitive vulnerability details or credentials in public issues. Use an available private reporting channel where possible.
- Rotate exposed credentials; removing a file from Git tracking does not erase it from repository history.

Automated vulnerability and secret scanning are planned improvements, not currently verified CI capabilities.

## Performance and Benchmarking

Performance improvements must be supported by reproducible benchmark evidence. SentinelGraph currently uses Locust for load testing.

Where applicable, document:

- Baseline and updated configurations, including commit references.
- Hardware, software versions, and deployment topology.
- Workload characteristics, concurrency, test duration, and replica count.
- Throughput, latency percentiles (including P95 and P99), and error rates.
- CPU and memory utilization.
- Relevant benchmark artifact locations and reproduction commands.
- Phase-specific technical and business KPIs.

Use comparable workloads and environments for baseline and updated measurements. Distinguish measured results from targets, hypotheses, and illustrative examples.

Performance improvement claims must not be introduced without supporting evidence. This applies to commit messages, documentation, benchmark reports, and portfolio claims.

See the [benchmark documentation](benchmarks/README.md) for project-specific guidance.

## Documentation Standards

Update relevant documentation when changing public APIs, architecture, dependencies, configuration, deployment procedures, or operational behavior.

- [Project README](README.md) — project overview, features, and roadmap.
- [Development setup](docs/development/setup.md) — installation and development instructions.
- [API contract](docs/api/api-contract.md) — endpoint behavior and request/response contracts.
- [Architecture documentation](docs/architecture/architecture.md) — system design.
- [Architecture decision records](docs/decisions/) — significant engineering decisions.
- [Section B verification](docs/verification/phase-1/section-b/verification.md) — preserve raw success/failure/retest evidence, source SHA, environment, timestamps and actual results. Never rewrite approved historical acceptance records to hide failures.
- [Benchmarks](benchmarks/) — reproducible performance evidence.

Clearly distinguish implemented, in-development, and planned functionality. Do not present unverified capabilities or measurements as completed results.

## References

- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Pytest Documentation](https://docs.pytest.org/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Coverage.py Documentation](https://coverage.readthedocs.io/)
- [pytest-cov Documentation](https://pytest-cov.readthedocs.io/)
- [Actionlint Documentation](https://github.com/rhysd/actionlint)

---

**SentinelGraph engineering principle:** Build deliberately, validate continuously, document decisions, and support claims with evidence.
