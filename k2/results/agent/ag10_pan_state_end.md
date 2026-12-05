# AG10: does the food-in-pan state end when cooking ends?

HD-EPIC dev (P03, P04); episodes end at the last state look before a 60 s gap. Objective.

| Run | intervals caught | median end error (s) | median |end error| (s) | ending > 60 s late |
|---|---|---|---|---|
| wording 1 (e204_defs) | 28 | +3 | 25 | 32% |
| wording 2 (e205_A) | 31 | +14 | 22 | 39% |
| wording 3 (e205_B) | 29 | +5 | 22 | 31% |
| live (e207_live_defs, reported) | 28 | +5 | 11 | 29% |

Rule (Notes/26 AG10, fixed before running): median |end error| ≤ 30 s and ≤ 20 % ending > 60 s late, under ≥ 2 of 3 wordings: met under 0 of 3: not met.
