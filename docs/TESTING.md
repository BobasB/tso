# Testing Strategy

## Test levels

- Unit tests for isolated mechanics and data validation.
- Integration tests for API, database, and job workflows.
- Reference tests for source-backed scenarios.
- Regression tests for every ruleset/dataset change.
- End-to-end tests for the initial vertical flow.
- Performance tests for optimizer and Monte Carlo workloads.

## Reference fixture metadata

Each reference fixture must include:

- source URL or local source artifact;
- source revision/date;
- game version or explicit unknown;
- verification status;
- expected result;
- dataset/ruleset version;
- seed where deterministic;
- open assumptions.

## Synthetic dataset fixtures

`backend/tests/fixtures/datasets/` contains invented data only, not game
reference scenarios. Each JSON file has a header with source `synthetic test
data`, dataset version, explicit unknown game version, `unverified` status,
and open assumptions. Catalog IDs and referenced catalog IDs use the
`synthetic-` prefix; general instance IDs must instead be canonical UUIDv4s.
No synthetic fixture may claim verified status. The fixture-label test checks
these requirements.

`valid.json` defines a structurally valid dataset and instances. Other files
replace named dataset collections in that baseline to express one failure
kind. The test helper supplies the header's shared provenance and fixed source
date to each record before loading. Fixtures are JSON data, not executable
code, and tests need no network. A structurally valid synthetic dataset is
still unverified and is never usable for production optimization.

`backend/tests/integration/test_m1_data_flow.py` loads the synthetic dataset,
validates it, imports a profile containing two independently configured
instances, and verifies a deterministic export/import round trip. It also
checks incompatible versions and the untrusted optimization gate.
`backend/tests/unit/test_domain_import_boundary.py` checks the public schema
exports and statically checks domain and engine imports for HTTP and
persistence framework dependencies. Neither test uses a network or real game
data. The usability report is a gate for future consumers; no optimizer exists
yet to enforce it.

## Statistical tests

Monte Carlo tests use explicit seeds and tolerances. Tests must distinguish estimates from exact or guaranteed outcomes.

## Initial Battle Engine reference scenarios

These are implementation acceptance scenarios, not claims that the game behavior is already verified:

1. Base deterministic battle with synthetic units and an approved ruleset.
2. Initiative tie and ordering fixture.
3. First Strike fixture.
4. Last Strike fixture.
5. Splash Damage primary and secondary-target fixture.
6. Unit target-priority fixture.
7. Talent numeric modifier fixture.
8. Two-wave camp fixture with explicit enemy-state transition.
9. Victory/defeat termination fixture.
10. Retreat fixture once state semantics are confirmed.

Realistic game values may enter these fixtures only after source verification.
