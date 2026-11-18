# FU9 — soft per-second evidence (qwen3vl_emb2b, head post:data/e44_post/qwen3vl_emb2b_b2)

Head argmax right on 51% of 2534 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 50.5% (245 / 485) | 18.1% (243 / 1341) | 30 / 63 (48%) |
| 0.25 | DAG online | 14.8% (72 / 485) | 1.3% (18 / 1341) | 6 / 63 (10%) |
| 0.25 | DAG lag 32 s | 20.0% (97 / 485) | 0.2% (3 / 1341) | 11 / 63 (17%) |
| 1.0 | DAG online | 36.5% (177 / 485) | 3.7% (49 / 1341) | 18 / 63 (29%) |
| 1.0 | DAG lag 32 s | 47.8% (232 / 485) | 2.5% (34 / 1341) | 26 / 63 (41%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.52 | 25% | 27% | 16 s | 29% (18 / 62) | – |
| 0.25 | DAG online | 0.00 | 0% | 0% | – | 0% (0 / 1) | – |
| 0.25 | DAG lag 32 s | 0.00 | 0% | 0% | – | 0% (0 / 1) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.96 | 25% | 27% | 16 s | 41% (49 / 119) | – |
| 0.25 | DAG online, once per step | 0.00 | 0% | 0% | – | 0% (0 / 1) | – |
| 0.25 | DAG lag 32 s, once per step | 0.00 | 0% | 0% | – | 0% (0 / 1) | – |

| 1.0 | DAG online | 0.09 | 9% | 12% | 27 s | 47% (8 / 17) | – |
| 1.0 | DAG lag 32 s | 0.13 | 0% | 10% | 38 s | 37% (7 / 19) | – |
| 1.0 | DAG online, once per step | 0.09 | 9% | 12% | 27 s | 67% (8 / 12) | – |
| 1.0 | DAG lag 32 s, once per step | 0.09 | 0% | 10% | 38 s | 54% (7 / 13) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
