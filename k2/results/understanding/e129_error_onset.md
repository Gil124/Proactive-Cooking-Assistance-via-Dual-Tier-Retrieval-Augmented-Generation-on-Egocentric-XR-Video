# E129 — the live error look over the log's segment, its start moved back by E125's onset look

94 *error* questions, 14 dev videos; 28 (video, step) windows, 14 moved back (median 2 s). Objective.

| Answers | balanced accuracy |
|---|---|
| 4B look, moved window (E129) | 55.3% |
| 4B look, log's segment (E108) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E129 − E108: -2.1 (-6.7 … +0.0); E129 − reader: +5.3 (+1.4 … +9.7); 95 % intervals, videos resampled.

Rule (EXPERIMENTS.md E129, fixed before): the moved window helps the error look if E129 − E108 is ≥ +4 points with the interval excluding 0: not met.
