#!/bin/zsh
# E135 (k2/EXPERIMENTS.md): E133's scan under wording 3 (E133_PROMPT=3). One GPU job (~45 min).
cd "$(dirname "$0")/.."
echo "== e135 when scan, wording 3 $(date)"
E133_PROMPT=3 uv run python scripts/e133_when_scan.py > data/runs/e135.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e135.log
echo "== done $(date)"
