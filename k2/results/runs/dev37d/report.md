# K2 run dev37d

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
| qwen35_4b_mlx4 | action, food, items | 6.4 | 54.3% | 85.4% | 93.2% | 18.6% | 0.31 | 0.25 | 71.6% |

## Step recognition: K2 + Fusion alignment (frame level, against CaptainCook4D steps mapped to K1)

Latency is where the model ran (column "Ran on"); none of it is K2 latency unless the run is on the 5090.

| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | Mac (MLX) | 47934 | 0.236 | 0.522 | 0.25 | 2759 | 2625 | 2820 |

## Egg state

Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` or `liquid`; during `cook` it should move towards `coagulating` / `solid`.

**qwen35_4b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 35% | 2% | 29% | 1% | 33% |
| crack | 24% | 0% | 0% | 0% | 76% |
| eggs_into_pan | 55% | 0% | 4% | 0% | 41% |
| heat_fat | 17% | 0% | 0% | 0% | 83% |
| mix_eggs | 59% | 0% | 0% | 0% | 41% |
| other | 11% | 0% | 2% | 0% | 88% |
| plate | 10% | 0% | 42% | 0% | 48% |
| season | 19% | 0% | 0% | 0% | 81% |

