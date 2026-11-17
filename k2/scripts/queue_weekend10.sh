#!/bin/zsh
# E32b: adopted K2 (verb_list + claims memory) rerun with token confidence logged (K2_CONF=1);
# doubles as a replication of dev37a (run-to-run noise). Then eval, recall, local judge,
# confidence analysis, local understanding. Waits for queue 9.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend[3-9].sh" > /dev/null; do sleep 60; done
R=dev32b
echo "== smoke $(date)"
K2_CONF=1 uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe verb_list \
  --run dev32b_smoke --videos 22_137 --max-seconds 30 > data/runs/dev32b_smoke.log 2>&1
grep -q '"action_lp_mean"' data/runs/dev32b_smoke/qwen35_4b_mlx4/22_137.jsonl || { echo "SMOKE FAILED"; exit 1; }
echo "== run $R $(date)"
K2_CONF=1 uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe verb_list --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run python scripts/e31_recall.py dev37a_cl1:qwen35_4b_mlx4 ${R}:qwen35_4b_mlx4 > data/runs/e32b_recall.log 2>&1
echo "== judge $R $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --run $R > data/runs/e32b_judge.log 2>&1 || echo "FAILED judge"
uv run python scripts/e32b_confidence.py $R > data/runs/e32b_conf.log 2>&1 || echo "FAILED conf"
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
uv run k2 understand --run $R --workers 1 >> data/runs/e32b_u.log 2>&1 || echo "FAILED u"
echo "== done $(date)"
