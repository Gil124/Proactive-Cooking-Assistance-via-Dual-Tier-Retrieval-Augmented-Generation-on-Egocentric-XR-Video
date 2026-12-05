# AG06: timer hints from a step's stated duration, driven by the live step log

Recipe 16, 5 dev videos, 14 timed step instances; margin 15 s. Objective (gold segments).

| video | step | stated (s) | gold run (s) | live run (s) | live start − gold start (s) | overrun | hint |
|---|---|---|---|---|---|---|---|
| 16_10 | Cook covered for 1 minute or until the tomato | 60 | 1011–1058 (47) | 224–229 (6) | -787 | no | no |
| 16_10 | Cook for 1 minute, mixing everything | 60 | 868–893 (25) | 744–847 (103) | -124 | no | yes |
| 16_10 | Keep mixing with a spatula for 3 minutes or u | 180 | 1064–1134 (70) | 1076–1140 (64) | +12 | no | no |
| 16_17 | Cook covered for 1 minute or until the tomato | 60 | 1353–1466 (113) | 1397–1429 (32) | +44 | yes | no |
| 16_17 | Cook for 1 minute, mixing everything | 60 | 1234–1273 (39) | absent |  | no | no |
| 16_17 | Keep mixing with a spatula for 3 minutes or u | 180 | 1485–1630 (145) | 1492–1626 (134) | +7 | no | no |
| 16_3 | Cook covered for 1 minute or until the tomato | 60 | 2022–2058 (36) | 2026–2064 (38) | +4 | no | no |
| 16_3 | Cook for 1 minute, mixing everything | 60 | 1844–1929 (84) | 1263–1273 (10) | -581 | yes | no |
| 16_3 | Keep mixing with a spatula for 3 minutes or u | 180 | 2133–2307 (173) | 1980–1991 (11) | -153 | no | no |
| 16_40 | Cook covered for 1 minute or until the tomato | 60 | 1265–1378 (113) | 1287–1330 (43) | +22 | yes | no |
| 16_40 | Cook for 1 minute, mixing everything | 60 | 1233–1265 (32) | absent |  | no | no |
| 16_40 | Keep mixing with a spatula for 3 minutes or u | 180 | 1385–1554 (169) | 656–677 (21) | -729 | no | no |
| 16_44 | Cook for 1 minute, mixing everything | 60 | 646–738 (92) | 705–713 (8) | +59 | yes | no |
| 16_44 | Keep mixing with a spatula for 3 minutes or u | 180 | 906–1076 (170) | 926–944 (18) | +20 | no | no |

Hints 1, overruns 4, both 0: precision 0%, recall 0%; median |live − gold start| 52 s.

Rule (Notes/26 AG06, fixed before running): precision ≥ 70 % and recall ≥ 50 %: not met.
