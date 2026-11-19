# E56b — fused heads at matched false steps (DAG online, β = 1)

`other` emission × γ, γ chosen per held-out video on the other 13 (most K1-step calls right with false steps ≤ 9.0%); γ grid (0.1, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0).

| Head | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 47.4% / 9.0% | 1.4 (0.7–1.4) | 45.6% (221 / 485) | 8.5% (114 / 1341) |
| joined features (E45) | 48.0% / 6.0% | 0.25 (0.25–0.5) | 52.0% (252 / 485) | 8.6% (115 / 1341) |
| late fusion (E54) | 52.0% / 6.9% | 0.7 (0.5–0.7) | 54.4% (264 / 485) | 8.2% (110 / 1341) |
| late SigLIP 2 + DINOv2 (E57) | 51.1% / 6.7% | 0.7 (0.5–1.0) | 53.4% (259 / 485) | 8.7% (116 / 1341) |
| late SigLIP 2 + Qwen3-VL (E57) | 48.9% / 7.8% | 0.7 (0.5–1.0) | 50.9% (247 / 485) | 9.2% (124 / 1341) |

Pooled curve over γ (all videos; K1-step calls right / false steps), for reading only:

| Head | γ = 0.1 | γ = 0.15 | γ = 0.25 | γ = 0.35 | γ = 0.5 | γ = 0.7 | γ = 1.0 | γ = 1.4 | γ = 2.0 |
|---|---|---|---|---|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 54.4% / 21.8% | 54.0% / 19.5% | 52.8% / 16.6% | 52.2% / 13.7% | 50.7% / 12.0% | 48.9% / 10.4% | 47.4% / 9.0% | 46.2% / 7.5% | 43.1% / 6.3% |
| joined features (E45) | 57.1% / 12.5% | 55.7% / 11.0% | 53.4% / 8.7% | 52.0% / 8.4% | 50.3% / 7.8% | 49.1% / 6.9% | 48.0% / 6.0% | 46.0% / 5.2% | 43.1% / 4.4% |
| late fusion (E54) | 63.1% / 18.3% | 63.7% / 16.0% | 61.0% / 12.5% | 59.0% / 11.4% | 56.1% / 9.5% | 54.2% / 7.8% | 52.0% / 6.9% | 49.9% / 5.7% | 46.4% / 4.5% |
| late SigLIP 2 + DINOv2 (E57) | 58.4% / 22.9% | 57.1% / 20.1% | 57.5% / 15.8% | 56.5% / 12.9% | 54.8% / 10.4% | 54.0% / 8.2% | 51.1% / 6.7% | 47.4% / 5.6% | 44.7% / 4.3% |
| late SigLIP 2 + Qwen3-VL (E57) | 62.9% / 17.2% | 60.6% / 15.1% | 57.3% / 12.9% | 55.5% / 11.5% | 54.0% / 10.4% | 51.3% / 8.5% | 48.9% / 7.8% | 48.2% / 6.5% | 45.6% / 5.6% |

Rule (EXPERIMENTS.md E56b, fixed before): adopt online late fusion + γ if right ≥ 50.4 % with false steps ≤ 12.0 %; if SigLIP 2 + γ also reaches 50.4 %, the gain is γ's.
