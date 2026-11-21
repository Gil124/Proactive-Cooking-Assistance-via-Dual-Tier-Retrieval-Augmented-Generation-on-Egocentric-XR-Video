#!/bin/zsh
# E93 (k2/EXPERIMENTS.md): the live prototype (E68 design, as E75) on the other ten dev videos, whole; K2's memory from its
# output on all 14 (E75's four reused); the leak-free read (one question per call, then `when` with "never unknown");
# compare with the offline simulation (e70_trig_step) with a paired video bootstrap. One GPU job at a time.
cd "$(dirname "$0")/.."
export PROTO_HEADS=3 PROTO_TRIG=32 PROTO_DEGRADE=1
NEW=(22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3)
for V in $NEW; do
  echo "== live ${V} $(date)"
  uv run python scripts/proto_live.py ${V} 100000 > data/runs/e93_${V}.log 2>&1 || { echo "FAILED ${V}"; exit 1; }
  cp results/e62_live_deg_3h_trig32.md results/e93_live_${V}.md
  grep "Rule" results/e93_live_${V}.md
done
git checkout results/e62_live_deg_3h_trig32.md  # E68's own result file
E75_OUT=e93_live uv run python scripts/e75_live_memory.py build 22_30 22_41 22_37 22_26 $NEW || exit 1
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e93_live ${MODE} $(date)"
  env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e93_live --workers 1 \
    > data/runs/e93_read_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e93_compare.py | tail -30
echo "== done $(date)"
