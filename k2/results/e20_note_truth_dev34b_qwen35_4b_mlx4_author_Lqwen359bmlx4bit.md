# E20 — are K2's notes true to the video? (dev34b, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 269 | 86% | 2% | 12% | 77% | 26% |
| During a gold step | 238 | 88% | 2% | 10% | 78% | 22% |
| Between gold steps | 31 | 71% | 0% | 29% | 68% | 55% |
| Judge: recipe activity | 192 | 90% | 1% | 9% | 84% | 0% |
| Judge: other kitchen activity | 66 | 76% | 2% | 23% | 58% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

