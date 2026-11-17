# E20 — are K2's notes true to the video? (dev24g, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 266 | 78% | 4% | 18% | 71% | 30% |
| During a gold step | 238 | 79% | 4% | 17% | 70% | 29% |
| Between gold steps | 28 | 68% | 4% | 29% | 82% | 41% |
| Judge: recipe activity | 171 | 80% | 4% | 16% | 74% | 0% |
| Judge: other kitchen activity | 73 | 67% | 4% | 29% | 59% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 82; of those, the note is **correct to the video** for 66 (80%), 16 of them during other kitchen activity.

