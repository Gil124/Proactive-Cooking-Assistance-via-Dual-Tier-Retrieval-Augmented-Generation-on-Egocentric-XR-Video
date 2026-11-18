# FU9 — soft per-second evidence (qwen3vl_emb2b, head ens:data/e44_post/qwen3vl_emb2b_b2)

Head argmax right on 57% of 2534 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 59.4% (288 / 485) | 19.9% (267 / 1341) | 40 / 63 (63%) |
| 0.25 | DAG online | 40.8% (198 / 485) | 7.0% (94 / 1341) | 19 / 63 (30%) |
| 0.25 | DAG lag 32 s | 50.3% (244 / 485) | 5.7% (77 / 1341) | 29 / 63 (46%) |
| 1.0 | DAG online | 47.4% (230 / 485) | 6.3% (85 / 1341) | 25 / 63 (40%) |
| 1.0 | DAG lag 32 s | 56.9% (276 / 485) | 7.2% (97 / 1341) | 32 / 63 (51%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.17 | 19% | 27% | 17 s | 53% (18 / 34) | – |
| 0.25 | DAG online | 0.04 | 9% | 9% | 16 s | 60% (6 / 10) | – |
| 0.25 | DAG lag 32 s | 0.09 | 1% | 12% | 42 s | 47% (8 / 17) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.44 | 19% | 27% | 17 s | 65% (56 / 86) | – |
| 0.25 | DAG online, once per step | 0.04 | 9% | 9% | 16 s | 60% (6 / 10) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 1% | 12% | 42 s | 47% (8 / 17) | – |

| 1.0 | DAG online | 0.22 | 31% | 37% | 14 s | 54% (25 / 46) | – |
| 1.0 | DAG lag 32 s | 0.13 | 1% | 33% | 38 s | 58% (22 / 38) | – |
| 1.0 | DAG online, once per step | 0.17 | 31% | 36% | 12 s | 66% (25 / 38) | – |
| 1.0 | DAG lag 32 s, once per step | 0.13 | 1% | 33% | 38 s | 61% (22 / 36) | – |
| 1.0 | FU11 dur ρ = 0.15 | 0.04 | 6% | 6% | 7 s | 67% (4 / 6) | – |
| 1.0 | FU11 dur ρ = 0.3 | 0.17 | 19% | 25% | 9 s | 63% (17 / 27) | – |
| 1.0 | FU11 dur ρ = 0.5 | 0.39 | 31% | 34% | 9 s | 52% (28 / 54) | – |

Cost: head training (all folds) 47 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
