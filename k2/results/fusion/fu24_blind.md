# FU24: the omission-alert look calibrated by a content-free (black-frame) pass (CaptainCook4D dev; truth objective)

65 alerts (32 true), 230 min. Window score = sigmoid(logit P(yes) − logit P_blind(yes)).

| Wording | P_blind(yes) range | FU16: true kept, false / 10 min, AUROC | FU24: true kept, false / 10 min, AUROC | better |
|---|---|---|---|---|
| 1 | 0.01 … 0.22 | 26, 0.22, 0.933 | 29, 0.22, 0.950 | yes |
| 2 | 0.15 … 0.40 | 22, 0.26, 0.900 | 24, 0.22, 0.903 | yes |
| 3 | 0.08 … 0.23 | 26, 0.13, 0.934 | 24, 0.17, 0.946 | no |

Rule (EXPERIMENTS.md FU24, fixed before): in ≥ 2 of 3 wordings more true alerts kept at no more false alerts per 10 min: met (2 of 3).
