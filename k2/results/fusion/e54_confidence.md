# E54 — confidence of the late-fused tracker's K1-step calls (DAG lag 32 s, β = 1)

485 K1-step calls, 61.0% right.

| Confidence | AUROC (right vs wrong) | calls right at the top 50 % confidence | share of calls ≥ 0.9 / = 1 |
|---|---|---|---|
| tracker top marginal | 0.74 | 77.8% (243) | 89% |
| head agreement | 0.75 | 72.9% (332) | 37% |

Rule (ii) (EXPERIMENTS.md E54, fixed before): head agreement is a usable silence signal if AUROC ≥ 0.70 and ≥ the top marginal's + 0.05.
