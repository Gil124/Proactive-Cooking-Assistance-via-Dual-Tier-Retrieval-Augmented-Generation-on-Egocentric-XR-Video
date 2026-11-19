#!/bin/zsh
# Week queue 9 (2026-11-19): E49 anchored DINOv2 features (one GPU job), then FU9 head runs. Log: results/queue_week9.log
cd "$(dirname "$0")/.."
echo "== E49 extract $(date)" >> results/queue_week9.log
uv run python scripts/e49_anchored.py > data/runs/e49_extract.log 2>&1
tail -3 data/runs/e49_extract.log >> results/queue_week9.log
for E in dinov2_l14 dinov2_l14_cls_anc dinov2_l14_anc; do
  uv run python scripts/fusion/fu9_soft.py $E > data/runs/e49_fu9_$E.log 2>&1
  grep -E "^\| 1.0 \| DAG lag 32 s \| [0-9.]+%" results/fusion/fu9_soft_$E.md | sed "s/^/$E /" >> results/queue_week9.log
done
echo "== queue_week9 done $(date)" >> results/queue_week9.log
