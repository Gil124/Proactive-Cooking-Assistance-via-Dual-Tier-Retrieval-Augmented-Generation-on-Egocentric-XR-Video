# E198 confirmation on P04 (18 videos): skip dense looks when the thumbnail change is small (objective)

## 25% of looks saved (target)

Looks kept: 72%. F1 at 3 s: skip 0.146, even dropping 0.141, all dense looks 0.157 (per-video mean).

- skip − even: +0.011 (-0.001 … +0.024), p = 0.125
- skip − all dense looks: -0.003 (-0.008 … +0.003)

| Coverage measure | skip | even |
|---|---|---|
| actions ≥ 2 s seen | 88.5 % | 88.9 % |
| actions seen early | 56.4 % | 50.4 % |
| steps seen | 89.5 % | 93.3 % |
| steps seen early | 70.9 % | 76.0 % |

## 50% of looks saved (target)

Looks kept: 48%. F1 at 3 s: skip 0.130, even dropping 0.123, all dense looks 0.157 (per-video mean).

- skip − even: +0.010 (+0.001 … +0.019), p = 0.043
- skip − all dense looks: -0.022 (-0.030 … -0.015)

| Coverage measure | skip | even |
|---|---|---|
| actions ≥ 2 s seen | 64.5 % | 75.1 % |
| actions seen early | 41.2 % | 36.8 % |
| steps seen | 70.9 % | 90.4 % |
| steps seen early | 52.1 % | 66.0 % |

Rule (EXPERIMENTS.md E198, fixed before): at 50 % saved, skip − even has an interval above 0: met.
