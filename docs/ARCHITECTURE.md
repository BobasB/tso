# Architecture

## Repository shape

The initial repository is a foundation-only repository. Implementation is expected to follow the modular-monolith layout in the master prompt while avoiding premature infrastructure.

## Boundaries

- `engine/battle`: mechanics, simulation, statistics; framework-independent.
- `engine/optimizer`: army, general, attack-plan, cost, and Pareto optimization.
- `engine/adventure`: graph, state, completion, planning, and solver components.
- `app/api`: HTTP contracts and request/job handling.
- `app/db`, `app/models`, `app/schemas`, `app/services`: persistence and application wiring.
- `data`: versioned, validated game datasets and provenance manifests.
- `frontend`: React UI that consumes stable API contracts.

## Dependency direction

`API -> services -> domain`; `UI -> API`; `domain -> typed game data`. Domain packages must not import FastAPI, SQLAlchemy, or frontend code.

## Data boundaries

Game data is data, not executable logic. Typed effect records may represent approved numeric modifiers or controlled behavior keys.

## Persistence

SQLite is the initial local database. SQLAlchemy 2.x provides the persistence boundary. PostgreSQL remains a deployment option, not an MVP dependency.

## Jobs

Long-running optimization and Monte Carlo jobs use a durable or local job model. HTTP endpoints enqueue work and expose status/result endpoints.

## Reproducibility

A battle or guide result must retain:

- profile snapshot or profile version;
- dataset and ruleset versions;
- algorithm version;
- optimization settings;
- random seed and run count;
- provenance and confidence labels.

## Cache invalidation

Relevant dataset/ruleset changes invalidate battle and optimization caches; profile changes invalidate affected plans.
