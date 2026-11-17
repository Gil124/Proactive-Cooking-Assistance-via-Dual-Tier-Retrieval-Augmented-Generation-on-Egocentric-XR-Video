#!/bin/zsh
# E36b: judge each claim of the K2 v2 memory (dev37a_cl1) on its own. Waits for queues 3-10.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend(3|4|5|6|7|8|9|10)\.sh" > /dev/null; do sleep 60; done
echo "== E36b per-claim judge dev37a_cl1 $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --run dev37a_cl1 --per-claim > data/runs/e36b_judge.log 2>&1
tail -12 data/runs/e36b_judge.log
echo "== done $(date)"
