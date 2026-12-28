# Data Model

## Core identities

- `GeneralDefinition`: global general type.
- `GeneralInstance`: stable player-owned instance of a definition, with independent talents and availability.
- `MilitaryUnit`: unit with only approved properties and provenance.
- `TalentDefinition` / `TalentConfiguration`: catalog talent and instance-specific level/configuration.
- `CombatAbility`: controlled typed combat behavior.

The shared Pydantic schemas are in `backend/app/schemas`, separate from
persistence and engine behavior. Catalog IDs use lowercase ASCII letters and
digits separated by single hyphens; player-owned instance IDs are canonical
UUIDv4s. Definitions and instances have independent identities.

`GeneralDefinition` and `TalentDefinition` require provenance. An optional
general army capacity is source-attributed, not a verified game value.
`GeneralInstance` owns an immutable collection of `TalentConfiguration`
records and an availability flag. Each configuration references a talent ID
and has a nonnegative level; no game-specific level limit is assumed.
Duplicate talent IDs within one instance are rejected. Whether referenced
catalog entries exist is checked separately, not by these models.

## Provenance entities

- `Ruleset`: rules and formula identifiers for a specific game period.
- Dataset metadata: `dataset_version`, `game_version`, `source`, `updated_at`, `verified_at`, and `verification_status`.
- Economic cost: resources, alternative scarcity cost, and production-time data where verified.

`Provenance` requires all six metadata fields. Sources are immutable references
with a title, retrieval date, and either an HTTP(S) URL or a relative local
artifact path. Timestamps must be timezone-aware. Community- and game-verified
records require a source and verification timestamp; unverified records cannot
have a verification timestamp. Deprecated records may retain their history but
are not trusted. Only verified records with a known game version are considered
trusted for production; `unknown` is an explicit unknown version marker.
Mechanic audit states are represented separately from data verification status.
Unknown fields are rejected, including in nested records.

## Adventure entities

- `Adventure`: category, player classification, map, sectors, objectives, ruleset, and sources.
- `Sector`: graph region and opening/completion conditions.
- `Camp`: position, sector, type, enemy composition, leader flag, dependencies, and Loot Spot eligibility.
- `Objective`: typed desired outcome/action, not only a camp list.
- `Dependency`: directed prerequisite relation with typed conditions.
- `AdventureMap`: sectors, camps, objectives, and graph metadata.

## Unit state

Model unit quantities in separate fields:

- availability;
- initial quantity;
- assigned quantity;
- losses;
- survivors;
- economic cost of losses.

## Talent effects

Talent effects are experimental records with a closed discriminator: `additive`
(`amount`) or `multiplicative` (`factor`), both with the only currently modeled
target `army_capacity`. Values must be finite numbers. These are schema shapes,
not claims about real talent effects, scope, stacking, or application order.
Unknown kinds, targets, and fields are rejected; arbitrary code and free-form
behavior keys are prohibited. No effect application is implemented.
