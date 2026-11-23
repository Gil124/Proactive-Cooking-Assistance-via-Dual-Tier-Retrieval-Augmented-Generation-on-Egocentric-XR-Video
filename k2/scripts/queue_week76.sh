#!/bin/zsh
# E141 (k2/EXPERIMENTS.md): *now* by rule, checked by a 4B look. One GPU job.
cd "$(dirname "$0")/.."
echo "== e141 now check $(date)"
uv run python scripts/e141_now_verify.py > data/runs/e141.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e141.log
echo "== done $(date)"
