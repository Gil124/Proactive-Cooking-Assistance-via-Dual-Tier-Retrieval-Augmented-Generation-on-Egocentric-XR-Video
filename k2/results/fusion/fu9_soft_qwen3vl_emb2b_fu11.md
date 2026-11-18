# FU9 — soft per-second evidence (qwen3vl_emb2b, head lovo)

Head argmax right on 56% of 2534 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 59.8% (290 / 485) | 25.1% (336 / 1341) | 40 / 63 (63%) |
| 0.25 | DAG online | 47.8% (232 / 485) | 8.1% (109 / 1341) | 25 / 63 (40%) |
| 0.25 | DAG lag 32 s | 56.1% (272 / 485) | 8.1% (109 / 1341) | 32 / 63 (51%) |
| 1.0 | DAG online | 48.7% (236 / 485) | 8.0% (107 / 1341) | 27 / 63 (43%) |
| 1.0 | DAG lag 32 s | 57.5% (279 / 485) | 8.8% (118 / 1341) | 34 / 63 (54%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.17 | 15% | 22% | 17 s | 58% (15 / 26) | – |
| 0.25 | DAG online | 0.13 | 22% | 28% | 22 s | 61% (19 / 31) | – |
| 0.25 | DAG lag 32 s | 0.09 | 1% | 24% | 37 s | 57% (16 / 28) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.39 | 15% | 22% | 17 s | 57% (41 / 72) | – |
| 0.25 | DAG online, once per step | 0.13 | 22% | 28% | 22 s | 68% (19 / 28) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 1% | 24% | 37 s | 64% (16 / 25) | – |

| 1.0 | DAG online | 0.13 | 12% | 18% | 12 s | 55% (12 / 22) | – |
| 1.0 | DAG lag 32 s | 0.26 | 1% | 24% | 37 s | 38% (16 / 42) | – |
| 1.0 | DAG online, once per step | 0.13 | 12% | 16% | 8 s | 60% (12 / 20) | – |
| 1.0 | DAG lag 32 s, once per step | 0.22 | 1% | 24% | 37 s | 41% (16 / 39) | – |
| 1.0 | FU11 dur ρ = 0.15 | 0.13 | 12% | 18% | 6 s | 65% (13 / 20) | – |
| 1.0 | FU11 dur ρ = 0.3 | 0.39 | 25% | 30% | 6 s | 41% (23 / 56) | – |
| 1.0 | FU11 dur ρ = 0.5 | 0.57 | 40% | 48% | 8 s | 43% (37 / 87) | – |

Cost: head training (all folds) 40 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
