# Phase 0 — Acceptance and Release Checklist

The Phase 0 G4 controlled benchmark baseline was accepted
on December 6, 2026, at the summary-evidence level.

The Phase 0 engineering foundation has been integrated into
`main` and published as
[v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0).

The original benchmark source revision and historical
verification evidence remain preserved.

This document records the acceptance criteria, completed
release gates, and engineering closure evidence associated
with Phase 0.

## Phase 0 Closure Record

| Attribute | Recorded value |
| --- | --- |
| Engineering status | Completed and accepted |
| Controlled baseline acceptance | 2026-12-06 |
| Integration branch | `main` |
| Integration revision | `2b0de9fa44d1b837053bf2a3accff7318a29c9d4` |
| Release version | `v0.1.0` |
| Release revision | `201a550d7491d4aa977c935fbcb3251d46482f5f` |
| Benchmark source revision | `31c81dc3f8260114dc5ecf8419cecdee6be15e0e` |
| Benchmark environment | `SG-LOCAL-WIN-001` |
| Benchmark evidence classification | E2 |
| License | MIT |

Release: [v0.1.0 — Engineering Foundation](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0)

The published release revision includes the accepted Phase 0
engineering foundation, subsequent documentation updates,
and the MIT license.

The release revision is distinct from the original Phase 0
integration revision and the controlled benchmark source revision.

### Preserved Git References

- `archive/phase-0-development`: original development history.
- `benchmark/phase-0-g4`: original controlled benchmark source.
- `v0.1.0`: published engineering foundation.

The published release tag and historical benchmark references
must remain unchanged following release publication.

### Acceptance Boundary

Phase 0 establishes the verified engineering and performance
measurement foundation for subsequent development.

Its completion does not establish production readiness,
distributed security effectiveness, real-world inference
performance or demonstrated AI-driven business improvements.

## Verified Benchmark Evidence

- [x] Eight controlled suites, 24 valid runs, 506,786 measured requests, zero observed failures; all 606,321 recorded requests also failure-free.
- [x] Matching recorded source revision, dependency inventory hashes, Locust image and configured limits; differing gateway image IDs documented.
- [x] Health and search median P95 < 50 ms; four/eight-worker expensive median P95 < 3.5 s. One/two-worker latency is characterization, not a failed release gate.
- [x] All throughput relative ranges < 10%; no reported Locust CPU warnings or user exceptions.
- [x] Reported clean working tree and no leftover matching benchmark containers/networks at evidence collection.

Evidence:

- [Phase 0 performance report](../../benchmarks/reports/phase-0-performance-report.md)
- [Consolidated benchmark baseline](../../benchmarks/baseline/phase-0-baseline.csv)
- [Detailed benchmark verification](../../benchmarks/baseline/phase-0-verification.txt)

## Release Gates — Completed

The following completed release gates are recorded on the basis of project-owner confirmation. Run-specific evidence that is not present in the supplied documentation is identified separately below. These checks refer to Phase 0 closure, not to the later Task A2 documentation changes.

### Evidence and Documentation

- [x] Curated evidence reviewed for secrets and personal data; raw benchmark artifacts backed up separately.
- [x] README, environment, architecture and ADR status reviewed; implemented and planned features distinguished.
- [x] Documentation links validated and final diff reviewed; no secrets or raw generated artifacts staged.

### Local Quality Validation

- [x] `python -m pip check` passed.
- [x] `python -m ruff check .` passed.
- [x] `python -m ruff format --check .` passed.
- [x] `python -m pytest --cov --cov-config=pyproject.toml --cov-report=term-missing` passed with the configured coverage threshold.
- [x] Compose configuration validation passed for development and benchmark files.

### Continuous Integration and Repository Integration

- [x] Phase 0 pull request from `starting` to `main` completed following the applicable integration and required CI requirements.
- [x] Final integration diff reviewed.
- [x] Required CI checks on `main` passed.
- [x] Repository working tree verified clean at closure.
- [x] Original Phase 0 development history preserved through the archive tag.

### Release Publication

- [x] Phase 0 release revision verified against the intended repository snapshot.
- [x] MIT license included in the published release snapshot.
- [x] `v0.1.0` tag pushed and verified against the remote repository.
- [x] Original benchmark and archive tag references preserved.
- [x] GitHub Release `v0.1.0` published.

## Acceptance Evidence Index

| Evidence | Recorded result or reference |
|---|---|
| Controlled baseline acceptance | [Performance report](../../benchmarks/reports/phase-0-performance-report.md), 2026-12-06 |
| Benchmark source | `31c81dc3f8260114dc5ecf8419cecdee6be15e0e` (`benchmark/phase-0-g4`) |
| Original Phase 0 pull request | Merged, owner-confirmed; exact PR number and URL not recorded in the supplied documentation |
| Integration commit | [`2b0de9fa44d1b837053bf2a3accff7318a29c9d4`](https://github.com/DevanshGupta7/sentinelgraph/commit/2b0de9fa44d1b837053bf2a3accff7318a29c9d4) |
| Local dependency, lint and formatting gates | Passed, owner-confirmed |
| Local automated tests | Passed, owner-confirmed; final test count and execution duration not recorded |
| Coverage threshold | 90% combined application coverage, confirmed by the release configuration |
| Actual final measured coverage | Threshold satisfied, owner-confirmed; exact percentage not recorded |
| Required integration CI | Passed, owner-confirmed; original run URL and detailed metrics not recorded |
| CI failure-path experiments and reports | See [CI validation report](ci-validation.md) for individual evidence gaps |
| Compose validation | Passed, owner-confirmed |
| Release commit | [`201a550d7491d4aa977c935fbcb3251d46482f5f`](https://github.com/DevanshGupta7/sentinelgraph/commit/201a550d7491d4aa977c935fbcb3251d46482f5f) |
| Published release | [v0.1.0](https://github.com/DevanshGupta7/sentinelgraph/releases/tag/v0.1.0); exact publication timestamp not recorded here |
| Raw benchmark artifact backup | Completed, owner-confirmed; private backup inventory not included |

The 23 checked items (5 benchmark evidence items and 18 release gates) record the accepted closure. Missing run-specific metrics and links are evidence-documentation gaps, not newly observed test failures. Recover original test counts, coverage, PR and CI run URLs, release publication metadata and available report references when possible. Record new executions separately with their actual revisions and dates. Do not backfill historical measurements from later tests.

## Historical Evidence Preservation

The accepted Phase 0 benchmark baseline remains the historical
performance reference for subsequent SentinelGraph implementations.

The following records must be preserved:

- Original benchmark source revision.
- Recorded execution environment and dependency inventories.
- Workload definitions and measurement methodology.
- Consolidated benchmark results.
- Original verification reports.
- Historical exploratory benchmark results.
- Separately backed-up raw benchmark artifacts.
- Original Phase 0 development history.
- Published release revision.

Subsequent development must not retroactively alter historical
measurements, experimental conditions, evidence classifications,
or benchmark conclusions.

Documentation corrections may clarify historical context without
changing the underlying engineering evidence.

See [CI validation](ci-validation.md) for the initial CI validation
record and remaining run-specific evidence gaps.

The G4 benchmark matrix must not be rerun solely for documentation
changes. Future benchmark executions must retain their own source
revision, execution environment, methodology, and evidence records.

## Final Acceptance

Phase 0 is completed and accepted by the project owner.

The engineering foundation, controlled benchmark baseline,
repository integration, and release publication requirements
are recorded as satisfied at closure. This acceptance does not
represent an independent audit of all historical CI logs and reports.

The published `v0.1.0` milestone establishes the initial versioned
engineering foundation for SentinelGraph.

Phase 1 development proceeds from the protected `main` branch
using the established short-lived branch and pull request workflow.

**Phase 0 status: CLOSED.**
