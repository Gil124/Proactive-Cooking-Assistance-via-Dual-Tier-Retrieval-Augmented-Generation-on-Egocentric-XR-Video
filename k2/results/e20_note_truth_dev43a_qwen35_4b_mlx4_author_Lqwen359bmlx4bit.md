# E20 — are K2's notes true to the video? (dev43a, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 267 | 85% | 0% | 14% | 68% | 27% |
| During a gold step | 245 | 84% | 0% | 15% | 69% | 24% |
| Between gold steps | 22 | 95% | 0% | 5% | 55% | 64% |
| Judge: recipe activity | 187 | 86% | 0% | 14% | 76% | 0% |
| Judge: other kitchen activity | 71 | 85% | 1% | 14% | 45% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

