# FU9 — soft per-second evidence (siglip2_so400m, head erlang)

Head argmax right on 53% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 52.4% (254 / 485) | 30.0% (402 / 1341) | 43 / 63 (68%) |
| 0.25 | DAG online | 49.9% (242 / 485) | 9.7% (130 / 1341) | 32 / 63 (51%) |
| 0.25 | DAG lag 32 s | 60.0% (291 / 485) | 10.1% (135 / 1341) | 40 / 63 (63%) |
| 1.0 | DAG online | 47.4% (230 / 485) | 9.4% (126 / 1341) | 30 / 63 (48%) |
| 1.0 | DAG lag 32 s | 60.8% (295 / 485) | 11.3% (151 / 1341) | 40 / 63 (63%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.26 | 13% | 21% | 24 s | 37% (14 / 38) | – |
| 0.25 | DAG online | 0.49 | 39% | 48% | 20 s | 36% (32 / 88) | – |
| 0.25 | DAG lag 32 s | 0.49 | 4% | 42% | 42 s | 32% (28 / 88) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.57 | 13% | 21% | 24 s | 45% (41 / 92) | – |
| 0.25 | DAG online, once per step | 0.35 | 34% | 43% | 22 s | 53% (31 / 58) | – |
| 0.25 | DAG lag 32 s, once per step | 0.31 | 3% | 40% | 42 s | 54% (27 / 50) | – |

| 1.0 | DAG online | 0.62 | 34% | 39% | 8 s | 29% (28 / 98) | – |
| 1.0 | DAG lag 32 s | 0.57 | 3% | 42% | 38 s | 30% (28 / 92) | – |
| 1.0 | DAG online, once per step | 0.40 | 24% | 24% | 6 s | 26% (16 / 62) | – |
| 1.0 | DAG lag 32 s, once per step | 0.31 | 1% | 28% | 39 s | 34% (19 / 56) | – |

Cost: head training (all folds) 20 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
