#!/bin/zsh
# E183 (k2/EXPERIMENTS.md): K2 alone live with the Qwen3.5 2B observer, two runs; L1, delay; the 9B reads run 1. Waits for E182.
cd "$(dirname "$0")/.."
while pgrep -f "queue_week114\.sh" > /dev/null; do sleep 60; done
export E179_MODEL=qwen35_2b_mlx4
for TAG in _k2only_2b _k2only_2b_r2; do
  export E179_TAG=${TAG}
  for V in 22_30 22_41 22_37 22_26 22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3; do
    echo "== live ${TAG} ${V} $(date)"
    [ -s data/e62/${V}${TAG}.jsonl ] && grep -q '"note"' data/e62/${V}${TAG}.jsonl && { echo "kept"; continue; }
    uv run python scripts/e179_live_k2only.py live ${V} > data/runs/e183${TAG}_${V}.log 2>&1 || { echo "FAILED ${V}"; exit 1; }
    tail -1 data/runs/e183${TAG}_${V}.log
  done
  uv run python scripts/e179_live_k2only.py build || { echo FAILED build; exit 1; }
done
echo "== read e179_live_2b $(date)"
K2_SINGLE=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e179_live_2b --workers 1 \
  > data/runs/e183_read.log 2>&1 || { echo "FAILED read"; exit 1; }
uv run python scripts/e183_live_2b.py | tail -4
echo "== done $(date)"
