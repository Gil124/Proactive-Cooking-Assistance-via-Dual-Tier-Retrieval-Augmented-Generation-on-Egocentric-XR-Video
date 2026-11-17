#!/bin/zsh
# K2 v2 = adopted observer (verb_list, E37a) + adopted claims memory (E36), offline rebuild of
# dev37a: local understanding + local judge, and the E32a filter on top. Waits for queue 8.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend[3-8].sh" > /dev/null; do sleep 60; done
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
J=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in dev37a_cl1 dev37a_cl2; do
  echo "== understand $R $(date)"
  uv run k2 understand --run $R --workers 1 >> data/runs/v2.log 2>&1 || echo "FAILED u $R"
  echo "== judge $R $(date)"
  uv run python scripts/e20_note_truth.py --judge $J --standard author --run $R \
    > data/runs/v2_judge_$R.log 2>&1 || echo "FAILED judge $R"
done
uv run python scripts/e30_identity.py dev21c dev37a_cl1 > data/runs/v2_e30.log 2>&1
echo "== done $(date)"
