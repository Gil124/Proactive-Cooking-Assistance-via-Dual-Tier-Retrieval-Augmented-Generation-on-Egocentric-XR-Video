#!/bin/zsh
# FU24 (Fusion session, k2/EXPERIMENTS.md FU24; requested 2026-12-05): 75 one-token looks over black frames, 3 wordings. After queue_week136.
cd "$(dirname $0)/../.."
until grep -qE "^== done|FAILED" data/runs/queue_week136.log; do sleep 120; done
for p in 1 2 3; do
  echo "== FU24 wording $p $(date)"
  E125_PROMPT=$p uv run python scripts/fusion/fu24_blind.py look > data/runs/fu24_p$p.log 2>&1 || { echo "FAILED FU24 wording $p"; tail -5 data/runs/fu24_p$p.log; continue; }
  grep -v -i "redirect\|loading weights" data/runs/fu24_p$p.log | sed 's/^== done/FU24 wording finished/' | tail -3
done
echo "== done $(date)"
