# E44 — K1 steps retrieved from the frame (qwen3vl_emb2b)

32 K1 phrases over 7 classes; `other` logit fitted leave-one-video-out.

| Arm | per-second right (all) | balanced | K1-step seconds right | top-1 of the 7 on K1-step seconds (no `other`; chance 14 %) | `other` logit (median) |
|---|---|---|---|---|---|
| a | 52% | 29% | 39% (4262) | 44% | 3.73 |
| b | 19% | 51% | 64% (4262) | 65% | 2.29 |
| c | 20% | 50% | 66% (4262) | 66% | 1.56 |

## E44b — `other` from 8 frame prototypes (no fitted constant)

| Arm | per-second right (all) | balanced | K1-step seconds right | `other` seconds right |
|---|---|---|---|---|
| a2 | 70% | 13% | 0% | 100% |
| b2 | 70% | 49% | 51% | 78% |
