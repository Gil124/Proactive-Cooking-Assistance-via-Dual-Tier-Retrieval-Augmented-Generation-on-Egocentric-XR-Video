# E48 — doneness from text prompts (SigLIP 2, after T185)

13 dev videos (E40's cases); prompt pairs: “a photo of raw liquid beaten eggs in a frying pan” → “a photo of cooked set scrambled eggs in a frying pan”; “runny raw egg” → “fully cooked firm egg”; “a pan of uncooked egg mixture” → “a pan of done, fluffy cooked eggs”

| Features | median within-cook ρ | videos ρ ≥ 0.5 | median ρ − whole frame |
|---|---|---|---|
| whole frame (control) | 0.50 | 6 / 13 | +0.00 |
| pan crop (primary) | 0.46 | 6 / 13 | -0.06 |

| video | whole frame (control) | pan crop (primary) |
|---|---|---|
| 16_3 | 0.49 | 0.46 |
| 16_40 | -0.26 | 0.38 |
| 22_2 | 0.79 | 0.73 |
| 22_31 | 0.47 | 0.51 |
| 22_37 | 0.31 | 0.90 |
| 16_17 | -0.06 | 0.30 |
| 16_10 | 0.85 | -0.33 |
| 16_44 | 0.59 | 0.24 |
| 22_13 | 0.50 | 0.65 |
| 22_21 | 0.93 | 0.86 |
| 22_26 | 0.93 | 0.78 |
| 22_30 | -0.34 | -0.89 |
| 22_41 | 0.91 | -0.54 |

Rule (EXPERIMENTS.md E48, fixed before): pan crop median ρ ≥ 0.5, ≥ 8 of 13 at ρ ≥ 0.5, and ≥ whole frame + 0.2.
