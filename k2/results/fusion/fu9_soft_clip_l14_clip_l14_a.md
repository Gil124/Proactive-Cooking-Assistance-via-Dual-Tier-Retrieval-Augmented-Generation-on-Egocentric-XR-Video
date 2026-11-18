# FU9 — soft per-second evidence (clip_l14, head post:data/e44_post/clip_l14_a)

Head argmax right on 17% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 16% | 26% | 9 / 63 (14%) |
| 0.25 | DAG online | 15% | 13% | 9 / 63 (14%) |
| 0.25 | DAG lag 32 s | 18% | 16% | 10 / 63 (16%) |
| 1.0 | DAG online | 13% | 14% | 9 / 63 (14%) |
| 1.0 | DAG lag 32 s | 16% | 17% | 10 / 63 (16%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 1.68 | 25% | 27% | 15 s | 9% (19 / 215) | – |
| 0.25 | DAG online | 1.81 | 19% | 39% | 28 s | 12% (27 / 220) | – |
| 0.25 | DAG lag 32 s | 1.94 | 15% | 40% | 35 s | 12% (29 / 236) | – |
| 0.25 | argmax 12-of-16 s, once per step | 1.90 | 4% | 7% | 20 s | 6% (13 / 228) | – |
| 0.25 | DAG online, once per step | 0.49 | 7% | 10% | 17 s | 11% (7 / 62) | – |
| 0.25 | DAG lag 32 s, once per step | 0.49 | 3% | 10% | 34 s | 11% (7 / 63) | – |

| 1.0 | DAG online | 1.72 | 27% | 36% | 16 s | 12% (24 / 207) | – |
| 1.0 | DAG lag 32 s | 1.76 | 6% | 33% | 38 s | 11% (23 / 209) | – |
| 1.0 | DAG online, once per step | 0.84 | 9% | 10% | 15 s | 7% (7 / 100) | – |
| 1.0 | DAG lag 32 s, once per step | 0.71 | 0% | 10% | 43 s | 8% (7 / 86) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
