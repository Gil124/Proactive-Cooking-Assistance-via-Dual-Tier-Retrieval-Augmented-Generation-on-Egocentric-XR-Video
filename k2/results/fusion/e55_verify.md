# E55 — local VLM (Qwen3.5 4B) verifies the DAG tracker's least-sure calls

SigLIP 2 lovo head, DAG lag 32 s (β = 1); calls below the training videos' 30th percentile of top marginal verified on frames t − 2 s and t (EXPERIMENTS.md E55).

| Calls | K1-step calls right | non-K1 calls given a K1 step |
|---|---|---|
| tracker (FU9 reference) | 60.6% (294 / 485) | 11.4% (153 / 1341) |
| tracker + VLM verifier | 56.3% (273 / 485) | 7.4% (99 / 1341) |

Verified 544 of 1826 calls (30%). On them: tracker right 67%, after the VLM 73%; changed 159; fixed 86, broken 53.

Rule (fixed before): adopt if K1-step calls right ≥ 63.6 % with non-K1 given a step ≤ 14.4 %.
