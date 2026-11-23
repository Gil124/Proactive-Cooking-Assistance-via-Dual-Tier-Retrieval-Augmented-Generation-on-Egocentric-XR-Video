#!/bin/zsh
# E111 (k2/EXPERIMENTS.md): E108 with 12 frames instead of 6 (the 4B; same windows). One GPU job.
cd "$(dirname "$0")/.."
echo "== e111 $(date)"
E107_ARM=log E107_K=12 uv run python scripts/e107_error_look.py > data/runs/e111.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e111.log
echo "== done $(date)"
