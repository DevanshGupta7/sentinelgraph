# Contributing to SentinelGraph

## Development Workflow

SentinelGraph follows a lightweight, feature-oriented Git branching strategy designed to maintain a stable main branch while supporting incremental development and continuous integration.

## Branching Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable and validated codebase |
| `starting` | Initial project foundation development |
| `feature/*` | New functionality |
| `fix/*` | Bug fixes |
| `docs/*` | Documentation changes |
| `chore/*` | Maintenance and configuration |
| `perf/*` | Performance improvements |
| `test/*` | Testing and benchmarking |

## Branch Lifecycle

1. Synchronize the local main branch with the remote repository.
2. Create a dedicated branch for the intended change.
3. Implement the functionality.
4. Add or update relevant tests.
5. Run local code-quality and test checks.
6. Commit changes using the project commit conventions.
7. Push the branch to GitHub.
8. Open a pull request.
9. Ensure all required CI checks pass.
10. Merge the pull request and delete the temporary branch.

## Creating a Feature Branch

```bash
git switch main
git pull --ff-only origin main
git switch -c feature/feature-name
```

## Branch Protection

The main branch is intended to be protected through GitHub repository rules.

Changes should be integrated through pull requests after successful automated validation.

Force pushes and unauthorized modifications to the main branch are prohibited.

## Code Quality Requirements

All contributions should satisfy the following requirements:

- Follow the existing project architecture.
- Maintain clear and modular code.
- Include appropriate tests.
- Pass automated linting and formatting checks.
- Avoid introducing security vulnerabilities.
- Never commit credentials, API keys, or other secrets.
- Document significant architectural changes.
- Support performance claims with reproducible benchmark evidence.

## Foundation Development

The `starting` branch is a temporary integration branch used during Phase 0.

Once the project foundation is completed and validated, it will be merged into `main`. Subsequent development will follow the feature-oriented branching workflow.

## Continuous Integration

GitHub Actions will automatically validate code changes through linting, formatting verification, automated tests, and coverage reporting.

Pull requests should only be merged after all required checks pass.

## Commit Message Conventions

SentinelGraph follows the Conventional Commits 1.0.0 specification to maintain a consistent, descriptive, and machine-readable Git history.

### Commit Format

```text
<type>(<optional-scope>): <description>

[optional body]

[optional footer]
```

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

Scopes should identify the affected subsystem where applicable.

Common scopes include:

- `gateway`
- `api`
- `auth`
- `middleware`
- `redis`
- `ratelimit`
- `tenancy`
- `quota`
- `kafka`
- `cache`
- `ml`
- `graph`
- `graphrag`
- `security`
- `logging`
- `metrics`
- `observability`
- `benchmark`
- `config`
- `docker`
- `deps`
- `architecture`

Additional scopes may be introduced as the architecture evolves.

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

Breaking changes must be explicitly identified using an exclamation mark in the commit header or a `BREAKING CHANGE:` footer.

Example:

```text
feat(auth)!: change API authentication header

BREAKING CHANGE: Clients must migrate to bearer authentication.
```

### Performance-Related Commits

Performance improvements should be supported by reproducible benchmark evidence.

Where applicable, document:

- Baseline configuration.
- Updated configuration.
- Workload characteristics.
- Measured throughput and latency.
- Resource utilization.
- Relevant benchmark artifact locations.

Performance improvement claims must not be introduced without supporting evidence.

### Historical Commits

Commits created before the adoption of this convention will remain unchanged to preserve repository history.

All new commits should follow this convention.

### Reference

[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
