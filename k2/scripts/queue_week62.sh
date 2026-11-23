#!/bin/zsh
# E122 (k2/EXPERIMENTS.md): the 4B reader on the live fine memory with reworded instructions (K2_PARA=1), as E105. One GPU job.
cd "$(dirname "$0")/.."
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e100c_fine 4B K2_PARA=1 ${MODE} $(date)"
  env ${=MODE} K2_PARA=1 K2_READER=local:mlx-community/Qwen3.5-4B-MLX-4bit uv run k2 understand --run e100c_fine --workers 1 \
    > data/runs/e122_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e122_reader_wording.py | tail -10
echo "== done $(date)"
