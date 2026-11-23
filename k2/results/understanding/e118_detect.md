# E118 — unprompted error detection: a 4B look at each finished step of the live fine log

413 segments (≥ 5 s) of the live fine log on 14 dev videos; 63 overlap an annotated visual error of that step. Objective.

| Measure | value |
|---|---|
| balanced accuracy | 48.5% |
| said yes | 227 (55%) |
| precision | 14.5% (33 / 227) |
| recall | 52.4% (33 / 63) |

Balanced − chance: -1.5 (-9.4 … +10.6; 95 % interval, videos resampled).

Rule (EXPERIMENTS.md E118, fixed before): a look at each finished step detects errors if balanced accuracy − 50 % is ≥ +5 points with the interval excluding 0: not met.
