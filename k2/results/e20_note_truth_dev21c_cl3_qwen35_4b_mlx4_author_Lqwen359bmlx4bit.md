# E20 — are K2's notes true to the video? (dev21c_cl3, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 267 | 76% | 1% | 23% | 64% | 33% |
| During a gold step | 235 | 77% | 1% | 23% | 62% | 29% |
| Between gold steps | 32 | 69% | 3% | 28% | 75% | 57% |
| Judge: recipe activity | 170 | 79% | 1% | 21% | 66% | 0% |
| Judge: other kitchen activity | 82 | 65% | 2% | 33% | 52% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

