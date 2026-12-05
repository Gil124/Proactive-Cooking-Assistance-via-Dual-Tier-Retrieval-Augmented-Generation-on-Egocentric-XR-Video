# AG08: can K2 start a cooking timer? "Food into a pan or pot" on HD-EPIC

HD-EPIC dev (P03, P04): 315 gold events in 28 videos; window [-2, +5] s. Objective.

| Run | detections | gold | matched | recall | precision | chance recall |
|---|---|---|---|---|---|---|
| wording 1 (e204_defs) | 141 | 315 | 36 | 11% | 26% | 2% |
| wording 2 (e205_A) | 104 | 315 | 30 | 10% | 29% | 2% |
| wording 3 (e205_B) | 135 | 315 | 31 | 10% | 23% | 2% |
| live (e207_live_defs, reported) | 150 | 315 | 47 | 15% | 31% | 2% |

Rule (Notes/26 AG08, fixed before running): recall ≥ 50 %, precision ≥ 50 %, recall ≥ chance + 20 points, under ≥ 2 of 3 wordings: met under 0 of 3: not met.
