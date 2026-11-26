# E180 — the 9B reads K2-alone's live log (E179)

## (b) *When* answers against onsets, Part B (26)

| Memory | 1 s | 2 s | 3 s | 5 s | 10 s |
|---|---|---|---|---|---|
| K2 alone, live (E179) | 2 | 2 | 4 | 5 | 8 |
| K2 + tracker, live (E178) | 2 | 3 | 4 | 8 | 9 |
| simulation (dev38_clean) | 3 | 3 | 4 | 9 | 9 |

## (c) Legacy understanding (recipe-step questions; 9B, one question per call)

| Memory | understanding | now | when ±10 s (annotation) | order | presence | error |
|---|---|---|---|---|---|---|
| K2 alone, live (E179) | 43.7% | 36.0% | 10.8% | 68.8% | 52.9% | 50.0% |
| K2 + tracker, live (E178) | 44.2% | 39.4% | 9.9% | 72.3% | 49.3% | 50.0% |
| simulation (dev38_clean) | 45.0% | 34.5% | 8.1% | 75.9% | 53.6% | 53.2% |

E179 − E178 (understanding): -0.5 (95 % interval -2.3 … +1.4; 2,000 video resamples).

Rule (EXPERIMENTS.md E180, fixed before): K2 alone's live log reads as well as E178's if (i) understanding ≥ E178's − 8 points (yes) and (ii) *when* within 10 s of the onset (Part B) ≥ E178's − 3 (8 vs 9: yes): met.
