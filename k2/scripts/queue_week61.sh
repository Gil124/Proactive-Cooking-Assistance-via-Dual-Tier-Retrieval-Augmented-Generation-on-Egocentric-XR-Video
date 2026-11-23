#!/bin/zsh
# E120 then E121 (k2/EXPERIMENTS.md): the error look's wording — E107 (annotated window) with E119's paraphrase, then E108 (live log) with a third wording. One GPU job.
cd "$(dirname "$0")/.."
echo "== e120 $(date)"
E107_PROMPT=2 uv run python scripts/e107_error_look.py > data/runs/e120.log 2>&1 || { echo FAILED; exit 1; }
tail -6 data/runs/e120.log
echo "== e121 $(date)"
E107_ARM=log E107_PROMPT=3 uv run python scripts/e107_error_look.py > data/runs/e121.log 2>&1 || { echo FAILED; exit 1; }
tail -6 data/runs/e121.log
echo "== done $(date)"
