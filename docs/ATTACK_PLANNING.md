# Attack Planning

## Core concept

An Attack Plan is an ordered list of waves against one camp. A wave is not a cosmetic split of an army: it has a general instance, army, starting enemy state, ending enemy state, losses, survivors, probability, and reproducibility metadata.

## Planning rules

- Search complete army and general combinations instead of hardcoding one sacrificial general plus a final army.
- Compare one-wave and multi-wave plans when mechanics are sufficiently modeled.
- Use the real remaining enemy state after each wave; never assume it unless the ruleset verifies that behavior.
- Track assigned units, losses, and survivors separately.
- Do not model blocking or sacrificial blocking in MVP.
- Do not claim guaranteed victory from Monte Carlo alone.

## General selection

The selector uses user-enabled instances only. A general instance has independent talents and availability. Multiple instances of the same definition are distinct.

## Output contract

An Attack Plan candidate should expose:

- ordered waves;
- general instance ID and definition;
- unit assignments and losses;
- expected/sampled enemy state;
- probability estimate or verified guarantee label;
- cost and duration estimates;
- source/ruleset versions;
- seed and simulation count.
