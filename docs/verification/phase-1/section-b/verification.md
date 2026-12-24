# Phase 1 — Section B Verification and Acceptance Record

## 1. Record control

| Attribute | Value |
| --- | --- |
| Project | SentinelGraph — Distributed AI Gateway & Security Intelligence |
| Roadmap scope | Phase 1, Section B — PostgreSQL and multi-tenant persistence (B1–B7) |
| Verification date | 2026-12-24 (IST) |
| Development branch | `feature/tenant-persistence` |
| Original collector revision | `05ebc55e7d69cc74c021b601c634e92bf97536a5` (17:25:05–17:25:42 IST) |
| Initial fresh failure | Same revision, 18:38 IST; missing authentication and management bootstrap roles |
| Corrected implementation revision | `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` |
| Fresh isolated retest window | 18:54:04–18:54:27 IST, corrected revision |
| Post-fix local quality window | 18:58:40–18:58:46 IST, corrected revision |
| Recorded working tree | Dirty due to documentation/evidence changes; initial collector showed six untracked docs; retest/post-fix showed two modified docs and untracked docs/evidence, no tracked code modifications listed |
| Initial / security revisions | `47555dc3a6c7` / `d85604afac35` |
| Technical implementation disposition | All B1–B7 scoped local/database checks supported, including corrected fresh bootstrap |
| Official acceptance | **Local verification complete; CI evidence and maintainer approval pending** |
| Merge authorization | None; remain on feature branch |

This record reconciles all 12 supplied logs, retains both failed and successful fresh installation evidence, and distinguishes historical collector results from post-fix runs. Reviewer inspected supplied documentation and logs, not the complete repository or independently executed tests. Observed passes are limited to tested cases and recorded revisions.

### 1.1 Evidence classification

| Label | Meaning |
| --- | --- |
| PASS (observed) | Actual supplied output supports the specified check at its recorded scope |
| PARTIAL | Some checks passed; one or more required elements are unverified |
| PASS (historical) | An available recorded result supports the stated check at its recorded revision/scope; not a final Section B pass |
| FAIL (historical) | A recorded execution failed; retain it even if a correction is subsequently reported |
| REPORTED | Maintainer reported the result, but the complete supporting final raw output is unavailable here |
| DEFINED | Source or procedure describes the check; no execution result established |
| PENDING | Required result or identifying evidence is unavailable |
| N/A | Outside Section B scope, with explicit rationale |

## 2. Verification environment

| Parameter | Recorded observation |
| --- | --- |
| Host | Windows AMD64; pytest win32; historical B1 recorded Windows 11 |
| Python | 3.14.11, observed locally and in API container |
| pip | 26.3.1 |
| SQLAlchemy / Psycopg / Psycopg binary / Alembic / Greenlet | 2.1.10 / 3.3.10 / 3.3.10 / 1.20.1 / 3.5.6 |
| Psycopg implementation | binary, local and API container |
| Pytest | 9.2.0 |
| Docker Desktop / Engine / Compose | 4.103.0 / 29.10.2 / v5.8.1 |
| API image (original collector) | `sentinelgraph:0.1.0`, short image ID `7f3881194a7e`, linux/amd64; corrected retest rebuilt images, so do not attribute the earlier image ID to the retest |
| PostgreSQL (original collector) | Server version 180007 = 18.7; image `postgres:18.7-bookworm`, short ID `d010eedf02d9`, linux/amd64 |
| Database / schema | `sentinelgraph` / `sentinelgraph` |
| Runtime role | `sg_runtime` |
| Migration role | `sg_migrator` |
| B7 isolated project | `sentinelgraph-b7-test`; Linux Python 3.14.11, pytest 9.2.0 |
| B7 pool configuration | Saved source config: size 1, overflow 0, pool/connect timeouts 5 s |
| Fresh B7 retest | `sentinelgraph-b7-fresh-20261224185353`, corrected SHA `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`, head `d85604afac35`, 18:54:04–18:54:27 IST |
| Full immutable PostgreSQL image digest | Not captured; previously observed short ID only |

Historical B1 revision: `33c9074e66c6d1da76d1a67d06e942afda708323`. Current collector revision is different. Source: [B1](evidence/B1-dependency-validation.txt), [B2](evidence/B2-database-integration.txt), [B7](evidence/B7-isolation-tests.txt), [final validation](evidence/section-b-final-validation.txt).

## 3. Section B objectives

- Select compatible database dependencies and integrate PostgreSQL as durable relational storage.
- Establish validated runtime settings and a bounded asynchronous engine/session lifecycle.
- Introduce the five-table identity and policy schema, constraints, indexes and versioned Alembic migration history.
- Separate database identities and enforce least privilege and transaction-local tenant RLS.
- Verify real PostgreSQL behavior under defined positive/negative isolation probes, including pooled connection reuse and rollback.
- Preserve reproducible evidence and document limitations before continuing to application authentication.

Application-level authorization, HMAC verification, credential lifecycle, distributed traffic control, inference, retrieval and cost accounting are outside this section's completion claim.

## 4. B1–B7 completion records

| Task | Deliverable | Actual observation | Disposition |
| --- | --- | --- | --- |
| B1 | Dependency selection | Seven collector commands exit 0, selected local/API package versions and binary driver agree; post-fix pip check exit 0 | PASS (observed; full PostgreSQL image digest not captured) |
| B2 | PostgreSQL connectivity/roles | Healthy services, runtime login and invalid-password rejection; initial fresh bootstrap role omission corrected and fresh role inventory passed | PASS (observed) |
| B3 | Runtime settings | 15 tests, 36 subtests passed in 0.38 s; post-fix settings suite included | PASS (observed) |
| B4 | Async engine/session lifecycle | Four focused engine tests pass; three lifecycle integration tests pass in post-fix regression | PASS (observed; focused collector omission superseded) |
| B5 | Schema and migrations | Ten model tests pass; after initial fresh failure both migrations apply from new volume; current=head and drift clean | PASS (corrected fresh upgrade observed) |
| B6 | Roles, grants, RLS, lookup | Earlier catalog: all nine displayed effective checks match, 5/5 RLS enabled/forced; corrected fresh roles and migration verified, B7 runtime probes pass | PASS in defined scope; full function body/other column grants and later auth workflow not independently verified |
| B7 | Isolation | Fresh retest: 23/23 in 0.83 s, exit 0, recorded SHA/time/head; no failed/skipped cases in summary | PASS (observed) |

The original collector excluded all of `tests/integration` (67 tests); the post-fix suite excludes only B7 (104 tests) and the separately executed fresh B7 covers 23 distinct cases. Focused test counts are subsets of the 104 and must not be added again. The two post-fix suites together report 127 passed test cases across their separate execution environments. Coverage is not added or averaged.

## 5. Actual observed results and evidence gaps

### 5.1 B1 historical dependency validation — 2026-12-12

Source: [database-dependencies.md](../../../development/database-dependencies.md), which records the prior observed results.

| Observation | Result at recorded B1 scope |
| --- | --- |
| Local pip consistency | PASS — no broken requirements |
| Local database package imports and Psycopg binary implementation | PASS |
| Async engine initialization | PASS — initialization alone did not establish live connectivity |
| Docker dependency consistency and native imports | PASS |
| Docker build | PASS — 13/13 operations completed; cached dependency build, not a clean-build verification |
| Regression tests | 68 collected, 68 passed, 0 failed, 0 skipped, 2.04 seconds |
| Coverage | 104 statements, 0 missed; 2 branches, 0 partial; 100.00% measured coverage of then-current scope |
| Ruff lint | PASS |
| Ruff format | PASS — 61 files already formatted |
| CI | Maintainer-reported PASS, run [48951359932](https://github.com/DevanshGupta7/sentinelgraph/actions/runs/48951359932); CI revision correspondence not independently established |
| PostgreSQL candidate | Pending at record date; reconcile later selection with final image/server evidence |

Do not reuse 68/68 or 100% as final Section B results: the historical suite predates the complete persistence implementation.

### 5.2 B1–B4 original collector and post-fix recheck

- B1: local/container pip checks, package versions, imports, binary driver and async engine creation/disposal succeeded. An engine initialization is not a database connection; B2 establishes the actual connection.
- B2: quiet Compose validation, both services healthy, runtime identity `sg_runtime` for both current and session user; database `sentinelgraph`, all five elevated flags false, invalid password rejected by PostgreSQL.
- B3: 15 tests, 36 subtests passed in 0.38 s; masked URL/validation input, privileged field exclusion and settings bounds covered by listed cases.
- B4: four engine tests passed in 0.11 s, including previously failing `test_engine_and_session_factory`. The earlier maintainer-reported 6/7 result remains historical. Collector explicitly says `test_database_lifecycle.py` not run (no matching non-integration file); do not equate this with failure of the test itself. B7 directly covers transaction rollback/commit, pool reuse and checked-out connection cleanup in its defined fixture. The original regression included four tenant-context cases and had 85% lifecycle coverage. Subsequent coverage validation and the corrected-revision post-fix regression explicitly include all three lifecycle integration tests (no DB, configured DB resource and disposal, invalid startup configuration), resolving that collector omission. The injected test URL and mocked disposal do not independently prove live connectivity; B2 and B7 provide real DB evidence.

### 5.3 B5 migration and schema

Preserve the earlier 2026-12-23 drift diagnostic failure (`FAILED: New upgrade operations detected`) and subsequently reported correction. The current evidence establishes a corrected state at the observed applied head.

| Check | Actual result |
| --- | --- |
| Initial revision | `47555dc3a6c7` |
| Security revision | `d85604afac35`, parent `47555dc3a6c7` |
| Current/head/version table | All equal `d85604afac35` |
| Drift | `No new upgrade operations detected.`, exit 0 (also repeated in final validation) |
| Business tables | Five, plus `alembic_version`; 32 column inventory rows |
| Constraints | Primary keys; tenant/account foreign keys; composite `fk_api_keys_service_account_ownership`; unique public ID; bounded policy and non-null/validity checks |
| Indexes | 10 physical indexes, including migration version PK, PK/unique indexes and two explicit composite indexes |
| Model tests | 10/10 passed, 0.09 s |
| Fresh isolated upgrade | Original collector did not apply migrations; initial fresh upgrade failed due to bootstrap role omission. Corrected retest applies both revisions, exit 0, current=head, clean drift. |
| Downgrade | Not executed; inspect requirements and test only in disposable data if explicitly required. |

### 5.3.1 Fresh bootstrap defect and corrective verification

| Attribute | Initial failure | Corrected retest |
| --- | --- | --- |
| Source | `05ebc55e7d69cc74c021b601c634e92bf97536a5` | `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` |
| Project | `sentinelgraph-b7-fresh-20261224183806` | `sentinelgraph-b7-fresh-20261224185353` |
| Storage | Newly created isolated named volume | New isolated named volume, previously absent |
| Startup | Healthy; only admin, migrator, runtime roles present (additional maintainer catalog output) | Healthy; all five roles listed, four restricted roles show LOGIN and all five elevated flags false |
| Migration | B5 then B6 attempted, B6 failed: `role "sg_auth" does not exist`, exit 1; B7 not executed | Initial current blank; B5 and B6 upgrades succeeded; current=head, no drift |
| B7 | Not executed | 23/23 passed, 0.83 s, exit 0 |

The initial bootstrap did not create auth and manager roles. The corrected script provisions them before migration, validates distinct identities/passwords and retains the restricted flags; the corresponding Compose service supplies the required inputs. The ordinary database was not reset to perform these tests. The supplied follow-up `current` output was blank after failure, consistent with transactional rollback; the original logs remain intact. The historical Windows-host `alembic check` hostname resolution failure is separate: the Compose hostname resolves inside its internal network; use the migrator container.

Sources: [original fresh failure](evidence/B5-B7-fresh-validation.txt), [successful fresh retest](evidence/B5-B7-fresh-validation-retest.txt). The failure transcript is mixed-encoding (original bytes preserved); review with an encoding-aware viewer.

### 5.4 B6 applied security catalog (original collector)

Source: [B6 evidence](evidence/B6-rls-role-verification.txt). Catalog query was run as `sg_admin` in a read-only transaction and rolled back; its own public search path is not the function's fixed search path.

- All five business tables are owned by `sg_migrator` with RLS enabled and forced. `alembic_version` is owner-controlled migration metadata, not a tenant business table.
- 15 policies observed: three per protected table (tenant runtime ALL, controlled management ALL, migration-owner SELECT). Both runtime USING and WITH CHECK compare the row's tenant ID (or `tenants.id`) to the null/empty-safe transaction setting.
- `sg_auth`, `sg_manager`, `sg_migrator`, `sg_runtime` have none of five cataloged elevated flags; no direct role-membership rows returned for the four roles. `sg_admin` has privileged flags and is separately trusted.
- `lookup_api_key` is SECURITY DEFINER, owned by `sg_migrator`, fixed search path `pg_catalog, pg_temp`; observed ACL includes owner and `sg_auth` only.
- All nine effective privilege booleans match expected values: runtime and manager digest SELECT denied; runtime service-account UPDATE and audit UPDATE/DELETE/TRUNCATE denied; auth function EXECUTE true and runtime/manager false.
- Table-level grants and API-key column grants match the intended selected scope. The result does not directly enumerate effective non-API-key column UPDATE grants or inspect the function body; do not claim every conceivable privilege or authentication behavior verified.

### 5.5 B7 real-PostgreSQL isolation suite

| Probe group | Expected outcome | Observed cases |
| --- | --- | --- |
| Tenant A/B scoped reads | Own rows visible, other tenant absent across protected tables | 5/5 passed |
| Missing-context reads | No protected rows visible | 5/5 passed |
| Runtime cross-tenant account UPDATE | Denied; account unchanged | 1/1 passed |
| Cross-tenant audit INSERT | Denied; no event persisted | 1/1 passed |
| Missing-context audit INSERT | Denied | 1/1 passed |
| Own-tenant audit INSERT | Durable committed event | 1/1 passed |
| Mismatched credential ownership | Foreign-key rejection | 1/1 passed |
| Pool reuse and rollback | Same backend, clear context, rollback absent, no connections checked out at fixture completion | 1/1 passed |
| Unauthorized RLS alteration and privileged role changes | Denied | 5/5 passed |
| row_security off | Does not bypass RLS | 1/1 passed |
| Runtime flags/owner/RLS | Expected privileges and five protected tables | 1/1 passed |

Cross-tenant account UPDATE denial establishes least privilege, not a standalone proof of an UPDATE RLS policy for an update-authorized role.

| Execution metric | Earlier B7 log | Fresh corrected retest |
| --- | --- | --- |
| Collected / passed / failed / skipped / errors | 23 / 23 / 0 / 0 / 0 | 23 / 23 / 0 / 0 / 0, per complete pytest summary |
| Duration | 0.87 s | 0.83 s |
| B7-only app coverage | 21% | 21% (235 statements, 186 missed, 16 branches, four partial); targeted Linux run only |
| Native exit code | Not recorded | 0 |
| Source / head / timestamp | Not recorded | `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` / `d85604afac35` / 18:54:04–18:54:27 IST |
| SHA-256 of earlier raw B7 log | `b71d75857aa1952f4103885fdb976480c6564f7c0b46ece9f6f94bd200e0ad8d`, matches original collector | Separate fresh log, preserve independently |
| Disposition | PASS, incomplete run provenance | PASS, required provenance captured |

The PowerShell NativeCommandError prefix in the original log reflects native Docker progress on stderr, not a pytest failure; the original raw log is retained. The fresh retest establishes the same 23 expected cases on the corrected revision with exit 0. B7 coverage is not averaged or combined with the full application suite.

### 5.6 Final regression and quality gates

| Check | Original 17:25 collector | 18:58 post-fix validation |
| --- | --- | --- |
| Source | `05ebc55e7d69cc74c021b601c634e92bf97536a5` | `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` |
| Regression | 67/67, 0.90 s; excludes all integration | 104/104, 1.02 s; excludes B7 only |
| Application coverage | 90.84%; 235 statements, 19 missed; 16 branches, two partial | 100.00%; 235 statements, zero missed; all 16 branches, zero partial; explicit 100% local gate passed |
| Ruff lint and formatting | All checks, 83 files formatted | All checks, 83 files formatted |
| Pip consistency | No broken requirements | No broken requirements |
| Git diff check | Not separately needed here | Exit 0, working-tree diff checked |
| Migration consistency | Current=head, clean drift | Fresh retest current=head, clean drift |
| CI | Not supplied | Not supplied; actual workflow and run conclusion require verification |

The intermediate coverage validation at 18:18:27 IST recorded 104/104 in 1.09 s, 100% coverage and exit 0 at the original revision. The post-fix run confirms the same scoped result on the corrected revision, with all five native commands exit 0. Nine empty files were skipped by coverage, not skipped pytest tests. The Phase 1 approved minimum of 90% is preserved; the 100% local threshold was achieved, not evidence of a permanent CI configuration change.

Sources: [original collector](evidence/section-b-final-validation.txt), [intermediate coverage](evidence/section-b-coverage-validation.txt), [post-fix validation](evidence/section-b-post-fix-validation.txt).

## 6. Verification commands and reproducibility

Use [Database Operations](../../../development/database-operations.md) for detailed safe execution, configuration, isolation preflight and troubleshooting. Commands below are the verification inventory, not newly executed evidence.

### 6.1 Record source and environment

```powershell
git branch --show-current
git rev-parse HEAD
git status --short
python --version
python -m pip --version
docker version
docker compose version
docker compose config --quiet
docker compose config --services
docker compose images
```

Record UTC/IST timestamp, server version, image digest, effective non-secret pool settings, test project identity and migration head. Sanitize outputs; never include full Compose configuration, environment dumps, database URLs, credential digests or secrets.

### 6.2 Regression, migration and security verification

```powershell
python -m pip check
python -m pytest tests --ignore=tests/integration/test_database_isolation.py --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=100
python -m ruff check .
python -m ruff format --check .
docker compose up -d --wait postgres
docker compose run --rm migrator current
docker compose run --rm migrator heads
docker compose run --rm migrator history
docker compose run --rm migrator check
```

Check each native exit code immediately. Use the runbook's runtime identity probe, catalog queries and isolated migration upgrade; record exact actual output. An ordinary development schema should not be reset merely to prove fresh migration behavior.

### 6.3 B7 fresh execution

Follow the isolated project preflight, role verification, migration upgrade/current/heads/check and B7 test procedure in [Database Operations](../../../development/database-operations.md). Use a new project-owned volume, no shared or external storage, dedicated test credentials and internal `postgres` URLs. Record branch/source, timestamps, actual native exit codes, applied head and full pytest summary. Preserve raw failed/successful evidence separately and write each new log consistently in UTF-8. The executable command sequence and result are captured in [fresh retest](evidence/B5-B7-fresh-validation-retest.txt). Never overwrite the original B7 proof or reset valuable storage to test initial deployment.

## 7. Evidence inventory

All 12 files below are preserved byte-for-byte from the submitted archive.

| Evidence | Result |
| --- | --- |
| [B1-dependency-validation.txt](evidence/B1-dependency-validation.txt) | Dependency and image inventory |
| [B2-database-integration.txt](evidence/B2-database-integration.txt) | Network identity and password denial |
| [B3-database-settings-tests.txt](evidence/B3-database-settings-tests.txt) | 15 tests, 36 subtests passed |
| [B4-engine-lifecycle-tests.txt](evidence/B4-engine-lifecycle-tests.txt) | Four engine cases passed; lifecycle NOT RUN in original collector only |
| [B5-migrations-schema.txt](evidence/B5-migrations-schema.txt) | Existing schema consistency, catalog, ten model tests |
| [B6-rls-role-verification.txt](evidence/B6-rls-role-verification.txt) | Earlier role/policy/grant catalog |
| [B7-isolation-tests.txt](evidence/B7-isolation-tests.txt) | Original 23 cases passed; matching hash, incomplete provenance |
| [section-b-final-validation.txt](evidence/section-b-final-validation.txt) | Original 67 tests and 90.84% scoped coverage, Ruff and migration checks |
| [section-b-coverage-validation.txt](evidence/section-b-coverage-validation.txt) | 104 tests and 100% measured coverage at pre-fix SHA |
| [B5-B7-fresh-validation.txt](evidence/B5-B7-fresh-validation.txt) | Original fresh deployment FAILED; missing auth role, exit 1; B7 not run |
| [B5-B7-fresh-validation-retest.txt](evidence/B5-B7-fresh-validation-retest.txt) | Corrected fresh project: all roles, both migrations, clean drift, 23/23 B7; all eight commands exit 0 |
| [section-b-post-fix-validation.txt](evidence/section-b-post-fix-validation.txt) | Corrected revision: 104/104, 100%, Ruff, pip and diff check; five commands exit 0 |

Best-effort scan found no apparent live connection URL, secret assignment or private-key marker in the 12 evidence logs (including mixed-encoding failure transcript). No secret canary or comprehensive secret audit is established; manually review before commit. Keep earlier logs distinct rather than overwriting them. The archive does not contain CI workflow or run evidence.

## 8. Business and engineering KPI record

| Metric | Target | Observed within defined cases | Scope |
| --- | --- | --- | --- |
| Cross-tenant exposure | 0 | 0 violations in 5 scoped-read cases covering both tenants | B7 |
| Missing-context read visibility | 0 | 0 violations in 5 table cases | B7 |
| Unauthorized database mutation | 0 | 0 persisted prohibited writes in 3 denial cases (account update, cross-tenant audit, missing-context audit) | B7 |
| Tenant ownership violations | 0 | 0 accepted mismatched ownership in 1 case | B7 |
| Pool context leakage / rollback durability error | 0 | 0 observed violations in 1 controlled reuse/rollback case | B7 |
| Runtime privilege bypass | 0 | 0 successes in 6 defined bypass cases | B7 |
| Positive tenant audit insert | Success | 1/1 passed | B7 |
| Schema drift | 0 | 0 unexpected upgrade operations | B5 and final |
| Application coverage | ≥90% approved; 100% explicit local retest threshold | 100% statements and branches, 104/104 | Local post-fix regression; CI pending |
| Gateway P99 overhead | ≤20 ms under approved paired workload | Not run | Later Phase 1 benchmark |
| Cost/token savings, ML and graph retrieval | Later phase targets | N/A | Outside Section B |

The B7 outcomes are specific to its defined cases; fresh retest provenance captured. No business improvement percentages, real-world attack prevention, or application-level authorization result is asserted. See [KPI specification](../../../kpis.md).

## 9. Known limitations and outstanding risks

- Final GitHub Actions workflow configuration, checked revision, required job results and run URL are not supplied. Do not infer CI success from local tests.
- Documentation/evidence changes are not yet confirmed committed; archive audit is not a source checkout. Full immutable PostgreSQL image digest is not supplied; earlier version and short image IDs are recorded. No source-level audit of every role grant or the auth-function body was performed.
- The original 90.84% collector excluded integration tests. The current 100% measured app statement and branch coverage excludes B7, separately passed; coverage does not prove semantic completeness, every deployment path, SQL internals or absence of vulnerabilities.
- The earlier B6 catalog is at the original revision. Fresh retest verifies role flags, migration and runtime isolation at the corrected revision; it does not re-enumerate all earlier catalog or effective grant checks. Confirm any additional required function/column privileges on the fresh head before their application integration.
- Runtime RLS depends on trusted application context. Arbitrary SQL, compromised privileged roles and incomplete application authorization remain threats. Application HMAC, credential lifecycle, scope and policy enforcement, management authorization and future cache/store isolation require later testing.
- No fresh downgrade, production throughput, full latency benchmark, restore/PITR drill, exhaustive SQL-injection/side-channel or security-canary test is demonstrated.
- No release approval or branch merge authorization is implied.

## 10. Mandatory acceptance checklist

Checked means submitted evidence supports the stated scoped requirement. A remaining item indicates missing evidence or approval, not a failed implementation.

### Source and dependencies

- [x] Collector and corrected branch, source revisions, timestamps and working-tree status recorded.
- [x] Selected dependency versions, PostgreSQL server/tag and short image IDs recorded in original collector.
- [x] B1 local/container checks and post-fix pip check passed.
- [ ] Full immutable PostgreSQL image identity recorded where reproducibility requirements mandate it.

### Persistence and lifecycle

- [x] PostgreSQL starts, runtime login succeeds and invalid password denied in original B2.
- [x] Settings, engine and three dedicated lifecycle cases passed in applicable suites.
- [x] Original five-table schema/catalog and ten model tests verified.
- [x] Initial fresh bootstrap defect recorded and corrected; all five roles provisioned.
- [x] Fresh isolated upgrade to head, current/head checks and clean drift observed.

### Security and B7

- [x] Original catalog shows forced RLS on five tables, migration ownership, expected scoped grants and lookup ACL.
- [x] Fresh role flags, both migrations and 23 B7 cases pass on corrected source.
- [x] Cross-tenant read/forbidden write, missing context, positive insert, mismatch, rollback/pool reuse and runtime bypass probes passed.
- [x] Fresh B7 tested source, applied head, timestamps and native exit status recorded.
- [ ] Reconcile further function/column grants or additional cases if mandated by roadmap; complete subsequent application tests before claiming full gateway security.

### Quality, documentation and approval

- [x] Post-fix regression 104/104, 100% of measured app statements and branches, all five native commands exit 0.
- [x] Evidence archive reviewed, historical/failure logs retained, scoped KPIs and limitations documented.
- [ ] Final CI workflow and revision-specific successful required job results verified.
- [ ] Maintainer manually reviews sanitized evidence and commits reviewed documentation/evidence; record final commit and verify required CI where applicable.
- [ ] Maintainer explicitly approves Section B; no merge implied.

## 11. Final approval

**Status: LOCAL IMPLEMENTATION VERIFICATION COMPLETE — CI AND MAINTAINER APPROVAL PENDING**

The corrected bootstrap verified all five role identities in a fresh isolated PostgreSQL project and both existing migrations reached head `d85604afac35` with no model/schema drift. The fresh B7 retest passed 23/23 and the post-fix local regression passed 104/104 with 100% measured statement/branch coverage. No claim of a green final CI run is supportable without the workflow and result. All seven tasks have scoped successful implementation evidence; official acceptance remains an owner decision after required review and CI.

| Approval field | Value |
| --- | --- |
| Maintainer | Devansh Gupta |
| Reviewed implementation revision | `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9` |
| Observed migration head | `d85604afac35` |
| Documentation commit | Not yet provided |
| CI run / conclusion | Not supplied, pending |
| Approval date / approved revision | Pending explicit decision |
| Next step | Verify actual CI, review and commit documentation/evidence, obtain explicit approval before proceeding to Section C on the authorized branch. |

Section B approval does not imply Phase 1 release authorization, permission to merge `feature/tenant-persistence` into `main`, or production readiness. Application-level tenant enforcement remains an explicit subsequent requirement.
