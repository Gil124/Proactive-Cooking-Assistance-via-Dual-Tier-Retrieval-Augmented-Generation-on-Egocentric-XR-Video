# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/siglip2_so400m_c)

Head argmax right on 54% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 56% | 92% | 38 / 63 (60%) |
| 0.25 | DAG online | 48% | 88% | 21 / 63 (33%) |
| 0.25 | DAG lag 32 s | 53% | 95% | 25 / 63 (40%) |
| 1.0 | DAG online | 53% | 92% | 26 / 63 (41%) |
| 1.0 | DAG lag 32 s | 64% | 96% | 30 / 63 (48%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.57 | 4% | 4% | 19 s | 4% (3 / 77) | – |
| 0.25 | DAG online | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | DAG lag 32 s | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.93 | 4% | 4% | 25 s | 5% (6 / 125) | – |
| 0.25 | DAG online, once per step | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | DAG lag 32 s, once per step | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |

| 1.0 | DAG online | 0.18 | 3% | 4% | 23 s | 7% (3 / 41) | – |
| 1.0 | DAG lag 32 s | 0.22 | 3% | 6% | 31 s | 8% (4 / 49) | – |
| 1.0 | DAG online, once per step | 0.09 | 0% | 1% | 42 s | 8% (1 / 13) | – |
| 1.0 | DAG lag 32 s, once per step | 0.09 | 0% | 1% | 40 s | 8% (1 / 13) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
