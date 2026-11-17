# E37b — a verb head on 1 fps encoder features

Leave-one-video-out on the 14 dev videos (2 recipes: optimistic). Windows inside gold steps; label = verb family of the step. Chance (always the most common family) and the 4B's ACTION note at its calls (dev21c) for comparison.

| Encoder | Frames | Pooling | Top-1 | Top-3 | Windows |
|---|---|---|---|---|---|
| eupe_vitb16 | 1 | concat | **49%** | 81% | 11977 |
| eupe_vitb16 | 4 | mean | **47%** | 81% | 11971 |
| eupe_vitb16 | 4 | concat | **47%** | 80% | 11971 |
| dinov2_l14 | 1 | concat | **55%** | 82% | 11861 |
| dinov2_l14 | 4 | mean | **56%** | 84% | 11855 |
| dinov2_l14 | 4 | concat | **56%** | 84% | 11855 |
| siglip2_so400m | 1 | concat | **56%** | 83% | 11861 |
| siglip2_so400m | 4 | mean | **55%** | 85% | 11855 |
| siglip2_so400m | 4 | concat | **55%** | 85% | 11855 |
| vjepa21_vitl | 1 | concat | **46%** | 77% | 11977 |
| vjepa21_vitl | 4 | mean | **46%** | 77% | 11971 |
| vjepa21_vitl | 4 | concat | **45%** | 76% | 11971 |

4B ACTION note names the step's verb family at 30% of 2305 calls inside steps.
Best head per family (dinov2_l14, 4 frames, concat): add 48%, crack 36%, cut 72%, heat 54%, mix 61%, peel 17%, stop 2%, take 33%
