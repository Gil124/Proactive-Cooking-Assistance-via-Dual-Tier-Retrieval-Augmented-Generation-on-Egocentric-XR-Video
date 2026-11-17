# E20 — are K2's notes true to the video? (dev21c_cl2, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 267 | 78% | 1% | 21% | 64% | 31% |
| During a gold step | 235 | 79% | 1% | 20% | 62% | 28% |
| Between gold steps | 32 | 69% | 3% | 28% | 75% | 55% |
| Judge: recipe activity | 177 | 82% | 1% | 18% | 66% | 0% |
| Judge: other kitchen activity | 80 | 66% | 2% | 31% | 54% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

