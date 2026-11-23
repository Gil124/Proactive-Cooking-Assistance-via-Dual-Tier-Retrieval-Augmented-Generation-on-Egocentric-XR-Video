# FU14 — FU13 with two yes windows needed to drop an alert

14 dev videos (230 min), unedited live fine log; an alert is true if a parent it names has no gold segment before it (objective). Look: 3 s windows every 15 s back from the alert, two yes windows = found.

| Alerts | all | true | false / 10 min | precision |
|---|---|---|---|---|
| raw (FU12) | 65 | 32 | 1.43 | 49% |
| looked, 2 yes (FU14) | 29 | 25 | 0.17 | 86% |

Rule (EXPERIMENTS.md FU14, fixed before; FU13's): the look confirms alerts if false alerts / 10 min fall to at most half and at least 80 % of the true alerts are kept: not met.
