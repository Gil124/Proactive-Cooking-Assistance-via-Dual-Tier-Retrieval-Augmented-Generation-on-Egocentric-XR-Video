# E166c — the live error look on the 12 s after the step's first log segment (its effects)

94 *error* questions, 14 dev videos; 66 looked at over the 12 s after the step's first segment. Objective.

| Answers | balanced accuracy |
|---|---|
| 4B look, 12 s after the step (E166c) | 55.3% |
| 4B look, first segment (E108) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E166c − E108: -2.1 (-10.0 … +7.0); E166c − reader: +5.3 (+1.2 … +10.7); 95 % intervals, videos resampled.

Rule (EXPERIMENTS.md E166c, fixed before; E166's): the frames after the step help the error look if E166c − E108 is ≥ +4 points with the interval excluding 0: not met.
