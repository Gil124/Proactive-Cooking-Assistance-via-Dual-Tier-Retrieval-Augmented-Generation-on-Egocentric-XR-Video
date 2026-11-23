#!/bin/zsh
# E119 (k2/EXPERIMENTS.md): E108's error look with a paraphrased prompt. One GPU job.
cd "$(dirname "$0")/.."
echo "== e119 $(date)"
E107_ARM=log E107_PROMPT=2 uv run python scripts/e107_error_look.py > data/runs/e119.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e119.log
echo "== done $(date)"
