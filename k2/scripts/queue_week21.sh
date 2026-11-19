#!/bin/bash
# E77 (k2/EXPERIMENTS.md): K2's memory with only some tracks beside the step log (from e76_plain_step, no VLM calls),
# the local 9B reader on each, and the paired bootstrap (one GPU job at a time).
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for P in "e77_step step" "e77_step_action step,action" "e77_step_food_items step,food,items"; do
  set -- $P
  uv run python scripts/e77_tracks.py $1 $2 || { echo "FAILED $1"; exit 1; }
  echo "== $1 $(date)"
  uv run k2 understand --run $1 --workers 1 > data/runs/$1_u.log 2>&1 || echo "FAILED $1"
  sed -n 7p results/runs/$1/understanding.Lqwen359bmlx4bit.md | cut -c1-120
done
E73_PAIRS=e77 uv run python scripts/e73_paired.py | tail -6
echo "== done $(date)"
