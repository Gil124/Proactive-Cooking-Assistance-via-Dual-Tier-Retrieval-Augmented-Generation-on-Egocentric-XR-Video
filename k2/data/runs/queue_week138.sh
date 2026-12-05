#!/bin/zsh
# FU25 (Fusion session, k2/EXPERIMENTS.md FU25; requested 2026-12-05): contrast look, 3 wordings. After queue_week137.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week137.log; do sleep 120; done
for p in 1 2 3; do
  echo "== FU25 wording $p $(date)"
  E125_PROMPT=$p uv run python scripts/fusion/fu25_contrast.py look > data/runs/fu25_p$p.log 2>&1 || { echo "FAILED FU25 wording $p"; tail -5 data/runs/fu25_p$p.log; continue; }
  grep -v -i "redirect\|loading weights" data/runs/fu25_p$p.log | sed 's/^== done/FU25 wording finished/' | tail -3
done
echo "== done $(date)"
