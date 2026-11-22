# E101 — live observer's running context: its own registry vs the dense run's (replayed at live's note times)

14 videos (618 questions); 9B reader, one question per call, `when` with "never unknown". `now` is judged by the 9B (model-judged); the rest is objective.

| Memory | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| e101_ctx | 42.1% | 31.4% | 13.5% | 65.2% | 51.4% | 48.9% |
| e94_raw | 42.3% | 24.5% | 15.3% | 67.9% | 55.0% | 48.9% |
| e70_trig_step | 44.3% | 32.0% | 21.6% | 67.0% | 52.9% | 47.9% |

| A − B | measure | difference | 95 % interval (videos resampled) | excludes 0 |
|---|---|---|---|---|
| e101_ctx − e94_raw | understanding | -0.2 | -3.1 … +2.3 | no |
| e101_ctx − e94_raw | now | +6.8 | -2.1 … +15.1 | no |
| e101_ctx − e70_trig_step | understanding | -2.2 | -4.1 … -0.4 | yes |
| e101_ctx − e70_trig_step | now | -0.6 | -7.5 … +6.1 | no |

Rule (EXPERIMENTS.md E101, fixed before): (i) the running context explains live's `now` loss if ctx − raw on `now` ≥ +4 points with the interval excluding 0: not met (+6.8, -2.1 … +15.1); (ii) it explains the understanding gap if ctx − raw on understanding > 0 with the interval excluding 0: not met (-0.2, -3.1 … +2.3).
