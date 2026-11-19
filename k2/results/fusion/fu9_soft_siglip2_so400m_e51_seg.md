# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/e51_seg)

Head argmax right on 56% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 57.3% (278 / 485) | 16.6% (223 / 1341) | 38 / 63 (60%) |
| 0.25 | DAG online | 47.8% (232 / 485) | 9.8% (131 / 1341) | 29 / 63 (46%) |
| 0.25 | DAG lag 32 s | 56.3% (273 / 485) | 10.0% (134 / 1341) | 35 / 63 (56%) |
| 1.0 | DAG online | 50.5% (245 / 485) | 10.0% (134 / 1341) | 34 / 63 (54%) |
| 1.0 | DAG lag 32 s | 57.7% (280 / 485) | 11.3% (151 / 1341) | 36 / 63 (57%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.84 | 46% | 60% | 15 s | 32% (40 / 124) | – |
| 0.25 | DAG online | 0.40 | 24% | 39% | 24 s | 40% (27 / 68) | – |
| 0.25 | DAG lag 32 s | 0.44 | 4% | 37% | 36 s | 34% (26 / 76) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.84 | 48% | 60% | 15 s | 48% (64 / 133) | – |
| 0.25 | DAG online, once per step | 0.26 | 22% | 37% | 24 s | 60% (25 / 42) | – |
| 0.25 | DAG lag 32 s, once per step | 0.26 | 3% | 36% | 36 s | 53% (24 / 45) | – |

| 1.0 | DAG online | 0.66 | 34% | 45% | 10 s | 32% (30 / 94) | – |
| 1.0 | DAG lag 32 s | 0.71 | 10% | 42% | 34 s | 28% (28 / 100) | – |
| 1.0 | DAG online, once per step | 0.49 | 31% | 42% | 12 s | 43% (28 / 65) | – |
| 1.0 | DAG lag 32 s, once per step | 0.49 | 9% | 39% | 34 s | 39% (26 / 67) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
