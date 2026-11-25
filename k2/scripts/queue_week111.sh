#!/bin/zsh
# E179 (k2/EXPERIMENTS.md): K2 alone, live: the observer every 4 s, no tracker / encoders, all 14 dev videos; L1 + delay.
cd "$(dirname "$0")/.."
for V in 22_30 22_41 22_37 22_26 22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3; do
  echo "== live ${V} $(date)"
  [ -s data/e62/${V}_k2only.jsonl ] && grep -q '"note"' data/e62/${V}_k2only.jsonl && { echo "kept"; continue; }
  uv run python scripts/e179_live_k2only.py live ${V} > data/runs/e179_${V}.log 2>&1 || { echo "FAILED ${V}"; exit 1; }
  tail -1 data/runs/e179_${V}.log
done
uv run python scripts/e179_live_k2only.py build || { echo FAILED; exit 1; }
uv run python scripts/e179_live_k2only.py compare | tail -4
echo "== done $(date)"
