# E192 sweep on P03 (20 videos): which rule picks the right moments? (look times only, no model)

Observer busy 2 s per look. No heartbeat, no maximum gap. Each cell: the rule's value read at that rate minus evenly spaced looks at the same rate, in points (− = worse than even spacing; blank = the rule never reaches that rate).

## actions ≥ 2 s seen

| Rule | form | busy | 10/min | 15/min | 20/min |
|---|---|---|---|---|---|
| evenly spaced (value) | – | – | 66.3 % | 81.4 % | 93.1 % |
| ssim drop | quantile | drop | -23.0 | -16.0 | -10.6 |
| ssim drop | quantile | defer | -24.1 | -18.5 | -12.9 |
| ssim drop | controller | drop | -21.5 | -16.1 | -11.7 |
| ssim drop | controller | defer | -22.9 | -17.6 | -12.8 |
| ssim drop | threshold | drop | -24.0 | -17.2 | -10.3 |
| ssim drop | threshold | defer | -23.1 | -19.1 | -11.9 |
| embedding change | quantile | drop | -26.7 | -20.3 | -11.9 |
| embedding change | quantile | defer | -29.2 | -22.3 | -15.9 |
| embedding change | controller | drop | -24.6 | -19.3 | -13.3 |
| embedding change | controller | defer | -26.8 | -22.1 | -16.3 |
| embedding change | threshold | drop | -27.8 | -21.8 | -12.7 |
| embedding change | threshold | defer | -29.9 | -24.6 | -16.4 |
| prediction error | quantile | drop | -28.1 | -22.3 | -14.7 |
| prediction error | quantile | defer | -29.4 | -23.5 | -14.8 |
| prediction error | controller | drop | -25.9 | -21.0 | -15.5 |
| prediction error | controller | defer | -27.5 | -22.3 | -16.1 |
| prediction error | threshold | drop | -29.8 | -24.5 | -15.0 |
| prediction error | threshold | defer | -30.6 | -24.9 | -16.2 |
| depth peak (StreamRAG) | quantile | drop | -23.2 | -15.7 | -8.6 |
| depth peak (StreamRAG) | quantile | defer | -25.1 | -18.9 | -12.4 |
| depth peak (StreamRAG) | controller | drop | -21.9 | -14.0 | -10.3 |
| depth peak (StreamRAG) | controller | defer | -22.8 | -18.6 | -11.9 |
| depth peak (StreamRAG) | threshold | drop | -24.1 | -15.9 | -8.7 |
| depth peak (StreamRAG) | threshold | defer | -25.7 | -20.4 | -12.0 |
| motion onset | quantile | drop | -15.4 | -7.5 | -4.9 |
| motion onset | quantile | defer | -20.4 | -15.6 | -10.5 |
| motion onset | controller | drop | -14.5 | -7.9 | -5.9 |
| motion onset | controller | defer | -20.7 | -14.1 | -11.2 |
| motion onset | threshold | drop | -15.9 | -8.1 | -4.1 |
| motion onset | threshold | defer | -20.5 | -16.4 | -11.2 |
| motion stop | quantile | drop | -9.0 | -4.7 | -3.1 |
| motion stop | quantile | defer | -14.7 | -9.6 | -6.6 |
| motion stop | controller | drop | -9.8 | -4.2 | -4.6 |
| motion stop | controller | defer | -14.0 | -8.4 | -6.9 |
| motion stop | threshold | drop | -8.5 | -4.2 | -2.6 |
| motion stop | threshold | defer | -14.5 | -9.9 | -6.5 |
| novelty vs last look | quantile | drop | -25.9 | -21.4 | -13.6 |
| novelty vs last look | quantile | defer | -26.5 | -21.3 | -14.5 |
| novelty vs last look | controller | drop | -23.6 | -19.3 | -13.6 |
| novelty vs last look | controller | defer | -24.0 | -20.5 | -14.2 |
| novelty vs last look | threshold | drop |  | -22.5 | -13.0 |
| novelty vs last look | threshold | defer |  | -22.9 | -13.4 |
| novelty vs segment mean | quantile | drop | -28.4 | -23.1 | -15.1 |
| novelty vs segment mean | quantile | defer | -29.3 | -24.1 | -16.4 |
| novelty vs segment mean | controller | drop | -26.5 | -21.4 | -16.0 |
| novelty vs segment mean | controller | defer | -27.5 | -23.9 | -16.1 |
| novelty vs segment mean | threshold | drop | -29.3 | -25.4 | -15.3 |
| novelty vs segment mean | threshold | defer | -31.8 | -25.6 | -16.1 |
| random | threshold | drop | -8.2 | -5.1 | -5.3 |
| random | threshold | defer | -11.2 | -11.3 | -9.3 |

## actions seen early

| Rule | form | busy | 10/min | 15/min | 20/min |
|---|---|---|---|---|---|
| evenly spaced (value) | – | – | 23.4 % | 35.2 % | 46.4 % |
| ssim drop | quantile | drop | +1.5 | +1.0 | +0.2 |
| ssim drop | quantile | defer | +3.0 | +3.6 | +1.7 |
| ssim drop | controller | drop | +0.7 | +0.2 | -1.4 |
| ssim drop | controller | defer | +2.6 | +2.3 | +1.1 |
| ssim drop | threshold | drop | +1.6 | +2.1 | +0.8 |
| ssim drop | threshold | defer | +3.2 | +3.8 | +3.1 |
| embedding change | quantile | drop | +0.9 | +0.2 | -0.8 |
| embedding change | quantile | defer | +1.6 | +2.5 | +2.0 |
| embedding change | controller | drop | +0.7 | +0.1 | -1.6 |
| embedding change | controller | defer | +1.7 | +1.8 | +1.0 |
| embedding change | threshold | drop | +1.3 | +0.1 | -0.2 |
| embedding change | threshold | defer | +1.5 | +2.7 | +2.6 |
| prediction error | quantile | drop | +0.4 | +0.1 | -0.9 |
| prediction error | quantile | defer | +1.5 | +3.0 | +2.3 |
| prediction error | controller | drop | +0.5 | -0.5 | -1.8 |
| prediction error | controller | defer | +1.5 | +2.5 | +0.7 |
| prediction error | threshold | drop | +0.5 | +0.2 | +0.9 |
| prediction error | threshold | defer | +1.7 | +3.4 | +2.5 |
| depth peak (StreamRAG) | quantile | drop | +1.4 | +1.3 | +0.2 |
| depth peak (StreamRAG) | quantile | defer | +1.8 | +2.5 | +1.7 |
| depth peak (StreamRAG) | controller | drop | +1.0 | +1.1 | -0.3 |
| depth peak (StreamRAG) | controller | defer | +1.7 | +1.9 | +0.6 |
| depth peak (StreamRAG) | threshold | drop | +1.9 | +2.3 | +1.2 |
| depth peak (StreamRAG) | threshold | defer | +2.0 | +3.4 | +2.9 |
| motion onset | quantile | drop | +0.5 | -1.1 | -3.1 |
| motion onset | quantile | defer | +1.5 | +2.0 | +0.4 |
| motion onset | controller | drop | +0.1 | -2.1 | -3.9 |
| motion onset | controller | defer | +1.1 | +1.0 | -0.4 |
| motion onset | threshold | drop | +0.5 | -0.3 | -2.4 |
| motion onset | threshold | defer | +2.0 | +2.2 | +0.9 |
| motion stop | quantile | drop | +8.4 | +7.6 | +4.0 |
| motion stop | quantile | defer | +6.1 | +6.0 | +4.5 |
| motion stop | controller | drop | +8.8 | +7.1 | +2.6 |
| motion stop | controller | defer | +5.9 | +6.5 | +3.6 |
| motion stop | threshold | drop | +8.8 | +8.3 | +4.5 |
| motion stop | threshold | defer | +6.3 | +6.2 | +4.8 |
| novelty vs last look | quantile | drop | +1.7 | +1.9 | +1.4 |
| novelty vs last look | quantile | defer | +1.4 | +2.3 | +1.7 |
| novelty vs last look | controller | drop | +1.7 | +1.7 | +0.2 |
| novelty vs last look | controller | defer | +2.1 | +1.7 | +0.4 |
| novelty vs last look | threshold | drop |  | +3.1 | +2.9 |
| novelty vs last look | threshold | defer |  | +3.6 | +3.5 |
| novelty vs segment mean | quantile | drop | +0.5 | +1.0 | +0.3 |
| novelty vs segment mean | quantile | defer | +1.4 | +2.4 | +1.8 |
| novelty vs segment mean | controller | drop | +0.3 | +0.2 | -1.3 |
| novelty vs segment mean | controller | defer | +1.3 | +1.6 | +1.2 |
| novelty vs segment mean | threshold | drop | +0.6 | +0.9 | +2.3 |
| novelty vs segment mean | threshold | defer | +0.8 | +2.8 | +3.2 |
| random | threshold | drop | -1.2 | -1.2 | -1.6 |
| random | threshold | defer | -1.6 | -3.4 | -4.2 |

## steps seen

| Rule | form | busy | 10/min | 15/min | 20/min |
|---|---|---|---|---|---|
| evenly spaced (value) | – | – | 90.0 % | 95.2 % | 97.2 % |
| ssim drop | quantile | drop | -36.6 | -23.6 | -12.0 |
| ssim drop | quantile | defer | -45.6 | -33.3 | -18.1 |
| ssim drop | controller | drop | -30.6 | -18.6 | -8.4 |
| ssim drop | controller | defer | -39.0 | -26.9 | -14.3 |
| ssim drop | threshold | drop | -42.8 | -22.1 | -10.0 |
| ssim drop | threshold | defer | -49.8 | -37.2 | -15.9 |
| embedding change | quantile | drop | -30.4 | -15.5 | -10.5 |
| embedding change | quantile | defer | -40.0 | -24.7 | -14.3 |
| embedding change | controller | drop | -27.0 | -13.6 | -7.6 |
| embedding change | controller | defer | -38.2 | -22.5 | -12.7 |
| embedding change | threshold | drop | -36.3 | -19.2 | -9.4 |
| embedding change | threshold | defer | -45.4 | -30.5 | -15.3 |
| prediction error | quantile | drop | -33.3 | -19.4 | -11.6 |
| prediction error | quantile | defer | -43.4 | -24.7 | -14.3 |
| prediction error | controller | drop | -28.1 | -17.0 | -9.0 |
| prediction error | controller | defer | -40.5 | -21.5 | -12.6 |
| prediction error | threshold | drop | -39.1 | -24.0 | -11.3 |
| prediction error | threshold | defer | -50.8 | -29.5 | -14.1 |
| depth peak (StreamRAG) | quantile | drop | -27.4 | -19.1 | -11.7 |
| depth peak (StreamRAG) | quantile | defer | -34.8 | -18.9 | -13.7 |
| depth peak (StreamRAG) | controller | drop | -25.6 | -16.7 | -8.3 |
| depth peak (StreamRAG) | controller | defer | -33.7 | -18.7 | -13.5 |
| depth peak (StreamRAG) | threshold | drop | -37.9 | -18.6 | -12.0 |
| depth peak (StreamRAG) | threshold | defer | -39.5 | -26.0 | -12.7 |
| motion onset | quantile | drop | -13.3 | -9.5 | -2.3 |
| motion onset | quantile | defer | -21.2 | -15.5 | -9.3 |
| motion onset | controller | drop | -10.3 | -5.2 | -1.3 |
| motion onset | controller | defer | -18.0 | -11.9 | -7.9 |
| motion onset | threshold | drop | -12.6 | -8.6 | -2.8 |
| motion onset | threshold | defer | -19.3 | -15.3 | -8.6 |
| motion stop | quantile | drop | -31.9 | -21.6 | -12.8 |
| motion stop | quantile | defer | -28.6 | -20.2 | -13.7 |
| motion stop | controller | drop | -27.5 | -18.2 | -8.1 |
| motion stop | controller | defer | -25.7 | -17.9 | -12.5 |
| motion stop | threshold | drop | -32.5 | -18.8 | -10.8 |
| motion stop | threshold | defer | -28.6 | -19.7 | -12.1 |
| novelty vs last look | quantile | drop | -32.9 | -20.4 | -7.4 |
| novelty vs last look | quantile | defer | -33.0 | -20.7 | -10.6 |
| novelty vs last look | controller | drop | -31.5 | -18.7 | -7.6 |
| novelty vs last look | controller | defer | -31.2 | -19.9 | -8.6 |
| novelty vs last look | threshold | drop |  | -26.4 | -10.1 |
| novelty vs last look | threshold | defer |  | -28.5 | -12.1 |
| novelty vs segment mean | quantile | drop | -35.0 | -19.5 | -11.2 |
| novelty vs segment mean | quantile | defer | -41.5 | -23.3 | -12.3 |
| novelty vs segment mean | controller | drop | -32.8 | -18.9 | -9.6 |
| novelty vs segment mean | controller | defer | -41.2 | -21.8 | -12.3 |
| novelty vs segment mean | threshold | drop | -43.9 | -26.3 | -11.0 |
| novelty vs segment mean | threshold | defer | -51.3 | -30.8 | -14.2 |
| random | threshold | drop | -5.3 | -3.6 | -0.4 |
| random | threshold | defer | -8.1 | -6.8 | -4.2 |

## steps seen early

| Rule | form | busy | 10/min | 15/min | 20/min |
|---|---|---|---|---|---|
| evenly spaced (value) | – | – | 47.4 % | 76.5 % | 97.2 % |
| ssim drop | quantile | drop | -27.5 | -37.3 | -41.1 |
| ssim drop | quantile | defer | -23.2 | -34.4 | -37.2 |
| ssim drop | controller | drop | -25.4 | -32.9 | -36.6 |
| ssim drop | controller | defer | -21.4 | -30.9 | -33.6 |
| ssim drop | threshold | drop | -30.1 | -43.4 | -44.6 |
| ssim drop | threshold | defer | -25.6 | -38.6 | -39.7 |
| embedding change | quantile | drop | -21.3 | -29.1 | -32.2 |
| embedding change | quantile | defer | -18.4 | -27.3 | -30.3 |
| embedding change | controller | drop | -23.9 | -27.3 | -29.7 |
| embedding change | controller | defer | -18.4 | -30.1 | -29.5 |
| embedding change | threshold | drop | -25.5 | -34.3 | -37.5 |
| embedding change | threshold | defer | -22.6 | -32.7 | -31.7 |
| prediction error | quantile | drop | -20.2 | -31.3 | -31.4 |
| prediction error | quantile | defer | -19.1 | -25.0 | -26.5 |
| prediction error | controller | drop | -18.9 | -26.6 | -28.3 |
| prediction error | controller | defer | -17.1 | -23.2 | -26.4 |
| prediction error | threshold | drop | -26.3 | -39.5 | -37.2 |
| prediction error | threshold | defer | -26.8 | -31.6 | -29.4 |
| depth peak (StreamRAG) | quantile | drop | -14.7 | -28.5 | -29.0 |
| depth peak (StreamRAG) | quantile | defer | -8.1 | -15.6 | -24.2 |
| depth peak (StreamRAG) | controller | drop | -18.4 | -26.7 | -26.2 |
| depth peak (StreamRAG) | controller | defer | -8.9 | -17.4 | -26.1 |
| depth peak (StreamRAG) | threshold | drop | -22.6 | -32.3 | -32.6 |
| depth peak (StreamRAG) | threshold | defer | -13.8 | -21.1 | -25.6 |
| motion onset | quantile | drop | -18.4 | -34.2 | -32.7 |
| motion onset | quantile | defer | -20.3 | -31.7 | -39.0 |
| motion onset | controller | drop | -15.5 | -31.9 | -26.9 |
| motion onset | controller | defer | -21.7 | -31.8 | -39.0 |
| motion onset | threshold | drop | -19.7 | -35.6 | -33.8 |
| motion onset | threshold | defer | -19.1 | -34.4 | -39.0 |
| motion stop | quantile | drop | -9.6 | -17.3 | -20.9 |
| motion stop | quantile | defer | +7.4 | -6.7 | -16.7 |
| motion stop | controller | drop | -5.1 | -12.5 | -17.5 |
| motion stop | controller | defer | +8.8 | -5.4 | -15.6 |
| motion stop | threshold | drop | -10.4 | -16.5 | -19.6 |
| motion stop | threshold | defer | +7.7 | -5.8 | -14.3 |
| novelty vs last look | quantile | drop | -10.7 | -19.8 | -23.2 |
| novelty vs last look | quantile | defer | -12.0 | -19.2 | -21.9 |
| novelty vs last look | controller | drop | -12.0 | -19.4 | -20.7 |
| novelty vs last look | controller | defer | -10.4 | -22.8 | -21.2 |
| novelty vs last look | threshold | drop |  | -29.1 | -24.7 |
| novelty vs last look | threshold | defer |  | -30.5 | -27.3 |
| novelty vs segment mean | quantile | drop | -21.1 | -30.8 | -30.4 |
| novelty vs segment mean | quantile | defer | -22.3 | -27.9 | -25.1 |
| novelty vs segment mean | controller | drop | -20.5 | -28.5 | -26.6 |
| novelty vs segment mean | controller | defer | -21.5 | -26.7 | -26.3 |
| novelty vs segment mean | threshold | drop | -27.7 | -40.1 | -36.3 |
| novelty vs segment mean | threshold | defer | -29.7 | -36.7 | -32.1 |
| random | threshold | drop | -3.7 | -11.4 | -13.8 |
| random | threshold | defer | -6.6 | -17.9 | -21.2 |

