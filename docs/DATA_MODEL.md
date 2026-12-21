# Data Model

## Core identities

- `GeneralDefinition`: global general type.
- `GeneralInstance`: stable player-owned instance of a definition, with independent talents and availability.
- `MilitaryUnit`: unit with only approved properties and provenance.
- `TalentDefinition` / `TalentConfiguration`: catalog talent and instance-specific level/configuration.
- `CombatAbility`: controlled typed combat behavior.

## Provenance entities

- `Ruleset`: rules and formula identifiers for a specific game period.
- Dataset metadata: `dataset_version`, `game_version`, `source`, `updated_at`, `verified_at`, and `verification_status`.
- Economic cost: resources, alternative scarcity cost, and production-time data where verified.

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

Talent effects use a closed set of typed effect records. Numeric modifier types and allowed behavior keys must be validated by the schema. Arbitrary code in data is prohibited.
