# FU3 — step tracking over matched K2 labels (dev38_clean, FU2 arm C)

Online estimate of the current K1 step at every VLM call; emissions and durations leave-one-video-out from dev gold; calls on error-annotated steps excluded from the scores.

| Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) | step-to-step switches / 10 min |
|---|---|---|---|---|
| argmax | 25% | 7% | 11 / 63 (17%) | 2.6 |
| free HMM | 27% | 11% | 14 / 63 (22%) | 1.2 |
| chain | 26% | 9% | 14 / 63 (22%) | 1.1 |
| DAG | 25% | 9% | 15 / 63 (24%) | 1.0 |
| DAG offline | 38% | 14% | 22 / 63 (35%) | 0.6 |
