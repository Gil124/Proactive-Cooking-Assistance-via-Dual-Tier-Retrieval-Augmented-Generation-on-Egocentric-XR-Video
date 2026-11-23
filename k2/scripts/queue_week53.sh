#!/bin/zsh
# E109b (k2/EXPERIMENTS.md): E109 (the 9B looking at the live log's windows) with a 64-token reply; first yes / no word. One GPU job.
cd "$(dirname "$0")/.."
echo "== e109b $(date)"
E107_ARM=log E107_VLM=mlx-community/Qwen3.5-9B-MLX-4bit E107_TOK=64 uv run python scripts/e107_error_look.py > data/runs/e109b.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e109b.log
echo "== done $(date)"
