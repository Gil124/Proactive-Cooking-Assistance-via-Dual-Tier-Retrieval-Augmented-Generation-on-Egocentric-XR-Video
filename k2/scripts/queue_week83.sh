#!/bin/zsh
# E148 (k2/EXPERIMENTS.md): the cost of the end-time order: E147 in start-time order, in one piece. One GPU job.
cd "$(dirname "$0")/.."
echo "== e148 start order, generate decoding $(date)"
E143_DECODE=generate E143_MODE=once_start uv run python scripts/e143_live_reader.py all > data/runs/e148.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e148.log
echo "== done $(date)"
