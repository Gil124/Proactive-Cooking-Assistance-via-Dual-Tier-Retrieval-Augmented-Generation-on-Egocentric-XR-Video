#!/bin/zsh
# E146 (k2/EXPERIMENTS.md): the live reader (E143) on all 14 dev videos: accuracy against the batch read. One GPU job.
cd "$(dirname "$0")/.."
echo "== e146 live reader, 14 videos $(date)"
uv run python scripts/e143_live_reader.py all > data/runs/e146.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e146.log
echo "== done $(date)"
