#!/bin/zsh
# E144 (k2/EXPERIMENTS.md): E143's accuracy loss: line order or joins? The whole log fed once, end- then start-time order. One GPU job.
cd "$(dirname "$0")/.."
for MODE in once_end once_start; do
  echo "== e144 ${MODE} $(date)"
  E143_MODE=$MODE uv run python scripts/e143_live_reader.py > data/runs/e144_${MODE}.log 2>&1 || { echo FAILED; exit 1; }
  grep -E "accuracy|agreement" data/runs/e144_${MODE}.log
done
echo "== done $(date)"
