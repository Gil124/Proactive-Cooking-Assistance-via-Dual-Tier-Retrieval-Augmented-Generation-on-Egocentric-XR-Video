# Understanding — run devall01

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini_flash_ceiling | **41%** (31%–50%) | 27% | 13% | 27% | 18 s | 56% | 59% | 52% | 17% | 25% | 86% (65% answered) | 29% (44% answered) | 13% | 41% / 23% |
| qwen3vl_8b_or | **40%** (34%–46%) | 32% | 13% | 21% | 23 s | 41% | 61% | 53% | 6% | 21% | 84% (49% answered) | 35% (36% answered) | 13% | 26% / 4% |
| qwen35_4b_mlx4 | **37%** (28%–44%) | 33% | 10% | 15% | 24 s | 39% | 58% | 45% | 2% | 28% | 80% (49% answered) | 35% (28% answered) | 10% | 29% / 13% |
| gemini_pro_ceiling | **36%** (24%–47%) | 24% | 16% | 25% | 18 s | 47% | 53% | 38% | 4% | 34% | 87% (54% answered) | 41% (40% answered) | 16% | 33% / 27% |
| gemma4_26b_or | **36%** (26%–45%) | 22% | 10% | 21% | 17 s | 43% | 58% | 45% | 4% | 30% | 84% (51% answered) | 31% (32% answered) | 9% | 33% / 17% |
| qwen35_9b_or | **33%** (25%–41%) | 31% | 6% | 16% | 25 s | 29% | 56% | 45% | 4% | 30% | 86% (33% answered) | 21% (31% answered) | 6% | 27% / 16% |
| qwen36_27b_or | **30%** (18%–42%) | 22% | 11% | 17% | 23 s | 36% | 47% | 35% | 9% | 44% | 93% (38% answered) | 35% (31% answered) | 11% | 27% / 33% |
| molmo2_8b_mlx4 | **29%** (22%–35%) | 24% | 2% | 7% | 41 s | 19% | 55% | 45% | 2% | 33% | 75% (25% answered) | 9% (20% answered) | 2% | 20% / 10% |
| gemma4_e2b_mlx4 | **28%** (23%–33%) | 20% | 5% | 9% | 29 s | 18% | 48% | 52% | 4% | 36% | 87% (21% answered) | 25% (18% answered) | 5% | 11% / 16% |
| gemma4_31b_or | **28%** (18%–38%) | 24% | 5% | 13% | 28 s | 24% | 51% | 34% | 2% | 42% | 87% (28% answered) | 23% (23% answered) | 5% | 29% / 26% |
| gemma4_e4b_mlx4 | **27%** (19%–34%) | 29% | 7% | 11% | 18 s | 13% | 48% | 38% | 2% | 40% | 94% (14% answered) | 44% (16% answered) | 7% | 13% / 17% |
| qwen35_2b_mlx4 | **25%** (14%–36%) | 20% | 4% | 12% | 27 s | 31% | 44% | 26% | 2% | 51% | 85% (37% answered) | 17% (22% answered) | 4% | 27% / 40% |

No words to read (not scored here): colour_floor, clip_l14, siglip2_so400m, dinov2_l14.

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
