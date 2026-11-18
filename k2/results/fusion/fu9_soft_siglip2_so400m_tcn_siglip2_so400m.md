# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/tcn_siglip2_so400m)

Head argmax right on 62% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 62.7% (304 / 485) | 15.4% (207 / 1341) | 43 / 63 (68%) |
| 0.25 | DAG online | 44.5% (216 / 485) | 9.1% (122 / 1341) | 26 / 63 (41%) |
| 0.25 | DAG lag 32 s | 54.4% (264 / 485) | 9.1% (122 / 1341) | 37 / 63 (59%) |
| 1.0 | DAG online | 50.3% (244 / 485) | 10.1% (135 / 1341) | 31 / 63 (49%) |
| 1.0 | DAG lag 32 s | 57.9% (281 / 485) | 10.1% (135 / 1341) | 40 / 63 (63%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.31 | 34% | 42% | 16 s | 42% (28 / 67) | – |
| 0.25 | DAG online | 0.09 | 15% | 22% | 13 s | 44% (15 / 34) | – |
| 0.25 | DAG lag 32 s | 0.09 | 3% | 24% | 38 s | 36% (16 / 45) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.53 | 33% | 39% | 16 s | 48% (48 / 99) | – |
| 0.25 | DAG online, once per step | 0.09 | 13% | 18% | 13 s | 52% (12 / 23) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 1% | 21% | 38 s | 45% (14 / 31) | – |

| 1.0 | DAG online | 0.13 | 24% | 25% | 8 s | 44% (17 / 39) | – |
| 1.0 | DAG lag 32 s | 0.09 | 3% | 27% | 36 s | 41% (18 / 44) | – |
| 1.0 | DAG online, once per step | 0.13 | 21% | 24% | 8 s | 56% (18 / 32) | – |
| 1.0 | DAG lag 32 s, once per step | 0.09 | 1% | 25% | 36 s | 52% (17 / 33) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
