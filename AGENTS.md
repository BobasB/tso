# Agent Rules

- Read `docs/AI_AGENT_GUIDELINES.md` and relevant docs before changing code or data.
- Before implementation, review `docs/decisions/README.md` and relevant ADRs; follow Accepted decisions and identify whether a new ADR is needed.
- Report conflicts with Accepted ADRs rather than silently overriding them. Propose changes for maintainer review; never independently mark an ADR Accepted or silently change an Accepted decision.
- Do not invent TSO mechanics, unit statistics, formulas, or behavior. Unverified information must remain explicitly unverified.
- Separate domain logic from API, database, UI, and game-data files.
- Do not copy third-party code or artwork. Use source links and provenance instead.
- Keep changes small, deterministic, and compatible.
- Update documentation with implementation changes.
- Use GitHub Actions CI as the canonical runner for tests, lint, formatting, type checks, and builds; do not run these checks locally by default. Once changes are ready, create a focused commit and push it to `main` or push the branch and open/update a pull request targeting `main` so CI runs. Check the CI jobs for that exact commit until they complete, inspect failures, and report the run and its actual results. Run local checks only when needed to diagnose a CI failure or when CI cannot be triggered.
- Never add blocking/sacrificial blocking to MVP behavior or optimizer defaults.
- Never store credentials or implement automatic gameplay actions.
