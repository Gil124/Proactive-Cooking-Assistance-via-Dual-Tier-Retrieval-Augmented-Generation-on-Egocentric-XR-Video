#!/bin/zsh
# E34b: Thing line without the menu; code owns identity (thing_nomenu). Waits for queues 3-15.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend([3-9]|1[0-5])\.sh" > /dev/null; do sleep 60; done
R=dev34b
echo "== smoke $(date)"
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe thing_nomenu \
  --run ${R}_smoke --videos 22_137 --max-seconds 30 > data/runs/${R}_smoke.log 2>&1
grep -q '"item": "[a-z]' data/runs/${R}_smoke/qwen35_4b_mlx4/22_137.jsonl || { echo "SMOKE FAILED"; exit 1; }
echo "== run ${R} $(date)"
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe thing_nomenu --run ${R} \
  > data/runs/${R}.log 2>&1; echo "exit $?" >> data/runs/${R}.log
uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1
uv run python scripts/e31_recall.py dev38_clean:qwen35_4b_mlx4 dev34:qwen35_4b_mlx4 "${R}:qwen35_4b_mlx4" > data/runs/e34b_recall.log 2>&1
tail -3 data/runs/e34b_recall.log
uv run python scripts/e30b_identity_code.py dev21c dev38_clean ${R} | tail -3
echo "== judge ${R} $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --run ${R} > data/runs/e34b_judge.log 2>&1 || echo "FAILED judge"
grep "All sampled" results/e20_note_truth_${R}_*Lqwen*.md
echo "== understand ${R} $(date)"
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
uv run k2 understand --run ${R} --workers 1 > data/runs/e34b_u.log 2>&1 || echo "FAILED u"
sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-80
echo "== done $(date)"
