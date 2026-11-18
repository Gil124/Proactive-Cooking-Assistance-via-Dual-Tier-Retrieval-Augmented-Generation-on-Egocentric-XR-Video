# E40b — doneness as pan-region drift since the pour

13 dev videos (E40's cases). Within-cook trend = Spearman ρ(time, drift) over [pour + 5 s, cook end] per video; control = whole-frame SigLIP 2 (E40's features) on the same seconds.

| Signal | median within-cook ρ | videos with ρ ≥ 0.5 | median ρ − whole frame | plateau: median abs error (s) | Spearman (estimate, cook end) |
|---|---|---|---|---|---|
| whole frame (SigLIP 2, control) | 0.59 | 7 / 13 | +0.00 | 32 | 0.42 |
| pan SigLIP 2 (primary) | 0.24 | 3 / 13 | -0.20 | 52 | 0.11 |
| pan DINOv2-L | 0.57 | 7 / 13 | +0.01 | 58 | 0.23 |
| pan colour (CIELAB mean) | -0.04 | 1 / 13 | -0.36 | 65 | 0.60 |

Baseline for the plateau (pour + mean cook duration, leave one out): median abs error 52 s.

| video | pan found | cook end − pour (s) | whole frame (SigLIP 2, control) | pan SigLIP 2 (primary) | pan DINOv2-L | pan colour (CIELAB mean) |
|---|---|---|---|---|---|---|
| 16_3 | 90% | 235 | 0.67 | 0.13 | 0.39 | -0.28 |
| 16_40 | 95% | 176 | 0.66 | 0.17 | 0.40 | 0.49 |
| 22_2 | 97% | 152 | 0.48 | 0.18 | 0.69 | -0.36 |
| 22_31 | 91% | 104 | 0.78 | 0.37 | 0.63 | 0.26 |
| 22_37 | 78% | 130 | 0.13 | -0.08 | -0.04 | -0.19 |
| 16_17 | 89% | 163 | 0.80 | -0.29 | -0.24 | -0.04 |
| 16_10 | 97% | 76 | 0.06 | 0.47 | 0.57 | 0.33 |
| 16_44 | 100% | 173 | -0.35 | -0.52 | -0.47 | -0.62 |
| 22_13 | 100% | 95 | 0.59 | 0.66 | 0.72 | -0.56 |
| 22_21 | 100% | 76 | 0.75 | 0.90 | 0.80 | 0.05 |
| 22_26 | 96% | 124 | 0.64 | 0.43 | 0.65 | 0.44 |
| 22_30 | 62% | 31 | 0.09 | 0.93 | 0.92 | 0.76 |
| 22_41 | 84% | 71 | -0.13 | 0.24 | 0.32 | -0.49 |

Rule (EXPERIMENTS.md E40b, fixed before): a within-cook trend exists if pan SigLIP 2 median ρ ≥ 0.5, ≥ 8 of the videos at ρ ≥ 0.5, and median ρ − whole frame ≥ + 0.2.
