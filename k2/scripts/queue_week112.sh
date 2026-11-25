#!/bin/zsh
# E180 (k2/EXPERIMENTS.md): the 9B reads E179's live log (one question per call; then when with never-unknown).
cd "$(dirname "$0")/.."
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e179_live ${MODE} $(date)"
  env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e179_live --workers 1 \
    > data/runs/e180_read_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e180_read_k2only.py | tail -6
echo "== done $(date)"
