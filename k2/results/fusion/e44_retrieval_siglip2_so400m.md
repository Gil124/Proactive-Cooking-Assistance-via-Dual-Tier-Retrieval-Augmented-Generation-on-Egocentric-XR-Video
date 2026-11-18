# E44 — K1 steps retrieved from the frame (siglip2_so400m)

32 K1 phrases over 7 classes; `other` logit fitted leave-one-video-out.

| Arm | per-second right (all) | balanced | K1-step seconds right | top-1 of the 7 on K1-step seconds (no `other`; chance 14 %) | `other` logit (median) |
|---|---|---|---|---|---|
| a | 40% | 29% | 31% (4232) | 35% | 1.22 |
| b | 19% | 49% | 61% (4232) | 62% | 7.11 |
| c | 22% | 47% | 59% (4232) | 59% | 4.47 |

## E44b — `other` from 8 frame prototypes (no fitted constant)

| Arm | per-second right (all) | balanced | K1-step seconds right | `other` seconds right |
|---|---|---|---|---|
| a2 | 70% | 12% | 0% | 100% |
| b2 | 68% | 45% | 47% | 78% |
