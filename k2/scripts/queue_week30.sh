#!/bin/bash
# E86 (k2/EXPERIMENTS.md): the 4B (the observer's own model) as the dual-tier question reader on the dense memory with
# the step log, one question per call; objective-score paired bootstrap against the 9B; seconds per question.
cd "$(dirname "$0")/.."
echo "== 4B retrieve e70_dense_step $(date)"
K2_SINGLE=1 K2_RETRIEVE=1 K2_READER=local:mlx-community/Qwen3.5-4B-MLX-4bit uv run k2 understand --run e70_dense_step --workers 1 \
  > data/runs/e86_e70_dense_step.log 2>&1 || { echo FAILED; exit 1; }
sed -n 7p results/runs/e70_dense_step/understanding.Lqwen354bmlx4bitsr.md | cut -c1-200
E73_PAIRS=e86 E73_OBJ=1 uv run python scripts/e73_paired.py | tail -5
uv run python - <<'P'
import glob, json, numpy as np
s = [x for f in glob.glob("data/runs/e70_dense_step/qwen35_4b_mlx4/*.understanding.Lqwen354bmlx4bitsr.json")
     for x in json.load(open(f)).get("reader_secs", [])]
print(f"4B reader seconds per question: n {len(s)}, median {np.median(s):.2f}, p95 {np.percentile(s, 95):.2f}, max {max(s):.2f}")
P
echo "== done $(date)"
