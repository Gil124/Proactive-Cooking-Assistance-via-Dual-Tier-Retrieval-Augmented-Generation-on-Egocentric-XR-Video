# F1 above chance (events shifted to random times), 39 dev videos

| Arm | F1 1 s | chance 1 s | above chance 1 s | F1 3 s | chance 3 s | above chance 3 s |
|---|---|---|---|---|---|---|
| K2 v3 (every 4 s, 3 s minimum) | 0.063 | 0.028 | 0.035 | 0.144 | 0.077 | 0.067 |
| E197 dense (2 s grid) | 0.091 | 0.032 | 0.058 | 0.183 | 0.086 | 0.097 |
| E197 dense, every other look | 0.061 | 0.023 | 0.038 | 0.146 | 0.065 | 0.081 |
| E199 live | 0.090 | 0.034 | 0.056 | 0.183 | 0.093 | 0.090 |
| E202 live + hand transitions | 0.246 | 0.188 | 0.058 | 0.511 | 0.417 | 0.095 |
| E202 live + take / put at every look (spam) | 0.241 | 0.209 | 0.032 | 0.515 | 0.478 | 0.037 |

Per-video differences of F1 above chance (mean, 95 % interval):
- τ 1 s: E197 dense (2 s grid) − K2 v3 (every 4 s, 3 s minimum): +0.023 (+0.012 … +0.034)
- τ 3 s: E197 dense (2 s grid) − K2 v3 (every 4 s, 3 s minimum): +0.030 (+0.020 … +0.040)
- τ 1 s: E199 live − K2 v3 (every 4 s, 3 s minimum): +0.020 (+0.011 … +0.030)
- τ 3 s: E199 live − K2 v3 (every 4 s, 3 s minimum): +0.022 (+0.012 … +0.033)
- τ 1 s: E197 dense, every other look − K2 v3 (every 4 s, 3 s minimum): +0.003 (-0.005 … +0.011)
- τ 3 s: E197 dense, every other look − K2 v3 (every 4 s, 3 s minimum): +0.014 (+0.003 … +0.025)
- τ 1 s: E202 live + hand transitions − E199 live: +0.002 (-0.008 … +0.013)
- τ 3 s: E202 live + hand transitions − E199 live: +0.005 (-0.010 … +0.020)
- τ 1 s: E202 live + take / put at every look (spam) − E199 live: -0.024 (-0.032 … -0.016)
- τ 3 s: E202 live + take / put at every look (spam) − E199 live: -0.053 (-0.060 … -0.046)
