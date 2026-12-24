# SentinelGraph — CI Validation Report

## 1. Overview

This document records the initial validation of SentinelGraph's continuous integration pipeline during Phase 0.

The CI pipeline validates dependency installation, environment isolation, application initialization, code quality, automated tests, and application coverage.

**Closure status:** Phase 0 engineering and release gates are complete, as confirmed by the project owner. Required CI checks on `main` passed according to the [Phase 0 acceptance record](phase-0-acceptance.md). The original detailed CI execution evidence has not been supplied for this documentation review. Completion confirmation is not a substitute for run-specific logs, reports or measured values.

## 2. Validation Environment

| Parameter | Recorded value |
|---|---|
| Validation date | Not recorded in the supplied CI record |
| Validated commit | Not recorded for the original validation run |
| Historical branch | `starting` |
| CI provider | GitHub Actions |
| Configured runner | Ubuntu 24.04 |
| Configured Python | 3.14.11 |
| Workflow | SentinelGraph CI |
| Validation job | Validate SentinelGraph |

The original branch and configured environment are retained for historical context. Actual run metadata must be recovered from the corresponding CI run. Subsequent integration and validation use protected `main` and short-lived development branches.

The Phase 0 integration revision is `2b0de9fa44d1b837053bf2a3accff7318a29c9d4`; the published release revision is `201a550d7491d4aa977c935fbcb3251d46482f5f`. Neither is assumed to be the original CI validation run's revision without matching run metadata.

## 3. Successful Execution

The release gates and required CI checks were reported as passed by the project owner. The following table separates that overall completion confirmation from the original run-specific evidence.

| Metric | Recorded result / evidence status |
|---|---|
| Workflow conclusion | Required release/integration CI passed (owner-confirmed); original run conclusion not recorded |
| Workflow duration | Not recorded |
| Dependency compatibility | Release gate passed (owner-confirmed); original CI step output not supplied |
| Virtual environment isolation | Original CI step output not supplied |
| Application smoke test | Original CI step output not supplied |
| Ruff lint violations | Release lint gate passed (owner-confirmed); original CI count not recorded |
| Formatting violations | Release format gate passed (owner-confirmed); original CI count not recorded |
| Tests collected | Not recorded |
| Tests passed | Release test gate passed (owner-confirmed); original CI count not recorded |
| Tests failed | Not recorded |
| Tests skipped | Not recorded |
| Statement coverage | Not recorded |
| Branch coverage | Not recorded |
| Combined coverage | Release coverage gate passed (owner-confirmed); measured CI percentage not recorded |
| Required combined coverage | 90% (confirmed by the archived release `pyproject.toml`) |
| Test execution duration | Not recorded |

Workflow run URL: Not recorded in the supplied evidence. See the [workflow history](https://github.com/DevanshGupta7/sentinelgraph/actions/workflows/ci.yml) to locate original runs, if retained.

## 4. Failure-Path Validation

The original report defined the following experiments. The supplied record does not identify their individual observed outcomes or run URLs. Preserve these gaps until corresponding evidence is recovered; do not infer successful negative-path validation from a passing integration run.

| Experiment | Expected result | Observed result | Evidence |
|---|---|---|---|
| Valid baseline | Success | Required CI passed at integration (owner-confirmed); original experiment outcome not separately recorded | Original run URL not recorded |
| Intentional lint violation | Failure | Not individually recorded | Not supplied |
| Intentional formatting violation | Failure | Not individually recorded | Not supplied |
| Intentional failing test | Failure | Not individually recorded | Not supplied |
| Insufficient coverage | Failure | Not individually recorded | Not supplied |

All intentional failure experiments must execute on an isolated temporary branch and must not be merged into the primary development branches. Any new validation must be identified by its actual source revision and execution date rather than presented as historical Phase 0 evidence.

## 5. Generated Artifacts

The documented workflow is configured to generate and upload available reports:

- JUnit XML test report.
- Coverage XML report.
- Interactive HTML coverage report.

Configured artifact retention: 14 days.

Artifact availability and contents: not established by the supplied CI record. Original reports may be recovered from retained workflow artifacts or separately preserved backups. Report retention is a configured policy, not proof of continued availability.

## 6. Branch Protection

| Policy | Verification status |
|---|---|
| Pull requests required | Protected PR-based integration confirmed by the owner |
| Required CI checks | Passed for Phase 0 integration according to the acceptance record; exact rule configuration not supplied |
| Force pushes blocked | Original protection-setting evidence not supplied |
| Branch deletion restricted | Original protection-setting evidence not supplied |
| Linear history required | Original protection-setting evidence not supplied |
| Pull request CI execution | Phase 0 PR and required CI completed (owner-confirmed); exact run URL not recorded |

These entries distinguish the documented integration policy from an independently inspected GitHub ruleset. The current contribution policy is described in [CONTRIBUTING.md](../../CONTRIBUTING.md).

## 7. Known Limitations

- CI currently validates one documented Linux runner configuration and one Python version.
- Automated security scanning is not yet implemented.
- Distributed infrastructure integration tests are not yet implemented.
- Production deployment validation is outside the current workflow scope.
- Coverage measurements do not guarantee correctness or security.
- Direct dependency versions are pinned, but complete transitive dependency reproducibility is not yet enforced.
- Detailed original CI run metrics, failure-path results, artifact contents and protection-setting evidence are not available in the supplied record.

## 8. Conclusion

**Engineering closure:** Completed and accepted by the project owner as part of Phase 0.  
**Detailed CI evidence:** Incomplete in the supplied record; original run-specific measurements and links are not independently verified.

The original validation plan requires positive and negative execution scenarios, report inspection and verification of applicable repository protection settings. Recover and attach the original evidence where available. Do not invent missing measurements or describe a new run as the original one.

This record preserves the owner's confirmed release acceptance without asserting that every historical CI experiment has been independently substantiated. See the [Phase 0 acceptance record](phase-0-acceptance.md) for the closure decision and [published milestone](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0) for the release reference.

## 9. Phase 1 Section B — post-fix local validation (2026-12-24)

The original Phase 0 CI record above is historical. The following results are **local evidence, not GitHub Actions runs**, recorded on `feature/tenant-persistence` at `54e3c62907af24ffeff4060dc1f9ba2b1b5c92a9`.

| Check | Observed result |
| --- | --- |
| Application regression | 104/104, 1.02 s; includes lifecycle and endpoint integration, excludes B7 |
| Statement/branch coverage of app | 235/235 statements, all 16 branches, 100.00%; explicit 100% local threshold passed |
| Ruff | Lint passed; 83 files already formatted |
| Dependency consistency and git diff check | Exit 0 |
| Fresh migration | Both migrations applied from empty project-owned volume, head `d85604afac35`, no unexpected upgrades |
| B7 | 23/23 passed, 0.83 s; targeted app coverage 21%, not a general quality gate |
| GitHub Actions result and active workflow YAML | Not supplied in archive; pending verification |

The approved Phase 1 minimum remains 90% combined coverage unless explicitly revised. The post-fix run demonstrated 100% with a stricter command; do not claim the workflow enforces 100% without inspecting its configuration. CI should run the applicable normal regression, lint, formatter and dependency checks, and separately provision isolated PostgreSQL, apply migrations and explicitly run B7 without skips if a database integration stage is required. Record actual workflow run URL, checked SHA, conclusion, jobs and test counts. Do not treat a skipped B7 test or green unit-only job as isolation evidence.

Sources: [post-fix validation](../verification/phase-1/section-b/evidence/section-b-post-fix-validation.txt), [fresh retest](../verification/phase-1/section-b/evidence/B5-B7-fresh-validation-retest.txt), [Section B verification](../verification/phase-1/section-b/verification.md). Final CI and owner approval are pending; the feature branch must not be merged without authorization.
