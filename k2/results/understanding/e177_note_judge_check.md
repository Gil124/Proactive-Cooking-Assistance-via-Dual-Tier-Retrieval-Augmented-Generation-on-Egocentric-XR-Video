# E177 — the note-truth judges against the author's 56 labels (author's standard)

56 ACTION segments of `dev06b` (3 videos) labelled by the author: correct 34, partly 18, wrong 4. Objective comparison with one annotator.

| Judge | judged | exact | true-or-partly vs wrong | weighted κ | judge correct / partly / wrong |
|---|---|---|---|---|---|
| 9B local (E20b / E31 judge) | 56 | 59% | 88% | 0.22 | 45 / 2 / 9 |
| Gemma 4 E4B local (other family; E177) | 56 | 64% | 95% | 0.29 | 45 / 8 / 3 |
| API judge 2026-11-12 (historical; reported only) | 56 | 48% | 86% | 0.26 | 24 / 20 / 12 |

Rule (EXPERIMENTS.md E177, fixed before): Gemma replaces the 9B as the note-truth judge if its weighted κ is at least the 9B's and ≥ 0.40: 0.29 vs 0.22: not met.
