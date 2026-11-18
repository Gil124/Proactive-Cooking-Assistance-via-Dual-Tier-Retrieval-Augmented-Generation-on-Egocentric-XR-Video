#!/bin/zsh
# Week plan: FU10b (reader with the recipe) after queue_week2 frees the GPU. Rule in EXPERIMENTS.md FU10b.
cd "$(dirname "$0")/.."
while pgrep -f "queue_week2\.sh" > /dev/null; do sleep 60; done
echo "== FU10b $(date)"
K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/fusion/fu10b_reader.py \
  > data/runs/fu10b.log 2>&1 || echo "FAILED fu10b"
tail -8 data/runs/fu10b.log
echo "== queue_week3 done $(date)"
