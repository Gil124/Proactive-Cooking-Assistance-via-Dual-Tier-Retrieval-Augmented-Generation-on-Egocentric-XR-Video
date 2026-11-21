#!/bin/bash
# E91 (k2/EXPERIMENTS.md): the 9B, one question per call on the full log, presence and error questions only, with a
# 0-100 likelihood (K2_LIKELY=1); dense memory with and without the step log; AUROC and LOVO-threshold balanced accuracy.
# (E90, withdrawn before any result, used this file name first.)
cd "$(dirname "$0")/.."
for R in e70_dense_step dev38_clean; do
  echo "== likelihood ${R} $(date)"
  K2_SINGLE=1 K2_LIKELY=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e91_${R}.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e91_likely.py | tail -8
echo "== done $(date)"
