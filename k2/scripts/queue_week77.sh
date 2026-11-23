#!/bin/zsh
# E142 (k2/EXPERIMENTS.md): *now* by rule, checked by a 4B look, E126's wording (E141_PROMPT=2). One GPU job.
cd "$(dirname "$0")/.."
echo "== e142 now check, wording 2 $(date)"
E141_PROMPT=2 uv run python scripts/e141_now_verify.py > data/runs/e142.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e142.log
echo "== done $(date)"
