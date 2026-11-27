# E186 — each thing's appearance: plain mean vs last sighting vs e-means running average

78 right / 11 wrong links (the author's labels); encoder dinov2_l14_hand. Objective against one annotator.

| Prototype | AUROC | wrong blocked at 95 % right kept | of them kept by the storage rule |
|---|---|---|---|
| mean | 0.87 | 3 of 11 | 2 |
| last | 0.82 | 4 of 11 | 2 |
| e-means γ 0.8 | 0.86 | 3 of 11 | 2 |
| e-means γ 0.5 | 0.84 | 3 of 11 | 2 |

Rule (EXPERIMENTS.md E186, fixed before): the e-means running average (γ 0.8) replaces the plain mean if its AUROC is at least the mean's (0.86 vs 0.87) and it blocks at least as many wrong links the storage rule keeps (2 vs 2): not met.
