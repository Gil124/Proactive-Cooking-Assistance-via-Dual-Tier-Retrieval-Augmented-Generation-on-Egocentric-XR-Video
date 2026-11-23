#!/bin/zsh
# E124 (k2/EXPERIMENTS.md): E102's *now* answers re-judged by the 9B under reworded judge instructions. One GPU job.
cd "$(dirname "$0")/.."
echo "== e124 judge wording $(date)"
K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e124_judge_wording.py > data/runs/e124.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e124.log
echo "== done $(date)"
