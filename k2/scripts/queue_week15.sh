#!/bin/zsh
# Week queue 15 (k2/EXPERIMENTS.md E70): K2 memory + the robust tracker's step log, local 9B reader (one GPU job at a time).
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in e70_trig_step e70_dense_step; do
  echo "== ${R} $(date)"
  uv run k2 understand --run ${R} --workers 1 > data/runs/${R}_u.log 2>&1 || echo "FAILED ${R}"
  sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-120
done
echo "== done $(date)"
