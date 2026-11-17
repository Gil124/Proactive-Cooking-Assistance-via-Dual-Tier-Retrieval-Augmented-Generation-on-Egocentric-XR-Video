# E20 — are K2's notes true to the video? (dev21c, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 267 | 74% | 1% | 25% | 66% | 34% |
| During a gold step | 235 | 75% | 1% | 24% | 64% | 31% |
| Between gold steps | 32 | 69% | 3% | 28% | 75% | 57% |
| Judge: recipe activity | 161 | 77% | 1% | 22% | 68% | 0% |
| Judge: other kitchen activity | 83 | 63% | 2% | 35% | 53% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

