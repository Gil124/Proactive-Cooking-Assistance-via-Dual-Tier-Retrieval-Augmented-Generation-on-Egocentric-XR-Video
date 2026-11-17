# E20 — are K2's notes true to the video? (dev33_own, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 265 | 75% | 2% | 23% | 63% | 30% |
| During a gold step | 236 | 75% | 3% | 22% | 64% | 28% |
| Between gold steps | 29 | 72% | 0% | 28% | 62% | 50% |
| Judge: recipe activity | 167 | 79% | 2% | 19% | 64% | 0% |
| Judge: other kitchen activity | 73 | 60% | 1% | 38% | 53% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

