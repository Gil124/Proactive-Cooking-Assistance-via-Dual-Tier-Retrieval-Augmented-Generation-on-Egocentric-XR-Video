# Understanding — run dev23

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 139 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, 29d1a2f2458c). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| minicpmv47_1b_mlx8 | **42%** (31%–54%), passes 42%/42% | 38% | 11% | 24% | 25 s | 40% | 72% | 50% | 0% | 19% | 95% (42% answered) | 23% (48% answered) | 11% | 43% / 0% |
| qwen3vl_2b_mlx4 | **41%** (37%–43%), passes 41%/42% | 31% | 13% | 17% | 48 s | 50% | 63% | 50% | 0% | 15% | 83% (60% answered) | 25% (52% answered) | 13% | 37% / 10% |
| qwen3vl_4b_mlx4 | **40%** (30%–57%), passes 40%/39% | 34% | 9% | 26% | 21 s | 33% | 70% | 52% | 3% | 19% | 80% (42% answered) | 19% (46% answered) | 7% | 43% / 3% |
| smolvlm2_22b_mlx | **29%** (23%–36%), passes 29%/29% | 19% | 2% | 7% | 101 s | 15% | 60% | 50% | 0% | 28% | 83% (17% answered) | 10% (17% answered) | 2% | 20% / 0% |
| lfm25vl_16b_mlx4 | **28%** (0%–46%), passes 24%/32% | 25% | 2% | 11% | 39 s | 19% | 52% | 41% | 0% | 39% | 62% (29% answered) | 8% (22% answered) | 2% | 20% / 17% |
| ministral3_3b_mlx4 | **26%** (22%–32%), passes 27%/26% | 28% | 0% | 2% | 218 s | 0% | 52% | 53% | 6% | 33% | - (0% answered) | 0% (7% answered) | 0% | 3% / 0% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
