#!/bin/zsh
# Week queue 18 (k2/EXPERIMENTS.md E74): step log from the lag-32 s tracker in K2 memory, local 9B reader; then E73's bootstrap.
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in e74_trig_lag e74_dense_lag; do
  echo "== ${R} $(date)"
  uv run k2 understand --run ${R} --workers 1 > data/runs/${R}_u.log 2>&1 || echo "FAILED ${R}"
  sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-120
done
E73_PAIRS=e74 uv run python scripts/e73_paired.py | tail -6
echo "== done $(date)"
