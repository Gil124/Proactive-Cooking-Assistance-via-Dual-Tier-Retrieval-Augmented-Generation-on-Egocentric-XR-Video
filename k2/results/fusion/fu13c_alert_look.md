# FU13c — FU12's omission alerts confirmed by a 4B look back at the video, E127's wording

14 dev videos (230 min), unedited live fine log; an alert is true if a parent it names has no gold segment before it (objective). Look: 3 s windows every 15 s back from the alert, first yes = found.

| Alerts | all | true | false / 10 min | precision |
|---|---|---|---|---|
| raw (FU12) | 65 | 32 | 1.43 | 49% |
| looked (FU13c) | 22 | 21 | 0.04 | 95% |

Rule (EXPERIMENTS.md FU13c, fixed before; FU13's): the look confirms alerts if false alerts / 10 min fall to at most half and at least 80 % of the true alerts are kept: not met.
