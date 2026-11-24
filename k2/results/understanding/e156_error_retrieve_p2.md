# E156b — the error look where the live log lacks the step, on a window retrieved for the step text

94 *error* questions, 14 dev videos; 28 where the log lacks the step, 28 looked at over the best 12 s window by Qwen3-VL-Embedding (the rest: E108's answers). Objective.

| Answers | balanced accuracy |
|---|---|
| E108 + retrieved-window looks (E156b) | 56.4% |
| E108 (reader where the log lacks the step) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E156b − E108: -1.1 (-10.4 … +7.1; 95 % interval, videos resampled).

Rule (EXPERIMENTS.md E156b, fixed before; E156's): retrieved windows help the error look if E156b − E108 is ≥ +4 points with the interval excluding 0: not met.
