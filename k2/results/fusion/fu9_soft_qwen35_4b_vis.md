# FU9 — soft per-second evidence (qwen35_4b_vis, head lovo)

Head argmax right on 51% of 2534 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 52% | 24% | 40 / 63 (63%) |
| 0.25 | DAG online | 41% | 6% | 20 / 63 (32%) |
| 0.25 | DAG lag 32 s | 50% | 5% | 28 / 63 (44%) |
| 1.0 | DAG online | 42% | 6% | 24 / 63 (38%) |
| 1.0 | DAG lag 32 s | 55% | 7% | 33 / 63 (52%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.26 | 24% | 28% | 20 s | 43% (19 / 44) | – |
| 0.25 | DAG online | 0.04 | 13% | 18% | 15 s | 67% (12 / 18) | – |
| 0.25 | DAG lag 32 s | 0.04 | 0% | 19% | 40 s | 57% (13 / 23) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.48 | 24% | 28% | 20 s | 56% (50 / 89) | – |
| 0.25 | DAG online, once per step | 0.04 | 13% | 18% | 15 s | 67% (12 / 18) | – |
| 0.25 | DAG lag 32 s, once per step | 0.04 | 0% | 19% | 40 s | 57% (13 / 23) | – |

| 1.0 | DAG online | 0.31 | 19% | 22% | 11 s | 32% (15 / 47) | – |
| 1.0 | DAG lag 32 s | 0.22 | 1% | 28% | 40 s | 38% (19 / 50) | – |
| 1.0 | DAG online, once per step | 0.26 | 16% | 19% | 10 s | 33% (13 / 39) | – |
| 1.0 | DAG lag 32 s, once per step | 0.22 | 1% | 28% | 40 s | 41% (19 / 46) | – |

Cost: head training (all folds) 45 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
