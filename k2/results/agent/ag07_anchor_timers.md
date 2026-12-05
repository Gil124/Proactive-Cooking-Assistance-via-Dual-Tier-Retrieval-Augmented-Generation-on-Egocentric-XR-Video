# AG07: a timer anchored on the step's first live sighting, stopped by the next step

Recipe 16, 14 timed step instances (AG06's); margin 15 s. Objective.

| video | step | overrun | hint | hint − gold overrun time (s) |
|---|---|---|---|---|
| 16_10 | Cook covered for 1 minute or until the tomato | no | yes |  |
| 16_10 | Cook for 1 minute, mixing everything | no | yes |  |
| 16_10 | Keep mixing with a spatula for 3 minutes or u | no | yes |  |
| 16_17 | Cook covered for 1 minute or until the tomato | yes | no |  |
| 16_17 | Cook for 1 minute, mixing everything | no | no |  |
| 16_17 | Keep mixing with a spatula for 3 minutes or u | no | no |  |
| 16_3 | Cook covered for 1 minute or until the tomato | no | yes |  |
| 16_3 | Cook for 1 minute, mixing everything | yes | yes | -581 |
| 16_3 | Keep mixing with a spatula for 3 minutes or u | no | yes |  |
| 16_40 | Cook covered for 1 minute or until the tomato | yes | no |  |
| 16_40 | Cook for 1 minute, mixing everything | no | no |  |
| 16_40 | Keep mixing with a spatula for 3 minutes or u | no | yes |  |
| 16_44 | Cook for 1 minute, mixing everything | yes | yes | +59 |
| 16_44 | Keep mixing with a spatula for 3 minutes or u | no | no |  |

Hints 8, overruns 4, both 2: precision 25%, recall 50%.

Rule (Notes/26 AG07, fixed before running; AG06's): precision ≥ 70 % and recall ≥ 50 %: not met.
