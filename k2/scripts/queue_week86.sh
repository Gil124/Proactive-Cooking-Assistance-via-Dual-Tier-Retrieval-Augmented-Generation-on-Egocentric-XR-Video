#!/bin/zsh
# FU13 (k2/EXPERIMENTS.md): FU12's omission alerts confirmed by a 4B look back at the video. One GPU job.
cd "$(dirname "$0")/.."
echo "== fu13 alert look $(date)"
uv run python scripts/fusion/fu13_alert_look.py > data/runs/fu13.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/fu13.log
echo "== done $(date)"
