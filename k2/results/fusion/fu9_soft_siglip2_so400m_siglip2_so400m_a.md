# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/siglip2_so400m_a)

Head argmax right on 30% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 30% | 52% | 17 / 63 (27%) |
| 0.25 | DAG online | 16% | 29% | 8 / 63 (13%) |
| 0.25 | DAG lag 32 s | 18% | 32% | 11 / 63 (17%) |
| 1.0 | DAG online | 20% | 34% | 8 / 63 (13%) |
| 1.0 | DAG lag 32 s | 21% | 38% | 11 / 63 (17%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 2.43 | 25% | 31% | 12 s | 7% (22 / 302) | – |
| 0.25 | DAG online | 0.00 | 0% | 0% | – | 0% (0 / 2) | – |
| 0.25 | DAG lag 32 s | 0.22 | 6% | 10% | 24 s | 24% (8 / 34) | – |
| 0.25 | argmax 12-of-16 s, once per step | 2.25 | 24% | 27% | 13 s | 9% (24 / 268) | – |
| 0.25 | DAG online, once per step | 0.00 | 0% | 0% | – | 0% (0 / 2) | – |
| 0.25 | DAG lag 32 s, once per step | 0.04 | 1% | 3% | 28 s | 18% (2 / 11) | – |

| 1.0 | DAG online | 1.23 | 24% | 34% | 17 s | 14% (29 / 211) | – |
| 1.0 | DAG lag 32 s | 1.41 | 19% | 37% | 26 s | 13% (31 / 245) | – |
| 1.0 | DAG online, once per step | 0.40 | 7% | 12% | 24 s | 15% (8 / 54) | – |
| 1.0 | DAG lag 32 s, once per step | 0.40 | 4% | 9% | 34 s | 11% (6 / 55) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
