#!/bin/zsh
# E97 (k2/EXPERIMENTS.md): replay the live observer at E93's note times on the sharpest frame of the last 4 s
# (variance of the Laplacian); K2's memory (live steps kept), the leak-free read, compare with E94's arms. One GPU job.
cd "$(dirname "$0")/.."
VIDS=(22_30 22_41 22_37 22_26 22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3)
echo "== observe sharp $(date)"
uv run python scripts/e94_frames.py observe sharp $VIDS > data/runs/e97_observe_sharp.log 2>&1 || { echo "FAILED sharp"; exit 1; }
grep notes data/runs/e97_observe_sharp.log
E75_OUT=e97_sharp E75_SRC=_e94sharp uv run python scripts/e75_live_memory.py build $VIDS || exit 1
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e97_sharp ${MODE} $(date)"
  env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e97_sharp --workers 1 \
    > data/runs/e97_read_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e97_compare.py | tail -12
echo "== done $(date)"
