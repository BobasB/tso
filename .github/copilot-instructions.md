# Copilot Instructions

Follow the repository-wide rules in [`AGENTS.md`](../AGENTS.md) and the detailed domain guidance in [`docs/AI_AGENT_GUIDELINES.md`](../docs/AI_AGENT_GUIDELINES.md). This file records the commands, architecture boundaries, and domain conventions most relevant to changes here.

## CI validation and commands

GitHub Actions is the canonical runner for tests, lint, formatting, type checks, and builds. Do not run these checks locally by default. When implementation is ready, create a focused commit and push it to `main`, or push the working branch and open/update a pull request targeting `main`. Then inspect the Actions run for that exact commit until both jobs complete. If a job fails, inspect its logs, fix the cause, push the fix, and verify the resulting run. Use local checks only to diagnose CI failures or when CI cannot be triggered. Report the exact commit and actual CI outcomes; never describe pending or skipped checks as passed.

The following commands are available from the repository root for CI-equivalent diagnosis:

| Command | Purpose |
| --- | --- |
| `make install` | Install backend and frontend dependencies from their lockfiles. |
| `make test` | Run backend tests and the frontend test script, if configured. |
| `make lint` | Run Ruff, ESLint, and formatting checks. |
| `make format` | Apply Ruff and Prettier formatting. |
| `make typecheck` | Run mypy and TypeScript checks. |
| `make build` | Build backend distributions and the frontend production bundle. |
| `make dev` | Start the local backend and frontend servers. |

Use `make backend-test` or `make frontend-test` to run a single side's test command when diagnosing locally. The corresponding focused checks are `make backend-lint backend-format-check backend-typecheck backend-build` and `make frontend-lint frontend-format-check frontend-typecheck frontend-build`.

Run one backend test with pytest's node selector:

```sh
cd backend && poetry run pytest tests/path/to/test_file.py::test_name
```

For example:

```sh
cd backend && poetry run pytest tests/integration/test_health.py::test_health
```

The frontend currently has no test script. `make frontend-test` skips it unless one is added to `frontend/package.json`. CI runs the Python and React checks independently on pushes to `main` and pull requests targeting `main`; see [`.github/workflows/ci.yml`](./workflows/ci.yml).

## Architecture

This is a local-first modular monolith, currently at foundation stage. `backend/app` is application infrastructure (FastAPI, API, persistence, schemas, and services); `backend/engine` is reserved for framework-independent battle, optimizer, and adventure domain logic; `backend/data` is reserved for versioned game data. The React/TypeScript frontend lives in `frontend` and talks to the API. The only implemented API behavior is `GET /api/v1/health`; battle simulation, optimization, and adventure planning are not implemented.

Keep the dependency direction `API -> services -> domain`, `UI -> API`, and `domain -> typed game data`. Engine packages must not depend on FastAPI, SQLAlchemy, or frontend code. Keep game data as validated records, not executable logic. SQLite/SQLAlchemy and asynchronous job processing are planned boundaries, not currently configured behavior; consult [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) before extending them.

## Domain conventions

- Do not infer or invent TSO mechanics, unit properties, statistics, formulas, or exact values. Check [`docs/BATTLE_MECHANICS.md`](../docs/BATTLE_MECHANICS.md) and [`docs/DATA_SOURCES.md`](../docs/DATA_SOURCES.md); leave unsupported details explicitly unverified.
- Dataset and ruleset records carry `dataset_version`, `game_version`, `source`, `updated_at`, `verified_at`, and `verification_status`. Allowed data statuses are `unverified`, `community_verified`, `game_verified`, and `deprecated`. Mechanic implementation audit states are `verified`, `partially_verified`, `unverified`, and `conflicting`. Community or simulator evidence alone does not establish a verified mechanic.
- Keep `GeneralDefinition` separate from player-owned `GeneralInstance`. Track unit availability, initial quantity, assignment, losses, survivors, and economic costs as distinct values.
- Incomplete or conflicting records must not silently affect optimization. Blocking and locking are excluded from MVP optimization; do not make sacrificial blocking a default.
- Keep profile/data formats and public API contracts versioned. When behavior or data contracts change, update the relevant specification and consider saved-guide compatibility and cache invalidation.
- Never store player credentials or implement automatic in-game actions. Do not copy third-party code or artwork; preserve source links and provenance instead.

For the full development and data rules, see [`docs/AI_AGENT_GUIDELINES.md`](../docs/AI_AGENT_GUIDELINES.md), [`docs/SPECIFICATION.md`](../docs/SPECIFICATION.md), and [`docs/DATA_MODEL.md`](../docs/DATA_MODEL.md).
