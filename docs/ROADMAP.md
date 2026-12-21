# Roadmap

## M0 - Project Foundation

Deliverables: repository structure, tooling, CI, core documentation, data/provenance conventions.
Acceptance: clean setup instructions, automated formatting/lint commands, and no production mechanic data.

## M1 - Game Data Model

Deliverables: typed Pydantic/SQLAlchemy-ready domain schemas, validation, provenance, profile JSON import/export.
Acceptance: definitions and instances are distinct; incomplete records are rejected or explicitly surfaced.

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

## M0-M3 proposed execution plan

### M0 - Foundation

- Deliverables: Python/FastAPI/pytest/Ruff/mypy baseline, frontend scaffold, CI, Docker Compose, documentation index.
- Acceptance: clean install, lint/type/test commands, and a documented first vertical slice.
- Main risk: tooling churn delays domain work. Mitigation: scaffold only one backend and one frontend baseline.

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
