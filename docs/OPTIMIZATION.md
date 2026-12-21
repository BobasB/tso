# Optimization

## Objectives

- Minimum Loss.
- Minimum Cost.
- Maximum Safety.
- Maximum Speed.
- Custom weighted objective.
- Pareto frontier of trade-offs.

## Pareto sets

A custom scalar objective is allowed only as an additional view; it must not hide all alternatives. Pareto candidates should be comparable across loss, cost, probability of success, and duration.

## Cost model

Economic cost is a sum of losses valued by each Military Unit's approved economic cost model. Resource type, production cost, scarcity, and production time remain separate data fields. Missing or unverified costs must be visibly marked and must not be silently substituted.

## Scope

MVP optimization evaluates a complete campaign state, not merely a local camp in isolation. The adventure solver owns global state and calls battle-level components for approved combat objectives.

## Implementation sequence

OR-Tools or another solver is not an MVP dependency. Benchmark the data shape and search space before introducing one.
