# E40 — doneness as drift since the pour (dinov2_l14)

13 dev videos with a pour and a later cook step. Window 600 s, reference first 5 s, median 9 s, done = first time drift ≥ 90% of its window max.

| | median abs error (s) | mean abs error (s) |
|---|---|---|
| drift | 29 | 58 |
| baseline (pour + mean cook duration, leave one out) | 52 | 48 |

Spearman ρ(estimate, true cook end − pour) = 0.23 (p = 0.45). Rule (≤ 0.75 × baseline error and ρ ≥ 0.5): **not met**.

| video | cook step | true end − pour (s) | drift estimate (s) | baseline (s) | drift at true end / max |
|---|---|---|---|---|---|
| 16_3 | mixing-Keep mixing with a spatula for 3  | 235 | 379 | 114 | 0.66 |
| 16_40 | mixing-Keep mixing with a spatula for 3  | 176 | 207 | 119 | 0.51 |
| 22_2 | stir-stir gently with a wooden spoon so  | 152 | 43 | 121 | 0.99 |
| 22_31 | stir-stir gently with a wooden spoon so  | 104 | 103 | 125 | 1.00 |
| 22_37 | stir-stir gently with a wooden spoon so  | 130 | 26 | 123 | 0.75 |
| 16_17 | mixing-Keep mixing with a spatula for 3  | 163 | 185 | 120 | 0.65 |
| 16_10 | mixing-Keep mixing with a spatula for 3  | 76 | 105 | 128 | 0.46 |
| 16_44 | mixing-Keep mixing with a spatula for 3  | 173 | 11 | 119 | 0.29 |
| 22_13 | stir-stir gently with a wooden spoon so  | 95 | 105 | 126 | 0.42 |
| 22_21 | stir-stir gently with a wooden spoon so  | 76 | 91 | 128 | 0.70 |
| 22_26 | stir-stir gently with a wooden spoon so  | 124 | 15 | 124 | 0.26 |
| 22_30 | stir-stir gently with a wooden spoon so  | 31 | 43 | 131 | 0.87 |
| 22_41 | stir-stir gently with a wooden spoon so  | 71 | 80 | 128 | 0.74 |
