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
