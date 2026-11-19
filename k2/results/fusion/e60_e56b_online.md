# E56b — fused heads at matched false steps (DAG online, β = 1)

`other` emission × γ, γ chosen per held-out video on the other 13 (most K1-step calls right with false steps ≤ 9.0%); γ grid (0.1, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0).

| Head | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 47.4% / 9.0% | 1.4 (0.7–1.4) | 45.6% (221 / 485) | 8.5% (114 / 1341) |
| late SigLIP 2 + DINOv2 (E57) | 51.1% / 6.7% | 0.7 (0.5–1.0) | 53.4% (259 / 485) | 8.7% (116 / 1341) |
| which from SigLIP 2 frame prototypes (E60) | 53.0% / 7.2% | 0.7 (0.7–1.0) | 53.8% (261 / 485) | 8.6% (115 / 1341) |
| which from K1 phrases, SigLIP 2 text (E60) | 54.0% / 7.5% | 1.0 (0.7–1.0) | 54.6% (265 / 485) | 8.2% (110 / 1341) |

Pooled curve over γ (all videos; K1-step calls right / false steps), for reading only:

| Head | γ = 0.1 | γ = 0.15 | γ = 0.25 | γ = 0.35 | γ = 0.5 | γ = 0.7 | γ = 1.0 | γ = 1.4 | γ = 2.0 |
|---|---|---|---|---|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 54.4% / 21.8% | 54.0% / 19.5% | 52.8% / 16.6% | 52.2% / 13.7% | 50.7% / 12.0% | 48.9% / 10.4% | 47.4% / 9.0% | 46.2% / 7.5% | 43.1% / 6.3% |
| late SigLIP 2 + DINOv2 (E57) | 58.4% / 22.9% | 57.1% / 20.1% | 57.5% / 15.8% | 56.5% / 12.9% | 54.8% / 10.4% | 54.0% / 8.2% | 51.1% / 6.7% | 47.4% / 5.6% | 44.7% / 4.3% |
| which from SigLIP 2 frame prototypes (E60) | 61.0% / 27.3% | 59.8% / 23.7% | 58.4% / 19.0% | 57.9% / 14.4% | 57.9% / 11.2% | 56.1% / 8.9% | 53.0% / 7.2% | 50.1% / 6.2% | 46.0% / 4.9% |
| which from K1 phrases, SigLIP 2 text (E60) | 61.6% / 27.5% | 60.4% / 24.0% | 57.9% / 19.2% | 58.1% / 14.9% | 58.8% / 11.3% | 57.1% / 9.1% | 54.0% / 7.5% | 50.3% / 6.1% | 46.4% / 4.8% |

Rule (EXPERIMENTS.md E56b, fixed before): adopt online late fusion + γ if right ≥ 50.4 % with false steps ≤ 12.0 %; if SigLIP 2 + γ also reaches 50.4 %, the gain is γ's.
