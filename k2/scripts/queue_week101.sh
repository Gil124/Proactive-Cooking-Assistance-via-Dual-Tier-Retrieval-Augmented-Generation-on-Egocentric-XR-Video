#!/bin/zsh
# E167 (k2/EXPERIMENTS.md): *now* by rule, gap → next segment within 12 s; judged by the local 9B. One GPU job.
cd "$(dirname "$0")/.."
echo "== e167 now gapnext $(date)"
E150_MODE=gapnext K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e150_now_shift.py > data/runs/e167.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e167.log
echo "== done $(date)"
