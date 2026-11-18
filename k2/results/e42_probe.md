# E42 — truth probe on Qwen3.5 4B hidden states (K2 v3, `dev38_clean`, local judge)

Leave one video out; AUROC > 0.5 = higher probe score on notes the judge calls wrong. Primary (fixed before): action, layer 16. Rule: AUROC ≥ 0.65 with CI lower end > 0.5.

| Line | Layer | n (wrong) | AUROC | 95 % CI | shuffled labels (mean, max of 20) | wrong among kept after dropping top 20 % |
|---|---|---|---|---|---|---|
| action | 8 | 268 (41) | 0.73 | 0.64–0.82 | 0.53, 0.68 | 9% (all 15%) |
| action | 16 | 268 (41) | 0.74 | 0.65–0.83 | 0.54, 0.62 | 9% (all 15%) |
| action | 24 | 268 (41) | 0.73 | 0.64–0.82 | 0.53, 0.63 | 10% (all 15%) |
| action | norm | 268 (41) | 0.76 | 0.67–0.85 | 0.51, 0.62 | 9% (all 15%) |
| food | 8 | 268 (57) | 0.74 | 0.66–0.81 | 0.47, 0.55 | 14% (all 21%) |
| food | 16 | 268 (57) | 0.72 | 0.63–0.79 | 0.47, 0.55 | 15% (all 21%) |
| food | 24 | 268 (57) | 0.72 | 0.63–0.80 | 0.48, 0.56 | 14% (all 21%) |
| food | norm | 268 (57) | 0.70 | 0.61–0.78 | 0.48, 0.59 | 14% (all 21%) |

E32b (token confidence, same judge, run dev32b): action AUROC 0.45, food 0.26.
