#!/bin/zsh
# FU13c / FU15c (k2/EXPERIMENTS.md): the omission look under E127's wording, then with FU15's 12 s skip. One GPU job.
cd "$(dirname "$0")/.."
echo "== fu13c alert look, wording 3 $(date)"
uv run python scripts/fusion/fu13c_alert_look.py > data/runs/fu13c.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/fu13c.log
echo "== fu15c skip 12 s, wording 3 $(date)"
FU15_PROMPT=3 uv run python scripts/fusion/fu15_alert_skip.py > data/runs/fu15c.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/fu15c.log
echo "== done $(date)"
