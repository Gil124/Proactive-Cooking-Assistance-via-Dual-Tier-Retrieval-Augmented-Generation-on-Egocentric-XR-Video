#!/bin/zsh
# FU15 / FU15b (k2/EXPERIMENTS.md): the omission look without the 12 s before the alert, wordings 1 and 2. One GPU job.
cd "$(dirname "$0")/.."
echo "== fu15 alert look, skip 12 s, wording 1 $(date)"
FU15_PROMPT=1 uv run python scripts/fusion/fu15_alert_skip.py > data/runs/fu15.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/fu15.log
echo "== fu15b wording 2 $(date)"
FU15_PROMPT=2 uv run python scripts/fusion/fu15_alert_skip.py > data/runs/fu15b.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/fu15b.log
echo "== done $(date)"
