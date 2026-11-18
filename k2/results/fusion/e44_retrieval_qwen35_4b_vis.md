# E44 — K1 steps retrieved from the frame (qwen35_4b_vis)

32 K1 phrases over 7 classes; `other` logit fitted leave-one-video-out.

| Arm | per-second right (all) | balanced | K1-step seconds right | top-1 of the 7 on K1-step seconds (no `other`; chance 14 %) | `other` logit (median) |
|---|---|---|---|---|---|
| b | 16% | 44% | 54% (4262) | 54% | 8.93 |

## E44b — `other` from 8 frame prototypes (no fitted constant)

| Arm | per-second right (all) | balanced | K1-step seconds right | `other` seconds right |
|---|---|---|---|---|
| b2 | 65% | 37% | 36% | 77% |
