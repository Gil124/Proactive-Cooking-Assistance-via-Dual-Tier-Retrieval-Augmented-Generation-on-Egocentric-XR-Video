#!/bin/sh
# Overnight GPU queue, part 3 (2026-11-13). Replaces part 2 after smoke21b: the 4B copied the
# placeholder text "<what it is>: …" in 14 of 35 calls. Prompt now gives a worked example and the
# parser rejects template copies. smoke21c → check (≥ 70 % real answers) → dev21 → dev26 → dense01.
set -u
rm -rf data/runs/smoke21c
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe anchor --videos 22_137 \
  --max-seconds 180 --run smoke21c > data/runs/smoke21c.log 2>&1; echo "exit $?" >> data/runs/smoke21c.log
OK=$(uv run python -c "
import json, sys
sys.path.insert(0, 'src')
from k2_bench.anchor import parse_thing
rows=[json.loads(l) for l in open('data/runs/smoke21c/qwen35_4b_mlx4/22_137.jsonl')]
c=[(r.get('obs',{}).get('text') or {}).get('thing','') for r in rows if r.get('called')]
p=[parse_thing(x)[0] for x in c]
print('yes' if c and sum(k!='unparsed' for k in p)/len(c)>=0.7 else 'no')" 2>/dev/null)
echo "smoke21c parse ok: $OK" >> data/runs/smoke21c.log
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
rm -rf data/runs/$R
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe kitchen --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run k2 understand --run $R --passes 3 > data/runs/$R.understand.log 2>&1; echo "exit $?" >> data/runs/$R.understand.log
R=dense01
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 1.0 --no-gate --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
