#!/bin/zsh
# E37a (verb list) and E37c (light-model verb hints) on the adopted observer; baseline dev21c.
cd "$(dirname "$0")/.."
while pgrep -f "queue_e29.sh|queue_weekend2.sh|queue_weekend3.sh|queue_weekend4.sh" > /dev/null; do sleep 60; done
while [ ! -f data/e37_verb_hints.json ]; do sleep 60; done
for pair in dev37a:verb_list dev37c:verb_hint; do
  R=${pair%%:*}; V=${pair##*:}
  echo "== $R $(date)"
  uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe $V --run $R \
    > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
  uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
done
uv run python scripts/e31_recall.py dev21c:qwen35_4b_mlx4 dev37a:qwen35_4b_mlx4 \
  dev37c:qwen35_4b_mlx4 > data/runs/e37_recall.log 2>&1
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in dev37a dev37c; do
  uv run k2 understand --run $R --workers 1 >> data/runs/e37.log 2>&1 || echo "FAILED u $R"
done
echo "== done $(date)"
