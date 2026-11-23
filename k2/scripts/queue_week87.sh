#!/bin/zsh
# FU13b (k2/EXPERIMENTS.md): FU13 under E126's wording. One GPU job.
cd "$(dirname "$0")/.."
echo "== fu13b alert look, wording 2 $(date)"
uv run python scripts/fusion/fu13b_alert_look.py > data/runs/fu13b.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/fu13b.log
echo "== done $(date)"
