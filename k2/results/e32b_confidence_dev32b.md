# E32b — token confidence vs the local judge (dev32b, qwen35_4b_mlx4)

266 judged segments with confidence (of 266). AUROC: chance 0.5; > 0.5 = lower confidence on notes the judge calls wrong.

| Line | Signal | AUROC | Wrong | Right |
|---|---|---|---|---|
| action | lp_mean | 0.45 | 27 | 239 |
| action | lp_min | 0.47 | 27 | 239 |
| action | margin | 0.39 | 27 | 239 |
| food | lp_mean | 0.26 | 111 | 155 |
| food | lp_min | 0.26 | 111 | 155 |
| food | margin | 0.25 | 111 | 155 |

Filter on action lp_mean (drop the lowest q of notes):

| Dropped | Kept | Wrong among kept | Wrong among dropped |
|---|---|---|---|
| 0% | 266 | 10% | 0% |
| 10% | 240 | 10% | 15% |
| 20% | 213 | 10% | 9% |
| 30% | 187 | 11% | 8% |
