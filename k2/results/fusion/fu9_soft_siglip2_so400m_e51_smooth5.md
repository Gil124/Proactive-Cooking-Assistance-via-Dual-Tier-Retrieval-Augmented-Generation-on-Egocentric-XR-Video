# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/e51_smooth5)

Head argmax right on 57% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 57.9% (281 / 485) | 19.9% (267 / 1341) | 43 / 63 (68%) |
| 0.25 | DAG online | 48.7% (236 / 485) | 9.8% (131 / 1341) | 30 / 63 (48%) |
| 0.25 | DAG lag 32 s | 60.0% (291 / 485) | 10.0% (134 / 1341) | 38 / 63 (60%) |
| 1.0 | DAG online | 48.9% (237 / 485) | 9.3% (125 / 1341) | 29 / 63 (46%) |
| 1.0 | DAG lag 32 s | 60.4% (293 / 485) | 11.2% (150 / 1341) | 38 / 63 (60%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.57 | 37% | 43% | 17 s | 29% (29 / 100) | – |
| 0.25 | DAG online | 0.31 | 25% | 36% | 24 s | 48% (24 / 50) | – |
| 0.25 | DAG lag 32 s | 0.40 | 3% | 36% | 42 s | 38% (24 / 63) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.88 | 33% | 39% | 18 s | 40% (57 / 143) | – |
| 0.25 | DAG online, once per step | 0.22 | 25% | 36% | 24 s | 72% (26 / 36) | – |
| 0.25 | DAG lag 32 s, once per step | 0.22 | 3% | 36% | 42 s | 63% (24 / 38) | – |

| 1.0 | DAG online | 0.62 | 39% | 43% | 13 s | 32% (29 / 91) | – |
| 1.0 | DAG lag 32 s | 0.62 | 3% | 46% | 39 s | 33% (31 / 95) | – |
| 1.0 | DAG online, once per step | 0.35 | 30% | 30% | 16 s | 37% (22 / 59) | – |
| 1.0 | DAG lag 32 s, once per step | 0.35 | 1% | 37% | 40 s | 43% (27 / 63) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
