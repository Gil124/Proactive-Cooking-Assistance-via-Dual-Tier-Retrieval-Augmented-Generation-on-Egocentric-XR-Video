# E63 — video bootstrap of the matched-false-step gains

Outcomes per video at the γ chosen leave one out (E57 / E59 runs; lag 32 from the wide grid). 10,000 resamples of the 14 videos, seed 0; difference in pooled K1-step calls right.

## Online

| Head | K1-step calls right | false steps |
|---|---|---|
| SigLIP 2 | 45.6% (221 / 485) | 8.5% |
| pair (E57) | 53.4% (259 / 485) | 8.7% |
| three heads (E54) | 54.4% (264 / 485) | 8.2% |
| E59 | 56.5% (274 / 485) | 8.4% |

| Difference | pooled | 95 % interval (videos resampled) | videos better / worse / tied | robust (interval excludes 0) |
|---|---|---|---|---|
| pair (E57) − SigLIP 2 | +7.8 | -0.4 … +18.8 | 7 / 3 / 4 | no |
| three heads (E54) − SigLIP 2 | +8.9 | +1.6 … +19.4 | 7 / 3 / 4 | yes |
| E59 − three heads (E54) | +2.1 | -1.6 … +5.6 | 6 / 2 / 6 | no |
| E59 − pair (E57) | +3.1 | +0.7 … +5.9 | 8 / 1 / 5 | yes |

## Lag 32 s

| Head | K1-step calls right | false steps |
|---|---|---|
| SigLIP 2 | 57.3% (278 / 485) | 11.3% |
| pair (E57) | 64.3% (312 / 485) | 11.3% |
| three heads (E54) | 69.9% (339 / 485) | 12.2% |
| E59 | 70.1% (340 / 485) | 9.6% |

| Difference | pooled | 95 % interval (videos resampled) | videos better / worse / tied | robust (interval excludes 0) |
|---|---|---|---|---|
| pair (E57) − SigLIP 2 | +7.0 | -1.5 … +17.6 | 8 / 3 / 3 | no |
| three heads (E54) − SigLIP 2 | +12.6 | +5.8 … +22.5 | 9 / 1 / 4 | yes |
| E59 − three heads (E54) | +0.2 | -5.4 … +5.2 | 5 / 5 / 4 | no |
| E59 − pair (E57) | +5.8 | +1.9 … +9.9 | 6 / 2 / 6 | yes |

Rule (EXPERIMENTS.md E63, fixed before): a gain is robust if its 95 % interval excludes 0; verdicts are unchanged.
