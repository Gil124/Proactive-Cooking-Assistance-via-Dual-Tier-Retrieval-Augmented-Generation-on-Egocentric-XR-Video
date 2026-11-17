# K2 run dev06b

Dataset: captaincook4d, 14 videos, 4.0 fps, gated: True, first all s.
Device: mps (macOS-26.6.2-arm64-arm-64bit-Mach-O), torch 2.14.1.

> **Development run.** Latency is not reportable: only CUDA runs on the RTX 5090 are (Notes/12, Q3).

## Gate (Q2)

| Frames dropped | Onset recall ±0.5 s | ±1 s | ±2 s | Longest gap |
|---|---|---|---|---|
| 86.7% | 51.9% | 91.0% | 100.0% | 3.2 s |

## K2 on its own (no K1)

Boundaries: starts of K2 segments (action, food or scene track). Recall: share of gold step starts with a K2 boundary within the tolerance. Precision: share of K2 boundaries with a gold step start within it. Chance: the model's own boundaries shifted at random within each video (200 shifts), same count and spacing. Recall alone rewards making many boundaries; compare F1 with its chance level.

| Model | Tracks | Boundaries / min | Recall ±2 s | ±5 s | ±10 s | Precision ±5 s | F1 ±5 s | Chance F1 ±5 s | Recall ±5 s chance |
|---|---|---|---|---|---|---|---|---|---|
| qwen35_2b_mlx4 | action, food | 4.6 | 39.3% | 68.0% | 92.7% | 15.8% | 0.26 | 0.24 | 64.4% |
| qwen35_4b_mlx4 | action, food | 4.5 | 38.4% | 72.1% | 92.7% | 17.6% | 0.28 | 0.24 | 63.8% |
| gemma4_e4b_mlx4 | action, food | 4.5 | 37.9% | 68.9% | 90.9% | 16.7% | 0.27 | 0.24 | 62.8% |

## Step recognition: K2 + Fusion alignment (frame level, against CaptainCook4D steps mapped to K1)

Latency is where the model ran (column "Ran on"); none of it is K2 latency unless the run is on the 5090.

| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| qwen35_2b_mlx4 | Mac (MLX) | 47934 | 0.242 | 0.497 | 0.25 | 2759 | 957 | 1135 |
| qwen35_4b_mlx4 | Mac (MLX) | 47934 | 0.272 | 0.556 | 0.25 | 2759 | 1629 | 1839 |
| gemma4_e4b_mlx4 | Mac (MLX) | 47934 | 0.190 | 0.476 | 0.25 | 2759 | 2009 | 2257 |

## Egg state

Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` or `liquid`; during `cook` it should move towards `coagulating` / `solid`.

**qwen35_2b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 19% | 0% | 29% | 11% | 41% |
| crack | 34% | 0% | 5% | 4% | 57% |
| eggs_into_pan | 23% | 0% | 2% | 0% | 75% |
| heat_fat | 20% | 0% | 2% | 0% | 78% |
| mix_eggs | 68% | 0% | 0% | 0% | 32% |
| other | 13% | 0% | 1% | 0% | 85% |
| plate | 9% | 0% | 41% | 0% | 50% |
| season | 24% | 0% | 2% | 0% | 73% |

**qwen35_4b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 18% | 0% | 44% | 0% | 39% |
| crack | 11% | 0% | 0% | 0% | 89% |
| eggs_into_pan | 37% | 0% | 0% | 0% | 63% |
| heat_fat | 17% | 0% | 0% | 0% | 83% |
| mix_eggs | 53% | 0% | 0% | 0% | 47% |
| other | 13% | 0% | 3% | 0% | 84% |
| plate | 3% | 0% | 50% | 0% | 47% |
| season | 9% | 0% | 0% | 0% | 91% |

**gemma4_e4b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 44% | 0% | 14% | 0% | 42% |
| crack | 23% | 0% | 3% | 0% | 74% |
| eggs_into_pan | 43% | 0% | 7% | 0% | 51% |
| heat_fat | 39% | 0% | 0% | 0% | 61% |
| mix_eggs | 46% | 0% | 0% | 0% | 54% |
| other | 20% | 0% | 1% | 0% | 79% |
| plate | 35% | 0% | 4% | 0% | 61% |
| season | 12% | 0% | 6% | 0% | 82% |

