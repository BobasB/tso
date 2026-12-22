# Architecture Decision Records

Architecture Decision Records (ADRs) preserve the context, reasoning, and history of significant architectural decisions. They live in `docs/decisions/` and are the authoritative decision history; project specifications and existing conventions still apply unless changed through review. A Proposed ADR does not by itself establish an approved constraint.

## Creating and reviewing a record

1. Check this index and relevant documentation for existing decisions. Use an ADR for one significant decision, not routine implementation details.
2. Copy [ADR_TEMPLATE.md](ADR_TEMPLATE.md) and name the file `YYYY-MM-DD-short-description.md` using the creation date and lowercase kebab-case. For example, `2026-12-22-modular-monolith.md`. The ISO date prefix sorts records chronologically by filename. Never rename or reuse an existing record; resolve same-day filename collisions with distinct descriptive suffixes while preserving history.
3. Describe the problem, decision drivers, realistic alternatives and trade-offs, citing evidence and related records. Set the status to **Proposed** and add the record to the index below.
4. Link the ADR in the pull request, identify implementation that depends on approval, and request maintainer review. A proposed decision is not approval; do not claim otherwise.
5. Only the maintainer may authorize acceptance. Record explicit approval in the ADR (for example, a link to the approving review) when changing its status to **Accepted**. A reviewed and explicitly rejected proposal becomes **Rejected**.

Historical records must not be deleted. Agents must not independently mark a record Accepted or silently change an Accepted decision. A substantive change requires a new ADR, or an explicitly reviewed amendment when the scope warrants it; record the approval and rationale. To replace an Accepted decision, propose a new ADR referencing the old one. Once the maintainer explicitly approves the replacement, mark the old record **Superseded** and link it to the new Accepted ADR; the new record must link back to the old one. Update the index for all status changes.

## Statuses

- **Proposed**: documented for review, not an approved architectural constraint.
- **Accepted**: explicitly approved by the maintainer and an architectural constraint.
- **Rejected**: explicitly rejected after review; retained for history.
- **Superseded**: a formerly Accepted decision replaced by a newer Accepted ADR; retained for history.

## When to write an ADR

An ADR is required for a change that:

- introduces or changes a major architectural component or layer/module boundary;
- changes the Battle Engine's responsibility;
- introduces significant technology or infrastructure;
- changes a data model across multiple components;
- changes deterministic simulation or random-number generation strategy;
- introduces significant optimization algorithms or solver architecture;
- changes persistence, versioning, or data provenance strategy;
- introduces a significant API or integration design decision; or
- changes established project-wide development conventions.

An ADR is generally unnecessary for small bug fixes, routine refactoring without architectural impact, minor UI changes, isolated tests, internal renames, or implementation of an already approved decision. When uncertain, explain in the pull request why an ADR may be needed.

## Index

| ADR | Title | Status |
| --- | --- | --- |
| [2026-12-22-modular-monolith](2026-12-22-modular-monolith.md) | Modular monolith | Proposed |
| [2026-12-22-domain-engine-isolation](2026-12-22-domain-engine-isolation.md) | Domain engine isolation | Proposed |
| [2026-12-22-domain-model-location](2026-12-22-domain-model-location.md) | Domain model location and Pydantic usage | Proposed |
| [2026-12-22-schema-data-application-versioning](2026-12-22-schema-data-application-versioning.md) | Schema, data, and application versioning | Proposed |
