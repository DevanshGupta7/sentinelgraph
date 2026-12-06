# Phase 0 — Acceptance and release checklist

Benchmark revision: `31c81dc3f8260114dc5ecf8419cecdee6be15e0e`. G4 accepted 2026-12-06 at summary level. Phase 0 release remains pending final local checks and merge.

## Verified evidence

- [x] Eight controlled suites, 24 valid runs, 506,786 measured requests, zero observed failures; all 606,321 recorded requests also failure-free.
- [x] Matching recorded source revision, dependency inventory hashes, Locust image and configured limits; differing gateway image IDs documented.
- [x] Health and search median P95 < 50 ms; four/eight-worker expensive median P95 < 3.5 s. One/two-worker latency is characterization, not a failed release gate.
- [x] All throughput relative ranges < 10%; no reported Locust CPU warnings or user exceptions.
- [x] Reported clean working tree and no leftover matching benchmark containers/networks at evidence collection.

Evidence: [performance report](../../benchmarks/reports/phase-0-performance-report.md), [baseline](../../benchmarks/baseline/phase-0-baseline.csv), [verification](../../benchmarks/baseline/phase-0-verification.txt).

## Release gates — complete locally before merge

- [ ] Review curated evidence for secrets and personal data; back up raw artifacts separately.
- [ ] Review README, environment, architecture and ADR status; distinguish implemented from planned features.
- [ ] `python -m pip check` passes.
- [ ] `python -m ruff check .` and `python -m ruff format --check .` pass.
- [ ] `python -m pytest --cov --cov-config=pyproject.toml --cov-report=term-missing` passes with configured coverage threshold (90% if unchanged).
- [ ] Compose configuration validation passes for development and benchmark files.
- [ ] Documentation links work, diff is reviewed, no secrets or raw generated artifacts staged.
- [ ] PR from `starting` to `main` passes required CI; review final diff, squash merge if appropriate.
- [ ] Main CI passes; working tree clean; tag points to merged release commit and is pushed.

Record final test count, coverage, CI run URL, merge commit and tag in PR/release notes. Do not mark pending gates completed until observed. See [CI validation](ci-validation.md). Do not rerun G4 solely for documentation edits; preserve benchmark source revision.
