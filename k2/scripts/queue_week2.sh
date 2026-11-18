#!/bin/zsh
# Week plan (TODO.md): after the E39 embeddings (queue_week1.sh): E39 head (CPU), E43a smoke + run,
# then E39c if E39's rule holds. One GPU job at a time; every rule is in EXPERIMENTS.md before this runs.
cd "$(dirname "$0")/.."
while pgrep -f "queue_week1\.sh" > /dev/null; do sleep 60; done
echo "== E39 head $(date)"
uv run python scripts/e39_cross_recipe_head.py eupe_vitb16 > data/runs/e39_head.log 2>&1 || echo "FAILED e39"
tail -6 data/runs/e39_head.log

echo "== E43a smoke $(date)"
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe food_any_stream4 --run smoke43a \
  --videos 16_3 --max-seconds 90 > data/runs/smoke43a.log 2>&1; echo "exit $?" >> data/runs/smoke43a.log
if grep -q "exit 0" data/runs/smoke43a.log; then
  R=dev43a
  echo "== run ${R} $(date)"
  uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe food_any_stream4 --run ${R} \
    > data/runs/${R}.log 2>&1; echo "exit $?" >> data/runs/${R}.log
  uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1
  uv run python scripts/e31_recall.py dev38_clean:qwen35_4b_mlx4 "${R}:qwen35_4b_mlx4" > data/runs/e43a_recall.log 2>&1
  echo "== judge ${R} $(date)"
  uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
    --standard author --run ${R} > data/runs/e43a_judge.log 2>&1 || echo "FAILED judge"
  echo "== understand ${R} $(date)"
  K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e43a_u.log 2>&1 || echo "FAILED u"
else
  echo "E43a smoke failed; see data/runs/smoke43a.log"
fi

if grep -q "primary) .*| met |" data/runs/e39_head.log; then
  R=dev39c
  echo "== run ${R} $(date)"
  uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe food_any_hint39 --run ${R} \
    > data/runs/${R}.log 2>&1; echo "exit $?" >> data/runs/${R}.log
  uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1
  uv run python scripts/e31_recall.py dev38_clean:qwen35_4b_mlx4 "${R}:qwen35_4b_mlx4" > data/runs/e39c_recall.log 2>&1
  echo "== judge ${R} $(date)"
  uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
    --standard author --run ${R} > data/runs/e39c_judge.log 2>&1 || echo "FAILED judge"
  echo "== understand ${R} $(date)"
  K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e39c_u.log 2>&1 || echo "FAILED u"
else
  echo "E39 rule not met (or head failed): E39c not run"
fi
echo "== queue_week2 done $(date)"
