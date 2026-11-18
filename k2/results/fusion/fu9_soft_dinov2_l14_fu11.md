# FU9 — soft per-second evidence (dinov2_l14, head lovo)

Head argmax right on 51% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 53.6% (260 / 485) | 30.9% (414 / 1341) | 38 / 63 (60%) |
| 0.25 | DAG online | 46.2% (224 / 485) | 7.8% (104 / 1341) | 25 / 63 (40%) |
| 0.25 | DAG lag 32 s | 55.9% (271 / 485) | 8.1% (108 / 1341) | 34 / 63 (54%) |
| 1.0 | DAG online | 45.4% (220 / 485) | 8.4% (113 / 1341) | 30 / 63 (48%) |
| 1.0 | DAG lag 32 s | 55.7% (270 / 485) | 10.5% (141 / 1341) | 34 / 63 (54%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.40 | 30% | 33% | 16 s | 40% (22 / 55) | – |
| 0.25 | DAG online | 0.09 | 15% | 18% | 24 s | 50% (12 / 24) | – |
| 0.25 | DAG lag 32 s | 0.04 | 0% | 16% | 44 s | 50% (11 / 22) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.79 | 27% | 34% | 24 s | 45% (51 / 114) | – |
| 0.25 | DAG online, once per step | 0.09 | 15% | 18% | 24 s | 63% (12 / 19) | – |
| 0.25 | DAG lag 32 s, once per step | 0.04 | 0% | 16% | 44 s | 61% (11 / 18) | – |

| 1.0 | DAG online | 0.44 | 24% | 27% | 6 s | 32% (20 / 63) | – |
| 1.0 | DAG lag 32 s | 0.53 | 6% | 33% | 38 s | 29% (22 / 77) | – |
| 1.0 | DAG online, once per step | 0.40 | 21% | 22% | 6 s | 35% (19 / 55) | – |
| 1.0 | DAG lag 32 s, once per step | 0.53 | 6% | 33% | 38 s | 32% (24 / 75) | – |
| 1.0 | FU11 dur ρ = 0.15 | 0.13 | 12% | 12% | 2 s | 41% (9 / 22) | – |
| 1.0 | FU11 dur ρ = 0.3 | 0.35 | 21% | 21% | 4 s | 35% (18 / 51) | – |
| 1.0 | FU11 dur ρ = 0.5 | 0.57 | 39% | 39% | 6 s | 38% (32 / 84) | – |

Cost: head training (all folds) 21 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
