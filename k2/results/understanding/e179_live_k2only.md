# E179 — K2 alone, live (observer every 4 s, no tracker, no encoders)

14 dev videos; the author's 33 onsets with a verb in the observer's list. Objective against one annotator.

## L1: an ACTION entry of the step's verb class within τ of the onset

| Memory | 1 s | 2 s | 3 s | 5 s | 10 s | 5 s, written ≤ 10 s after the onset |
|---|---|---|---|---|---|---|
| K2 alone, live (E179) | 8 / 33 | 10 / 33 | 11 / 33 | 12 / 33 | 19 / 33 | 12 / 33 |
| K2 + tracker on one GPU, live (E178) | 2 / 33 | 7 / 33 | 10 / 33 | 15 / 33 | 20 / 33 | 0 / 33 |
| simulation (dev38_clean) | 6 / 33 | 9 / 33 | 13 / 33 | 17 / 33 | 22 / 33 | – |

## Note delay (written − observed), per video

| Video | K2 alone, live (E179) median / p95 / max | K2 + tracker on one GPU, live (E178) median / p95 / max |
|---|---|---|
| 22_30 | 3.2 / 3.7 / 3.8 s | 94.9 / 176.2 / 184.5 s |
| 22_41 | 3.6 / 3.8 / 3.9 s | 72.7 / 134.6 / 141.7 s |
| 22_37 | 3.6 / 3.8 / 3.9 s | 90.4 / 165.3 / 172.3 s |
| 22_26 | 3.5 / 3.7 / 4.3 s | 95.6 / 175.7 / 184.1 s |
| 22_31 | 3.5 / 3.8 / 4.3 s | 110.2 / 205.2 / 216.2 s |
| 22_21 | 3.5 / 3.7 / 3.9 s | 125.4 / 231.0 / 243.0 s |
| 22_137 | 3.5 / 3.8 / 3.9 s | 112.6 / 216.8 / 228.4 s |
| 22_13 | 3.5 / 3.8 / 3.9 s | 134.2 / 252.7 / 266.7 s |
| 22_2 | 3.5 / 3.7 / 3.9 s | 161.3 / 297.8 / 311.7 s |
| 16_44 | 3.5 / 3.8 / 3.9 s | 180.3 / 335.6 / 353.3 s |
| 16_10 | 3.5 / 3.7 / 3.9 s | 182.4 / 337.9 / 355.4 s |
| 16_40 | 3.5 / 3.8 / 4.8 s | 277.3 / 522.1 / 549.5 s |
| 16_17 | 3.5 / 3.7 / 4.0 s | 295.0 / 553.8 / 583.2 s |
| 16_3 | 3.5 / 3.8 / 4.0 s | 452.7 / 855.0 / 898.5 s |

Rule (EXPERIMENTS.md E179, fixed before): K2 alone keeps up live if (i) its note delay p95 is ≤ 8 s on every video (worst 3.8 s: yes) and (ii) its L1 hits at 5 s are ≥ E178's − 3 (12 vs 15: yes): met.
