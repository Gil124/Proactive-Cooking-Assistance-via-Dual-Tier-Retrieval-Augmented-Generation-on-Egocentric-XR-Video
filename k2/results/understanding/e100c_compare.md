# E100C — fine step log in K2's memory vs the 7-phase one (`e93_live` notes; siglip2_so400m, dinov2_l14, qwen3vl_emb2b, causal)

| Memory | objective without presence | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|---|
| e100c_fine | 51.6% | 54.6% | 31.4% | 25.2% | 79.5% | 87.1% | 50.0% |
| e93_live | 44.0% | 42.3% | 24.5% | 15.3% | 67.9% | 55.0% | 48.9% |

Fine − 7-phase, objective without presence: +7.5, 95 % interval +2.4 … +12.5.
Presence is not used for the verdict (decoys are other recipes' steps; a recipe-specific log rejects them by knowing the recipe).

Rule (EXPERIMENTS.md E100C, fixed before): met.
