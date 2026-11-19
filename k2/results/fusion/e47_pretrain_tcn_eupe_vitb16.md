# E47 — TCN pretrained on the other recipes (eupe_vitb16)

Pretraining: 203 non-egg recordings (persons outside dev), 10 verb-family labels, 10 epochs. Fine-tuning and scratch: E46's settings.

| Train → test | TCN from scratch | TCN pretrained | difference |
|---|---|---|---|
| 16 → 22 | 32.6% (586 / 1797) | 35.5% (638 / 1797) | +2.9 |
| 22 → 16 | 43.3% (1065 / 2461) | 42.0% (1033 / 2461) | -1.3 |

Per-second argmax on K1-step seconds. Rule (EXPERIMENTS.md E47, fixed before): pretraining helps if pretrained ≥ scratch + 5 points in both directions.
