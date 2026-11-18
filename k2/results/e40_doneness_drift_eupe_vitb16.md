# E40 — doneness as drift since the pour (eupe_vitb16)

13 dev videos with a pour and a later cook step. Window 600 s, reference first 5 s, median 9 s, done = first time drift ≥ 90% of its window max.

| | median abs error (s) | mean abs error (s) |
|---|---|---|
| drift | 63 | 68 |
| baseline (pour + mean cook duration, leave one out) | 52 | 48 |

Spearman ρ(estimate, true cook end − pour) = 0.07 (p = 0.82). Rule (≤ 0.75 × baseline error and ρ ≥ 0.5): **not met**.

| video | cook step | true end − pour (s) | drift estimate (s) | baseline (s) | drift at true end / max |
|---|---|---|---|---|---|
| 16_3 | mixing-Keep mixing with a spatula for 3  | 235 | 95 | 114 | 0.31 |
| 16_40 | mixing-Keep mixing with a spatula for 3  | 176 | 33 | 119 | 0.47 |
| 22_2 | stir-stir gently with a wooden spoon so  | 152 | 44 | 121 | 0.86 |
| 22_31 | stir-stir gently with a wooden spoon so  | 104 | 104 | 125 | 1.00 |
| 22_37 | stir-stir gently with a wooden spoon so  | 130 | 29 | 123 | 0.75 |
| 16_17 | mixing-Keep mixing with a spatula for 3  | 163 | 186 | 120 | 0.29 |
| 16_10 | mixing-Keep mixing with a spatula for 3  | 76 | 123 | 128 | 0.58 |
| 16_44 | mixing-Keep mixing with a spatula for 3  | 173 | 41 | 119 | 0.61 |
| 22_13 | stir-stir gently with a wooden spoon so  | 95 | 106 | 126 | 0.66 |
| 22_21 | stir-stir gently with a wooden spoon so  | 76 | 91 | 128 | 0.46 |
| 22_26 | stir-stir gently with a wooden spoon so  | 124 | 34 | 124 | 0.43 |
| 22_30 | stir-stir gently with a wooden spoon so  | 31 | 36 | 131 | 0.79 |
| 22_41 | stir-stir gently with a wooden spoon so  | 71 | 8 | 128 | 0.59 |
