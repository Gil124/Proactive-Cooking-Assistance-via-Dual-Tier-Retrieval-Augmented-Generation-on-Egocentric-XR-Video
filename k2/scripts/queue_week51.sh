#!/bin/zsh
# E109 (k2/EXPERIMENTS.md): E108 with the 9B as the VLM (same windows from the live fine log). One GPU job.
cd "$(dirname "$0")/.."
echo "== e109 $(date)"
E107_ARM=log E107_VLM=mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e107_error_look.py > data/runs/e109.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e109.log
echo "== done $(date)"
