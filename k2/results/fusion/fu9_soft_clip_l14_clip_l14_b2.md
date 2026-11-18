# FU9 — soft per-second evidence (clip_l14, head post:data/e44_post/clip_l14_b2)

Head argmax right on 26% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 27% | 21% | 12 / 63 (19%) |
| 0.25 | DAG online | 9% | 3% | 2 / 63 (3%) |
| 0.25 | DAG lag 32 s | 12% | 2% | 5 / 63 (8%) |
| 1.0 | DAG online | 18% | 5% | 6 / 63 (10%) |
| 1.0 | DAG lag 32 s | 20% | 5% | 8 / 63 (13%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.35 | 7% | 18% | 31 s | 22% (12 / 54) | – |
| 0.25 | DAG online | 0.09 | 0% | 7% | 49 s | 56% (5 / 9) | – |
| 0.25 | DAG lag 32 s | 0.09 | 0% | 7% | 49 s | 56% (5 / 9) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.35 | 7% | 13% | 25 s | 26% (16 / 62) | – |
| 0.25 | DAG online, once per step | 0.09 | 0% | 7% | 49 s | 56% (5 / 9) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 0% | 7% | 49 s | 56% (5 / 9) | – |

| 1.0 | DAG online | 0.40 | 18% | 28% | 22 s | 35% (19 / 54) | – |
| 1.0 | DAG lag 32 s | 0.18 | 0% | 9% | 40 s | 21% (6 / 28) | – |
| 1.0 | DAG online, once per step | 0.22 | 16% | 19% | 19 s | 43% (13 / 30) | – |
| 1.0 | DAG lag 32 s, once per step | 0.13 | 0% | 9% | 40 s | 32% (6 / 19) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
