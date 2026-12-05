# FU18 check: real add windows cut vs random windows of the same length (after the rule; objective)

| Arm | detected, real add windows cut | detected, random windows cut (mean of 20) | real − random, per capture (95 % interval; sign-flip p) |
|---|---|---|---|
| K2 v3 (every 4 s) | 87 / 112 (78%) | 83.1 / 112 (74%) | +0.028 (+0.007 … +0.055; p 0.063) |
| live, one frame (E199) | 48 / 112 (43%) | 42.6 / 112 (38%) | +0.038 (-0.000 … +0.086; p 0.126) |
| live, two frames + definitions (E207) | 53 / 112 (47%) | 46.5 / 112 (42%) | +0.039 (+0.012 … +0.072; p 0.032) |

If real ≈ random, FU18 (a)'s 0.522 is what cutting any windows does, not evidence that the add moments are seen.
