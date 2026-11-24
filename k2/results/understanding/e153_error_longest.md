# E153 — the live error look over the step's longest segment in the log

94 *error* questions, 14 dev videos; 36 have a longest segment that is not the first (frames changed). Objective.

| Answers | balanced accuracy |
|---|---|
| 4B look, longest segment (E153) | 60.6% |
| 4B look, first segment (E108) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E153 − E108: +3.2 (-1.6 … +10.0); E153 − reader: +10.6 (+5.6 … +16.3); 95 % intervals, videos resampled.

Rule (EXPERIMENTS.md E153, fixed before): the longest segment helps the error look if E153 − E108 is ≥ +4 points with the interval excluding 0: not met.
