#!/bin/zsh
# Week plan: E41 hand-region crops (OWLv2 + DINOv2-L, MPS), then FU9's head on frame-only (exact counts), [frame, crop] and crop only.
cd "$(dirname "$0")/.."
echo "== E41 crops $(date)"
uv run python scripts/e41_hand_crops.py > data/runs/e41_crops.log 2>&1 || { echo "FAILED crops"; tail -5 data/runs/e41_crops.log; exit 1; }
grep " ms$" data/runs/e41_crops.log | tail -3
for E in dinov2_l14 dinov2_l14_fr_lowc dinov2_l14_fr_hand dinov2_l14_lowc dinov2_l14_hand; do
  uv run python scripts/fusion/fu9_soft.py $E > data/runs/e41_fu9_$E.log 2>&1 || echo "FAILED fu9 $E"
done
echo "== queue_week6 done $(date)"
