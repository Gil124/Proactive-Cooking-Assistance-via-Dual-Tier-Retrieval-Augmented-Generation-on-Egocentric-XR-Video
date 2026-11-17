# Calling schedules from dense notes (E27, no VLM calls, no API)

Notes: `dense01` (Qwen3.5 4B every second, ungated). Templates take each call of a real run and give it the dense note nearest in time. Metrics as E24: change delay (median s from a gold step start to a new memory entry), ≤ 5 s and chance, lift = difference, entries / min, quiet new = new entries per min inside long steps away from boundaries (jumpiness).

| Schedule | Merge < s | Calls | Delay | ≤ 5 s | Chance | Lift | Entries / min | Quiet new / min |
|---|---|---|---|---|---|---|---|---|
| gate_cap | 6s | 2759 | 3.5 s | 67% | 50% | +16% | 4.40 | 3.97 |
| gate_cap | 3s | 2759 | 0.7 s | 90% | 70% | +19% | 7.30 | 6.20 |
| gate_all | 6s | 6197 | 2.7 s | 66% | 49% | +17% | 4.47 | 4.18 |
| gate_all | 3s | 6197 | 0.7 s | 94% | 76% | +19% | 9.31 | 8.01 |
| clock_4s | 6s | 3501 | 3.1 s | 64% | 46% | +18% | 4.31 | 3.84 |
| clock_4s | 3s | 3501 | 0.4 s | 90% | 72% | +18% | 8.65 | 7.38 |
| clock_2s | 6s | 7024 | 3.2 s | 62% | 51% | +11% | 4.88 | 4.52 |
| clock_2s | 3s | 7024 | 1.0 s | 87% | 72% | +16% | 8.09 | 7.09 |
| every_1s | 6s | 14050 | 3.3 s | 59% | 41% | +18% | 4.17 | 3.75 |
| every_1s | 3s | 14050 | 0.6 s | 93% | 73% | +21% | 9.32 | 8.06 |

Sanity, `gate_cap` vs the real `dev06b` (6 s rule as stored): real delay 3.4 s, lift +16%, 4.45 entries / min; median time gap to the substituted note 0.23 s; the substituted Action line is word for word the real one in 39% of 2759 calls.
