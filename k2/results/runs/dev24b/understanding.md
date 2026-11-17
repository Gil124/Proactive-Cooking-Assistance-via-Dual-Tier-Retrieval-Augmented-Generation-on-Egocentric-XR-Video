# Understanding — run dev24b

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **48%** (40%–53%), passes 47%/47%/50% | 32% | 20% | 34% | 19 s | 61% | 70% | 56% | 16% | 15% | 90% (68% answered) | 37% (54% answered) | 19% | 48% / 8% |
| qwen3vl_8b_or | **44%** (39%–50%), passes 45%/45%/44% | 32% | 15% | 32% | 18 s | 50% | 69% | 56% | 13% | 18% | 98% (51% answered) | 33% (47% answered) | 15% | 45% / 7% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
