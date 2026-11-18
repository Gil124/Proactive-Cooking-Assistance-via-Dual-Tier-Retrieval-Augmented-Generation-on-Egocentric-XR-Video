# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/siglip2_so400m_b2)

Head argmax right on 42% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 42% | 20% | 27 / 63 (43%) |
| 0.25 | DAG online | 0% | 0% | 0 / 63 (0%) |
| 0.25 | DAG lag 32 s | 0% | 0% | 0 / 63 (0%) |
| 1.0 | DAG online | 9% | 1% | 4 / 63 (6%) |
| 1.0 | DAG lag 32 s | 15% | 1% | 9 / 63 (14%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 1.01 | 27% | 40% | 21 s | 20% (27 / 137) | – |
| 0.25 | DAG online | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | DAG lag 32 s | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | argmax 12-of-16 s, once per step | 1.19 | 33% | 40% | 17 s | 37% (62 / 168) | – |
| 0.25 | DAG online, once per step | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | DAG lag 32 s, once per step | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |

| 1.0 | DAG online | 0.09 | 0% | 3% | 54 s | 20% (2 / 10) | – |
| 1.0 | DAG lag 32 s | 0.13 | 0% | 3% | 53 s | 13% (2 / 15) | – |
| 1.0 | DAG online, once per step | 0.09 | 0% | 3% | 54 s | 20% (2 / 10) | – |
| 1.0 | DAG lag 32 s, once per step | 0.09 | 0% | 3% | 54 s | 20% (2 / 10) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
