#!/bin/zsh
# E100 stage B (k2/EXPERIMENTS.md): K2's memory with the fine (sub-step) step log (data/runs/e100_fine, built by
# e100_fine_steps.py build), read as E93; compared with e70_trig_step. One GPU job at a time.
cd "$(dirname "$0")/.."
uv run python scripts/e100_fine_steps.py build || exit 1
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e100_fine ${MODE} $(date)"
  env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e100_fine --workers 1 \
    > data/runs/e100_read_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e100_fine_steps.py compare | tail -10
echo "== done $(date)"
