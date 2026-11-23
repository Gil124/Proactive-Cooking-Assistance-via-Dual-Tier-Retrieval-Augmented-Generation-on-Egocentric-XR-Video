# E140 — the live error look over all of the step's segments in the log

94 *error* questions, 14 dev videos; 50 have 2+ segments of the step (frames changed). Objective.

| Answers | balanced accuracy |
|---|---|
| 4B look, all segments (E140) | 56.4% |
| 4B look, first segment (E108) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E140 − E108: -1.1 (-5.2 … +4.4); E140 − reader: +6.4 (+2.9 … +10.3); 95 % intervals, videos resampled.

Rule (EXPERIMENTS.md E140, fixed before): all segments help the error look if E140 − E108 is ≥ +4 points with the interval excluding 0: not met.
