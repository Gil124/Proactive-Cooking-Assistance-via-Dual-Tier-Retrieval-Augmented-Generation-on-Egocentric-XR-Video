#!/bin/zsh
# E115 (k2/EXPERIMENTS.md): latency of K2 v4's looks (4B) on the 16 GB Mac. One GPU job.
cd "$(dirname "$0")/.."
echo "== e115 $(date)"
uv run python scripts/e115_latency.py > data/runs/e115.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e115.log
echo "== done $(date)"
