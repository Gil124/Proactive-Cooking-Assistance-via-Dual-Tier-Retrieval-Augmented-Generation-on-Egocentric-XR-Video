# E184 — an image embedding per thing: does appearance separate the registry's right and wrong links?

3 audited dev videos; 78 sightings the author marked *same*, 11 *different* (with an earlier sighting to compare against). Similarity = cosine to the mean embedding of the thing's earlier sightings. Objective against one annotator.

| Encoder | AUROC | median sim same / different | blocked at 95 % same kept | of them missed by the storage rule |
|---|---|---|---|---|
| dinov2_l14_hand (primary) | 0.87 | 0.75 / 0.38 | 3 of 11 | 2 of 4 |
| dinov2_l14 | 0.88 | 0.79 / 0.38 | 4 of 11 | 2 of 4 |
| siglip2_so400m | 0.91 | 0.95 / 0.83 | 6 of 11 | 2 of 4 |

Storage rule + appearance (primary): keeps 70 of 78 right links (storage rule alone 74), blocks 9 of 11 wrong links (storage rule alone 7).

Wrong links (author: different):

- 22_137 container-1 241s: storage rule blocked; dinov2_l14_hand 0.41, dinov2_l14 0.48, siglip2_so400m 0.83
- 22_137 container-1 270s: storage rule kept; dinov2_l14_hand 0.52, dinov2_l14 0.77, siglip2_so400m 0.94
- 22_137 container-1 366s: storage rule blocked; dinov2_l14_hand 0.38, dinov2_l14 0.43, siglip2_so400m 0.85
- 22_137 container-2 544s: storage rule kept; dinov2_l14_hand 0.09, dinov2_l14 0.10, siglip2_so400m 0.73
- 22_137 plate-3 664s: storage rule blocked; dinov2_l14_hand 0.26, dinov2_l14 0.26, siglip2_so400m 0.76
- 16_44 drawer-1 94s: storage rule blocked; dinov2_l14_hand 0.52, dinov2_l14 0.43, siglip2_so400m 0.89
- 16_44 bottle-1 258s: storage rule blocked; dinov2_l14_hand 0.33, dinov2_l14 0.36, siglip2_so400m 0.77
- 16_44 bottle-1 262s: storage rule kept; dinov2_l14_hand 0.71, dinov2_l14 0.69, siglip2_so400m 0.92
- 16_44 bag-2 513s: storage rule kept; dinov2_l14_hand 0.14, dinov2_l14 0.14, siglip2_so400m 0.75
- 16_44 drawer-2 541s: storage rule blocked; dinov2_l14_hand 0.33, dinov2_l14 0.38, siglip2_so400m 0.82
- 22_26 drawer-1 223s: storage rule blocked; dinov2_l14_hand 0.44, dinov2_l14 0.30, siglip2_so400m 0.85

Rule (EXPERIMENTS.md E184, fixed before): appearance matching is worth adding to the registry if, with the primary encoder, AUROC ≥ 0.75 (0.87) and at the threshold keeping 95 % of right links it blocks ≥ 2 wrong links the storage rule keeps (2): met.
