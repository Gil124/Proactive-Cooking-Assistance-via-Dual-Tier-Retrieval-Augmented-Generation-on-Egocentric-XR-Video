# E44 — K1 steps retrieved from the frame (clip_l14)

32 K1 phrases over 7 classes; `other` logit fitted leave-one-video-out.

| Arm | per-second right (all) | balanced | K1-step seconds right | top-1 of the 7 on K1-step seconds (no `other`; chance 14 %) | `other` logit (median) |
|---|---|---|---|---|---|
| a | 55% | 21% | 25% (4232) | 31% | 22.51 |
| b | 15% | 38% | 50% (4232) | 50% | 72.18 |
| c | 18% | 28% | 42% (4232) | 44% | 45.84 |

## E44b — `other` from 8 frame prototypes (no fitted constant)

| Arm | per-second right (all) | balanced | K1-step seconds right | `other` seconds right |
|---|---|---|---|---|
| a2 | 70% | 12% | 0% | 100% |
| b2 | 64% | 29% | 26% | 80% |
