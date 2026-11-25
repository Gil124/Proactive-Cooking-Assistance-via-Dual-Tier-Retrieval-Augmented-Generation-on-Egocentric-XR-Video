# FU16c — FU13's omission-alert look scored by first-token P(yes), threshold held out by video

14 dev videos (230 min), unedited live fine log; an alert is true if a parent it names has no gold segment before it (objective). Every 3 s window every 15 s back from the alert scored; thresholds 0.341 … 0.361; AUROC of the keep score 0.934.

| Alerts | all | true | false / 10 min | precision |
|---|---|---|---|---|
| raw (FU12) | 65 | 32 | 1.43 | 49% |
| text look (FU13C, = P ≥ 0.5 on the stub) | 21 | 20 | 0.04 | 95% |
| P(yes), held-out threshold (FU16c) | 29 | 26 | 0.13 | 90% |

Rule (EXPERIMENTS.md FU16c, fixed before; FU13's): the look confirms alerts if false alerts / 10 min fall to at most half and at least 80 % of the true alerts are kept: met.
