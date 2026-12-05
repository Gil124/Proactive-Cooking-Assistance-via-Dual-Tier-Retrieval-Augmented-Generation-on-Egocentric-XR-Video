# AG09: can K2's FOOD state ("eggs in the pan") start a cooking timer?

HD-EPIC dev (P03, P04): 66 gold cooking intervals in 18 videos. Objective.

| Run | intervals caught | median onset error (s) | state looks | state precision |
|---|---|---|---|---|
| wording 1 (e204_defs) | 48 / 66 (73%) | -0 | 2937 | 69% |
| wording 2 (e205_A) | 51 / 66 (77%) | -0 | 2856 | 69% |
| wording 3 (e205_B) | 50 / 66 (76%) | -1 | 2862 | 69% |
| live (e207_live_defs, reported) | 50 / 66 (76%) | -1 | 2916 | 69% |

Rule (Notes/26 AG09, fixed before running): ≥ 50 % of intervals caught, median onset error ≤ 30 s, state precision ≥ 50 %, under ≥ 2 of 3 wordings: met under 3 of 3: met.
