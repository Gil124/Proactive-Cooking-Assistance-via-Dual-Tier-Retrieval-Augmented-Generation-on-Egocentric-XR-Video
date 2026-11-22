#!/bin/zsh
# E102b (k2/EXPERIMENTS.md): E102's *now* answers (rule and reader) re-judged by the 4B. One GPU job at a time.
cd "$(dirname "$0")/.."
echo "== e102b judge $(date)"
K2_READER=local:mlx-community/Qwen3.5-4B-MLX-4bit uv run python scripts/e102b_judge.py > data/runs/e102b.log 2>&1 || { echo FAILED; exit 1; }
tail -10 data/runs/e102b.log
echo "== done $(date)"
