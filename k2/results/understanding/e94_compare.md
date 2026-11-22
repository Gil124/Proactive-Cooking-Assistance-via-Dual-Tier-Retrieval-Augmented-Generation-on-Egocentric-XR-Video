# E94 — live observer's frame: raw latest frame vs the settle gate's frame (replayed at live's note times)

14 videos (618 questions); 9B reader, one question per call, `when` with "never unknown". `now` is judged by the 9B (model-judged); the rest is objective.

| Memory | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| e94_gate | 42.6% | 27.6% | 16.2% | 67.9% | 53.6% | 47.9% |
| e94_raw | 42.3% | 24.5% | 15.3% | 67.9% | 55.0% | 48.9% |
| e93_live | 42.3% | 24.5% | 15.3% | 67.9% | 55.0% | 48.9% |
| e70_trig_step | 44.3% | 32.0% | 21.6% | 67.0% | 52.9% | 47.9% |

| A − B | measure | difference | 95 % interval (videos resampled) | excludes 0 |
|---|---|---|---|---|
| e94_gate − e94_raw | understanding | +0.3 | -2.3 … +3.1 | no |
| e94_gate − e94_raw | now | +3.1 | -4.0 … +10.1 | no |
| e94_raw − e93_live | understanding | +0.0 | +0.0 … +0.0 | no |
| e94_raw − e93_live | now | +0.0 | +0.0 … +0.0 | no |
| e94_gate − e70_trig_step | understanding | -1.6 | -3.7 … +0.4 | no |
| e94_gate − e70_trig_step | now | -4.3 | -14.3 … +3.3 | no |

Rule (EXPERIMENTS.md E94, fixed before): (i) the frame explains live's `now` loss if gate − raw on `now` ≥ +4 points with the interval excluding 0: not met (+3.1, -4.0 … +10.1); (ii) adopt the gate's frame in the prototype if gate − raw on understanding > 0 with the interval excluding 0: not met (+0.3, -2.3 … +3.1). Control: raw − e93_live (the replay reproduces live if near 0).
