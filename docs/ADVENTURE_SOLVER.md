# Adventure Solver

## Graph model

Adventures are represented by sectors, camps, objectives, and directed dependencies. Camp lists alone are insufficient.

## Modes

- Full Solo Clear.
- Solo Clear + Loot Spot.
- Cooperative Planning (future).

## Global state

The solver tracks:

- unit assignments, losses, and survivors;
- general assignments and availability;
- completed objectives;
- unlocked sectors;
- available actions;
- dependencies;
- optional Last Strike / Loot Spot target.

## Solver algorithm

1. Load adventure and compatible ruleset.
2. Reject stale, incomplete, or unverified data that would silently affect the plan.
3. Build and validate the dependency graph.
4. Generate permitted actions.
5. Request battle plans only for verified combat objectives.
6. Apply losses and availability.
7. Update objectives and unlocks.
8. Continue to completion or a confirmed transfer point.
9. Verify completion/transfer conditions.

## Loot Spot safety

The solver may identify a possible transfer target, but it must not assume an unknown other player's army or capability. The guide must state preconditions and allow manual override.
