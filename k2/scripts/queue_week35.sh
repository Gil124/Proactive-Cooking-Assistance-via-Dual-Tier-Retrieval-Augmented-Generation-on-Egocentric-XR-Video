#!/bin/bash
# E92 (k2/EXPERIMENTS.md): the live prototype's memory (E75) and the offline sparse + steps memory (E70) read with the
# leak-free protocol: one question per call, then `when` questions with "never unknown"; compare on E75's videos.
cd "$(dirname "$0")/.."
for R in e75_live e70_trig_step; do
  for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
    echo "== ${R} ${MODE} $(date)"
    env ${MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
      > data/runs/e92_${R}_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
  done
done
uv run python scripts/e92_live_clean.py | tail -12
echo "== done $(date)"
