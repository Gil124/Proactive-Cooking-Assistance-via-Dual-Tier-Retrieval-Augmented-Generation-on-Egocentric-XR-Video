# AG01: Fusion's omission alerts replayed through simple intervention policies

CaptainCook4D dev, 14 videos. Objective truth (gold step starts, the dataset's task graph). A message is true if a step it names has no gold start before it; for the content-free reminder, 'true' = it falls in a critical moment's window. Moment window [m − 10, m + 60] s; mid-step = inside a gold step, ≥ 3 s from its edges.

## Wording 1

230 min; 23 critical moments.

| Policy | spoken | / 10 min | false / 10 min | precision | moments caught | median latency (s) | mid-step | median wait (s) | U (c = 1 / 2 / 4) |
|---|---|---|---|---|---|---|---|---|---|
| B1 every raw alert | 65 | 2.82 | 1.43 | 49% | 15 / 23 (65%) | +14 | 75% | nan | -1 / -34 / -100 |
| B2 every confirmed alert | 31 | 1.35 | 0.22 | 84% | 8 / 23 (35%) | +5 | 68% | nan | 21 / 16 / 6 |
| B3 reminder every 60 s | 225 | 9.77 | 8.77 | 10% | 23 / 23 (100%) | +33 | 80% | nan | -179 / -381 / -785 |
| B3 reminder every 120 s | 108 | 4.69 | 4.34 | 7% | 8 / 23 (35%) | +41 | 77% | nan | -92 / -192 / -392 |
| B3 reminder every 300 s | 38 | 1.65 | 1.35 | 18% | 7 / 23 (30%) | +25 | 74% | nan | -24 / -55 / -117 |
| A1 say once + 120 s refractory | 22 | 0.96 | 0.13 | 86% | 7 / 23 (30%) | +5 | 68% | 0 | 16 / 13 / 7 |
| A2 A1 + wait for a pause ≤ 15 s | 22 | 0.96 | 0.13 | 86% | 7 / 23 (30%) | +15 | 50% | 11 | 16 / 13 / 7 |

A1 − B2: false / 10 min -0.09 [-0.24, +0.00], true messages -7 [-14, -2]; A1 rule (false not higher, ≥ 90 % of B2's true): not met.
A2 − A1: mid-step share -18% [-41%, +10%], median wait 11 s, moments 7 vs 7; A2 rule (mid-step −10 points, wait ≤ 10 s, recall not lower): not met.

Bootstrap over videos (10,000, seed 0), 95 % percentile intervals.

## Wording 2

230 min; 23 critical moments.

| Policy | spoken | / 10 min | false / 10 min | precision | moments caught | median latency (s) | mid-step | median wait (s) | U (c = 1 / 2 / 4) |
|---|---|---|---|---|---|---|---|---|---|
| B1 every raw alert | 65 | 2.82 | 1.43 | 49% | 15 / 23 (65%) | +14 | 75% | nan | -1 / -34 / -100 |
| B2 every confirmed alert | 28 | 1.22 | 0.26 | 79% | 9 / 23 (39%) | +6 | 68% | nan | 16 / 10 / -2 |
| B3 reminder every 60 s | 225 | 9.77 | 8.77 | 10% | 23 / 23 (100%) | +33 | 80% | nan | -179 / -381 / -785 |
| B3 reminder every 120 s | 108 | 4.69 | 4.34 | 7% | 8 / 23 (35%) | +41 | 77% | nan | -92 / -192 / -392 |
| B3 reminder every 300 s | 38 | 1.65 | 1.35 | 18% | 7 / 23 (30%) | +25 | 74% | nan | -24 / -55 / -117 |
| A1 say once + 120 s refractory | 21 | 0.91 | 0.22 | 76% | 8 / 23 (35%) | +8 | 57% | 0 | 11 / 6 / -4 |
| A2 A1 + wait for a pause ≤ 15 s | 21 | 0.91 | 0.22 | 76% | 7 / 23 (30%) | +15 | 57% | 11 | 11 / 6 / -4 |

A1 − B2: false / 10 min -0.04 [-0.16, +0.00], true messages -6 [-13, -1]; A1 rule (false not higher, ≥ 90 % of B2's true): not met.
A2 − A1: mid-step share +0% [-25%, +27%], median wait 11 s, moments 7 vs 8; A2 rule (mid-step −10 points, wait ≤ 10 s, recall not lower): not met.

Bootstrap over videos (10,000, seed 0), 95 % percentile intervals.

## Wording 3

230 min; 23 critical moments.

| Policy | spoken | / 10 min | false / 10 min | precision | moments caught | median latency (s) | mid-step | median wait (s) | U (c = 1 / 2 / 4) |
|---|---|---|---|---|---|---|---|---|---|
| B1 every raw alert | 65 | 2.82 | 1.43 | 49% | 15 / 23 (65%) | +14 | 75% | nan | -1 / -34 / -100 |
| B2 every confirmed alert | 29 | 1.26 | 0.13 | 90% | 9 / 23 (39%) | +6 | 62% | nan | 23 / 20 / 14 |
| B3 reminder every 60 s | 225 | 9.77 | 8.77 | 10% | 23 / 23 (100%) | +33 | 80% | nan | -179 / -381 / -785 |
| B3 reminder every 120 s | 108 | 4.69 | 4.34 | 7% | 8 / 23 (35%) | +41 | 77% | nan | -92 / -192 / -392 |
| B3 reminder every 300 s | 38 | 1.65 | 1.35 | 18% | 7 / 23 (30%) | +25 | 74% | nan | -24 / -55 / -117 |
| A1 say once + 120 s refractory | 20 | 0.87 | 0.04 | 95% | 8 / 23 (35%) | +5 | 60% | 0 | 18 / 17 / 15 |
| A2 A1 + wait for a pause ≤ 15 s | 20 | 0.87 | 0.04 | 95% | 8 / 23 (35%) | +17 | 55% | 10 | 18 / 17 / 15 |

A1 − B2: false / 10 min -0.09 [-0.24, +0.00], true messages -7 [-14, -2]; A1 rule (false not higher, ≥ 90 % of B2's true): not met.
A2 − A1: mid-step share -5% [-36%, +31%], median wait 10 s, moments 8 vs 8; A2 rule (mid-step −10 points, wait ≤ 10 s, recall not lower): not met.

Bootstrap over videos (10,000, seed 0), 95 % percentile intervals.

## Verdicts (Notes/26 AG01, fixed before running)

- A1 over B2: met under 0 of 3 wordings: not adopted.
- A2 over A1: met under 0 of 3 wordings: not adopted.
