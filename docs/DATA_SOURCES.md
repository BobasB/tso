# Data Sources

## Audit date

2026-12-21.

## Field inventory

See the [M1 source-supported field inventory](research/m1-field-inventory.md) for a dated audit of source-backed fields, their verification status, conflicts, and M1 recommendations.
The [data model](DATA_MODEL.md#provenance-entities) describes source-reference
and provenance validation; a valid reference does not itself verify a claim.

## Primary sources

| Source | URL | Type | Use | Current assessment |
|---|---|---|---|---|
| Settlers Online Wiki | https://settlersonlinewiki.eu/en/military/general/ | Community wiki | General and talent reference | Inspect and cross-check; updated timestamps exist but gameplay confirmation is limited |
| Settlers Online Wiki units | https://settlersonlinewiki.eu/en/military/military-units/ | Community wiki | Unit reference | Community reference; old page timestamps (2016) |
| Settlers Online Wiki adventures | https://settlersonlinewiki.eu/en/adventures/ | Community wiki | Adventure reference | Reachable; content and game-version completeness require audit |
| TSOMaps generals | https://en.tsomaps.com/handbook/generals/ | Community guide | General statistics/skills | Useful current-looking catalog but independently verify values |
| TSOMaps chat help | https://en.tsomaps.com/handbook/chathelp/ | Community guide | Blocking/locking, retreat caveats | Supporting community evidence; not MVP implementation evidence |
| TSOSim | https://tsosim.github.io/ | Third-party simulator | Reference implementation/data comparison | Old public simulator; no license found; not an independent source |
| Settlers Combat Simulator | https://www.settlerscombatsimulator.com/ | Third-party simulator | Reference comparison | Reachable; source and methodology require audit |
| tso-combat-simulator | https://github.com/asipak4you/tso-combat-simulator | Third-party analytical solver | Reference methodology only | Repository reports 2026 updates and “other/no asserted SPDX license”; private source/algorithms; must not be copied |
| TSOsim Erlang | https://github.com/luksan/TSOsim | Third-party reference implementation | Historical comparison | No license; inactive since 2013; not sufficient for current rules |
| The Settlers Online Wiki Fandom | https://thesettlersonline.fandom.com/wiki/Combat | Community wiki | Retreat/recovery | Community evidence only; some time claims need independent confirmation |

## Source rules

- A source URL alone does not establish a mechanic.
- Record page/file revision or access date for every imported value.
- Cite independent sources for `community_verified` values where possible.
- Mark conflicts explicitly instead of choosing an average.
- Do not copy source code, game images, or datasets without license and rights review.
- The public TSOSim repository and the recent browser solver must not be treated as official game documentation.

## Blockers

The following are known blockers before a production battle engine:

1. No official ruleset or game-version manifest has been identified.
2. Multi-wave enemy survivor behavior is not confirmed from an authoritative source.
3. Exact round and target-priority order require independent in-game/reference tests.
4. General recovery values vary in wording or may be stale.
5. Talent mechanics need per-talent scope, applicability, and order-of-operations evidence.
