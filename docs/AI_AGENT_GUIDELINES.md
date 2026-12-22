# AI Agent Guidelines

## Scope and workflow

1. Read repository status and relevant specifications before editing.
2. Preserve existing work and make the smallest complete vertical change.
3. For any mechanic, research sources before implementing it.
4. Add provenance, tests, and documentation for every relevant rule.
5. Use GitHub Actions CI as the canonical runner for repository tests, lint, formatting, type checks, and builds; do not run these checks locally by default. Once changes are ready, create a focused commit and push it to `main` or push the branch and open/update a pull request targeting `main` so CI runs. Check the CI jobs for that exact commit until they complete, inspect failures, and report the run and actual results. Run local checks only to diagnose CI failures or when CI cannot be triggered.
6. Review the final diff for secrets and unrelated changes.

## Architectural decisions

Before implementation, read [AGENTS.md](../AGENTS.md), relevant documentation, and the [ADR workflow and index](decisions/README.md). Identify relevant ADRs, follow all applicable Accepted decisions, and assess whether the task requires a new architectural decision. Existing project conventions still apply; a Proposed ADR is not an approved constraint.

When a decision is needed, describe the problem, investigate reasonable alternatives, and create a Proposed ADR when appropriate. Reference it in the implementation pull request and identify work dependent on maintainer approval. If a task conflicts with an Accepted ADR, report the conflict rather than silently overriding it or choosing an easier conflicting architecture. Changes to Accepted decisions require a new ADR or an explicitly reviewed amendment as described in the workflow.

In the pull request, reference relevant ADRs, state whether an existing ADR was followed, identify new proposals, and explain any deviations from Accepted decisions. Do not claim a Proposed ADR is approved. Only the maintainer may authorize acceptance; once Accepted, the decision is an architectural constraint.

## Architecture

- Use a modular monolith.
- Keep Battle Engine, optimizer, and adventure solver independent of FastAPI, SQLAlchemy, and UI.
- Represent game data as typed, validated records with provenance.
- Do not execute Python or arbitrary code from data files.
- Use dependency injection only when it improves testing or substitutability.
- Keep asynchronous jobs outside HTTP request handlers.

## Provenance

Every dataset or ruleset record must carry: `dataset_version`, `game_version`, `source`, `updated_at`, `verified_at`, and `verification_status`.

Allowed status values:

- `unverified`: no sufficiently reliable confirmation.
- `community_verified`: independent or community evidence, not official confirmation.
- `game_verified`: confirmed against the game or a suitably controlled in-game test.
- `deprecated`: superseded or known to be outdated.

Mechanics also use implementation-audit states: `verified`, `partially_verified`, `unverified`, and `conflicting`.

Never promote community or third-party simulator behavior to `verified` without independent confirmation.

## Data rules

- Do not add a game property because it is common in other games.
- Do not add exact values unless they have a cited source and status.
- Incomplete records must not silently affect optimization.
- Store `GeneralDefinition` separately from `GeneralInstance`.
- Track assigned units, losses, survivors, and economic costs separately.
- Blocking and locking are excluded from MVP optimization.

## Testing

- Prefer deterministic unit tests.
- Reference tests must include source, expected result, and data/ruleset version.
- Monte Carlo results are estimates, never guarantees.
- Exact probability or exhaustive outcomes may be labeled only as such.
- Add regression tests for any discovered mechanics change.

## Compatibility

- Version public schemas and data formats.
- Evaluate saved guides and cache invalidation on ruleset/dataset changes.
- Avoid breaking public API fields without a migration plan.
- Do not commit credentials or tokens.

## Documentation

Update the relevant specification whenever behavior or data contracts change. The mandatory documents are in `docs/` and must remain consistent with the implementation.
