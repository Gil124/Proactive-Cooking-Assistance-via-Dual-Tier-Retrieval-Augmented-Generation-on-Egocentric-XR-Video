# E20 — are K2's notes true to the video? (dev26, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 268 | 76% | 6% | 19% | 71% | 23% |
| During a gold step | 234 | 78% | 5% | 17% | 72% | 20% |
| Between gold steps | 34 | 62% | 9% | 29% | 65% | 45% |
| Judge: recipe activity | 187 | 78% | 4% | 18% | 78% | 0% |
| Judge: other kitchen activity | 57 | 58% | 12% | 30% | 44% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 92; of those, the note is **correct to the video** for 69 (75%), 17 of them during other kitchen activity.

