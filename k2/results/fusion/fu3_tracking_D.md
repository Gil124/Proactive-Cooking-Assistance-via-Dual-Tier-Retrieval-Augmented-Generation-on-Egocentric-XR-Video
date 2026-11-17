# FU3 — step tracking over matched K2 labels (dev38_clean, FU2 arm D)

Online estimate of the current K1 step at every VLM call; emissions and durations leave-one-video-out from dev gold; calls on error-annotated steps excluded from the scores.

| Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) | step-to-step switches / 10 min |
|---|---|---|---|---|
| argmax | 33% | 16% | 18 / 63 (29%) | 4.9 |
| free HMM | 31% | 17% | 15 / 63 (24%) | 1.6 |
| chain | 27% | 14% | 12 / 63 (19%) | 1.5 |
| DAG | 25% | 15% | 11 / 63 (17%) | 1.7 |
| DAG lag 16 s | 37% | 18% | 25 / 63 (40%) | 1.4 |
| DAG lag 32 s | 43% | 18% | 25 / 63 (40%) | 1.1 |
| DAG lag 60 s | 48% | 19% | 28 / 63 (44%) | 1.1 |
| DAG offline | 55% | 16% | 31 / 63 (49%) | 0.8 |
