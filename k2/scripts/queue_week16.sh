#!/bin/zsh
# Week queue 16 (k2/EXPERIMENTS.md E71): step log with shifted times (control), local 9B reader.
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in e71_dense_shift e71_trig_shift; do
  echo "== ${R} $(date)"
  uv run k2 understand --run ${R} --workers 1 > data/runs/${R}_u.log 2>&1 || echo "FAILED ${R}"
  sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-120
done
echo "== done $(date)"
