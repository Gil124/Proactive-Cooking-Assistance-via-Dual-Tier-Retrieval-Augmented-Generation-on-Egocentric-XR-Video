#!/bin/zsh
# E113 (k2/EXPERIMENTS.md): E108 plus 3 reference frames of the step done correctly in another dev video. One GPU job.
cd "$(dirname "$0")/.."
echo "== e113 $(date)"
E107_ARM=ref uv run python scripts/e107_error_look.py > data/runs/e113.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e113.log
echo "== done $(date)"
