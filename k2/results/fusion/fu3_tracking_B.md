# FU3 — step tracking over matched K2 labels (dev38_clean, FU2 arm B)

Online estimate of the current K1 step at every VLM call; emissions and durations leave-one-video-out from dev gold; calls on error-annotated steps excluded from the scores.

| Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) | step-to-step switches / 10 min |
|---|---|---|---|---|
| argmax | 23% | 7% | 10 / 63 (16%) | 2.7 |
| free HMM | 26% | 12% | 13 / 63 (21%) | 1.5 |
| chain | 26% | 10% | 15 / 63 (24%) | 1.2 |
| DAG | 25% | 10% | 16 / 63 (25%) | 1.4 |
| DAG lag 16 s | 32% | 12% | 18 / 63 (29%) | 1.1 |
| DAG lag 32 s | 33% | 13% | 21 / 63 (33%) | 1.0 |
| DAG lag 60 s | 32% | 14% | 20 / 63 (32%) | 0.7 |
| DAG offline | 34% | 17% | 20 / 63 (32%) | 0.6 |
