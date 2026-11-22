#!/bin/zsh
# E101 (k2/EXPERIMENTS.md): replay the live observer at E93's note times on the raw frame with the registry brought up to
# the dense run's state; K2's memory, the leak-free read, and the comparison with E94's raw arm. One GPU job at a time.
cd "$(dirname "$0")/.."
VIDS=(22_30 22_41 22_37 22_26 22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3)
echo "== observe ctx $(date)"
uv run python scripts/e101_context.py observe $VIDS > data/runs/e101_observe.log 2>&1 || { echo "FAILED observe"; exit 1; }
grep notes data/runs/e101_observe.log
E75_OUT=e101_ctx E75_SRC=_e101ctx uv run python scripts/e75_live_memory.py build $VIDS || exit 1
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e101_ctx ${MODE} $(date)"
  env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e101_ctx --workers 1 \
    > data/runs/e101_read_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e101_context.py compare | tail -12
echo "== done $(date)"
