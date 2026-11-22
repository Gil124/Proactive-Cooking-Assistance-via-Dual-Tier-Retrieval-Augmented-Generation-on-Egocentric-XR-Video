#!/bin/zsh
# E95 (k2/EXPERIMENTS.md): `now` questions with the reader told to use the lines at or before the asked time, on the
# simulation (e70_trig_step) and the live memory (e93_live); compare with the reference read. One GPU job at a time.
cd "$(dirname "$0")/.."
for R in e70_trig_step e93_live; do
  echo "== ${R} K2_NOW=2 $(date)"
  K2_SINGLE=1 K2_NOW=2 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e95_${R}.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e95_now.py | tail -8
echo "== done $(date)"
