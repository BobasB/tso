# Architecture

Significant architectural decisions and their review status are tracked in the [ADR workflow and index](decisions/README.md).

## Repository shape

The repository is a local-first modular monolith. `backend/app` holds application infrastructure and shared Pydantic data schemas, `backend/engine` holds independent domain packages, and `backend/data` is reserved for datasets. `frontend` contains the UI. The only implemented API behavior is the versioned `/api/v1/health` status endpoint; dataset and profile operations are Python library functions, not HTTP endpoints. No battle or planning behavior is implemented.

## Boundaries

- `backend/engine/battle`: mechanics, simulation, statistics; framework-independent.
- `backend/engine/optimizer`: army, general, attack-plan, cost, and Pareto optimization.
- `backend/engine/adventure`: graph, state, completion, planning, and solver components.
- `backend/app/api`: HTTP contracts and request/job handling.
- `backend/app/schemas`: shared data models, dataset validation, and profile interchange; no FastAPI or SQLAlchemy dependency in the domain modules.
- `backend/app/db`, `backend/app/models`, `backend/app/services`: persistence and application wiring (not yet implemented).
- `backend/data`: versioned, validated game datasets and provenance manifests.
- `frontend`: React UI that consumes stable API contracts.

## Dependency direction

`API -> services -> domain`; `UI -> API`; `domain -> typed game data`. Domain packages must not import FastAPI, SQLAlchemy, or frontend code.

## Data boundaries

Game data is data, not executable logic. Typed effect records may represent approved numeric modifiers or controlled behavior keys.

## Persistence

SQLite is the planned initial local database. SQLAlchemy 2.x provides the persistence boundary; no connection or models are configured yet. PostgreSQL remains a deployment option, not an MVP dependency.

## Jobs

Planned long-running optimization and Monte Carlo jobs will use a durable or local job model. Planned HTTP endpoints will enqueue work and expose status/result endpoints.

## Reproducibility

A battle or guide result must retain:

- profile snapshot or profile version;
- dataset and ruleset versions;
- algorithm version;
- optimization settings;
- random seed and run count;
- provenance and confidence labels.

## Cache invalidation

Relevant dataset/ruleset changes invalidate battle and optimization caches; profile changes invalidate affected plans. Cache keys must distinguish profile, dataset, game, ruleset, and algorithm versions. Dataset schema version identifies the file contract separately from dataset content and application versions.
