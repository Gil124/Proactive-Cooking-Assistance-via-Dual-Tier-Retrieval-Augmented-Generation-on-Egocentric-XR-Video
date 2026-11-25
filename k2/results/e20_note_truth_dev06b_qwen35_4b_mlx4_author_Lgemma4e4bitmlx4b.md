# E20 — are K2's notes true to the video? (dev06b, qwen35_4b_mlx4, author standard)

Judge `local:lmstudio-community/gemma-4-E4B-it-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 56 | 80% | 14% | 5% | 75% | 23% |
| During a gold step | 50 | 80% | 14% | 6% | 74% | 20% |
| Between gold steps | 6 | 83% | 17% | 0% | 83% | 50% |
| Judge: recipe activity | 42 | 79% | 17% | 5% | 76% | 0% |
| Judge: other kitchen activity | 13 | 85% | 8% | 8% | 69% | 100% |

**`now` questions** (pass 1 step judge): 35 with a sampled segment; scored 0 by the step judge: 19; of those, the note is **correct to the video** for 13 (68%), 5 of them during other kitchen activity.

