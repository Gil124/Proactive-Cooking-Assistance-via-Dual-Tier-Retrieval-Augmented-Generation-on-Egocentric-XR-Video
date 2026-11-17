# K2 run dev23

Dataset: captaincook4d, 3 videos, 4.0 fps, gated: True, first all s.
Device: mps (macOS-26.6.2-arm64-arm-64bit-Mach-O), torch 2.14.1.

> **Development run.** Latency is not reportable: only CUDA runs on the RTX 5090 are (Notes/12, Q3).

## Gate (Q2)

| Frames dropped | Onset recall ±0.5 s | ±1 s | ±2 s | Longest gap |
|---|---|---|---|---|
| 86.3% | 55.3% | 94.7% | 100.0% | 3.2 s |

## K2 on its own (no K1)

Boundaries: starts of K2 segments (action, food or scene track). Recall: share of gold step starts with a K2 boundary within the tolerance. Precision: share of K2 boundaries with a gold step start within it. Chance: the model's own boundaries shifted at random within each video (200 shifts), same count and spacing. Recall alone rewards making many boundaries; compare F1 with its chance level.

| Model | Tracks | Boundaries / min | Recall ±2 s | ±5 s | ±10 s | Precision ±5 s | F1 ±5 s | Chance F1 ±5 s | Recall ±5 s chance |
|---|---|---|---|---|---|---|---|---|---|
| qwen3vl_4b_mlx4 | action, food | 3.9 | 25.7% | 68.6% | 82.9% | 17.3% | 0.28 | 0.23 | 58.4% |
| qwen3vl_2b_mlx4 | action, food | 3.6 | 25.7% | 54.3% | 77.1% | 16.9% | 0.26 | 0.23 | 53.3% |
| lfm25vl_16b_mlx4 | food | 2.3 | 25.7% | 54.3% | 85.7% | 22.8% | 0.32 | 0.20 | 35.7% |
| minicpmv47_1b_mlx8 | action, food | 4.4 | 28.6% | 57.1% | 88.6% | 13.1% | 0.21 | 0.23 | 60.7% |
| smolvlm2_22b_mlx | action, food | 2.9 | 25.7% | 62.9% | 82.9% | 19.8% | 0.30 | 0.22 | 46.2% |
| ministral3_3b_mlx4 | action, food | 4.7 | 31.4% | 65.7% | 94.3% | 13.4% | 0.22 | 0.23 | 64.3% |

## Step recognition: K2 + Fusion alignment (frame level, against CaptainCook4D steps mapped to K1)

Latency is where the model ran (column "Ran on"); none of it is K2 latency unless the run is on the 5090.

| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| qwen3vl_4b_mlx4 | Mac (MLX) | 8083 | 0.262 | 0.572 | 0.25 | 469 | 1380 | 1694 |
| qwen3vl_2b_mlx4 | Mac (MLX) | 8083 | 0.197 | 0.528 | 0.25 | 469 | 651 | 1023 |
| lfm25vl_16b_mlx4 | Mac (MLX) | - | - | - | 0.25 | 469 | 593 | 637 |
| minicpmv47_1b_mlx8 | Mac (MLX) | 8083 | 0.162 | 0.534 | 0.25 | 469 | 930 | 1038 |
| smolvlm2_22b_mlx | Mac (MLX) | 4961 | 0.108 | 0.468 | 0.25 | 469 | 4119 | 4317 |
| ministral3_3b_mlx4 | Mac (MLX) | 8083 | 0.133 | 0.465 | 0.25 | 469 | 2798 | 2952 |

## Egg state

Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` or `liquid`; during `cook` it should move towards `coagulating` / `solid`.

**qwen3vl_4b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 15% | 0% | 55% | 4% | 26% |
| crack | 0% | 0% | 0% | 0% | 100% |
| eggs_into_pan | 30% | 0% | 0% | 0% | 70% |
| heat_fat | 15% | 0% | 0% | 0% | 85% |
| mix_eggs | 52% | 0% | 0% | 0% | 48% |
| other | 7% | 0% | 0% | 0% | 93% |
| plate | 0% | 0% | 36% | 0% | 64% |
| season | 0% | 0% | 0% | 0% | 100% |

**qwen3vl_2b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 11% | 0% | 6% | 0% | 83% |
| crack | 8% | 0% | 0% | 0% | 92% |
| eggs_into_pan | 70% | 0% | 0% | 0% | 30% |
| heat_fat | 0% | 0% | 0% | 0% | 100% |
| mix_eggs | 33% | 0% | 0% | 0% | 67% |
| other | 0% | 0% | 0% | 0% | 100% |
| plate | 0% | 0% | 0% | 0% | 100% |
| season | 0% | 0% | 0% | 0% | 100% |

**lfm25vl_16b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 5% | 0% | 56% | 0% | 39% |
| crack | 0% | 0% | 12% | 0% | 88% |
| eggs_into_pan | 81% | 0% | 0% | 0% | 19% |
| heat_fat | 28% | 0% | 14% | 0% | 58% |
| mix_eggs | 52% | 0% | 0% | 0% | 48% |
| other | 7% | 0% | 0% | 0% | 93% |
| plate | 0% | 0% | 64% | 0% | 36% |
| season | 28% | 0% | 0% | 0% | 72% |

**minicpmv47_1b_mlx8**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 53% | 0% | 20% | 0% | 27% |
| crack | 13% | 0% | 0% | 0% | 87% |
| eggs_into_pan | 40% | 0% | 0% | 0% | 60% |
| heat_fat | 1% | 0% | 0% | 0% | 99% |
| mix_eggs | 52% | 0% | 0% | 0% | 48% |
| other | 14% | 0% | 0% | 0% | 86% |
| plate | 20% | 0% | 0% | 0% | 80% |
| season | 0% | 0% | 0% | 0% | 100% |

**smolvlm2_22b_mlx**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 15% | 0% | 21% | 0% | 64% |
| crack | 27% | 0% | 0% | 0% | 73% |
| eggs_into_pan | 10% | 0% | 0% | 0% | 90% |
| heat_fat | 0% | 0% | 0% | 0% | 100% |
| mix_eggs | 52% | 0% | 0% | 0% | 48% |
| other | 11% | 1% | 0% | 0% | 88% |
| plate | 0% | 0% | 0% | 0% | 100% |
| season | 0% | 0% | 0% | 0% | 100% |

**ministral3_3b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 13% | 0% | 29% | 0% | 58% |
| crack | 0% | 0% | 0% | 0% | 100% |
| eggs_into_pan | 0% | 0% | 0% | 0% | 100% |
| heat_fat | 5% | 0% | 52% | 0% | 43% |
| mix_eggs | 52% | 0% | 0% | 0% | 48% |
| other | 10% | 2% | 9% | 0% | 79% |
| plate | 0% | 0% | 64% | 0% | 36% |
| season | 12% | 0% | 0% | 0% | 88% |

