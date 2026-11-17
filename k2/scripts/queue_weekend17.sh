#!/bin/zsh
# E34c: split observer (offline memory), local understanding only
cd "$(dirname $0)/.."
R=dev34c
echo "== understand ${R} $(date)"
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
uv run k2 understand --run ${R} --workers 1 > data/runs/e34c_u.log 2>&1 || echo "FAILED u"
sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-80
echo "== done $(date)"
