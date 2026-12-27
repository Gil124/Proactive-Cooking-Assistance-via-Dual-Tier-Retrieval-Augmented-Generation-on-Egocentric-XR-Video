#!/bin/zsh
# E223 (EXPERIMENTS.md E223): Meta's V-JEPA 2 as take / put specialist, all 39 dev videos, then the score. GPU ≈ 4 h.
cd "$(dirname $0)/../.."
echo "== E223 $(date)"
if uv run python scripts/e223_vjepa_motion.py look > data/runs/e223_look.log 2>&1; then
  grep -c looks data/runs/e223_look.log
  uv run python scripts/e223_vjepa_motion.py score > data/runs/e223_score.log 2>&1 || echo "FAILED E223 score"
  grep -v -i "redirect\|loading weights" data/runs/e223_score.log
else
  echo "FAILED E223 look"; tail -5 data/runs/e223_look.log
fi
echo "== done $(date)"
