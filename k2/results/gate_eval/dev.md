# Gate variants on dev (14 videos, 4 fps)

Key moments = CaptainCook4D step starts. *Event recall* counts only frames the gate forwarded because something happened (not heartbeat frames); *recall (all)* also counts heartbeat frames and is inflated by the heartbeat period.

| Gate | Dropped | Event recall ±1 s | ±2 s | ±3 s | Recall (all) ±2 s | Median delay | Missed (10 s) | Cook: frames/min | Cook: longest gap |
|---|---|---|---|---|---|---|---|---|---|
| PIC: SSIM + depth, 2 s heartbeat | 5% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0.0 s | 0% | 232 | 2.2 s |
| PIC: SSIM + depth | 5% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0.0 s | 0% | 232 | 8.5 s |
| depth score only | 94% | 40% | 70% | 80% | 85% | 91% | 97% | 85% | 0.7 s | 6% | 8 | 94.3 s |
| depth score, 2 s heartbeat | 85% | 40% | 70% | 80% | 85% | 91% | 97% | 100% | 0.7 s | 6% | 33 | 2.2 s |
| settle | 97% | 7% | 15% | 22% | 29% | 48% | 70% | 29% | 3.5 s | 17% | 10 | 29.0 s |
| settle, 3 s steady heartbeat | 93% | 3% | 8% | 13% | 17% | 26% | 48% | 74% | 4.8 s | 35% | 20 | 6.2 s |
| depth score + settle | 90% | 45% | 79% | 88% | 93% | 97% | 99% | 93% | 0.6 s | 0% | 18 | 26.3 s |
| depth score + settle, 3 s heartbeat | 87% | 45% | 79% | 88% | 93% | 97% | 99% | 100% | 0.6 s | 0% | 29 | 3.2 s |
| settle s>=0.45 n=1 nov<0.4 | 92% | 32% | 44% | 60% | 72% | 85% | 96% | 72% | 1.4 s | 3% | 19 | 27.2 s |
| settle s>=0.45 n=1 nov<0.6 | 91% | 33% | 45% | 61% | 72% | 86% | 96% | 72% | 1.3 s | 2% | 21 | 27.2 s |
| settle s>=0.45 n=2 nov<0.4 | 95% | 18% | 31% | 42% | 52% | 69% | 91% | 52% | 2.3 s | 6% | 14 | 27.5 s |
| settle s>=0.45 n=2 nov<0.6 | 94% | 19% | 33% | 43% | 52% | 69% | 91% | 52% | 2.2 s | 5% | 16 | 27.5 s |
| settle s>=0.55 n=1 nov<0.4 | 94% | 18% | 32% | 45% | 56% | 71% | 91% | 56% | 2.2 s | 5% | 15 | 27.7 s |
| settle s>=0.55 n=1 nov<0.6 | 94% | 18% | 32% | 45% | 56% | 71% | 91% | 56% | 2.2 s | 4% | 17 | 27.7 s |
| settle s>=0.55 n=2 nov<0.4 | 96% | 11% | 20% | 27% | 35% | 55% | 76% | 35% | 3.2 s | 13% | 11 | 28.0 s |
| settle s>=0.55 n=2 nov<0.6 | 96% | 11% | 21% | 28% | 36% | 55% | 77% | 36% | 3.3 s | 12% | 12 | 28.0 s |
