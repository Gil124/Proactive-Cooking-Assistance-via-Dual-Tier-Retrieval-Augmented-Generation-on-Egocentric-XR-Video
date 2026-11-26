#!/bin/zsh
# E181 (k2/EXPERIMENTS.md): E179 repeated (run-to-run noise of a live K2 run); L1 only.
cd "$(dirname "$0")/.."
export E179_TAG=_k2only_r2
for V in 22_30 22_41 22_37 22_26 22_31 22_21 22_137 22_13 22_2 16_44 16_10 16_40 16_17 16_3; do
  echo "== live ${V} $(date)"
  [ -s data/e62/${V}_k2only_r2.jsonl ] && grep -q '"note"' data/e62/${V}_k2only_r2.jsonl && { echo "kept"; continue; }
  uv run python scripts/e179_live_k2only.py live ${V} > data/runs/e181_${V}.log 2>&1 || { echo "FAILED ${V}"; exit 1; }
  tail -1 data/runs/e181_${V}.log
done
uv run python scripts/e179_live_k2only.py build || { echo FAILED; exit 1; }
uv run python scripts/e181_repeat.py | tail -4
echo "== done $(date)"
