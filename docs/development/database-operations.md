# Database Operations Guide

| Attribute | Value |
| --- | --- |
| Project | SentinelGraph |
| Scope | Phase 1, Section B — local PostgreSQL development and verification |
| Branch | `feature/tenant-persistence` |
| Last updated | 2026-12-24 |
| Target environment | Windows 11, PowerShell, Docker Desktop, Python 3.14.11 |
| Companion documents | [Setup](setup.md), [Database Architecture](../architecture/database-architecture.md), [Tenant Isolation](../security/tenant-isolation.md) |

## 1. Purpose and prerequisites

This runbook describes database-specific local operations; use [setup.md](setup.md) for general development setup. Commands are based on the supplied Compose service names (`api`, `postgres`, `migrator`, `b7-tests`) and saved B7 files. The final repository was not mounted during authoring: compare active Compose profiles, variable names, volume mappings, and file paths with your checkout before execution.

Run from your repository root with Docker Desktop running:

```powershell
Set-Location D:\sentinelgraph
git status --short --branch
docker version
docker compose version
docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw "Compose validation failed." }
docker compose config --services
```

Use the existing `feature/tenant-persistence` branch and its tests. Do not merge it as part of database verification. Never publish the PostgreSQL port solely to run local tests; use the internal Compose network.

## 2. Database configuration

### 2.1 Environment inputs

Keep real values in a private local environment or an ignored `.env` file. Use unique, strong passwords for each database identity. Ensure `.env`, test environment files, database backups and private logs are excluded from Git and Docker build context. Use placeholder values only in tracked examples.

| Variable | Consumer / purpose |
| --- | --- |
| `POSTGRES_DB` | Database name: `sentinelgraph` |
| `POSTGRES_USER`, `POSTGRES_PASSWORD` | Bootstrap administrator (expected `sg_admin`) |
| `POSTGRES_MIGRATOR_USER`, `POSTGRES_MIGRATOR_PASSWORD` | Migration identity (`sg_migrator`) |
| `POSTGRES_RUNTIME_USER`, `POSTGRES_RUNTIME_PASSWORD` | Gateway runtime identity (`sg_runtime`) |
| `POSTGRES_AUTH_USER`, `POSTGRES_AUTH_PASSWORD` | Restricted authentication identity (`sg_auth`) |
| `POSTGRES_MANAGER_USER`, `POSTGRES_MANAGER_PASSWORD` | Controlled management identity (`sg_manager`) |
| `DATABASE_URL` | Runtime SQLAlchemy URL — never migration/admin credentials |
| `MIGRATION_DATABASE_URL` | Dedicated migration URL, consumed by the migration configuration |
| `MANAGEMENT_DATABASE_URL` | Management URL, used explicitly by B7 Compose |
| `AUTH_DATABASE_URL` | Dedicated `sg_auth` URL for the future authentication path |
| `DATABASE_POOL_SIZE` | Default 5 per runtime engine |
| `DATABASE_MAX_OVERFLOW` | Default 0 |
| `DATABASE_POOL_TIMEOUT` | Default 5 seconds waiting for a pooled connection |
| `DATABASE_CONNECT_TIMEOUT` | Default 5 seconds establishing a connection |

The supplied corrected Compose and environment template confirm the variable names above. Check the active configuration before running, particularly environment overrides and dedicated test credentials. Compose may require values at model interpolation even when launching an unrelated service.

Illustrative private configuration (replace placeholders, never paste literal passwords into tracked docs):

```dotenv
POSTGRES_DB=sentinelgraph
POSTGRES_USER=sg_admin
POSTGRES_PASSWORD=REPLACE_WITH_PRIVATE_ADMIN_PASSWORD
POSTGRES_MIGRATOR_USER=sg_migrator
POSTGRES_MIGRATOR_PASSWORD=REPLACE_WITH_PRIVATE_MIGRATOR_PASSWORD
POSTGRES_RUNTIME_USER=sg_runtime
POSTGRES_RUNTIME_PASSWORD=REPLACE_WITH_PRIVATE_RUNTIME_PASSWORD
POSTGRES_AUTH_USER=sg_auth
POSTGRES_AUTH_PASSWORD=REPLACE_WITH_PRIVATE_AUTH_PASSWORD
POSTGRES_MANAGER_USER=sg_manager
POSTGRES_MANAGER_PASSWORD=REPLACE_WITH_PRIVATE_MANAGER_PASSWORD

DATABASE_URL=postgresql+psycopg://sg_runtime:URL_ENCODED_RUNTIME_PASSWORD@postgres:5432/sentinelgraph
MIGRATION_DATABASE_URL=postgresql+psycopg://sg_migrator:URL_ENCODED_MIGRATOR_PASSWORD@postgres:5432/sentinelgraph
AUTH_DATABASE_URL=postgresql+psycopg://sg_auth:URL_ENCODED_AUTH_PASSWORD@postgres:5432/sentinelgraph
MANAGEMENT_DATABASE_URL=postgresql+psycopg://sg_manager:URL_ENCODED_MANAGER_PASSWORD@postgres:5432/sentinelgraph
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=0
DATABASE_POOL_TIMEOUT=5
DATABASE_CONNECT_TIMEOUT=5
```

This is a partial configuration example, not a complete replacement for the final environment template. Raw PostgreSQL password variables contain the actual password; the URL password component must be percent-encoded when required. Shell environment values can override dotenv values. The host `postgres` resolves inside the Compose network, not necessarily from the Windows host.

### 2.2 Credential separation

| Execution path | Required identity |
| --- | --- |
| Normal gateway engine | sg_runtime |
| Alembic migration service | sg_migrator |
| Pre-authentication lookup | sg_auth |
| Controlled management/fixture seeding | sg_manager |
| Database bootstrap and approved administrative operations | sg_admin |

The API runtime must not receive the administrator or migration URL, raw bootstrap passwords, or the complete privileged environment file. Configure per-service environment mappings. Never print `docker compose config`, container environment dumps or full connection URLs in public evidence; use `config --quiet` and `config --services` instead.

## 3. PostgreSQL lifecycle

### 3.1 Start

```powershell
docker compose up -d --wait postgres
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL failed to start." }
docker compose ps postgres
docker compose logs --tail 80 postgres
```

The initial bootstrap creates required roles and schema on an empty database data directory. Updating initialization scripts or password environment values does not automatically change an already initialized database. Check existing state and use a deliberate administrative change when necessary.

Health status indicates server readiness, not successful authentication as the runtime user, correct schema revision or tenant isolation.

After applying migrations, start/rebuild the API as needed:

```powershell
docker compose up -d --build --wait api
if ($LASTEXITCODE -ne 0) { throw "API startup failed." }
Invoke-RestMethod http://localhost:8000/health
```

The Phase 0 health endpoint alone is not a database security or readiness test.

### 3.2 Stop and restart safely

Stop application traffic before database shutdown:

```powershell
docker compose stop api
docker compose stop postgres
docker compose ps -a
```

Restart via `docker compose up -d --wait postgres`, then the API. `docker compose stop` preserves containers and volumes. `docker compose down` ordinarily removes project containers and networks while retaining named volumes, but inspect actual volume configuration. Do not add `--volumes` during ordinary shutdown.

## 4. Alembic migration lifecycle

Use the dedicated migrator service; if it is behind the `tools` profile, explicit `run` of the service normally activates it, or supply `--profile tools`. Confirm the service is configured to invoke Alembic with the specified arguments.

### 4.1 Inspect before applying

```powershell
docker compose run --rm migrator current
if ($LASTEXITCODE -ne 0) { throw "Cannot read current migration revision." }
docker compose run --rm migrator heads
if ($LASTEXITCODE -ne 0) { throw "Cannot read migration heads." }
docker compose run --rm migrator history --verbose
if ($LASTEXITCODE -ne 0) { throw "Cannot read migration history." }
```

B5 initial revision is `47555dc3a6c7`; B6 security revision `d85604afac35` is the observed head. Check the actual revision history after subsequent changes. Resolve unexpected multiple heads intentionally.

### 4.2 Apply migrations

On a new isolated or approved development database:

```powershell
docker compose up -d --wait postgres
if ($LASTEXITCODE -ne 0) { throw "Database startup failed." }
docker compose run --rm migrator upgrade head
if ($LASTEXITCODE -ne 0) { throw "Migration upgrade failed." }
docker compose run --rm migrator current
if ($LASTEXITCODE -ne 0) { throw "Migration verification failed." }
```

Rebuild the migrator image if migration files are copied at build time and have changed. Confirm current equals the intended head. Never run migrations using the gateway runtime identity or manually stamp a revision to conceal unapplied SQL. For a non-disposable database, take and verify an appropriate backup, review migration impact, and plan recovery first.

### 4.3 Detect model/schema drift

```powershell
docker compose run --rm migrator check
if ($LASTEXITCODE -ne 0) { throw "Schema drift check failed." }
```

Expected output when synchronized: `No new upgrade operations detected.` A previous B5 run reported all five tables as new due to a reflection/search-path issue; a corrected check was subsequently reported. Confirm the final Alembic environment explicitly controls schema/search path and validates migration identity.

Do not create a new migration merely because reflection incorrectly sees existing tables as absent. Inspect current revision, schema-qualified table presence, search path, metadata and include-schema settings first. A clean Alembic check does not validate RLS, function definitions or privilege grants; use catalog tests.

### 4.4 Create reviewed revisions

For model changes, generate a candidate revision using the repository's established writable source/bind-mount workflow:

```powershell
docker compose run --rm migrator revision --autogenerate -m "describe schema change"
```

Confirm the generated file is actually present in the host repository before proceeding. Use manually authored migrations for security objects such as policies, grants and restricted functions. Review generated DDL, ordering, indexes, default values and downgrade behavior. Test upgrades from the prior revision and a fresh isolated database; retain source SHA and output.

Do not modify already applied historical revisions to repair a shared environment. Create a corrective revision. Downgrade only on disposable data after reviewing the downgrade SQL and explicit scope; security downgrades can remove isolation.

## 5. Verify connections, roles and schema

### 5.1 Actual API runtime identity

With the API image rebuilt and running, execute this secret-safe probe using the URL actually passed to the API. It does not report passwords or connection strings:

```powershell
@'
import os
import sys
import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

async def main():
    engine = None
    try:
        engine = create_async_engine(
            os.environ["DATABASE_URL"],
            hide_parameters=True,
            connect_args={"connect_timeout": 5},
        )
        async with engine.connect() as conn:
            row = (await conn.execute(text("""
                SELECT current_user, session_user, current_database(),
                       rolsuper, rolbypassrls, rolcreaterole, rolcreatedb, rolreplication
                FROM pg_roles WHERE rolname = current_user
            """))).one()
        if tuple(row[:3]) != ("sg_runtime", "sg_runtime", "sentinelgraph") or any(row[3:]):
            sys.exit("Unexpected runtime identity or role attributes.")
        print("Runtime database identity and role attributes: PASS")
    except Exception:
        sys.exit("Database probe failed. Diagnose privately without exposing URLs.")
    finally:
        if engine is not None:
            await engine.dispose()

asyncio.run(main())
'@ | docker compose exec -T api python -
if ($LASTEXITCODE -ne 0) { throw "Runtime database probe failed." }
```

Run the equivalent identity checks in B7 and the migration service as designed. A runtime probe is not an RLS/grant test.

### 5.2 Read-only catalog inspection

Use an appropriately authorized administrative/catalog-reading connection. Open psql inside the running PostgreSQL service, without placing the password on the command line:

```powershell
docker compose exec postgres psql -U sg_admin -d sentinelgraph
```

If authentication is requested, supply credentials privately. Local socket authentication is not a substitute for testing the API's network credentials.

```sql
SELECT current_user, session_user, current_database(), current_schema();
SHOW server_version;
SHOW search_path;

SELECT rolname, rolsuper, rolcreatedb, rolcreaterole, rolbypassrls, rolreplication
FROM pg_roles
WHERE rolname IN ('sg_admin','sg_migrator','sg_runtime','sg_auth','sg_manager')
ORDER BY rolname;

SELECT parent.rolname AS granted_role, member.rolname AS member_role
FROM pg_auth_members m
JOIN pg_roles parent ON parent.oid = m.roleid
JOIN pg_roles member ON member.oid = m.member
WHERE member.rolname IN ('sg_runtime','sg_auth','sg_manager','sg_migrator')
ORDER BY member_role, granted_role;

SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,
       pg_get_userbyid(c.relowner) AS owner
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'sentinelgraph' AND c.relkind = 'r'
ORDER BY c.relname;

SELECT tablename, policyname, roles, cmd, qual, with_check
FROM pg_policies
WHERE schemaname = 'sentinelgraph'
ORDER BY tablename, policyname;

SELECT grantee, table_name, privilege_type
FROM information_schema.role_table_grants
WHERE table_schema = 'sentinelgraph'
ORDER BY grantee, table_name, privilege_type;

SELECT grantee, table_name, column_name, privilege_type
FROM information_schema.column_privileges
WHERE table_schema = 'sentinelgraph' AND table_name = 'api_keys'
ORDER BY grantee, column_name, privilege_type;

SELECT p.proname, p.prosecdef, p.proconfig,
       pg_get_userbyid(p.proowner) AS owner, p.proacl
FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
WHERE n.nspname = 'sentinelgraph' AND p.proname = 'lookup_api_key';

SELECT version_num FROM sentinelgraph.alembic_version;
```

Exit psql using `\q`. Compare results to [Tenant Isolation](../security/tenant-isolation.md) and final migration source. Information-schema grants depend on the inspecting role's visibility; check effective privilege functions and B7 denial probes in addition to listings. Never copy live tenant rows or credential digests into evidence.

## 6. Testing and evidence

### 6.1 Unit and regression checks

From the activated project virtual environment:

```powershell
python -m pip check
python -m pytest tests --ignore=tests/integration/test_database_isolation.py --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=100
if ($LASTEXITCODE -ne 0) { throw "Regression tests failed." }
python -m ruff check .
if ($LASTEXITCODE -ne 0) { throw "Ruff lint failed." }
python -m ruff format --check .
if ($LASTEXITCODE -ne 0) { throw "Ruff formatting failed." }
```

For a focused run, use pytest's selection (confirm actual paths with `--collect-only`):

```powershell
python -m pytest --collect-only -q -k "database"
python -m pytest -v -k "database and not isolation"
```

Some integration tests require explicit opt-in/service availability. Never confuse skipped cases with passing real-database tests. Do not pass production/database credentials to generic test invocations. Follow the individual test configuration.

### 6.2 B7 isolated integration suite

Files: `docker-compose.yml`, `docker-compose.b7.yml`, `Dockerfile.b7` and `tests/integration/test_database_isolation.py`.

The B7 overlay passes `SG_RUN_B7=1`, `B7_RUNTIME_DATABASE_URL` from `DATABASE_URL`, and `B7_MANAGER_DATABASE_URL` from `MANAGEMENT_DATABASE_URL` to a dedicated test runner. The test code requires hostname `postgres`, database `sentinelgraph`, and the exact `sg_runtime` and `sg_manager` identities. Fixtures are synthetic and intentionally persist until the disposable database is discarded.

**Isolation preflight is mandatory.** Use a distinct Compose project and dedicated test credentials. Confirm no fixed container names collide with the ordinary project; neither PostgreSQL storage nor network may be external/shared, or bind the normal development data directory. If the base definition fixes names or shared volumes/networks, adjust the isolated overlay before proceeding. A different project name alone is insufficient. Inspect project labels/mounts locally; do not print resolved secrets.

Example PowerShell workflow (create an ignored private `.env.b7` with all required test settings first; this filename is a suggested convention, not a verified existing file):

```powershell
$B7Compose = @(
    "-p", "sentinelgraph-b7-test",
    "--env-file", ".env.b7",
    "-f", "docker-compose.yml",
    "-f", "docker-compose.b7.yml",
    "--profile", "tools"
)
docker compose @B7Compose config --quiet
if ($LASTEXITCODE -ne 0) { throw "B7 configuration invalid." }
docker compose @B7Compose config --services
docker compose @B7Compose ps -a
docker volume ls --filter label=com.docker.compose.project=sentinelgraph-b7-test
```

Verify the isolated project and confirm actual mount/network settings before running:

```powershell
docker compose @B7Compose up -d --wait postgres
if ($LASTEXITCODE -ne 0) { throw "B7 PostgreSQL startup failed." }

docker compose @B7Compose run --rm --build migrator upgrade head
if ($LASTEXITCODE -ne 0) { throw "B7 migration failed." }

docker compose @B7Compose build b7-tests
if ($LASTEXITCODE -ne 0) { throw "B7 test image build failed." }

$Evidence = "docs\verification\phase-1\section-b\evidence"
New-Item -ItemType Directory -Force $Evidence | Out-Null

$B7Log = Join-Path $Evidence "B7-isolation-rerun-$(Get-Date -Format yyyyMMddHHmmss).txt"
if (Test-Path $B7Log) { throw "Evidence already exists." }
$B7Output = @()
docker compose @B7Compose run --rm b7-tests 2>&1 |
    ForEach-Object { $_.ToString() } |
    Tee-Object -Variable B7Output
$B7ExitCode = $LASTEXITCODE
$B7Output | Out-File -FilePath $B7Log -Encoding utf8
"Native exit code: $B7ExitCode" | Out-File -FilePath $B7Log -Append -Encoding utf8
if ($B7ExitCode -ne 0) { throw "B7 integration verification failed." }
```

On PowerShell versions where Docker progress sent to stderr appears as `NativeCommandError`, that formatting alone is not a pytest failure. Prefer PowerShell 7 for clear native output and inspect the native exit code, full pytest summary, skips and tracebacks. Under a terminating-error policy ensure the output is retained and the exit code captured before any other native command; do not suppress genuine failures.

Inspect the output for the actual collected, passed, failed, skipped and error counts. An exit code of zero with skipped B7 probes does not establish completion. The saved test source defines 23 expected parameterized cases (confirm the actual collection for your revision); the final suite output, not this expected count, is authoritative.

Capture source identity and sanitized environment:

```powershell
git branch --show-current
git rev-parse HEAD
git status --short
docker compose @B7Compose run --rm migrator current
```

Store the outputs with the evidence after confirming they contain no secrets. Do not mix results from different revisions or test environments without clear labels.

## 7. Troubleshooting

| Symptom | Likely check / action |
| --- | --- |
| Compose reports required variable missing | Check active environment file and shell overrides; use `config --quiet` |
| Hostname `postgres` not resolved from Windows | It is an internal Compose hostname; run probes within the appropriate service/network |
| Connection refused or timeout | Check service health, logs, network and URL host/port; do not expose port to bypass network design |
| Password authentication failed (28P01) | Match raw role password with URL-encoded component; verify existing role/password state privately |
| Runtime connected as admin or migrator | Stop protected traffic; correct runtime URL and service mapping; repeat actual role probe |
| Required role absent | Check bootstrap script and initialized-volume state; use reviewed administrative remediation or a confirmed disposable reset |
| Pool timeout | Check leaked sessions, long transactions, concurrency and server capacity; do not increase pool blindly |
| Relation missing (42P01) | Check applied revision, correct database and schema-qualified references |
| Permission/RLS failure (42501) | Check role, column grants, policy and transaction tenant context; never disable RLS or grant broad access to solve runtime errors |
| FK violation (23503) | Validate referenced entity and same-tenant ownership |
| Alembic suggests already-existing tables | Check revision, schema reflection, search path, include-schema configuration and actual catalog |
| Alembic revision mismatch or multiple heads | Inspect history and source checkout; resolve intentionally, never stamp away inconsistencies |
| B7 skips | Ensure isolated test runner sets SG_RUN_B7=1 and both B7 URLs, then inspect actual collected tests |
| Unexpected existing B7 data | Confirm distinct project, storage and test configuration; reset only explicitly disposable isolated storage |

## 8. Safe development and test resets

A reset can irreversibly delete all database data. Prefer continuing with ordinary stop/start; avoid resetting the normal development database to repair a migration error.

### 8.1 Disposable B7 project

After recording results, inspect the isolated project's containers and volumes:

```powershell
docker compose @B7Compose ps -a
docker volume ls --filter label=com.docker.compose.project=sentinelgraph-b7-test
```

Only after verifying the named project uses disposable, project-local storage and no ordinary development bind mount or shared volume, run:

```powershell
$Confirm = Read-Host "Type DELETE-B7 to delete isolated B7 data"
if ($Confirm -cne "DELETE-B7") { throw "Reset cancelled." }
docker compose @B7Compose down --volumes
if ($LASTEXITCODE -ne 0) { throw "B7 project cleanup failed." }
```

This deletes the isolated project's named and anonymous Compose volumes. Do not execute if the project targets important data. External volumes are not managed by Compose; manually shared or bind-mounted data requires separate assessment.

### 8.2 Normal development project

1. Verify the exact Compose project, database identity, mounts and volume contents.
2. Determine whether any data is valuable; back up and test restore first.
3. Stop the API and database.
4. Prefer a separate fresh disposable project for schema experiments rather than deleting the existing development project.
5. If a normal development reset is explicitly approved, use the appropriate project-specific `down --volumes` only after backup and confirmation; never use global `docker volume prune`, `system prune --volumes` or arbitrary volume removal.
6. Reinitialize PostgreSQL, apply migration head, confirm roles/schema and re-run the regression/integration suite.

No reset command should target production or an unidentified volume.

## 9. Backup and recovery limitations

Section B does not establish automated backups, point-in-time recovery (PITR), disaster recovery, retention, encrypted backup storage, or availability guarantees. Docker named volumes provide persistence, not backup.

For a development logical backup, use an authorized identity with sufficient read privileges across the intended database; the tenant-scoped runtime role is not appropriate for a full backup. Example workflow with the configured PostgreSQL administrator (confirm exact privileges and authentication locally):

```powershell
# Database dump inside the container, avoiding PowerShell binary redirection.
docker compose exec -T postgres sh -c 'umask 077; PGPASSWORD="$POSTGRES_PASSWORD" pg_dump -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/sentinelgraph-dev.dump'
if ($LASTEXITCODE -ne 0) { throw "Database backup failed." }

# Choose an access-controlled directory outside the repository.
$BackupDir = "D:\sentinelgraph-private-backups"
New-Item -ItemType Directory -Force $BackupDir | Out-Null
$BackupFile = Join-Path $BackupDir ("sentinelgraph-dev-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".dump")
docker compose cp postgres:/tmp/sentinelgraph-dev.dump $BackupFile
if ($LASTEXITCODE -ne 0) { throw "Backup copy failed." }
Get-FileHash $BackupFile -Algorithm SHA256
docker compose exec -T postgres rm -f /tmp/sentinelgraph-dev.dump
```

Protect the backup directory with appropriate access controls; a dump can contain confidential tenant data and credential digests. Do not commit or share it. A checksum only detects subsequent file changes; it is not proof of restorability.

A database-level dump does not by itself capture all cluster-wide roles, memberships, deployment secrets or external authentication peppers. Maintain a reviewed bootstrap/migration procedure and protected secrets backup strategy separately. Restore only into a fresh, isolated database with compatible PostgreSQL tooling and required roles; review `pg_restore --list`, test the restore, reconcile owners/grants/RLS and run B7 before trusting recovered data. Avoid destructive restore flags against a live environment.

## 10. Evidence and related documentation

Record commands, timestamp, source SHA, working-tree state, image/server version, applied migration head, actual test summary, exit code and limitations in [Section B verification](../verification/phase-1/section-b/verification.md). Keep raw evidence under its `evidence/` directory using the established project naming convention.

Related: [Database dependencies](database-dependencies.md), [Database architecture](../architecture/database-architecture.md), [Tenant isolation](../security/tenant-isolation.md), [Threat model](../security/threat-model.md).

## 10. Fresh verification after bootstrap correction

The 2026-12-24 initial fresh test failed on `role "sg_auth" does not exist`; the role catalog also lacked `sg_manager`. The script correction at `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` now creates both roles alongside the existing restricted roles. All four service roles require distinct passwords, no elevated privilege flags, and exact migration-required service names. Administrator is independent. Preserve the failed raw log; it uses mixed PowerShell encodings. The successful fresh retest used separate storage and a consistent UTF-8 record.

For a fresh repeat, choose a unique project name, use the existing B7 arguments while replacing only the project name, verify that the resolved PostgreSQL named volume and network have project-specific names, are not external, and no pre-existing volume or host data mount is shared. Check all database URLs (without printing them) target that project's internal postgres service and expected role. Start only PostgreSQL, verify the five role flags, query migrator current before upgrade, then upgrade to head, compare current/heads, check drift, and run B7. Preserve separate logs with source SHA, timestamps and native exit codes. See [fresh retest](../verification/phase-1/section-b/evidence/B5-B7-fresh-validation-retest.txt) for the observed command sequence. Do not create roles manually merely to pass a reproducibility check or modify past migrations to conceal a bootstrap failure.

For existing initialized storage, plan any missing-role creation as a controlled administrative operation; changing a bootstrap file or restarting does not rerun initialization scripts. Ordinary developer data must never be removed solely to demonstrate a fresh upgrade.
