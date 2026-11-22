#!/bin/zsh
# E103 (k2/EXPERIMENTS.md): the 4B reader on E100 stage B's two memories (fine vs 7-phase step log), as E93. One GPU job.
cd "$(dirname "$0")/.."
for R in e100_fine e70_trig_step; do
  for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
    echo "== ${R} 4B ${MODE} $(date)"
    env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-4B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
      > data/runs/e103_${R}_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
  done
done
uv run python scripts/e103_reader.py | tail -8
echo "== done $(date)"
