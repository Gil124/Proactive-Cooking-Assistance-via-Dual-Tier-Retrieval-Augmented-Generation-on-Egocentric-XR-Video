# E20 — are K2's notes true to the video? (dev37a_cl1, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 266 | 86% | 4% | 10% | 57% | 27% |
| During a gold step | 228 | 88% | 4% | 8% | 56% | 25% |
| Between gold steps | 38 | 76% | 3% | 21% | 61% | 41% |
| Judge: recipe activity | 188 | 90% | 2% | 7% | 58% | 0% |
| Judge: other kitchen activity | 69 | 77% | 4% | 19% | 52% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

