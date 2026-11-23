# FU15c — FU13's omission look (wording 3) without the windows in the 12 s before the alert

14 dev videos (230 min), unedited live fine log; an alert is true if a parent it names has no gold segment before it (objective). Look: 3 s windows every 15 s back from the alert, first yes = found.

| Alerts | all | true | false / 10 min | precision |
|---|---|---|---|---|
| raw (FU12) | 65 | 32 | 1.43 | 49% |
| looked, skip 12 s (FU15c) | 23 | 22 | 0.04 | 96% |

Rule (EXPERIMENTS.md FU15c, fixed before; FU13's; primary on FU15b): the look confirms alerts if false alerts / 10 min fall to at most half and at least 80 % of the true alerts are kept: not met.
