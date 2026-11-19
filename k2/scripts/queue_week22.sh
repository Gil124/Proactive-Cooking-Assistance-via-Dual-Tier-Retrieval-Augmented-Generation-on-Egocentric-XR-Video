#!/bin/bash
# E78 (k2/EXPERIMENTS.md): smaller local readers (Qwen3.5 4B, the observer's own model, and 2B) on the same memories
# as the 9B, then the paired bootstrap on the objective parts (one GPU job at a time).
cd "$(dirname "$0")/.."
for P in "e76_plain_step mlx-community/Qwen3.5-4B-MLX-4bit" "e76_plain_step mlx-community/Qwen3.5-2B-4bit" \
         "e76_plain mlx-community/Qwen3.5-4B-MLX-4bit"; do
  set -- $P
  echo "== $1 $2 $(date)"
  K2_READER=local:$2 uv run k2 understand --run $1 --workers 1 > data/runs/e78_$1_${2##*/}.log 2>&1 || echo "FAILED $1 $2"
  tail -3 data/runs/e78_$1_${2##*/}.log | cut -c1-160
done
E73_PAIRS=e78 uv run python scripts/e73_paired.py | tail -6
echo "== done $(date)"
