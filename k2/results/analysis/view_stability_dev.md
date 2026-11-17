# View stability on dev (14 videos, 4 fps)

Consecutive-frame SSIM (higher = steadier view).

- All frames: median 0.50
- Around gold step starts (n=231): 2–6 s before 0.44, at the start ±1 s 0.32, 2–6 s after 0.38

| During step | Median SSIM | Frames with SSIM ≥ 0.8 | Frames |
|---|---|---|---|
| mix_eggs | 0.64 | 23% | 1759 |
| cook | 0.60 | 15% | 5372 |
| other | 0.52 | 15% | 31093 |
| eggs_into_pan | 0.47 | 9% | 1006 |
| plate | 0.45 | 8% | 1156 |
| season | 0.42 | 15% | 2773 |
| heat_fat | 0.41 | 13% | 3700 |
| crack | 0.35 | 5% | 2217 |
