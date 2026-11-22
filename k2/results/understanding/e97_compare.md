# E97 — live observer on the sharpest frame of the last 4 s vs the newest frame (replayed at live's note times)

14 videos (618 questions); 9B reader, one question per call. `now` is judged by the 9B (model-judged).

| Memory | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| e97_sharp | 42.6% | 30.1% | 14.4% | 67.9% | 51.4% | 48.9% |
| e94_raw | 42.3% | 24.5% | 15.3% | 67.9% | 55.0% | 48.9% |
| e94_gate | 42.6% | 27.6% | 16.2% | 67.9% | 53.6% | 47.9% |
| e70_trig_step | 44.3% | 32.0% | 21.6% | 67.0% | 52.9% | 47.9% |

| A − B | measure | difference | 95 % interval (videos resampled) | excludes 0 |
|---|---|---|---|---|
| e97_sharp − e94_raw | understanding | +0.2 | -2.6 … +3.4 | no |
| e97_sharp − e94_raw | now | +5.6 | -0.6 … +11.5 | no |
| e97_sharp − e94_gate | understanding | -0.1 | -2.6 … +2.6 | no |
| e97_sharp − e94_gate | now | +2.5 | -5.6 … +10.9 | no |

Rule (EXPERIMENTS.md E97, fixed before): (i) sharpness helps *now* if sharp − raw on `now` ≥ +4 points with the interval excluding 0: not met (+5.6, -0.6 … +11.5); (ii) adopt in the prototype if sharp − raw on understanding > 0 with the interval excluding 0: not met (+0.2, -2.6 … +3.4). Sharp − gate reported.
