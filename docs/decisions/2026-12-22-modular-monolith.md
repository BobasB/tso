# ADR-2026-12-22: Modular monolith

## Status

Proposed

## Date

2026-12-22

## Context

The project is at foundation stage. Its architecture documentation describes a local-first modular monolith, and the repository separates the application, domain engine, data, and frontend. Only the health API is implemented; battle simulation, optimization, and game datasets are not. Existing documentation establishes this direction, but explicit maintainer approval of an ADR has not been established.

## Decision Drivers

- Keep the local-first foundation manageable as the application grows.
- Preserve clear boundaries between application infrastructure, domain logic, data, and UI.
- Avoid implying that planned components are already implemented.

## Decision

Continue the documented modular-monolith direction: keep application infrastructure and domain packages in the backend, reserve a separate area for game data, and have the frontend use the API. Do not split these components into independently deployed services as part of this direction. The engine's dependency boundary is addressed separately in [ADR-2026-12-22-domain-engine-isolation](2026-12-22-domain-engine-isolation.md).

## Alternatives Considered

These are alternatives for review, not claims about historical deliberations.

- Independently deployed services: enable independent deployment and scaling, but introduce operational and integration complexity for a local-first foundation; not selected.
- One undifferentiated application: simpler initial organization, but makes domain and infrastructure boundaries harder to maintain; not selected.

## Consequences

- A single backend with explicit modules keeps local development and integration simpler.
- Components share a deployment boundary, limiting independent scaling and deployment.
- Boundaries require ongoing discipline; the current scaffold does not demonstrate completed domain behavior.

## Implementation Notes

The existing documented conventions remain applicable independently of this proposal. Maintainer approval is needed before this record is Accepted. Persistence, background jobs, and domain capabilities are not established as implemented by this record.

## References

- [Architecture](../ARCHITECTURE.md)
- [Project README](../../README.md)
- [AI Agent Guidelines](../AI_AGENT_GUIDELINES.md)
- [ADR-2026-12-22-domain-engine-isolation: Domain engine isolation](2026-12-22-domain-engine-isolation.md)
