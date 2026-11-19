#!/bin/zsh
# Week queue 14 (k2/EXPERIMENTS.md E69): E68's live prototype on two more dev videos, 600 s each (one GPU job at a time).
cd "$(dirname "$0")/.."
export PROTO_HEADS=3 PROTO_TRIG=32 PROTO_DEGRADE=1
for V in 22_2 16_40; do
  echo "== ${V} $(date)"
  uv run python scripts/proto_live.py ${V} 600 > data/runs/e69_${V}.log 2>&1 || echo "FAILED ${V}"
  cp results/e62_live_deg_3h_trig32.md results/e69_live_${V}.md
  grep "Rule" results/e69_live_${V}.md
done
echo "== done $(date)"
