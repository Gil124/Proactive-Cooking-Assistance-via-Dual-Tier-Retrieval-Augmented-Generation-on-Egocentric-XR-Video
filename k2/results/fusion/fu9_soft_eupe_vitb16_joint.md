# FU9 — soft per-second evidence (eupe_vitb16, head joint)

Head argmax right on 48% of 2535 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 49% | 39% | 32 / 63 (51%) |
| 0.25 | DAG online | 45% | 10% | 21 / 63 (33%) |
| 0.25 | DAG lag 32 s | 51% | 13% | 28 / 63 (44%) |
| 1.0 | DAG online | 41% | 12% | 23 / 63 (37%) |
| 1.0 | DAG lag 32 s | 51% | 15% | 29 / 63 (46%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.17 | 10% | 16% | 25 s | 37% (11 / 30) | – |
| 0.25 | DAG online | 0.13 | 13% | 19% | 23 s | 36% (13 / 36) | – |
| 0.25 | DAG lag 32 s | 0.13 | 9% | 18% | 28 s | 36% (14 / 39) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.35 | 10% | 16% | 25 s | 47% (27 / 58) | – |
| 0.25 | DAG online, once per step | 0.09 | 10% | 15% | 14 s | 55% (11 / 20) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 6% | 15% | 32 s | 42% (10 / 24) | – |

| 1.0 | DAG online | 0.52 | 13% | 22% | 11 s | 22% (15 / 69) | – |
| 1.0 | DAG lag 32 s | 0.52 | 6% | 24% | 46 s | 24% (16 / 66) | – |
| 1.0 | DAG online, once per step | 0.44 | 10% | 16% | 11 s | 23% (11 / 48) | – |
| 1.0 | DAG lag 32 s, once per step | 0.35 | 6% | 21% | 40 s | 35% (16 / 46) | – |

Cost: head training (all folds) 14 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
