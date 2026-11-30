# E202: take and put from what the hands work with, look to look (E199's live run, 39 dev videos; objective)

| Arm | events / video | recall 3 s | precision 3 s | F1 1 s | F1 3 s | F1 5 s | take recall 3 s | put recall 3 s |
|---|---|---|---|---|---|---|---|---|
| K2 live (E199) | 240 | 0.171 | 0.176 | 0.085 | 0.174 | 0.217 | 0.148 | 0.003 |
| + hand transitions | 708 | 0.731 | 0.388 | 0.244 | 0.507 | 0.632 | 0.819 | 0.772 |
| + hand transitions, persisting (descriptive) | 398 | 0.497 | 0.306 | 0.165 | 0.379 | 0.498 | 0.555 | 0.430 |

Per-video F1 at 3 s, paired differences:
- + hand transitions − K2 live (E199): +0.329 (+0.304 … +0.354), p = 0.000
- + hand transitions, persisting (descriptive) − K2 live (E199): +0.206 (+0.187 … +0.224), p = 0.000

Rule (EXPERIMENTS.md E202, fixed before): + hand transitions − K2 live has an interval above 0: met.
