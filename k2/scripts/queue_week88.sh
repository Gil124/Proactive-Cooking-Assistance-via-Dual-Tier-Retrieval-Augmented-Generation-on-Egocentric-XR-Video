#!/bin/zsh
# FU14 (k2/EXPERIMENTS.md): FU13 with two yes windows needed to drop an alert. One GPU job.
cd "$(dirname "$0")/.."
echo "== fu14 alert look, two yes $(date)"
uv run python scripts/fusion/fu14_alert_look2.py > data/runs/fu14.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/fu14.log
echo "== done $(date)"
