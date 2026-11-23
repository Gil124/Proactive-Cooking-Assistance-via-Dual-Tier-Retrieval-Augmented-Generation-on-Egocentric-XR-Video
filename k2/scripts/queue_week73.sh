#!/bin/zsh
# E134 (k2/EXPERIMENTS.md): E133's scan under wording 2 (E133_PROMPT=2). One GPU job (~45 min).
cd "$(dirname "$0")/.."
echo "== e134 when scan, wording 2 $(date)"
E133_PROMPT=2 uv run python scripts/e133_when_scan.py > data/runs/e134.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e134.log
echo "== done $(date)"
