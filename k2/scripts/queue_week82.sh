#!/bin/zsh
# E147 (k2/EXPERIMENTS.md): the live reader with mlx-vlm's own decoding, 14 dev videos. One GPU job.
cd "$(dirname "$0")/.."
echo "== e147 live reader, generate decoding $(date)"
E143_DECODE=generate uv run python scripts/e143_live_reader.py all > data/runs/e147.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e147.log
echo "== done $(date)"
