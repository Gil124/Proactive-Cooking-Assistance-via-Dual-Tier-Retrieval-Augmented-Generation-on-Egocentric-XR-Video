# FU9 — soft per-second evidence (clip_l14, head post:data/e44_post/clip_l14_c)

Head argmax right on 32% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 33% | 90% | 22 / 63 (35%) |
| 0.25 | DAG online | 27% | 82% | 16 / 63 (25%) |
| 0.25 | DAG lag 32 s | 31% | 84% | 16 / 63 (25%) |
| 1.0 | DAG online | 27% | 83% | 15 / 63 (24%) |
| 1.0 | DAG lag 32 s | 32% | 84% | 19 / 63 (30%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 1.59 | 7% | 7% | 16 s | 3% (5 / 180) | – |
| 0.25 | DAG online | 2.29 | 24% | 25% | 17 s | 7% (19 / 257) | – |
| 0.25 | DAG lag 32 s | 2.69 | 24% | 25% | 17 s | 7% (22 / 299) | – |
| 0.25 | argmax 12-of-16 s, once per step | 1.81 | 3% | 4% | 18 s | 5% (10 / 195) | – |
| 0.25 | DAG online, once per step | 0.26 | 0% | 0% | – | 0% (0 / 26) | – |
| 0.25 | DAG lag 32 s, once per step | 0.35 | 0% | 0% | – | 0% (0 / 41) | – |

| 1.0 | DAG online | 2.51 | 22% | 33% | 14 s | 8% (24 / 303) | – |
| 1.0 | DAG lag 32 s | 3.35 | 30% | 37% | 14 s | 7% (26 / 383) | – |
| 1.0 | DAG online, once per step | 0.31 | 0% | 0% | – | 0% (0 / 36) | – |
| 1.0 | DAG lag 32 s, once per step | 0.57 | 0% | 0% | – | 0% (0 / 63) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
