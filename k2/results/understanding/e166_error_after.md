# E166 — the live error look on the 12 s after the step's first log segment (its effects)

94 *error* questions, 14 dev videos; 66 looked at over the 12 s after the step's first segment. Objective.

| Answers | balanced accuracy |
|---|---|
| 4B look, 12 s after the step (E166) | 56.4% |
| 4B look, first segment (E108) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E166 − E108: -1.1 (-7.8 … +6.7); E166 − reader: +6.4 (+0.0 … +14.0); 95 % intervals, videos resampled.

Rule (EXPERIMENTS.md E166, fixed before; E166's): the frames after the step help the error look if E166 − E108 is ≥ +4 points with the interval excluding 0: not met.
