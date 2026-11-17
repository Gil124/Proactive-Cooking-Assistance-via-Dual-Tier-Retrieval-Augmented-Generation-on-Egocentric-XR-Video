# E20 — are K2's notes true to the video? (dev33_k60, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 267 | 76% | 2% | 22% | 59% | 31% |
| During a gold step | 237 | 76% | 2% | 22% | 59% | 28% |
| Between gold steps | 30 | 70% | 3% | 27% | 63% | 52% |
| Judge: recipe activity | 171 | 79% | 2% | 19% | 60% | 0% |
| Judge: other kitchen activity | 76 | 63% | 1% | 36% | 50% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

