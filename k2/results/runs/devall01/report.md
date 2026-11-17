# K2 run devall01

Dataset: captaincook4d, 14 videos, 4.0 fps, gated: True, first all s.
Device: mps (macOS-26.6.2-arm64-arm-64bit-Mach-O), torch 2.14.1.

> **Development run.** Latency is not reportable: only CUDA runs on the RTX 5090 are (Notes/12, Q3).

## Gate (Q2)

| Frames dropped | Onset recall ±0.5 s | ±1 s | ±2 s | Longest gap |
|---|---|---|---|---|
| 5.1% | 100.0% | 100.0% | 100.0% | 2.2 s |

## K2 on its own (no K1)

Boundaries: starts of K2 segments (action, food or scene track). Recall: share of gold step starts with a K2 boundary within the tolerance. Precision: share of K2 boundaries with a gold step start within it. Chance: the model's own boundaries shifted at random within each video (200 shifts), same count and spacing. Recall alone rewards making many boundaries; compare F1 with its chance level.

| Model | Tracks | Boundaries / min | Recall ±2 s | ±5 s | ±10 s | Precision ±5 s | F1 ±5 s | Chance F1 ±5 s | Recall ±5 s chance |
|---|---|---|---|---|---|---|---|---|---|
| colour_floor | - | 0.0 | 0.0% | 0.0% | 0.0% | - | 0.00 | 0.00 | 0.0% |
| clip_l14 | scene | 2.3 | 28.8% | 52.1% | 75.8% | 21.3% | 0.30 | 0.22 | 37.3% |
| siglip2_so400m | scene | 2.0 | 24.2% | 46.6% | 67.6% | 21.6% | 0.30 | 0.21 | 33.7% |
| dinov2_l14 | scene | 2.1 | 10.0% | 27.9% | 54.3% | 12.2% | 0.17 | 0.21 | 34.4% |
| qwen3vl_8b_or | action, food | 3.0 | 25.6% | 51.1% | 79.0% | 16.9% | 0.25 | 0.23 | 46.3% |
| qwen35_9b_or | action, food | 4.2 | 39.7% | 73.1% | 95.4% | 18.8% | 0.30 | 0.24 | 60.6% |
| gemma4_26b_or | action, food | 3.6 | 28.8% | 60.7% | 84.5% | 17.1% | 0.27 | 0.24 | 53.6% |
| gemma4_31b_or | action, food | 4.1 | 33.8% | 68.5% | 89.0% | 17.6% | 0.28 | 0.24 | 59.1% |
| qwen36_27b_or | action, food | 3.6 | 40.2% | 70.3% | 89.5% | 19.6% | 0.31 | 0.24 | 53.4% |
| gemini_flash_ceiling | action, food | 4.1 | 29.2% | 72.1% | 94.5% | 18.9% | 0.30 | 0.24 | 59.1% |
| gemini_pro_ceiling | action, food | 4.0 | 33.3% | 68.5% | 91.3% | 18.3% | 0.29 | 0.24 | 58.8% |
| gemma4_e4b_mlx4 | action, food | 4.6 | 34.7% | 69.9% | 91.3% | 15.8% | 0.26 | 0.24 | 63.1% |
| gemma4_e2b_mlx4 | action, food | 4.8 | 38.8% | 71.2% | 95.0% | 17.8% | 0.29 | 0.24 | 66.2% |
| qwen35_4b_mlx4 | action, food | 4.3 | 38.8% | 74.4% | 92.2% | 18.8% | 0.30 | 0.24 | 61.2% |
| qwen35_2b_mlx4 | action, food | 4.5 | 39.3% | 75.3% | 92.7% | 18.0% | 0.29 | 0.24 | 63.0% |
| molmo2_8b_mlx4 | action, food | 3.7 | 30.1% | 60.7% | 83.1% | 16.6% | 0.26 | 0.23 | 54.0% |

## Step recognition: K2 + Fusion alignment (frame level, against CaptainCook4D steps mapped to K1)

Latency is where the model ran (column "Ran on"); none of it is K2 latency unless the run is on the 5090.

| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| colour_floor | mps | - | - | - | 4 | 54126 | 1 | 1 |
| clip_l14 | mps | 47934 | 0.227 | 0.433 | 4 | 54126 | 141 | 249 |
| siglip2_so400m | mps | 47934 | 0.185 | 0.154 | 4 | 54126 | 240 | 241 |
| dinov2_l14 | mps | - | - | - | 4 | 54126 | 86 | 100 |
| qwen3vl_8b_or | OpenRouter (Parasail) | 47934 | 0.277 | 0.521 | 0.25 | 3501 | 1211 | 3247 |
| qwen35_9b_or | OpenRouter (Darkbloom, DeepInfra, Parasail, PrimeIntellect, SiliconFlow) | 47934 | 0.279 | 0.562 | 0.25 | 3501 | 475 | 824 |
| gemma4_26b_or | OpenRouter (CoreWeave, Darkbloom, DekaLLM, Google, Io Net, Makora, NextBit, Parasail, SiliconFlow, Venice) | 47934 | 0.262 | 0.497 | 0.25 | 3501 | 934 | 1939 |
| gemma4_31b_or | OpenRouter (Chutes, CoreWeave, Crusoe, DeepInfra, Friendli, Io Net, Novita, Parasail, SambaNova) | 47934 | 0.282 | 0.537 | 0.25 | 3501 | 3252 | 12670 |
| qwen36_27b_or | OpenRouter (Alibaba, Chutes, DeepInfra, Phala, Reka, SiliconFlow, Venice) | 47934 | 0.289 | 0.564 | 0.25 | 3501 | 969 | 1747 |
| gemini_flash_ceiling | OpenRouter (Google, Google AI Studio) | 47934 | 0.353 | 0.584 | 0.25 | 3501 | 3262 | 6752 |
| gemini_pro_ceiling | OpenRouter (Google, Google AI Studio) | 47934 | 0.341 | 0.577 | 0.25 | 3501 | 6594 | 9531 |
| gemma4_e4b_mlx4 | Mac (MLX) | 47934 | 0.177 | 0.472 | 0.25 | 3501 | 3812 | 5194 |
| gemma4_e2b_mlx4 | Mac (MLX) | 47934 | 0.151 | 0.473 | 0.25 | 3501 | 1019 | 1154 |
| qwen35_4b_mlx4 | Mac (MLX) | 47934 | 0.295 | 0.566 | 0.25 | 3501 | 1645 | 2585 |
| qwen35_2b_mlx4 | Mac (MLX) | 47934 | 0.256 | 0.516 | 0.25 | 3501 | 1016 | 2623 |
| molmo2_8b_mlx4 | Mac (MLX) | 47934 | 0.261 | 0.512 | 0.25 | 3501 | 5256 | 10936 |

## Egg state

Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` or `liquid`; during `cook` it should move towards `coagulating` / `solid`.

**colour_floor**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 0% | 14% | 8% | 78% | 0% |
| crack | 3% | 9% | 13% | 75% | 0% |
| eggs_into_pan | 0% | 8% | 16% | 77% | 0% |
| heat_fat | 0% | 9% | 17% | 74% | 0% |
| mix_eggs | 0% | 5% | 16% | 79% | 0% |
| other | 0% | 8% | 11% | 80% | 0% |
| plate | 0% | 7% | 15% | 78% | 0% |
| season | 0% | 11% | 11% | 78% | 0% |

**clip_l14**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 7% | 0% | 52% | 4% | 37% |
| crack | 24% | 0% | 13% | 1% | 62% |
| eggs_into_pan | 24% | 0% | 18% | 1% | 56% |
| heat_fat | 2% | 0% | 2% | 1% | 95% |
| mix_eggs | 39% | 0% | 13% | 0% | 48% |
| other | 4% | 0% | 5% | 1% | 90% |
| plate | 1% | 0% | 15% | 6% | 79% |
| season | 11% | 0% | 2% | 1% | 87% |

**siglip2_so400m**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 0% | 0% | 0% | 88% | 12% |
| crack | 1% | 1% | 0% | 84% | 14% |
| eggs_into_pan | 2% | 0% | 0% | 85% | 13% |
| heat_fat | 0% | 0% | 0% | 61% | 39% |
| mix_eggs | 16% | 0% | 0% | 63% | 21% |
| other | 0% | 1% | 0% | 38% | 61% |
| plate | 0% | 0% | 0% | 72% | 28% |
| season | 0% | 0% | 0% | 55% | 45% |

**dinov2_l14**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 0% | 0% | 0% | 0% | 100% |
| crack | 0% | 0% | 0% | 0% | 100% |
| eggs_into_pan | 0% | 0% | 0% | 0% | 100% |
| heat_fat | 0% | 0% | 0% | 0% | 100% |
| mix_eggs | 0% | 0% | 0% | 0% | 100% |
| other | 0% | 0% | 0% | 0% | 100% |
| plate | 0% | 0% | 0% | 0% | 100% |
| season | 0% | 0% | 0% | 0% | 100% |

**qwen3vl_8b_or**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 8% | 12% | 27% | 27% | 26% |
| crack | 0% | 0% | 0% | 0% | 100% |
| eggs_into_pan | 3% | 0% | 7% | 7% | 83% |
| heat_fat | 0% | 0% | 0% | 0% | 100% |
| mix_eggs | 22% | 2% | 0% | 0% | 76% |
| other | 3% | 0% | 0% | 1% | 96% |
| plate | 0% | 11% | 13% | 17% | 59% |
| season | 0% | 0% | 0% | 0% | 100% |

**qwen35_9b_or**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 15% | 0% | 48% | 0% | 37% |
| crack | 5% | 0% | 0% | 0% | 95% |
| eggs_into_pan | 23% | 0% | 4% | 0% | 73% |
| heat_fat | 11% | 0% | 1% | 0% | 87% |
| mix_eggs | 49% | 0% | 3% | 0% | 49% |
| other | 8% | 0% | 1% | 0% | 91% |
| plate | 9% | 0% | 28% | 2% | 62% |
| season | 13% | 0% | 3% | 0% | 84% |

**gemma4_26b_or**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 6% | 0% | 24% | 0% | 70% |
| crack | 3% | 0% | 0% | 0% | 97% |
| eggs_into_pan | 20% | 0% | 0% | 0% | 80% |
| heat_fat | 10% | 0% | 0% | 0% | 90% |
| mix_eggs | 61% | 0% | 0% | 0% | 39% |
| other | 7% | 0% | 0% | 0% | 92% |
| plate | 0% | 0% | 24% | 0% | 76% |
| season | 13% | 0% | 0% | 0% | 87% |

**gemma4_31b_or**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 9% | 1% | 29% | 1% | 60% |
| crack | 7% | 0% | 0% | 0% | 93% |
| eggs_into_pan | 30% | 0% | 0% | 0% | 70% |
| heat_fat | 21% | 0% | 0% | 0% | 79% |
| mix_eggs | 59% | 0% | 0% | 0% | 41% |
| other | 18% | 0% | 0% | 0% | 82% |
| plate | 12% | 0% | 14% | 0% | 74% |
| season | 21% | 0% | 0% | 0% | 79% |

**qwen36_27b_or**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 19% | 0% | 50% | 6% | 25% |
| crack | 3% | 0% | 0% | 0% | 97% |
| eggs_into_pan | 49% | 0% | 4% | 0% | 47% |
| heat_fat | 11% | 1% | 0% | 0% | 88% |
| mix_eggs | 63% | 0% | 0% | 0% | 37% |
| other | 6% | 0% | 1% | 0% | 93% |
| plate | 0% | 0% | 38% | 2% | 60% |
| season | 10% | 0% | 0% | 0% | 90% |

**gemini_flash_ceiling**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 15% | 3% | 50% | 0% | 31% |
| crack | 14% | 0% | 0% | 0% | 86% |
| eggs_into_pan | 57% | 0% | 0% | 0% | 43% |
| heat_fat | 24% | 0% | 0% | 0% | 76% |
| mix_eggs | 68% | 0% | 0% | 0% | 32% |
| other | 23% | 0% | 1% | 0% | 76% |
| plate | 3% | 0% | 31% | 0% | 66% |
| season | 30% | 0% | 0% | 0% | 70% |

**gemini_pro_ceiling**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 10% | 0% | 72% | 3% | 15% |
| crack | 9% | 0% | 0% | 0% | 91% |
| eggs_into_pan | 49% | 0% | 5% | 0% | 46% |
| heat_fat | 21% | 0% | 0% | 0% | 79% |
| mix_eggs | 77% | 0% | 0% | 0% | 23% |
| other | 20% | 0% | 3% | 0% | 76% |
| plate | 0% | 0% | 50% | 0% | 50% |
| season | 24% | 0% | 0% | 0% | 76% |

**gemma4_e4b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 43% | 2% | 8% | 1% | 47% |
| crack | 21% | 0% | 1% | 0% | 78% |
| eggs_into_pan | 51% | 0% | 0% | 0% | 49% |
| heat_fat | 37% | 0% | 1% | 0% | 62% |
| mix_eggs | 58% | 0% | 2% | 0% | 40% |
| other | 20% | 0% | 1% | 0% | 79% |
| plate | 37% | 0% | 2% | 0% | 60% |
| season | 14% | 0% | 4% | 0% | 82% |

**gemma4_e2b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 6% | 0% | 1% | 0% | 93% |
| crack | 26% | 0% | 6% | 0% | 69% |
| eggs_into_pan | 30% | 0% | 5% | 0% | 66% |
| heat_fat | 19% | 0% | 3% | 0% | 78% |
| mix_eggs | 58% | 0% | 0% | 0% | 42% |
| other | 11% | 0% | 1% | 0% | 89% |
| plate | 20% | 0% | 0% | 0% | 80% |
| season | 16% | 0% | 0% | 0% | 84% |

**qwen35_4b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 19% | 0% | 50% | 0% | 31% |
| crack | 11% | 0% | 0% | 0% | 89% |
| eggs_into_pan | 33% | 0% | 0% | 0% | 67% |
| heat_fat | 15% | 0% | 0% | 0% | 85% |
| mix_eggs | 60% | 0% | 0% | 0% | 40% |
| other | 14% | 0% | 2% | 0% | 84% |
| plate | 6% | 0% | 37% | 0% | 57% |
| season | 13% | 0% | 0% | 0% | 87% |

**qwen35_2b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 17% | 2% | 32% | 10% | 39% |
| crack | 48% | 0% | 3% | 0% | 49% |
| eggs_into_pan | 34% | 2% | 0% | 0% | 64% |
| heat_fat | 20% | 0% | 3% | 0% | 77% |
| mix_eggs | 58% | 0% | 0% | 2% | 40% |
| other | 15% | 0% | 1% | 0% | 84% |
| plate | 12% | 0% | 23% | 6% | 59% |
| season | 22% | 0% | 2% | 0% | 76% |

**molmo2_8b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 22% | 0% | 29% | 2% | 47% |
| crack | 0% | 0% | 0% | 0% | 100% |
| eggs_into_pan | 23% | 4% | 3% | 0% | 70% |
| heat_fat | 2% | 0% | 0% | 0% | 98% |
| mix_eggs | 28% | 0% | 6% | 0% | 66% |
| other | 5% | 0% | 1% | 0% | 93% |
| plate | 12% | 0% | 10% | 0% | 79% |
| season | 3% | 0% | 0% | 0% | 97% |

