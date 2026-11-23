#!/bin/zsh
# E107b then E108 (k2/EXPERIMENTS.md): E107's text-only control, then errors looked at where the live fine log puts the step. One GPU job.
cd "$(dirname "$0")/.."
for A in text log; do
  echo "== e107 ${A} $(date)"
  E107_ARM=${A} uv run python scripts/e107_error_look.py > data/runs/e107_${A}.log 2>&1 || { echo FAILED; exit 1; }
  tail -6 data/runs/e107_${A}.log
done
echo "== done $(date)"
