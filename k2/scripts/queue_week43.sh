#!/bin/zsh
# E100c (k2/EXPERIMENTS.md): the live prototype's memory (e93_live) with the fine step log from its three heads, decoded
# causally (no future frames), read as E93; compared with e93_live. One GPU job at a time.
cd "$(dirname "$0")/.."
export E100_ENCS=siglip2_so400m,dinov2_l14,qwen3vl_emb2b E100_TAG=e100c E100_SRC=e93_live E100_OUT=e100c_fine E100_CAUSAL=1
uv run python scripts/e100_fine_steps.py build || exit 1
for MODE in "K2_SINGLE=1" "K2_SINGLE=1 K2_WHEN=1"; do
  echo "== e100c_fine ${MODE} $(date)"
  env ${=MODE} K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e100c_fine --workers 1 \
    > data/runs/e100c_read_${MODE##* }.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e100_fine_steps.py compare | tail -10
echo "== done $(date)"
