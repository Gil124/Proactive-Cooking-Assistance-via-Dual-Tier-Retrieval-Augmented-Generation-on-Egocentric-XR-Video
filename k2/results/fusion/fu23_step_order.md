# FU23: recipe step order on K2's frozen HD-EPIC logs (dev captures; onsets objective)

19 captures, 107 timed steps; mean over captures of the share of steps dated within the tolerance. Annotated onsets follow the listed order: Kendall τ mean 0.98 (1 = always).

| Log | Prediction | ±10 s | ±30 s | ±60 s | median abs. error (s) |
|---|---|---|---|---|---|
| K2 v3 (every 4 s) | F0 (no order) | 1% | 11% | 18% | 255 |
| K2 v3 (every 4 s) | F1 (recipe order) | 1% | 10% | 21% | 160 |
| K2 v3 (every 4 s) | F1-shuffled (control) | 2% | 8% | 15% | 598 |
| K2 v3 (every 4 s) | order only (no perception) | 2% | 4% | 9% | 361 |
| live, one frame (E199) | F0 (no order) | 6% | 14% | 17% | 308 |
| live, one frame (E199) | F1 (recipe order) | 9% | 17% | 27% | 155 |
| live, one frame (E199) | F1-shuffled (control) | 4% | 9% | 15% | 578 |
| live, one frame (E199) | order only (no perception) | 2% | 4% | 9% | 362 |
| live, two frames + definitions (E207) | F0 (no order) | 3% | 9% | 19% | 241 |
| live, two frames + definitions (E207) | F1 (recipe order) | 4% | 9% | 17% | 213 |
| live, two frames + definitions (E207) | F1-shuffled (control) | 3% | 6% | 13% | 595 |
| live, two frames + definitions (E207) | order only (no perception) | 2% | 4% | 9% | 362 |

Per-capture differences at ±30 s (bootstrap 95 %; sign-flip p):
- (a) F1 − F0: -0.004 (-0.059 … +0.048; p 0.873)
- (b) F1 − F1-shuffled: +0.028 (-0.020 … +0.080; p 0.310)
- (c) F1 − order only: +0.049 (-0.034 … +0.135; p 0.303)
- E207 − K2 v3 under F1 (reported): -0.016 (-0.107 … +0.069; p 0.745)

Rule (EXPERIMENTS.md FU23, fixed before): (a), (b) and (c) intervals above 0 on E207's log: not met.
