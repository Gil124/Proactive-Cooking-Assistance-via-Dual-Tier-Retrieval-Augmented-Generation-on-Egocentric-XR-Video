# E156c — the error look where the live log lacks the step, on a window retrieved for the step text

94 *error* questions, 14 dev videos; 28 where the log lacks the step, 28 looked at over the best 12 s window by Qwen3-VL-Embedding (the rest: E108's answers). Objective.

| Answers | balanced accuracy |
|---|---|
| E108 + retrieved-window looks (E156c) | 60.6% |
| E108 (reader where the log lacks the step) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E156c − E108: +3.2 (-1.8 … +8.9; 95 % interval, videos resampled).

Rule (EXPERIMENTS.md E156c, fixed before; E156's): retrieved windows help the error look if E156c − E108 is ≥ +4 points with the interval excluding 0: not met.
