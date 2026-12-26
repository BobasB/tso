# TSO Adventure Simulator

This repository contains the foundation for a local-first TSO battle and adventure planning application. Simulation, optimization, and game datasets are not implemented yet.

## Local setup

Prerequisites: Python 3.13 or newer, [Poetry 2.x](https://python-poetry.org/docs/#installation), Node.js 24 and npm, and GNU Make. Install Poetry separately using its official instructions. If necessary, select your Python 3.13+ interpreter with `cd backend && poetry env use /path/to/python3.13` before installation.

```sh
make install
make dev
```

Open http://localhost:5173 for the frontend, http://127.0.0.1:8000/docs for the API, or http://127.0.0.1:8000/api/v1/health for the health endpoint. The Vite development server proxies `/api` requests to the backend. Stop both servers with Ctrl+C.

Alternatively, with Docker and Docker Compose installed, run `docker compose up --build` and stop it with Ctrl+C followed by `docker compose down`. The containers expose the same local ports. Rebuild after source changes; this baseline does not mount source files.

## Commands

Run these from the repository root:

| Command | Purpose |
| --- | --- |
| `make install` | Install locked backend and frontend dependencies. |
| `make test` | Run backend tests and frontend tests, if configured. |
| `make lint` | Check Ruff, ESLint, and formatting. |
| `make format` | Apply Ruff and Prettier formatting. |
| `make typecheck` | Run mypy and TypeScript checks. |
| `make backend-build` | Build the backend Python distributions. |
| `make frontend-build` | Build the frontend for production. |
| `make build` | Build both projects. |
| `make dev` | Start both local development servers. |

Poetry manages the Python environment and `backend/poetry.lock`; npm uses `frontend/package-lock.json`. After dependency changes, update the appropriate lockfile and commit it. The current frontend has no test runner; its build and typecheck validate the scaffold.

Dependabot checks GitHub Actions, backend Poetry dependencies, and frontend npm dependencies weekly, grouping version updates into one pull request per ecosystem and allowing at most one open version-update pull request per ecosystem. Security update pull requests are handled separately. These pull requests use ecosystem-specific commit prefixes and labels and run the existing CI checks when targeting `main`; review and merge them only after CI passes.

Major updates to `@types/node` and `typescript` are ignored by Dependabot and must be reviewed and updated manually.

## Continuous integration

Pushes to `main` and pull requests targeting `main` run independent Python and React jobs. Python uses Python 3.13 and Poetry 2.5.3; React uses Node.js 24 and npm. Both install locked dependencies, cache dependency downloads, and publish individual check outcomes and an overall result in the GitHub Actions step summary. If a check fails, subsequent checks are reported as skipped, not passed.

GitHub Actions is the canonical runner for these checks. Push changes to `main` or open/update a pull request targeting `main`, then inspect the CI run for the commit. Local equivalents are available for diagnosing CI failures or when CI cannot be triggered:

```sh
make backend-install backend-test backend-lint backend-format-check backend-typecheck backend-build
make frontend-install frontend-lint frontend-format-check frontend-test frontend-typecheck frontend-build
```

`frontend-test` runs the npm `test` script when one is configured; otherwise it is skipped. The production frontend build also runs TypeScript checks.

## Structure and contributions

`backend/app` contains HTTP and application infrastructure; `backend/engine` contains framework-independent domain packages; `backend/data` is reserved for sourced datasets. Tests are under `backend/tests`. The UI is under `frontend`, documentation under `docs`, and automation under `scripts` and `.github/workflows`. Keep mechanics and data out of framework layers, add focused tests, run the commands above, and update relevant documentation with changes.

Use the GitHub Issue Forms for feature requests, research, bug reports, technical debt, and infrastructure/DevOps work; blank issues are disabled. Pull Requests use the repository template and must link the related issue, describe implementation and documentation changes, and report only validations actually run. State explicitly whether game mechanics or data changed, include sources and verification status where applicable, and document risks or limitations.

## Documentation

- Agent rules: [AGENTS.md](AGENTS.md)
- Detailed agent workflow: [docs/AI_AGENT_GUIDELINES.md](docs/AI_AGENT_GUIDELINES.md)
- Specification and architecture: [docs/SPECIFICATION.md](docs/SPECIFICATION.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Architectural decisions and workflow: [docs/decisions/README.md](docs/decisions/README.md)
- Battle mechanics and source audit: [docs/BATTLE_MECHANICS.md](docs/BATTLE_MECHANICS.md), [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)
- Roadmap and M1-M3 execution plan: [docs/ROADMAP.md](docs/ROADMAP.md)

No production Battle Engine behavior or game dataset should be implemented until the relevant mechanics are verified and documented. Blocking/locking is explicitly outside MVP scope.
