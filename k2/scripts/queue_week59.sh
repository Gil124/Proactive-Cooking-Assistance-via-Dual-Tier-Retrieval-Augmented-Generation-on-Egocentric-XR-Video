#!/bin/zsh
# E118 (k2/EXPERIMENTS.md): unprompted error detection — a 4B look at each finished step of the live fine log. One GPU job.
cd "$(dirname "$0")/.."
echo "== e118 $(date)"
uv run python scripts/e118_detect.py > data/runs/e118.log 2>&1 || { echo FAILED; exit 1; }
tail -12 data/runs/e118.log
echo "== done $(date)"
