# FU9 — soft per-second evidence (qwen3vl_emb2b, head post:data/e44_post/qwen3vl_emb2b_a)

Head argmax right on 33% of 2534 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 33% | 37% | 15 / 63 (24%) |
| 0.25 | DAG online | 21% | 24% | 10 / 63 (16%) |
| 0.25 | DAG lag 32 s | 26% | 27% | 12 / 63 (19%) |
| 1.0 | DAG online | 24% | 25% | 10 / 63 (16%) |
| 1.0 | DAG lag 32 s | 31% | 28% | 13 / 63 (21%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 3.49 | 52% | 64% | 17 s | 11% (48 / 443) | – |
| 0.25 | DAG online | 0.61 | 21% | 24% | 16 s | 17% (18 / 105) | – |
| 0.25 | DAG lag 32 s | 0.92 | 21% | 28% | 16 s | 13% (20 / 149) | – |
| 0.25 | argmax 12-of-16 s, once per step | 2.49 | 19% | 33% | 24 s | 15% (46 / 303) | – |
| 0.25 | DAG online, once per step | 0.17 | 9% | 9% | 15 s | 22% (6 / 27) | – |
| 0.25 | DAG lag 32 s, once per step | 0.26 | 6% | 7% | 13 s | 14% (5 / 35) | – |

| 1.0 | DAG online | 1.79 | 40% | 46% | 13 s | 14% (35 / 252) | – |
| 1.0 | DAG lag 32 s | 1.83 | 25% | 46% | 25 s | 13% (32 / 255) | – |
| 1.0 | DAG online, once per step | 0.52 | 12% | 18% | 23 s | 20% (12 / 61) | – |
| 1.0 | DAG lag 32 s, once per step | 0.52 | 3% | 16% | 38 s | 18% (11 / 61) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
