# E196: the 3 s minimum event length and denser looks (E185's 4B looks, 39 videos; objective)

| Schedule | minimum event | events / video | recall 3 s | precision 3 s | F1 3 s |
|---|---|---|---|---|---|
| clock 4 s | 3 s (K2 v3) | 143 | 0.116 | 0.197 | 0.146 |
| clock 4 s | none | 143 | 0.116 | 0.197 | 0.146 |
| every 2 s | 3 s (K2 v3) | 70 | 0.066 | 0.235 | 0.103 |
| every 2 s | none | 255 | 0.185 | 0.180 | 0.183 |
| gate | 3 s (K2 v3) | 119 | 0.096 | 0.195 | 0.129 |
| gate | none | 119 | 0.096 | 0.195 | 0.129 |

Per-video F1 at 3 s, paired differences (mean, 95 % interval, sign-flip p):
- every 2 s / none − every 2 s / 3 s: +0.094 (+0.078 … +0.111), p = 0.000
- every 2 s / none − clock 4 s / 3 s: +0.043 (+0.033 … +0.054), p = 0.000
- clock 4 s / none − clock 4 s / 3 s: -0.000 (-0.001 … -0.000), p = 0.000
- gate / none − clock 4 s / 3 s: -0.018 (-0.029 … -0.007), p = 0.004
