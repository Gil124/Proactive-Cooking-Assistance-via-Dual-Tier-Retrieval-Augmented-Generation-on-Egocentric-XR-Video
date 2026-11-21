#!/bin/zsh
# E94 (k2/EXPERIMENTS.md): replay the live observer at E93's note times on the raw frame vs the settle gate's frame;
# K2's memory from each (live steps kept), the leak-free read, and the comparison. One GPU job at a time.
cd "$(dirname "$0")/.."
VIDS=(22_30 22_41 22_37 22_26 22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3)
for ARM in raw gate; do
  echo "== observe ${ARM} $(date)"
  uv run python scripts/e94_frames.py observe ${ARM} $VIDS > data/runs/e94_observe_${ARM}.log 2>&1 || { echo "FAILED ${ARM}"; exit 1; }
  grep notes data/runs/e94_observe_${ARM}.log
  E75_OUT=e94_${ARM} E75_SRC=_e94${ARM} uv run python scripts/e75_live_memory.py build $VIDS || exit 1
  for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
    echo "== e94_${ARM} ${MODE} $(date)"
    env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e94_${ARM} --workers 1 \
      > data/runs/e94_read_${ARM}_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
  done
done
uv run python scripts/e94_frames.py compare | tail -20
echo "== done $(date)"
