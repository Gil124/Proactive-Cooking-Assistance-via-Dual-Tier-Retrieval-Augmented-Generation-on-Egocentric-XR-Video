#!/bin/zsh
# E149 (k2/EXPERIMENTS.md): E147 with replies up to the batch read's 8000 tokens. One GPU job.
cd "$(dirname "$0")/.."
echo "== e149 generate decoding, max_tokens 8000 $(date)"
E143_DECODE=generate E143_MAXTOK=8000 uv run python scripts/e143_live_reader.py all > data/runs/e149.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e149.log
echo "== done $(date)"
