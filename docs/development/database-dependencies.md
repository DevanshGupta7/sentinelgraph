# Database Dependency Selection Evidence

## 1. Scope and status (historical B1 execution)

| Attribute | Recorded value |
| --- | --- |
| Project | SentinelGraph |
| Roadmap | Phase 1 — Section B, Task B1 |
| Evidence record | B1.12 — Database dependency selection |
| Validation date | 2026-12-12 |
| Recorded validation timestamp | 2026-12-12 21:53:05 +05:30 (IST) |
| Branch | `feature/tenant-persistence` |
| Recorded local HEAD | `33c9074e66c6d1da76d1a67d06e942afda708323` |
| Status at recorded date | **Dependency validation passed; PostgreSQL candidate selection pending** |

This record documents the selection and observed compatibility of the asynchronous PostgreSQL persistence dependencies. It does not constitute acceptance of the PostgreSQL integration or of Phase 1 as a whole.

## 2. Validation environment

| Environment | Configured or selected version | Observed version |
| --- | --- | --- |
| Local Windows Python | — | CPython `3.14.11` |
| Local pip | — | `26.3.1` |
| Docker Python | `python:3.14.11-slim-trixie` | `3.14.11` |
| GitHub Actions Python | `3.14.11` | `3.14.11` (reported from CI logs) |

The local platform was Windows 11, AMD64 (platform version `10.0.26300`), as recorded in the supplied pip resolution report. All three interpreter environments use the same observed Python patch version.

## 3. Selected dependencies

| Dependency | Selected version | Windows installed version | Purpose / configuration |
| --- | --- | --- | --- |
| SQLAlchemy | `2.1.10` | `2.1.10` | Asynchronous database access; `asyncio` extra |
| Psycopg | `3.3.10` | `3.3.10` | PostgreSQL driver; `binary` extra |
| Alembic | `1.20.1` | `1.20.1` | Versioned database migrations |

Selected direct dependency declarations:

```text
SQLAlchemy[asyncio]==2.1.10
psycopg[binary]==3.3.10
alembic==1.20.1
```

These declarations reflect the supplied resolution report and installed versions. The dependency manifest itself was not supplied for inspection.

### Supporting dependencies

| Dependency | Version | Evidence |
| --- | --- | --- |
| psycopg-binary | `3.3.10` | Resolution report and local `pip show` |
| greenlet | `3.5.6` | Local `pip show` and successful import |
| typing-extensions | `4.16.0` | Local `pip show` |
| MarkupSafe | `3.0.4` | Local `pip show` |
| Mako | `1.4.3` | Resolution report |
| tzdata | `2026.6` | Resolution report |

Mako and tzdata versions are resolution-report observations, not separately confirmed installed versions. Greenlet, typing-extensions and MarkupSafe were absent from the earlier install list but are confirmed present in the local environment.

## 4. Dependency and runtime validation

| Check | Actual observation | Result |
| --- | --- | --- |
| Dependency resolution | Six distributions in the pip report; no apparent resolution conflicts | PASS |
| Package metadata compatibility | Declared Python requirements permit Python 3.14 | PASS |
| Windows native wheel compatibility | SQLAlchemy and psycopg-binary use `cp314-cp314-win_amd64` wheels | PASS |
| Distribution metadata | All six distributions non-yanked; PyPI file distribution URLs and SHA-256 hashes recorded | PASS |
| Local dependency consistency | `python -m pip check`: `No broken requirements found.` | PASS |
| Local package imports | SQLAlchemy, Psycopg, Alembic and Greenlet imported successfully; versions matched the local package records | PASS |
| Local Psycopg implementation | `psycopg.pq.__impl__`: `binary` | PASS |
| Async engine initialization | `create_async_engine('postgresql+psycopg://')` initialized successfully | PASS |
| Docker dependency consistency | Container `pip check`: `No broken requirements found.` | PASS |
| Docker native imports | SQLAlchemy, Psycopg, Alembic and Greenlet imported successfully | PASS |
| Docker Psycopg implementation | `psycopg.pq.__impl__`: `binary` | PASS |

Engine initialization does not establish a database connection. Distribution hashes are recorded in the report but have not been independently verified against downloaded artifacts.

## 5. Docker build evidence

| Attribute | Actual observation |
| --- | --- |
| Build command | `docker compose build` |
| Compose service | `api` |
| Base image | `python:3.14.11-slim-trixie` |
| Base image digest | `sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e` |
| Application image | `sentinelgraph:0.1.0` |
| Exported manifest list digest | `sha256:670aa49b4b9fe31681c5cc385a092f44cca141f657bcf1ca8c1894695d971632` |
| Build result | PASS — 13/13 build operations finished; image built |
| Build cache | Dependency installation and application copy layers were cached |
| Container Python | `3.14.11` |
| Container imports and dependency check | PASS |

The successful cached build and subsequent container runtime checks establish that the tested image contains a working dependency stack. A clean, uncached dependency installation was not demonstrated by this build log. Exact package versions inside the container were not printed by the supplied commands.

## 6. Regression and code quality evidence

Command: `python -m pytest --cov --cov-report=term-missing`

| Metric | Actual result |
| --- | --- |
| Pytest version | `9.2.0` |
| Tests collected | 68 |
| Passed | 68 |
| Failed | 0 |
| Skipped | 0 |
| Database dependency unit tests | 2 passed (included in total) |
| Test duration | 2.04 seconds |
| Statements | 104 |
| Missed statements | 0 |
| Branches | 2 |
| Partial branches | 0 |
| Required coverage | 90.00% |
| Measured coverage | **100.00%** |
| Coverage threshold | PASS |
| Ruff lint (`python -m ruff check .`) | PASS — all checks passed |
| Ruff formatting (`python -m ruff format --check .`) | PASS — 61 files already formatted |

Coverage applies to the measured application files in the supplied report; it does not establish coverage of PostgreSQL persistence functionality that has not yet been implemented.

## 7. CI evidence

| Attribute | Recorded value |
| --- | --- |
| Workflow run | [GitHub Actions run 48951359932](https://github.com/DevanshGupta7/sentinelgraph/actions/runs/48951359932) |
| Configured Python version | `3.14.11` |
| Observed Python version | `3.14.11` |
| Workflow result | PASS (reported by maintainer) |

The run URL, interpreter versions and result were supplied by the maintainer. The workflow logs and run commit SHA were not independently inspected; correspondence with the recorded local HEAD has not been confirmed. The local working-tree status was not captured.

## 8. PostgreSQL candidate image (as recorded on 2026-12-12)

| Attribute | Recorded value |
| --- | --- |
| Selected candidate image | **Not yet selected** |
| Compose image inventory | `sentinelgraph:0.1.0` only |
| PostgreSQL service | Not present in the supplied Compose service inventory |
| Selection status | PENDING |
| Database connectivity | Not evaluated |

No PostgreSQL image tag, digest or server version is asserted. Record the selected candidate image after the selection decision is made and before closing the required B1 evidence record.

## 9. Evidence references and conclusion

Evidence sources:

- Supplied pip resolution report (`Pasted text(20261212-155926).txt`): schema version 1, pip `26.3.1`.
- Maintainer-supplied PowerShell validation outputs dated 2026-12-12: installed versions, dependency checks, native imports, Docker build and runtime checks, regression tests, coverage and Ruff results.
- Maintainer-reported [GitHub Actions run](https://github.com/DevanshGupta7/sentinelgraph/actions/runs/48951359932).

**Conclusion:** The selected dependency stack passed the observed Windows and Docker compatibility checks using Python `3.14.11`, with the Psycopg binary implementation active in both environments. All 68 regression tests passed, measured coverage reached 100.00%, and Ruff checks passed. CI success was reported by the maintainer.

**At the recorded 2026-12-12 execution, B1.12 remained open** because the required PostgreSQL candidate image had not yet been selected. At that date the CI run revision and candidate image still required confirmation. Live database connectivity, migration execution, clean Docker rebuild reproducibility and vulnerability status are not established by this evidence.

## 10. Section B follow-up — 2026-12-24

The submitted B1 and B2 collector logs resolve the historical compatibility and PostgreSQL selection gap without rewriting the 2026-12-12 record. Collector branch: `feature/tenant-persistence`; source: `05ebc55e7d69cc74c021b601c634e92bf97536a5`.

| Component | Observed version / result |
| --- | --- |
| Python | 3.14.11, Windows and Linux API container |
| pip | 26.3.1 |
| SQLAlchemy | 2.1.10 |
| Psycopg / psycopg-binary | 3.3.10 / 3.3.10; binary implementation active locally and in API |
| Alembic | 1.20.1 |
| Greenlet | 3.5.6 |
| PostgreSQL | 18.7 (server version 180007), observed image `postgres:18.7-bookworm`, short ID `d010eedf02d9` |
| API image | `sentinelgraph:0.1.0`, short ID `7f3881194a7e` |
| Dependency checks | No broken requirements; local/API imports and async engine initialization succeeded |
| Connectivity | B2 healthy services; runtime login succeeded; invalid password rejected |

The 17:25 collector recorded **67/67 passed**, **90.84%** coverage (excluding all integration tests). At the corrected source `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`, the 18:58 post-fix suite records **104/104 passed**, **100.00%** app coverage (235 statements and 16 branches, zero misses or partial branches), Ruff lint and 83 formatted files, and pip check exit 0. B7 separately reports 23/23 fresh retest passed; do not combine its coverage arithmetically. All historical results are retained.

Full immutable image digests, final CI and independent manifest/source inspection remain outstanding. No vulnerability scan, fresh migration upgrade, or clean-build reproducibility is claimed by this record.

Evidence: [B1](../verification/phase-1/section-b/evidence/B1-dependency-validation.txt), [B2](../verification/phase-1/section-b/evidence/B2-database-integration.txt), [final validation](../verification/phase-1/section-b/evidence/section-b-final-validation.txt), [Section B verification](../verification/phase-1/section-b/verification.md), [ADR-006](../decisions/ADR-006-postgresql-persistence.md).

## 11. Reproducibility evidence

[Fresh upgrade and isolation retest](../verification/phase-1/section-b/evidence/B5-B7-fresh-validation-retest.txt) and [post-fix application validation](../verification/phase-1/section-b/evidence/section-b-post-fix-validation.txt) establish local reproducibility in the recorded scope. Earlier B1 package versions and PostgreSQL image observation remain historical at the collector SHA, not an independently remeasured dependency inventory at the correction SHA. Final GitHub Actions and complete PostgreSQL immutable image identity remain unconfirmed.
