# The author's step onsets vs K2 v4, E125 and the annotation

`data/author/onset_annotation.json` (2026-11-24): 44 clips labelled, 0 marked absent, 3 excluded by the author's notes (camera does not show the action). Error = start time − the author's onset. Objective against the author's labels (one annotator, AUTHOR_REVIEW.md §10's definition).

## Part A: clips picked from the E125 review (seen before): 16 clips (16 with the step in the live log)

| Start time | n | median \|error\| s | median signed s | ≤ 1 s | ≤ 2 s | ≤ 3 s | ≤ 5 s | ≤ 10 s | ≤ 20 s | early > 2 s / late > 2 s |
|---|---|---|---|---|---|---|---|---|---|---|
| K2 v4 (log's first segment, else reader) | 16 | 3.2 | +1.8 | 4 / 16 | 5 / 16 | 7 / 16 | 10 / 16 | 12 / 16 | 16 / 16 | 3 / 8 |
| E125 (onset look, else reader) | 16 | 5.0 | -4.5 | 5 / 16 | 5 / 16 | 5 / 16 | 8 / 16 | 14 / 16 | 15 / 16 | 9 / 2 |
| dataset annotation | 16 | 3.6 | -3.6 | 1 / 16 | 3 / 16 | 6 / 16 | 11 / 16 | 14 / 16 | 15 / 16 | 13 / 0 |

## Part B: unfiltered sample (up to 2 per video, seed 0): 25 clips (20 with the step in the live log)

| Start time | n | median \|error\| s | median signed s | ≤ 1 s | ≤ 2 s | ≤ 3 s | ≤ 5 s | ≤ 10 s | ≤ 20 s | early > 2 s / late > 2 s |
|---|---|---|---|---|---|---|---|---|---|---|
| K2 v4 (log's first segment, else reader) | 23 (+2 no time) | 85.5 | -46.7 | 2 / 25 | 3 / 25 | 3 / 25 | 4 / 25 | 7 / 25 | 7 / 25 | 19 / 1 |
| E125 (onset look, else reader) | 23 (+2 no time) | 85.5 | -46.7 | 2 / 25 | 3 / 25 | 3 / 25 | 4 / 25 | 7 / 25 | 7 / 25 | 19 / 1 |
| dataset annotation | 25 | 9.1 | -8.9 | 2 / 25 | 3 / 25 | 3 / 25 | 6 / 25 | 14 / 25 | 17 / 25 | 21 / 1 |

## All: 41 clips (36 with the step in the live log)

| Start time | n | median \|error\| s | median signed s | ≤ 1 s | ≤ 2 s | ≤ 3 s | ≤ 5 s | ≤ 10 s | ≤ 20 s | early > 2 s / late > 2 s |
|---|---|---|---|---|---|---|---|---|---|---|
| K2 v4 (log's first segment, else reader) | 39 (+2 no time) | 11.5 | -4.4 | 6 / 41 | 8 / 41 | 10 / 41 | 14 / 41 | 19 / 41 | 23 / 41 | 22 / 9 |
| E125 (onset look, else reader) | 39 (+2 no time) | 8.6 | -6.9 | 7 / 41 | 8 / 41 | 8 / 41 | 12 / 41 | 21 / 41 | 22 / 41 | 28 / 3 |
| dataset annotation | 41 | 6.7 | -6.6 | 3 / 41 | 6 / 41 | 9 / 41 | 17 / 41 | 28 / 41 | 32 / 41 | 34 / 1 |

## Part B, steps in the live log only: 20 clips (where K2 v4 and E125 use the log, not the reader)

| Start time | n | median \|error\| s | median signed s | ≤ 1 s | ≤ 2 s | ≤ 3 s | ≤ 5 s | ≤ 10 s | ≤ 20 s | early > 2 s / late > 2 s |
|---|---|---|---|---|---|---|---|---|---|---|
| K2 v4 (log's first segment, else reader) | 20 | 66.1 | -66.1 | 2 / 20 | 3 / 20 | 3 / 20 | 4 / 20 | 6 / 20 | 6 / 20 | 17 / 0 |
| E125 (onset look, else reader) | 20 | 66.1 | -66.1 | 2 / 20 | 3 / 20 | 3 / 20 | 4 / 20 | 6 / 20 | 6 / 20 | 17 / 0 |
| dataset annotation | 20 | 9.2 | -9.1 | 1 / 20 | 2 / 20 | 2 / 20 | 4 / 20 | 11 / 20 | 13 / 20 | 17 / 1 |

Per clip (s): author, K2 v4, E125, annotation.

| clip | part | author | K2 v4 | E125 | annotation | note |
|---|---|---|---|---|---|---|
| 16_3/when/5 | A | 2025.3 | 2026.0 | 2020.0 | 2022.1 |  |
| 22_2/when/7 | A | 862.8 | 865.0 | 862.0 | 860.5 |  |
| 22_31/when/6 | A | 634.2 | 642.0 | 630.0 | 632.8 |  |
| 16_17/when/5 | A | 1471.2 | 1472.0 | 1466.0 | 1466.2 |  |
| 16_17/when/6 | A | 1485.3 | 1492.0 | 1486.0 | 1485.0 |  |
| 16_10/when/0 | A | 156.9 | 156.0 | 150.0 | 146.4 |  |
| 16_44/when/1 | A | 102.5 | 114.0 | 102.0 | 93.2 |  |
| 22_13/when/1 | A | 254.4 | 257.0 | 254.0 | 250.4 |  |
| 22_21/when/7 | A | 694.0 | 697.0 | 694.0 | 691.8 |  |
| 22_26/when/0 | A | 99.7 | 100.0 | 94.0 | 96.2 |  |
| 22_26/when/1 | A | 112.1 | 108.0 | 105.0 | 104.1 |  |
| 22_41/when/6 | A | 438.9 | 454.0 | 442.0 | 437.9 |  |
| 16_3/when/0 | A | 57.6 | 40.0 | 31.0 | 6.2 |  |
| 16_44/when/7 | A | 908.8 | 926.0 | 923.0 | 906.4 |  |
| 22_21/when/0 | A | 14.4 | 11.0 | 8.0 | 4.7 |  |
| 22_37/when/2 | A | 138.7 | 140.0 | 134.0 | 135.0 |  |
| 16_3/when/3 | B | 1822.9 | 1949.0 | 1949.0 | 1816.2 |  |
| 16_3/when/4 | B | 1845.1 | 1263.0 | 1257.0 | 1844.2 |  |
| 16_40/when/1 | B | 565.5 | 532.0 | 532.0 | 524.0 |  |
| 16_40/when/2 | B | 724.7 | 701.0 | 701.0 | 722.8 |  |
| 22_2/when/3 | B | 507.8 | 509.0 | 506.0 | 447.8 |  |
| 22_2/when/6 | B | 848.8 | 295.0 | 295.0 | 842.3 |  |
| 22_31/when/0 | B | 117.9 | 16.0 | 16.0 | 12.7 |  |
| 22_31/when/2 | B | 370.9 | 204.0 | 204.0 | 367.4 |  |
| 22_37/when/1 | B | 126.6 | 118.0 | 118.0 | 112.7 |  |
| 22_37/when/4 | B | 349.2 | – | – | 335.1 |  |
| 22_137/when/1 | B | 268.5 | 12.0 | 12.0 | 228.1 |  |
| 22_137/when/5 | B | 401.5 | 18.0 | 18.0 | 392.3 |  |
| 16_17/when/0 | B | 58.7 | 12.0 | 12.0 | 7.1 |  |
| 16_17/when/4 | B | 1317.8 | 1312.3 | 1312.0 | 1279.1 |  |
| 16_10/when/3 | B | 640.0 | 129.0 | 126.0 | 605.2 |  |
| 16_10/when/5 | B | 713.1 | 535.0 | 535.0 | 722.2 |  |
| 16_44/when/2 | B | 266.8 | 258.0 | 258.0 | 245.6 |  |
| 16_44/when/5 | B | 748.6 | 749.0 | 749.0 | 744.5 |  |
| 22_13/when/0 | B | 200.0 | 171.0 | 171.0 | 192.5 |  |
| 22_13/when/5 | B | 706.4 | 307.0 | 307.0 | 703.0 |  |
| 22_21/when/1 | B | 186.4 | 182.0 | 182.0 | 169.4 |  |
| 22_21/when/3 | B | 287.8 | 287.0 | 287.0 | 282.2 |  |
| 22_26/when/3 | B | 234.5 | 149.0 | 149.0 | 225.6 |  |
| 22_26/when/6 | B | 526.4 | 365.0 | 359.0 | 519.8 |  |
| 22_30/when/5 | B | 397.1 (excl.) | – | – | 389.0 | it happens but the camera does not catch it so I wouldnt count this one |
| 22_30/when/7 | B | 456.7 (excl.) | – | – | 453.0 | camera almost not catches it, I don't love this one , camera is pointing too upward |
| 22_41/when/3 | B | 405.9 (excl.) | 389.0 | 389.0 | 294.5 | this wasn't really beat the contents it was more like just shaking the bowl a bit with the hand |
| 22_41/when/4 | B | 323.4 | – | – | 323.0 |  |
