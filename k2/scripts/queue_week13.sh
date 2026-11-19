#!/bin/zsh
# Week queue 13 (k2/EXPERIMENTS.md E66): tracker-triggered thinned memory, then the local 9B reader (one GPU job at a time).
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
echo "== e66_trig $(date)"
uv run python scripts/e66_triggered.py || { echo "FAILED build"; exit 1; }
uv run k2 understand --run e66_trig --workers 1 > data/runs/e66_trig_u.log 2>&1 || echo "FAILED u"
sed -n 7p results/runs/e66_trig/understanding.Lqwen359bmlx4bit.md | cut -c1-120
echo "== done $(date)"
