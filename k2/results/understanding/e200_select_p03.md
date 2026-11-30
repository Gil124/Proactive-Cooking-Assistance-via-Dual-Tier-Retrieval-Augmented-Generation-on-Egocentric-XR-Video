# E200 selection on P03 (21 videos): skip unchanged dense looks, longest gap G (objective)

Each cell: skip-with-gap minus evenly dropping the same number of looks, per-video mean. Candidate: steps seen and actions ≥ 2 s seen not lower than −2 points; the candidate with the highest F1 gain is frozen.

| G | looks kept | F1 3 s | actions ≥ 2 s seen | actions seen early | steps seen | steps seen early | candidate |
|---|---|---|---|---|---|---|---|
| 4 | 70% | +0.006 | +2.8 | +2.5 | +0.0 | -10.0 | yes |
| 6 | 62% | +0.018 | -3.3 | +1.0 | -0.7 | -25.7 |  |
| 8 | 58% | +0.011 | -4.4 | +2.6 | -4.6 | -31.1 |  |
| 12 | 54% | +0.006 | -14.4 | +2.0 | -17.0 | -25.9 |  |

Frozen for P04: G 4 s.
