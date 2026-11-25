#!/bin/zsh
# E176 (k2/EXPERIMENTS.md): the *now* judges against the author's E102 ticks; Gemma 4 E4B as an other-family judge. One GPU job.
cd "$(dirname "$0")/.."
echo "== e176 $(date)"
K2_READER=local:lmstudio-community/gemma-4-E4B-it-MLX-4bit uv run python scripts/e176_judge_check.py > data/runs/e176.log 2>&1 || { echo FAILED; tail -5 data/runs/e176.log; exit 1; }
tail -3 data/runs/e176.log
echo "== done $(date)"
