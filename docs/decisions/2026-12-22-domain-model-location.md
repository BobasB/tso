# ADR-2026-12-22: Domain model location and Pydantic usage

## Status

Proposed

## Date

2026-12-22

## Context

M1 needs shared, typed game-data and profile entities for the battle, optimizer,
and adventure engines, application services and API, and profile I/O. The
[architecture](../ARCHITECTURE.md) describes `backend/engine` as independent
domain packages and `backend/app/schemas` as application wiring, but does not
specify where these shared models live. The roadmap calls for typed
Pydantic/SQLAlchemy-ready domain schemas; Pydantic is already a backend
dependency.

The [modular monolith](2026-12-22-modular-monolith.md) and
[domain engine isolation](2026-12-22-domain-engine-isolation.md) ADRs are
Proposed, not Accepted. This cross-component data-model decision needs its own
review and does not approve or replace those proposals.

## Decision Drivers

- Give all M1 consumers one consistent representation and validation boundary.
- Keep engine logic independent of HTTP, persistence, and frontend frameworks.
- Separate reusable domain records from persistence models and executable data.
- Preserve stable references between catalog records and player-owned entities.
- Avoid premature mapping layers while acknowledging the resulting dependency.

## Decision

Recommend placing shared M1 Pydantic domain schemas in `backend/app/schemas`,
organized by domain, and allowing engine code to import them. These schema
modules are a shared data boundary, despite their `app` location: they may
depend on Pydantic and other framework-independent schema modules, but must not
import FastAPI, SQLAlchemy, frontend code, application services, API modules, or
engine behavior. Their package initialization must also respect this boundary.
SQLAlchemy persistence models remain separate in `backend/app/models`; API
request/response schemas and persistence mappings may be separate where needed.

The intended dependency direction remains `API -> services -> domain`,
`UI -> API`, and `domain -> typed game data`: engine behavior consumes these
typed records, not application wiring or raw dataset files. This is a proposed
clarification of how shared types interact with the Proposed engine-isolation
ADR, not permission for engine logic to import application infrastructure. It
does make the engine depend on Pydantic and on a package under `app`, a trade-off
that requires review alongside that ADR.

Use `*Definition` for shared catalog definitions and `*Instance` for separately
identified player-owned instances referencing a definition. Use `*Record` for
typed data/provenance records where neither definition nor instance describes
the role; retain established specific names such as `Ruleset` and
`TalentConfiguration` where clearer. A definition is not a player instance.

Use string identifiers for catalog definitions and other named dataset records:
lowercase ASCII letters and digits separated by single hyphens, beginning and
ending with a letter or digit (`^[a-z0-9]+(?:-[a-z0-9]+)*$`). IDs are stable,
not display names, and unique within their entity type and dataset. References
carry the referenced entity's ID, not its display name. Use UUIDv4 identifiers
for player-owned instances, serialized as canonical lowercase hyphenated
strings; they remain stable for the lifetime of the instance. Identifiers of
different entity types are distinct even if their string values coincide.

Files under `backend/data/*` hold versioned, non-executable game data and
provenance, not Python model definitions or behavior. Data loading validates
those files against the shared schemas before domain logic uses the resulting
typed records. Schema modules define the types and validation, not embedded
datasets or unverified game mechanics.

## Alternatives Considered

- **Shared `backend/engine/domain` Pydantic models:** locates shared types
  alongside domain logic and avoids an engine-to-`app` import. It still couples
  the engine to Pydantic and departs from the maintainer's requested schema
  layout; not selected.
- **Pydantic models in `backend/app/schemas` (recommended):** gives all
  consumers the same validation types and aligns with the roadmap and
  maintainer direction. It requires strict isolation of the shared schema
  modules and makes the engine depend on Pydantic and the `app` package.
- **Engine dataclasses plus Pydantic API schemas and mappers:** keeps the
  engine free of Pydantic and `app` imports, but duplicates representations and
  validation and requires mapping at boundaries. The additional maintenance
  is not justified for M1; not selected.

## Consequences

- Engines, services, and profile I/O can share validated representations without
  importing HTTP or database infrastructure.
- Schema changes affect multiple consumers; module and import boundaries need
  deliberate review. Pydantic is a runtime dependency of engine consumers.
- Separate persistence and transport representations may still need mapping;
  SQLAlchemy readiness does not make a domain schema a database model.
- This proposal does not define schema or dataset compatibility, migrations,
  or versioning policy; those are the subject of [#27](https://github.com/BobasB/tso/issues/27).

## Implementation Notes

This ADR is Proposed. Explicit maintainer approval, recorded in this ADR, is
required before it is Accepted and before the dependent M1 implementation
starts. The initial maintainer direction to draft this option is not acceptance.
The dependent issues are [#29](https://github.com/BobasB/tso/issues/29)
(primitives and provenance), [#30](https://github.com/BobasB/tso/issues/30)
(general and talent), [#31](https://github.com/BobasB/tso/issues/31) (military,
ability, ruleset, and cost), [#32](https://github.com/BobasB/tso/issues/32)
(dataset), [#33](https://github.com/BobasB/tso/issues/33) (cross-entity
validation and fixtures), [#34](https://github.com/BobasB/tso/issues/34)
(profile I/O), and [#35](https://github.com/BobasB/tso/issues/35) (integration).
Other approval dependencies, including #27, remain separate.

No models or game mechanics are implemented by this record. Update architecture
documentation only after acceptance.

## References

- [Issue #26](https://github.com/BobasB/tso/issues/26) and [M1 parent #2](https://github.com/BobasB/tso/issues/2)
- [Architecture](../ARCHITECTURE.md), [Data Model](../DATA_MODEL.md), and [AI Agent Guidelines](../AI_AGENT_GUIDELINES.md)
- [Roadmap](../ROADMAP.md)
- [ADR: Modular monolith](2026-12-22-modular-monolith.md)
- [ADR: Domain engine isolation](2026-12-22-domain-engine-isolation.md)
