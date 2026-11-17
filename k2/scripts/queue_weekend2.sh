#!/bin/zsh
# After E29: E30 identity questions (local reader), then E31 local vision judge on the author's
# 56 labelled notes (validation). One GPU job at a time: waits for queue_e29.sh to finish.
cd "$(dirname "$0")/.."
while pgrep -f queue_e29.sh > /dev/null; do sleep 60; done
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
echo "== e30 $(date)"
uv run python scripts/e30_identity.py dev06b dev24b dev21n dev21c > data/runs/e30.log 2>&1 || echo "FAILED e30"
echo "== e31 judge $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --only-author-keys > data/runs/e31_judge.log 2>&1 || echo "FAILED e31"
echo "== done $(date)"
