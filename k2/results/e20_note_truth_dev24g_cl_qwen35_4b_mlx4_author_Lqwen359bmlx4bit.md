# E20 — are K2's notes true to the video? (dev24g_cl, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 266 | 80% | 3% | 17% | 70% | 28% |
| During a gold step | 238 | 82% | 3% | 16% | 68% | 26% |
| Between gold steps | 28 | 64% | 7% | 29% | 86% | 43% |
| Judge: recipe activity | 184 | 83% | 2% | 15% | 76% | 0% |
| Judge: other kitchen activity | 71 | 69% | 6% | 25% | 56% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

