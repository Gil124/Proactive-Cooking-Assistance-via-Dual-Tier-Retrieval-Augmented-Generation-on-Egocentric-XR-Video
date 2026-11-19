# E56 — fused heads at matched false steps (DAG lag 32 s, β = 1)

`other` emission × γ, γ chosen per held-out video on the other 13 (most K1-step calls right with false steps ≤ 11.4%); γ grid (0.1, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0).

| Head | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 60.6% / 11.4% | 1.2 (0.7–2.0) | 57.3% (278 / 485) | 11.3% (151 / 1341) |
| late SigLIP 2 + DINOv2 (E57) | 61.4% / 7.6% | 0.7 (0.5–1.0) | 64.3% (312 / 485) | 11.3% (152 / 1341) |
| which from SigLIP 2 frame prototypes (E60) | 63.5% / 8.1% | 0.7 (0.5–1.0) | 67.0% (325 / 485) | 11.3% (152 / 1341) |
| which from K1 phrases, SigLIP 2 text (E60) | 63.7% / 8.1% | 0.7 (0.5–1.0) | 67.2% (326 / 485) | 11.4% (153 / 1341) |

Pooled curve over γ (all videos; K1-step calls right / false steps), for reading only:

| Head | γ = 0.1 | γ = 0.15 | γ = 0.25 | γ = 0.35 | γ = 0.5 | γ = 0.7 | γ = 1.0 | γ = 1.4 | γ = 2.0 |
|---|---|---|---|---|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 71.8% / 26.9% | 68.7% / 23.7% | 67.0% / 20.4% | 65.6% / 16.7% | 63.3% / 14.8% | 62.1% / 12.6% | 60.6% / 11.4% | 57.5% / 10.0% | 53.8% / 8.4% |
| late SigLIP 2 + DINOv2 (E57) | 74.4% / 26.5% | 72.0% / 21.9% | 69.7% / 18.3% | 68.0% / 13.8% | 66.8% / 11.9% | 65.4% / 10.1% | 61.4% / 7.6% | 55.7% / 6.8% | 52.4% / 6.3% |
| which from SigLIP 2 frame prototypes (E60) | 75.9% / 29.8% | 72.4% / 26.2% | 70.9% / 21.2% | 69.5% / 17.3% | 68.9% / 12.3% | 68.9% / 9.8% | 63.5% / 8.1% | 57.7% / 7.3% | 54.2% / 6.1% |
| which from K1 phrases, SigLIP 2 text (E60) | 74.6% / 30.1% | 72.2% / 26.3% | 71.1% / 21.6% | 70.3% / 17.9% | 70.1% / 12.5% | 69.1% / 9.7% | 63.7% / 8.1% | 59.4% / 7.3% | 54.0% / 6.3% |

Rule (EXPERIMENTS.md E56, fixed before): adopt a fused head + γ if right ≥ 63.6 % with false steps ≤ 14.4 %; if SigLIP 2 + γ also reaches 63.6 %, the gain is γ's.
