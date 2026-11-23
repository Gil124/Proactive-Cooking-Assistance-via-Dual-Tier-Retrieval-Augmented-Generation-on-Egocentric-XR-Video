#!/bin/zsh
# E117 (k2/EXPERIMENTS.md): E113 replicated with the second eligible reference video. One GPU job.
cd "$(dirname "$0")/.."
echo "== e117 $(date)"
E107_ARM=ref E107_REFN=1 uv run python scripts/e107_error_look.py > data/runs/e117.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e117.log
echo "== done $(date)"
