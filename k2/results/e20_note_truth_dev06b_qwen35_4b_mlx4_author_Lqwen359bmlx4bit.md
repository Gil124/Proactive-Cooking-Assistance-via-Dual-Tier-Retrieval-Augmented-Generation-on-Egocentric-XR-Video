# E20 — are K2's notes true to the video? (dev06b, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 262 | 76% | 5% | 19% | 66% | 21% |
| During a gold step | 222 | 79% | 5% | 15% | 69% | 15% |
| Between gold steps | 40 | 57% | 2% | 40% | 52% | 55% |
| Judge: recipe activity | 182 | 79% | 5% | 16% | 66% | 0% |
| Judge: other kitchen activity | 50 | 58% | 2% | 40% | 52% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 79; of those, the note is **correct to the video** for 57 (72%), 10 of them during other kitchen activity.

