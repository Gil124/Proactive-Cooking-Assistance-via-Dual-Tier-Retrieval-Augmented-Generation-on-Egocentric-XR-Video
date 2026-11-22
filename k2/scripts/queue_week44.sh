#!/bin/zsh
# E102 (k2/EXPERIMENTS.md): *now* by rule from E100c's fine step log, judged by the local 9B; compared with the readers.
cd "$(dirname "$0")/.."
echo "== e102 judge $(date)"
K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e102_now_rule.py > data/runs/e102.log 2>&1 || { echo FAILED; exit 1; }
tail -12 data/runs/e102.log
echo "== done $(date)"
