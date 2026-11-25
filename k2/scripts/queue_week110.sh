#!/bin/zsh
# E178 (k2/EXPERIMENTS.md): recipe-free live K2: proto_live with the observer every 4 s (no trigger), all 14 dev videos;
# memory without the step track; the 9B reads it (one question per call; then when with never-unknown). One GPU job.
cd "$(dirname "$0")/.."
export PROTO_HEADS=3 PROTO_DEGRADE=1 PROTO_TRIG=0
for V in 22_30 22_41 22_37 22_26 22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3; do
  echo "== live ${V} $(date)"
  [ -s data/e62/${V}_deg_3h.jsonl ] && grep -q '"note"' data/e62/${V}_deg_3h.jsonl && { echo "kept"; continue; }
  uv run python scripts/proto_live.py ${V} 100000 > data/runs/e178_${V}.log 2>&1 || { echo "FAILED ${V}"; exit 1; }
  cp results/e62_live_deg_3h.md results/e178_live_${V}.md
done
uv run python scripts/e178_live_free.py build || { echo FAILED; exit 1; }
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e178_live ${MODE} $(date)"
  env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e178_live --workers 1 \
    > data/runs/e178_read_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e178_live_free.py compare | tail -12
echo "== done $(date)"
