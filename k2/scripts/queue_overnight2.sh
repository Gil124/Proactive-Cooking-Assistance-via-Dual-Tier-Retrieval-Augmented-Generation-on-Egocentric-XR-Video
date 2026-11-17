#!/bin/sh
# Overnight GPU queue, part 2 (2026-11-13), after scripts/queue_e23.sh: E21 smoke with the
# name-first Thing line, then E21 full dev run if it parses, E26, dense notes.
set -u
while pgrep -f "queue_e23.sh" > /dev/null; do sleep 60; done
rm -rf data/runs/smoke21b
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe anchor --videos 22_137 \
  --max-seconds 180 --run smoke21b > data/runs/smoke21b.log 2>&1; echo "exit $?" >> data/runs/smoke21b.log
OK=$(uv run python -c "
import json, sys
sys.path.insert(0, 'src')
from k2_bench.anchor import parse_thing
rows=[json.loads(l) for l in open('data/runs/smoke21b/qwen35_4b_mlx4/22_137.jsonl')]
c=[(r.get('obs',{}).get('text') or {}).get('thing','') for r in rows if r.get('called')]
p=[parse_thing(x)[0] for x in c]
print('yes' if c and sum(k!='unparsed' for k in p)/len(c)>=0.7 else 'no')" 2>/dev/null)
echo "smoke21b parse ok: $OK" >> data/runs/smoke21b.log
if [ "$OK" = "yes" ]; then
  R=dev21
  rm -rf data/runs/$R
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
