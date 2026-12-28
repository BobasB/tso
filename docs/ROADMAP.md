# Roadmap

## M0 - Project Foundation

Deliverables: repository structure, tooling, CI, core documentation, data/provenance conventions.
Acceptance: clean setup instructions, automated formatting/lint commands, and no production mechanic data.

Status: complete; the foundation issue and its follow-ups (#1, #12, #16, #20, #22, and #24) are closed.

Delivered:

- Backend and frontend project scaffolds, a modular repository layout, local development instructions, Makefile commands, and Docker Compose setup (#1).
- Independent Python and React CI jobs for pushes and pull requests targeting `main` (#12). The jobs install locked dependencies, run the configured test/lint/format/type-check/build commands, and publish step summaries. Frontend tests are skipped when no test script is configured.
- Weekly, grouped Dependabot updates for GitHub Actions, backend Poetry dependencies, and frontend npm dependencies, with ecosystem-specific labels and open-PR limits (#16).
- GitHub Issue Forms for feature requests, research, bugs, technical debt, and infrastructure/DevOps; blank issues are disabled (#20).
- A Pull Request template covering issue linkage, implementation, validation, documentation, game mechanics/data provenance, architecture decisions, risks, and reviewer checks (#22).
- An ADR workflow with a template, decision index, and review and approval process (#24).
- Setup, testing, dependency-update, architecture, provenance, and agent-workflow documentation.

M0 does not deliver game mechanics, production game datasets, battle simulation, or planning behavior. The API currently exposes only the versioned health endpoint. Frontend test execution remains conditional on adding a test script.

## M1 - Game Data Model

Deliverables: typed Pydantic/SQLAlchemy-ready domain schemas, validation, provenance, profile JSON import/export.
Acceptance: definitions and instances are distinct; incomplete records are rejected or explicitly surfaced.

Status: implementation delivered; integration and maintainer acceptance remain in
progress (#35, #2). No production game dataset or optimizer is delivered.

Delivered:

- Shared Pydantic definitions, independently configured general instances, unit,
  talent, ability, ruleset, cost, and provenance records (#29–#31).
- Versioned dataset and profile schemas, dataset loading, and deterministic
  profile JSON import/export with stable IDs and compatibility checks (#32, #34).
- Structured cross-record validation, a conservative optimization-usability
  report, and unverified synthetic fixtures (#33).
- End-to-end synthetic profile round-trip and framework import-boundary tests
  (#35). Profile storage, management workflows, and UI remain planned (#5, #9);
  mechanics research and optimization remain separate milestones (#3, #6).

The domain-model and versioning ADR files say Accepted, while their index and
parts of their text say Proposed; recorded approval is not identified there.
Maintainer clarification and reconciliation are needed before treating the
ADR status as settled (#2). SQLAlchemy persistence, schema migrations, and
production data coverage are not M1 deliverables (#11).

## M2 - Battle Mechanics Research

Deliverables: approved ruleset candidates, source audit, open-question list, and reference fixture specifications.
Acceptance: no unverified mechanic is promoted to production behavior.

## M3 - Battle Engine

Deliverables: deterministic and Monte Carlo simulation for the first approved mechanics only.
Acceptance: reference tests, seeded logs, loss/survivor accounting, and explicit guarantee semantics.

## M4 - Generals and Talents

Deliverables: catalog/import, multiple instances, independent talent configurations, availability state.
Acceptance: instance identity and talent independence are testable.

## M5 - Battle Optimizer

Deliverables: army/general selection, multi-wave plans, cost calculator, Pareto optimizer.
Acceptance: no blocking defaults and no claim of guaranteed safety without proof/exhaustive validation.

## M6 - Adventure Data and Graph

Deliverables: typed sectors/camps/objectives/dependencies and sample/local data.
Acceptance: graph completion and Loot Spot precondition validation.

## M7 - Adventure Solver

Deliverables: global state, route search, Last Strike transfer planning.
Acceptance: full routes and alternatives preserve unit/general state.

## M8 - Frontend

Deliverables: profile, simulator, planner, and result pages.
Acceptance: user-visible risk/provenance without technical log overload.

## M9 - Guide Generator

Deliverables: canonical JSON and Markdown/HTML/PDF export plans.
Acceptance: saved plans reproduce with captured versions and seed.

## M10 - Coverage and Deployment

Deliverables: dataset coverage expansion, deployment, and regression process.
Acceptance: compatibility checks and versioned migrations.

## M1-M3 proposed execution plan

### M1 - Typed game-data model

- Deliverables: Pydantic domain schemas, profile snapshot, provenance/version metadata, import/export validation, and synthetic fixture format.
- Acceptance: GeneralDefinition differs from GeneralInstance; datasets with unknown or conflicting fields cannot silently optimize.
- Main risk: schema completeness outruns verified data. Mitigation: model only fields proven or explicitly experimental.

### M2 - Mechanics research

- Deliverables: source matrix, exact open questions, ruleset candidate, and reference scenario specifications.
- Acceptance: every implemented rule has provenance and every uncertain mechanic is blocked or experimental.
- Main risk: conflicting/old community sources. Mitigation: independent in-game evidence or multiple corroborating sources before promotion.

### M3 - Minimal Battle Engine

- Deliverables: deterministic battle runner for a deliberately small approved subset, seeded Monte Carlo wrapper, structured logs, and loss/survivor accounting.
- Acceptance: passing synthetic reference tests, seed replay, explicit estimates versus guarantees, and no unverified mechanics in defaults.
- Main risk: a partial engine creates false confidence. Mitigation: export capability limitations and keep unsupported mechanics unavailable.

## Stop condition

Do not proceed to broad M4-M10 implementation after M3 without user approval. The next milestone is to approve the ruleset and reference scenarios that govern Battle Engine behavior.
