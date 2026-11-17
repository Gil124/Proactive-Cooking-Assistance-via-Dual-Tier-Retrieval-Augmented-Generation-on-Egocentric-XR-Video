# E20 — are K2's notes true to the video? (dev21c_cl, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 267 | 77% | 1% | 22% | 63% | 33% |
| During a gold step | 235 | 78% | 0% | 21% | 62% | 29% |
| Between gold steps | 32 | 69% | 3% | 28% | 75% | 61% |
| Judge: recipe activity | 172 | 82% | 0% | 18% | 65% | 0% |
| Judge: other kitchen activity | 85 | 65% | 2% | 33% | 56% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

