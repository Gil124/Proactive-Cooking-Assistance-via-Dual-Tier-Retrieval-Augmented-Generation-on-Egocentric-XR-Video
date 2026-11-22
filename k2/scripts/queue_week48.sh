#!/bin/zsh
# E105 (k2/EXPERIMENTS.md): the 4B reader on the live prototype's two memories (fine step log vs 7-phase), as E93. One GPU job.
cd "$(dirname "$0")/.."
for R in e100c_fine e93_live; do
  for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
    echo "== ${R} 4B ${MODE} $(date)"
    env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-4B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
      > data/runs/e105_${R}_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
  done
done
uv run python scripts/e105_reader.py | tail -10
echo "== done $(date)"
