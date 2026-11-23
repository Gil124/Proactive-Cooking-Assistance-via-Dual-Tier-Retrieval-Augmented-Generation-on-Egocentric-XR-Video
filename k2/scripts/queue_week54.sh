#!/bin/zsh
# E112 (k2/EXPERIMENTS.md): now by looking — the 4B picks the sub-step from the recipe's list. One GPU job.
cd "$(dirname "$0")/.."
echo "== e112 $(date)"
uv run python scripts/e112_now_look.py > data/runs/e112.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e112.log
echo "== done $(date)"
