#!/bin/bash
# E87 (k2/EXPERIMENTS.md): the 9B, one question per call, on the dual-tier read whose content tier ranks K2's lines by
# MiniLM similarity (K2_RETRIEVE=emb) instead of shared words; dense memory with the step log; paired bootstrap.
cd "$(dirname "$0")/.."
echo "== retrieve emb e70_dense_step $(date)"
K2_SINGLE=1 K2_RETRIEVE=emb K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e70_dense_step --workers 1 \
  > data/runs/e87_e70_dense_step.log 2>&1 || { echo FAILED; exit 1; }
sed -n 7p results/runs/e70_dense_step/understanding.Lqwen359bmlx4bitsre.md | cut -c1-200
E73_PAIRS=e87 uv run python scripts/e73_paired.py | tail -5
uv run python scripts/e83_types.py e87 e70_dense_step@qwen359bmlx4bitsre e70_dense_step@qwen359bmlx4bits | tail -7
uv run python scripts/e83_types.py e87_vs_e85 e70_dense_step@qwen359bmlx4bitsre e70_dense_step@qwen359bmlx4bitsr | tail -7
echo "== done $(date)"
