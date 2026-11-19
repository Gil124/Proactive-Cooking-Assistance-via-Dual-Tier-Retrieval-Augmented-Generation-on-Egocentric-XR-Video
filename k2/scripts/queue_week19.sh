#!/bin/zsh
# Week queue 19 (k2/EXPERIMENTS.md E75): the live prototype (E68 design) on four whole dev videos, then K2's memory from its
# output, the local 9B reader, and the comparison with the offline simulations (one GPU job at a time).
cd "$(dirname "$0")/.."
export PROTO_HEADS=3 PROTO_TRIG=32 PROTO_DEGRADE=1
VIDS=(22_30 22_41 22_37 22_26)
for V in $VIDS; do
  echo "== live ${V} $(date)"
  uv run python scripts/proto_live.py ${V} 100000 > data/runs/e75_${V}.log 2>&1 || echo "FAILED ${V}"
  cp results/e62_live_deg_3h_trig32.md results/e75_live_${V}.md
  grep "Rule" results/e75_live_${V}.md
done
git checkout results/e62_live_deg_3h_trig32.md  # E68's own result file
uv run python scripts/e75_live_memory.py build $VIDS || exit 1
K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e75_live --workers 1 > data/runs/e75_live_u.log 2>&1 || echo "FAILED u"
uv run python scripts/e75_live_memory.py compare
echo "== done $(date)"
