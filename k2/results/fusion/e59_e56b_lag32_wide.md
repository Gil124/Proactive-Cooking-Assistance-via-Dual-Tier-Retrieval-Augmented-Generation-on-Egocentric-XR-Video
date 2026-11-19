# E56 — fused heads at matched false steps (DAG lag 32 s, β = 1)

`other` emission × γ, γ chosen per held-out video on the other 13 (most K1-step calls right with false steps ≤ 11.4%); γ grid (0.1, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0).

| Head | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 60.6% / 11.4% | 1.2 (0.7–2.0) | 57.3% (278 / 485) | 11.3% (151 / 1341) |
| late SigLIP 2 + DINOv2 (E57) | 61.4% / 7.6% | 0.7 (0.5–1.0) | 64.3% (312 / 485) | 11.3% (152 / 1341) |
| late fusion, three heads (E54) | 61.0% / 7.8% | 0.5 (0.25–0.5) | 69.9% (339 / 485) | 12.2% (164 / 1341) |
| whether pair × which pair · RAG (E59) | 65.6% / 8.2% | 0.7 (0.7–0.7) | 70.1% (340 / 485) | 9.6% (129 / 1341) |

Pooled curve over γ (all videos; K1-step calls right / false steps), for reading only:

| Head | γ = 0.1 | γ = 0.15 | γ = 0.25 | γ = 0.35 | γ = 0.5 | γ = 0.7 | γ = 1.0 | γ = 1.4 | γ = 2.0 |
|---|---|---|---|---|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 71.8% / 26.9% | 68.7% / 23.7% | 67.0% / 20.4% | 65.6% / 16.7% | 63.3% / 14.8% | 62.1% / 12.6% | 60.6% / 11.4% | 57.5% / 10.0% | 53.8% / 8.4% |
| late SigLIP 2 + DINOv2 (E57) | 74.4% / 26.5% | 72.0% / 21.9% | 69.7% / 18.3% | 68.0% / 13.8% | 66.8% / 11.9% | 65.4% / 10.1% | 61.4% / 7.6% | 55.7% / 6.8% | 52.4% / 6.3% |
| late fusion, three heads (E54) | 77.3% / 20.8% | 75.7% / 17.6% | 73.4% / 13.9% | 71.8% / 12.5% | 67.6% / 9.5% | 63.9% / 8.5% | 61.0% / 7.8% | 59.4% / 6.9% | 55.1% / 6.0% |
| whether pair × which pair · RAG (E59) | 79.0% / 29.9% | 76.3% / 26.5% | 74.4% / 21.2% | 72.6% / 17.2% | 72.2% / 13.6% | 70.1% / 9.6% | 65.6% / 8.2% | 61.6% / 6.9% | 57.9% / 5.9% |

Rule (EXPERIMENTS.md E56, fixed before): adopt a fused head + γ if right ≥ 63.6 % with false steps ≤ 14.4 %; if SigLIP 2 + γ also reaches 63.6 %, the gain is γ's.
