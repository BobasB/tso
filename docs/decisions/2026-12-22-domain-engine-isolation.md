# ADR-2026-12-22: Domain engine isolation

## Status

Proposed

## Date

2026-12-22

## Context

The architecture and agent guidelines prescribe independent battle, optimizer, and adventure domain packages, separate from HTTP, persistence, and UI concerns. The engine package structure exists, but its domain logic is not implemented. Explicit maintainer approval of an ADR for this boundary has not been established.

## Decision Drivers

- Keep domain logic independently testable and reusable.
- Prevent framework and persistence choices from controlling domain behavior.
- Preserve the dependency direction documented for the modular monolith.

## Decision

Keep the domain engine independent of FastAPI, SQLAlchemy, and frontend code. Follow the documented dependency direction: API to services to domain, UI to API, and domain to typed game data. This does not define the algorithms or mechanics of the engine.

## Alternatives Considered

These are alternatives for review, not claims about historical deliberations.

- Implement domain behavior directly in API or persistence code: initially reduces indirection, but couples mechanics to frameworks and makes isolated testing harder; not selected.
- Expose the engine as a separate service: allows independent deployment, but adds network and operational complexity beyond the documented local-first foundation; not selected.

## Consequences

- Domain behavior can be tested without HTTP or database infrastructure once implemented.
- Interfaces and data translation may require additional code.
- The boundary must be maintained as new framework and data dependencies are introduced.

## Implementation Notes

The existing documented dependency rules remain applicable independently of this proposal. Maintainer approval is needed before this record is Accepted. Empty packages are not evidence of implemented simulation or optimization.

## References

- [Architecture and dependency direction](../ARCHITECTURE.md)
- [AI Agent Guidelines](../AI_AGENT_GUIDELINES.md)
- [Backend engine packages](../../backend/engine/)
- [ADR-2026-12-22-modular-monolith: Modular monolith](2026-12-22-modular-monolith.md)
