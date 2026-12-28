# Data Model

## Core identities

- `GeneralDefinition`: global general type.
- `GeneralInstance`: stable player-owned instance of a definition, with independent talents and availability.
- `MilitaryUnit`: unit with only approved properties and provenance.
- `TalentDefinition` / `TalentConfiguration`: catalog talent and instance-specific level/configuration.
- `CombatAbility`: controlled typed combat behavior.

The shared Pydantic schemas are in `backend/app/schemas`, separate from
persistence and engine behavior. `app.schemas` exports the shared domain
models, validation reports, dataset loaders, and profile interchange helpers;
their individual modules also remain importable. These are Python library
capabilities, not API endpoints or persisted SQLAlchemy models. Catalog IDs use lowercase ASCII letters and
digits separated by single hyphens; player-owned instance IDs are canonical
UUIDv4s. Definitions and instances have independent identities.

`GeneralDefinition` and `TalentDefinition` require provenance. An optional
general army capacity is source-attributed, not a verified game value.
`GeneralInstance` owns an immutable collection of `TalentConfiguration`
records and an availability flag. Each configuration references a talent ID
and has a nonnegative level; no game-specific level limit is assumed.
Duplicate talent IDs within one instance are rejected. Whether referenced
catalog entries exist is checked separately, not by these models.

`MilitaryUnit` has a stable catalog ID, name, an explicitly nullable
player/enemy category, and ability catalog IDs. `CombatAbility` is a
provenanced catalog entry (ID and name), not executable behavior; resolving
unknown ability IDs is deferred to dataset validation. No unit combat stats or
ability mechanics are supplied.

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

## Dataset format

`Dataset` contains `schema_version`, a `provenance` object with the six
metadata fields above, and required arrays `generals`, `talents`, `units`,
`abilities`, `rulesets`, and `costs`. Costs are `EconomicCost` records with a
catalog `id`. IDs must be unique within each collection. Dataset verification
cannot exceed any contained record; deprecated records cannot appear in an
active dataset. The loader does not resolve cross-record references.

`load_dataset_json` and `load_dataset_file` parse and validate data without
executing it. `DatasetLoadError` exposes a category and structured details:
`invalid_json`, `missing_field`, `unknown_field`, `unsupported_schema`,
`duplicate_id`, `verification_mismatch`, or `invalid_field`.
`dataset_json_schema()` generates the public versioned Pydantic JSON Schema.

Production trust requires trusted dataset and record provenance, at least one
record, known matching dataset/game versions, known general capacity and unit
category, nonempty talent effects,
and production-usable rules with formula IDs. Costs need resources or a
production time. Unit ability IDs must resolve within the dataset. Abilities
have no modeled mechanics and therefore prevent dataset-level production trust
even when referenced IDs resolve. This conservative check does not establish
that a dataset is fit for a particular calculation.

`validate_dataset(dataset, instances=())` in `app.schemas.dataset_validation`
returns a structured report with error and warning entries containing a code,
offending record ID, and explanation. It resolves unit abilities and, for the
separately supplied general instances, definitions and configured talents.
Missing references and conflicting rules or duplicates are errors; deprecated
references, incomplete records, untrusted provenance, version mismatches, and
unverified rules are warnings. Each missing or deprecated reference is reported
separately. The existing loader rejects duplicate catalog IDs before a dataset
can be reported; the report also detects duplicates in supplied instances or
already constructed datasets. No formula or resource catalog exists yet, so
their identifiers cannot be resolved.

`report.usable_for_optimization` is true only when the report has no errors or
warnings; `report.reasons` contains the entries explaining rejection. This is
a conservative dataset-wide gate, not evidence that a specific calculation is
supported. In particular, unverified data and abilities without modeled
effects cannot pass. It does not replace schema validation or the existing
`is_trusted_for_production` provenance/completeness check.

`Ruleset` carries an internal ID, provenance (including the game version or
period), and rule references with optional formula IDs. Each rule exposes its
audit state and defaults to not production-usable; marking it production-usable
requires the `verified` audit state. This is separate from dataset provenance
trust and does not itself verify a mechanic. Duplicate rule IDs are rejected.

`EconomicCost` carries provenance inherited by its resource quantities,
optional alternative scarcity estimate, and optional production time in
seconds with optional building context. Scarcity is an unverified application
estimate, not a source-established game property. Missing optional values do
not imply zero; duplicate resource IDs are rejected.

## Profile format

`Profile` contains a canonical UUIDv4 `id`, `schema_version`,
`dataset_version`, `game_version`, and an array of independently identified
`GeneralInstance` records. It contains no credentials, player-identifying
fields, or unit quantities. General definitions and talents are referenced by
stable catalog IDs, not copied into the profile.

`import_profile` validates the document against a supplied `Dataset`.
`export_profile` returns a JSON-compatible dictionary and
`export_profile_json` returns canonical JSON text. Instances are sorted by ID
and their talents by talent ID for export; the original input order is not
part of the format's meaning. `profile_json_schema()` generates its public
versioned JSON Schema.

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

`UnitQuantityState` keeps these fields independently optional and nonnegative.
When present, assigned quantity cannot exceed either initial quantity or
availability. It does not derive losses, survivors, or costs.

## Talent effects

Talent effects are experimental records with a closed discriminator: `additive`
(`amount`) or `multiplicative` (`factor`), both with the only currently modeled
target `army_capacity`. Values must be finite numbers. These are schema shapes,
not claims about real talent effects, scope, stacking, or application order.
Unknown kinds, targets, and fields are rejected; arbitrary code and free-form
behavior keys are prohibited. No effect application is implemented.
