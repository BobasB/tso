# ADR-2026-12-22: Schema, data, and application versioning

## Status

Proposed

## Date

2026-12-22

## Context

M1 needs versioned public dataset and profile JSON formats, but no schema
versioning or file compatibility policy exists yet. The application version
in `backend/pyproject.toml` identifies code, not the shape or provenance of a
file. Dataset and ruleset changes also matter to reproducibility and cache
invalidation. M10 mentions versioned migrations; M1 must not build a migration
framework.

The model-location decision is being drafted separately in
[#26](https://github.com/BobasB/tso/issues/26)
([proposed ADR, PR #36](https://github.com/BobasB/tso/pull/36)). This proposal
defines file contracts independently of their implementation location and
does not assume that decision has been Accepted.

## Decision Drivers

- Distinguish file shape, game-data content, and application code.
- Reject data that cannot be interpreted safely or reproduced reliably.
- Preserve existing provenance requirements and domain boundaries.
- Make unsupported files actionable to callers without implying migrations exist.

## Decision

Recommend the following policy for maintainer review. Examples are illustrative,
not claims that formats or datasets already exist.

### Version concepts and placement

| Concept | Meaning and scheme | Dataset JSON | Profile JSON |
| --- | --- | --- | --- |
| `schema_version` | Version of the file's structure and validation contract, as a stable SemVer `MAJOR.MINOR.PATCH` string, e.g. `1.0.0`. Each file type has its own version space. An incompatible contract change increments major, a backward-compatible addition increments minor, and a compatible correction increments patch. | Required for the dataset format. | Required for the profile format; the same number as a dataset does not imply the same schema. |
| `dataset_version`, `game_version` | Content identity, not file shape. `dataset_version` is an immutable identifier for a particular dataset release (e.g. `catalog-2026-01`); `game_version` identifies the game release or period the data describes (e.g. `game-release-example`). Treat both as opaque strings, not ordered SemVer values. Changed dataset content receives a new `dataset_version`. | Required as provenance; every dataset or ruleset record retains `dataset_version`, `game_version`, `source`, `updated_at`, `verified_at`, and `verification_status`. | Required references to the dataset and game versions against which the profile was created or last explicitly bound. They identify expected content, not provenance of player-owned records. |
| Application version | Version of the code release, using SemVer, e.g. the current backend `0.1.0`. It does not determine file shape or data identity. | Not required as a compatibility field. | Not required as a compatibility field. |

Schema SemVer communicates the nature of a change, but does not itself grant
read compatibility: strict unknown-field rejection makes even some minor
changes unreadable to older applications. In M1 each reader supports exactly
one explicitly declared stable schema version per file type, initially
`1.0.0`. Only a canonical `MAJOR.MINOR.PATCH` version without prerelease or
build metadata is accepted. Older and newer versions, including minor and
patch differences, are unsupported. A later release may change its supported
version but must not silently interpret an older file as the new shape.

### Compatibility and errors

Apply the following to both datasets and profiles, including nested objects.
Validation succeeds only when all applicable conditions pass.

| Input condition | Required behavior |
| --- | --- |
| Supported exact schema version, all required fields present and valid, no unknown fields, and matching data versions when a profile is used with a dataset | Accept. A profile may be imported and stored independently before a dataset is selected; this does not establish compatibility for use. |
| Missing or malformed `schema_version` | Reject with a file-validation error identifying the field. |
| Schema version differs from the reader's supported version, whether older or newer | Reject with an unsupported-schema-version error including file type, supplied version, and supported version. Do not migrate or read as a different version. |
| Missing required field or invalid field value, including required provenance or profile data-version references | Reject with a file-validation error identifying the field. |
| Unknown field in a dataset or profile, including a nested object | Reject with a file-validation error identifying the field; do not silently discard, preserve, or merely warn. Pydantic implementations should use `extra=forbid`. |
| Profile `dataset_version` or `game_version` differs from the selected dataset's corresponding version | Reject the profile/dataset pairing with a data-version-mismatch error identifying expected and actual versions. Do not simulate, optimize, or generate a guide with the pairing. |

The mismatch rejection is a recommendation, not an accepted decision: a warning
alone could silently apply different definitions to player-owned references.
The caller can select the matching dataset or explicitly obtain a compatible
profile through a future supported process; no automatic rebinding is implied.
Errors are conceptual categories, not a prescribed exception class or HTTP
status. Surface them to the caller rather than substituting defaults or
partially using invalid files.

## Alternatives Considered

- **Integer schema versions:** simple to compare and appropriate for strict
  exact matching, but carry no indication of the nature of a contract change.
  SemVer is preferred per maintainer direction, without assuming compatibility
  from the numbers.
- **Automatically read older schemas or preserve unknown fields:** may ease
  upgrades and round-tripping, but requires explicit compatibility logic and
  risks silently accepting unsupported data. Reject unsupported versions and
  unknown fields for M1 instead.
- **Warn on profile/dataset mismatch:** allows continued use with newer data,
  but may change referenced definitions and undermine reproducibility. Reject
  the pairing instead, pending maintainer review.

## Consequences

- Compatibility checks are deterministic and errors can explain what is
  unsupported; content versions remain independent of schema and code releases.
- Even compatible schema revisions require a matching reader. Users cannot
  automatically open older profiles after a schema upgrade in M1.
- Strict matching may require retaining the appropriate dataset and application
  version. Relevant dataset/ruleset changes still invalidate caches, and saved
  guides must retain their reproducibility inputs.

## Implementation Notes

This ADR is Proposed, not approval to implement it. Maintainer acceptance is
required before the dependent dataset schema/versioning
([#32](https://github.com/BobasB/tso/issues/32)) and profile import/export
([#34](https://github.com/BobasB/tso/issues/34)) work. The separate
model-location proposal in #26 also requires review. No models, validators, or
migration framework are introduced here; versioned migrations remain deferred
to M10 or a separately approved decision. After acceptance, implementing
issues should update `docs/DATA_MODEL.md` and `docs/SPECIFICATION.md`.

## References

- [Issue #27](https://github.com/BobasB/tso/issues/27) and [M1 parent #2](https://github.com/BobasB/tso/issues/2)
- [Model-location proposal #26](https://github.com/BobasB/tso/issues/26) and [PR #36](https://github.com/BobasB/tso/pull/36)
- [AI Agent Guidelines](../AI_AGENT_GUIDELINES.md), [Data Model](../DATA_MODEL.md), and [Specification](../SPECIFICATION.md)
- [Architecture: reproducibility and cache invalidation](../ARCHITECTURE.md) and [Roadmap](../ROADMAP.md)
- [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html)
