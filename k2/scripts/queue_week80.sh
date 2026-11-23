#!/bin/zsh
# E145 (k2/EXPERIMENTS.md): the decoding loop on the batch prompt's own tokens. One GPU job.
cd "$(dirname "$0")/.."
for MODE in once_ids; do
  echo "== e145 ${MODE} $(date)"
  E143_MODE=$MODE uv run python scripts/e143_live_reader.py > data/runs/e145_${MODE}.log 2>&1 || { echo FAILED; exit 1; }
  grep -E "accuracy|agreement" data/runs/e145_${MODE}.log
done
echo "== done $(date)"
