#!/bin/sh
# Overnight GPU queue (2026-11-12/13), one GPU job at a time, after queue_fixes (E15e, E19):
#   1. E21 smoke (2 min of 22_137)  2. E23 light-model screen  3. E21 full dev run if the smoke
#   parsed  4. E26 kitchen-action prompt (4B, dev06b setting)  5. dense notes: Qwen3.5 4B every second, ungated (timing experiments become free).
set -u
while pgrep -f queue_fixes_e15e_e18.sh > /dev/null; do sleep 60; done
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe anchor --videos 22_137 \
  --max-seconds 120 --run smoke21 > data/runs/smoke21.log 2>&1; echo "exit $?" >> data/runs/smoke21.log
OK=$(uv run python -c "
import json
rows=[json.loads(l) for l in open('data/runs/smoke21/qwen35_4b_mlx4/22_137.jsonl')]
c=[r for r in rows if r.get('called')]
t=[r for r in c if (r.get('obs',{}).get('text') or {}).get('thing')]
print('yes' if c and len(t)/len(c)>=0.7 else 'no')" 2>/dev/null)
echo "smoke21 thing lines ok: $OK" >> data/runs/smoke21.log
./scripts/queue_e23.sh
if [ "$OK" = "yes" ]; then
  R=dev21
  uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe anchor --run $R \
    > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
  uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
  uv run k2 understand --run $R --passes 3 > data/runs/$R.understand.log 2>&1; echo "exit $?" >> data/runs/$R.understand.log
  uv run python scripts/e21_anchor_audit.py $R qwen35_4b_mlx4 > data/runs/$R.audit.log 2>&1
fi
R=dev26
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe kitchen --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run k2 understand --run $R --passes 3 > data/runs/$R.understand.log 2>&1; echo "exit $?" >> data/runs/$R.understand.log
R=dense01
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 1.0 --no-gate --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
