#!/bin/zsh
# FU27 (Fusion session, k2/EXPERIMENTS.md FU27; requested 2026-12-05): unprompted error alerts by P(yes), 3 wordings. After queue_week138.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week138.log; do sleep 120; done
for p in 1 2 3; do
  echo "== FU27 wording $p $(date)"
  FU27_PROMPT=$p uv run python scripts/fusion/fu27_error_pyes.py look > data/runs/fu27_p$p.log 2>&1 || { echo "FAILED FU27 wording $p"; tail -5 data/runs/fu27_p$p.log; continue; }
  grep -v -i "redirect\|loading weights" data/runs/fu27_p$p.log | sed 's/^== done/FU27 wording finished/' | tail -3
done
echo "== done $(date)"
