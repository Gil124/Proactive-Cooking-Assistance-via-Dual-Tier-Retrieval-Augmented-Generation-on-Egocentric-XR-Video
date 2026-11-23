# FU12 — FU4's omission detector on K2 v4's live fine step log, with the dataset's task graph

14 dev videos; deletions of a step with a later task-graph child, one per stream; detector FU4's raw, cooldown 60 s. Objective.

| Stream | false alerts / 10 min (unedited) | deletions | recall ≤ 60 s | precision (edited) |
|---|---|---|---|---|
| live fine log (K2 v4) | 2.90 | 83 | 93% | 15% |
| oracle (gold segments) | 0.85 | 180 | 95% | 52% |

Rule (EXPERIMENTS.md FU12, fixed before; FU4's): the omission path is viable on the fine log if the live stream has recall ≥ 50 % within 60 s at ≤ 1 false alert / 10 min and precision ≥ 70 %: not met.
