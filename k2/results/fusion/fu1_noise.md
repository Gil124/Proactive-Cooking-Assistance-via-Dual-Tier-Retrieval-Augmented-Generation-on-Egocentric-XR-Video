# FU1 — K2 as a noisy sensor for Fusion (dev38_clean, qwen35_4b_mlx4)

Each VLM call's Action + Food lines → the K1 action classes they are compatible with (code, `scripts/fusion/fu1_noise.py`), compared with the gold step at that time. Dev split only.

| Calls during | n | support | contradict (other K1 class) | silent |
|---|---|---|---|---|
| K1 steps done right | 485 | 27% | 9% | 64% |
| `other` steps (K1 does not know them) | 887 | 0% | 5% | 95% |
| steps with an error annotation | 933 | 12% | 13% | 75% |
| between gold steps | 454 | 0% | 11% | 89% |

For `other` and between-step calls every K1 evidence is spurious (`contradict`; `support` is impossible since the gold class is not a K1 class).

**Persistence** (consecutive calls in the same gold step, spurious = contradict, or any K1 evidence in an `other` step): base rate 6%, P(spurious | previous spurious) **30%** over 1239 pairs. Run lengths (calls): 1: 126, 2: 24, 3: 18, 4: 6, 5+: 2

**Replay on the 5 clean dev videos** (16_3, 16_17, 16_10, 22_13, 22_21; 115 min; spurious share q0 = 5.3% of calls; 60 s cooldown for the rules):

| Rule | Spurious conflicts | per 10 min |
|---|---|---|
| raw (every such call) | 71 | 6.17 |
| 2 of 3 | 9 | 0.78 |
| 3 in a row | 5 | 0.43 |
| 3 of 4 | 5 | 0.43 |
| 4 of 5 | 3 | 0.26 |
| CUSUM h = 3.5 (q1 = 0.6) | 11 | 0.96 |
