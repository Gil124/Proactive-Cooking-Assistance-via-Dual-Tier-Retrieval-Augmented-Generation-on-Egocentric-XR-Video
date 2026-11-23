#!/bin/zsh
# E143 (k2/EXPERIMENTS.md): a live reader for K2 v4 (incremental prefill), the three longest dev logs. One GPU job.
cd "$(dirname "$0")/.."
echo "== e143 live reader $(date)"
uv run python scripts/e143_live_reader.py > data/runs/e143.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e143.log
echo "== done $(date)"
