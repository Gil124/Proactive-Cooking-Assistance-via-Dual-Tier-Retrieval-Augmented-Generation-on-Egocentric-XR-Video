#!/bin/zsh
# E182 (2B only, after its running k2 run), then E185 (K2 on HD-EPIC: 4B / 2B, every 2 s, gate) and E187 (image size).
cd "$(dirname "$0")/.."
while pgrep -f "k2 run --model qwen35_2b_mlx4 .*e182_models" > /dev/null; do sleep 60; done
R=e182_models
echo "== E182 eval + read $(date)"
uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1 || { echo "FAILED eval"; exit 1; }
K2_SINGLE=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
  > data/runs/${R}_u.log 2>&1 || { echo "FAILED u"; exit 1; }
uv run python scripts/e182_models.py | tail -3
while pgrep -f "hd_epic_(fetch|small)\.sh" > /dev/null; do sleep 60; done
V=($(ls data/datasets/hd_epic/small/P0[34]-*.mp4 | xargs -n1 basename | sed 's/\.mp4$//'))
echo "== E185 ${#V} videos $(date)"
for v in ${V}; do
  uv run python scripts/e185_hd_epic.py gate ${v} >> data/runs/e185.log 2>&1 || { echo "FAILED gate ${v}"; exit 1; }
  uv run python scripts/e185_hd_epic.py look qwen35_4b_mlx4 ${v} >> data/runs/e185.log 2>&1 || { echo "FAILED 4B ${v}"; exit 1; }
done
for v in ${V}; do
  uv run python scripts/e185_hd_epic.py look qwen35_2b_mlx4 ${v} >> data/runs/e185.log 2>&1 || { echo "FAILED 2B ${v}"; exit 1; }
done
uv run python scripts/e185_hd_epic.py score | tail -8
echo "== E187 $(date)"
python3 -c "import json,random; v='${V}'.split(); random.Random(0).shuffle(v); json.dump(sorted(v[:12]), open('data/e185/e187_videos.json','w'))"
for v in $(python3 -c "import json; print(' '.join(json.load(open('data/e185/e187_videos.json'))))"); do
  for S in 320 224; do
    uv run python scripts/e185_hd_epic.py look qwen35_4b_mlx4 ${v} ${S} 4 >> data/runs/e187.log 2>&1 || { echo "FAILED ${S} ${v}"; exit 1; }
  done
done
uv run python scripts/e185_hd_epic.py score187 | tail -4
echo "== done $(date)"
