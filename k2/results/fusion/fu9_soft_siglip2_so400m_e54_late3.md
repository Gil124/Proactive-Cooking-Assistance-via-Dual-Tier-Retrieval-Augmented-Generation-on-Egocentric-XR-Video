# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/e54_late3)

Head argmax right on 58% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 60.2% (292 / 485) | 20.0% (268 / 1341) | 43 / 63 (68%) |
| 0.25 | DAG online | 48.0% (233 / 485) | 7.2% (96 / 1341) | 27 / 63 (43%) |
| 0.25 | DAG lag 32 s | 60.0% (291 / 485) | 6.9% (92 / 1341) | 36 / 63 (57%) |
| 1.0 | DAG online | 52.0% (252 / 485) | 6.9% (93 / 1341) | 31 / 63 (49%) |
| 1.0 | DAG lag 32 s | 61.0% (296 / 485) | 7.8% (104 / 1341) | 38 / 63 (60%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.53 | 36% | 45% | 18 s | 37% (30 / 82) | – |
| 0.25 | DAG online | 0.09 | 16% | 19% | 18 s | 54% (13 / 24) | – |
| 0.25 | DAG lag 32 s | 0.13 | 1% | 19% | 40 s | 36% (13 / 36) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.84 | 37% | 46% | 18 s | 53% (75 / 141) | – |
| 0.25 | DAG online, once per step | 0.09 | 16% | 19% | 18 s | 58% (14 / 24) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 1% | 19% | 40 s | 50% (14 / 28) | – |

| 1.0 | DAG online | 0.26 | 16% | 24% | 13 s | 30% (16 / 54) | – |
| 1.0 | DAG lag 32 s | 0.35 | 0% | 24% | 38 s | 24% (16 / 68) | – |
| 1.0 | DAG online, once per step | 0.22 | 13% | 21% | 17 s | 37% (15 / 41) | – |
| 1.0 | DAG lag 32 s, once per step | 0.31 | 0% | 21% | 38 s | 27% (14 / 52) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
