# E56b — fused heads at matched false steps (DAG online, β = 1)

`other` emission × γ, γ chosen per held-out video on the other 13 (most K1-step calls right with false steps ≤ 9.0%); γ grid (0.1, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0).

| Head | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 47.4% / 9.0% | 1.4 (0.7–1.4) | 45.6% (221 / 485) | 8.5% (114 / 1341) |
| late SigLIP 2 + DINOv2 (E57) | 51.1% / 6.7% | 0.7 (0.5–1.0) | 53.4% (259 / 485) | 8.7% (116 / 1341) |
| late fusion, three heads (E54) | 52.0% / 6.9% | 0.7 (0.5–0.7) | 54.4% (264 / 485) | 8.2% (110 / 1341) |
| whether pair × which pair · RAG (E59) | 55.3% / 7.4% | 0.85 (0.7–1.0) | 56.5% (274 / 485) | 8.4% (112 / 1341) |

Pooled curve over γ (all videos; K1-step calls right / false steps), for reading only:

| Head | γ = 0.1 | γ = 0.15 | γ = 0.25 | γ = 0.35 | γ = 0.5 | γ = 0.7 | γ = 1.0 | γ = 1.4 | γ = 2.0 |
|---|---|---|---|---|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 54.4% / 21.8% | 54.0% / 19.5% | 52.8% / 16.6% | 52.2% / 13.7% | 50.7% / 12.0% | 48.9% / 10.4% | 47.4% / 9.0% | 46.2% / 7.5% | 43.1% / 6.3% |
| late SigLIP 2 + DINOv2 (E57) | 58.4% / 22.9% | 57.1% / 20.1% | 57.5% / 15.8% | 56.5% / 12.9% | 54.8% / 10.4% | 54.0% / 8.2% | 51.1% / 6.7% | 47.4% / 5.6% | 44.7% / 4.3% |
| late fusion, three heads (E54) | 63.1% / 18.3% | 63.7% / 16.0% | 61.0% / 12.5% | 59.0% / 11.4% | 56.1% / 9.5% | 54.2% / 7.8% | 52.0% / 6.9% | 49.9% / 5.7% | 46.4% / 4.5% |
| whether pair × which pair · RAG (E59) | 61.9% / 27.3% | 60.8% / 24.0% | 60.4% / 19.2% | 61.0% / 14.7% | 59.0% / 11.9% | 58.1% / 9.0% | 55.3% / 7.4% | 51.8% / 6.0% | 47.4% / 4.8% |

Rule (EXPERIMENTS.md E56b, fixed before): adopt online late fusion + γ if right ≥ 50.4 % with false steps ≤ 12.0 %; if SigLIP 2 + γ also reaches 50.4 %, the gain is γ's.
