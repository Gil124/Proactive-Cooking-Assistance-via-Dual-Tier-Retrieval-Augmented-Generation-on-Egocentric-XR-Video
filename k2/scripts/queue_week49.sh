#!/bin/zsh
# E107 (k2/EXPERIMENTS.md): the annotated errors looked at directly — the 4B VLM on 6 frames of each error question's window. One GPU job.
cd "$(dirname "$0")/.."
echo "== e107 $(date)"
uv run python scripts/e107_error_look.py > data/runs/e107.log 2>&1 || { echo FAILED; exit 1; }
tail -12 data/runs/e107.log
echo "== done $(date)"
