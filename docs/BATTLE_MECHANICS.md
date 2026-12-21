# Battle Mechanics Audit

## Status vocabulary

- `verified`: confirmed against sufficiently reliable evidence and covered by reference tests.
- `partially_verified`: meaningful evidence exists, but exact formulas/order or scope remain incomplete.
- `unverified`: insufficient evidence to implement as fact.
- `conflicting`: credible sources disagree or a source is internally/temporally inconsistent.

## Mechanic table

| Mechanic | Status | Evidence | Open questions |
|---|---|---|---|
| Basic turn-based combat | partially_verified | Community combat guides; third-party simulators | Exact round order and current formulas |
| Initiative | partially_verified | Community wiki/simulator data expose initiative fields | Eligibility, tie-breaking, and per-round reset |
| First Strike | partially_verified | Wiki unit/general tables | Which units trigger, ordering, and exact target sequence |
| Last Strike | partially_verified | Wiki unit/general tables | Ordering relative to casualties and round termination |
| Target priority | unverified | Wiki combat summaries mention normal/weakest targets | Exact priority by stack, flank, and ability |
| Accuracy | partially_verified | Wiki tables provide percentages | Random damage/accuracy formula and rounding |
| Min/max damage | partially_verified | Wiki tables provide ranges | Overkill and splash interaction |
| Splash damage | partially_verified | Multiple community sources describe it | Primary/secondary selection, overflow rules, and ability probability |
| Flanking/intercept | partially_verified | Wiki/general tables | Exact interaction and target-selection formula |
| Army unit-loss processing | unverified | General recovery and combat summaries exist | Survivor accounting, partial stacks, and reinsertion |
| Camp enemy casualty state | unverified | Anecdotal community statements disagree on edge cases | Whether kills persist, health regeneration, defeated bosses, and wave boundaries |
| Multiple sequential attacks | unverified | Product requirement; no authoritative mechanics confirmation | Reuse, enemy reset/survivors, and state after each wave |
| Retreat | partially_verified | Community combat guide | Exact timing windows and whether casualties/commanders/state are rolled back |
| General defeat/recovery | partially_verified | Fandom and wiki sources mention approximately 4 hours; medipacks exist | Current duration, medipack interaction, adventure-specific variations |
| General recovery/reuse | partially_verified | 4-hour community claim and medipack data | General talent or buff differences, exact available time, and in-adventure rules |
| Talents | partially_verified | Talent pages list possible effects | Applicability, stacking, prerequisites, rounding, and exact execution order |
| Camp locking/blocking | partially_verified | TSOMaps chat help describes mechanics | Timing and defeat interaction are risky; excluded from MVP |
| Adventure Loot Spot / Last Strike | unverified | Product requirement and category terminology | Game objective semantics and exact transfer conditions |
| Ventures/Scenarios actions | unverified | Out of scope until sources map each objective/action | Per-adventure rules and game-version variation |

## Safety rule

The battle engine must not implement any mechanism from the `unverified` or `conflicting` rows until it has a source-backed ruleset and passing reference tests.
