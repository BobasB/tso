# TSO Adventure Simulator Specification

## Purpose

TSO Adventure Simulator is a local-first planning and combat-analysis application for The Settlers Online. It manages a player's general instances and units, evaluates combat strategies, plans adventure routes, and generates reproducible guides.

This specification is a foundation for implementation. It does not assert unverified game mechanics.

## Dataset compatibility

The dataset format uses the exact supported canonical SemVer schema version
`1.0.0`. Older and newer versions and unknown fields are rejected, including
inside records; no migration is performed. The generated JSON Schema is
available from `app.schemas.dataset.dataset_json_schema`. Schema version
identifies the file contract, while `dataset_version` and `game_version` are
opaque content provenance identifiers. The application version identifies
the code release and is not a dataset compatibility field. See the
[versioning ADR](decisions/2026-12-22-schema-data-application-versioning.md).

## MVP outcomes

The MVP foundation must support:

- General definitions and independently configured general instances.
- Unit availability and unit costs represented by verified or explicitly provisional data.
- Deterministic battle inputs and structured combat logs once mechanics are approved.
- Monte Carlo statistics and explicit guarantee labels.
- Army and attack-plan optimization with Pareto trade-offs.
- Adventure graphs, objectives, dependencies, and Loot Spot / Last Strike metadata.
- Reproducible saved guides.

## Explicit exclusions

- Blocking and locking are not default or supported MVP strategies.
- Sacrificial attacks are not default optimizer behavior.
- PvP Expeditions and Colonies are outside initial scope.
- Automatic attacks in the game are prohibited.
- User credentials are not collected or stored.

## Modes

### Adventure modes

- Full Solo Clear.
- Solo Clear + Loot Spot.
- Cooperative Planning, future only.

### Optimization modes

- Minimum Loss.
- Minimum Cost.
- Maximum Safety.
- Maximum Speed.
- Custom weighted criteria.
- Pareto alternative results.

## Attack Plan

An Attack Plan is an ordered sequence of waves against one camp. It must carry per-wave general instance, army, enemy state, losses, survivors, probability, and seed/statistical metadata. The model must not assume that a wave is available until its mechanics and state transition are verified.

## General availability

General instances are unique, enabled or disabled, and refer to a definition. A single instance cannot be assigned to two simultaneous actions. Recovery and reuse are modeled only for verified rules.

## Unit accounting

A plan must distinguish availability, initial quantity, assigned quantity, losses, survivors, and economic cost. Unit quantities are unbounded in MVP unless the user sets limits.

## Last Strike

For Solo Clear + Loot Spot, the solver identifies candidate transfer targets from the objective graph and asks the user to confirm them. It must list preconditions, exclude assumptions about the unknown other player's army, and allow manual target override.
