#!/bin/zsh
# E150 (k2/EXPERIMENTS.md): *now* by rule at t + 4 s, judged by the local 9B. One GPU job.
cd "$(dirname "$0")/.."
echo "== e150 now shift $(date)"
K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e150_now_shift.py > data/runs/e150.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e150.log
echo "== done $(date)"
