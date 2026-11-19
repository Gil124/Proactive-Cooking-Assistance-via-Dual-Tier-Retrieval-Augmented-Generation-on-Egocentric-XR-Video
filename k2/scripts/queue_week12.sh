#!/bin/zsh
# Week queue 12 (k2/EXPERIMENTS.md E65): thinned memories, then the local 9B reader on each (one GPU job at a time).
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for N in 25 12; do
  echo "== e65_s${N} $(date)"
  uv run python scripts/e65_sparse.py ${N} || { echo "FAILED build ${N}"; continue; }
  uv run k2 understand --run e65_s${N} --workers 1 > data/runs/e65_s${N}_u.log 2>&1 || echo "FAILED u ${N}"
  sed -n 7p results/runs/e65_s${N}/understanding.Lqwen359bmlx4bit.md | cut -c1-120
done
echo "== done $(date)"
