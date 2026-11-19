#!/bin/zsh
# Week queue 17 (k2/EXPERIMENTS.md E72): a second independent read of dev38_clean and e70_dense_step (local 9B reader).
# Pass 1 is cached; the single-pass result files are kept as *.pass1.{md,json} first.
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in dev38_clean e70_dense_step; do
  echo "== ${R} $(date)"
  for x in md json; do
    [[ -f results/runs/${R}/understanding.Lqwen359bmlx4bit.pass1.${x} ]] || \
      cp results/runs/${R}/understanding.Lqwen359bmlx4bit.${x} results/runs/${R}/understanding.Lqwen359bmlx4bit.pass1.${x}
  done
  uv run k2 understand --run ${R} --workers 1 --passes 2 > data/runs/${R}_p2_u.log 2>&1 || echo "FAILED ${R}"
  sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-160
done
echo "== done $(date)"
