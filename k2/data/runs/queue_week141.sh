#!/bin/zsh
# FU30 (Fusion session, k2/EXPERIMENTS.md FU30, commit 12b2878; requested 2026-12-05, GPU ≈ 30 min): the confirming look's
# doubtful window seen wider (6 frames over 12 s). After queue_week139; queue_week140 now waits for this queue.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week139.log; do sleep 120; done
echo "== FU30 smoke $(date)"
uv run python scripts/fusion/fu30_wide.py look --smoke > data/runs/fu30_smoke.log 2>&1 || { echo "FAILED FU30 smoke"; tail -5 data/runs/fu30_smoke.log; echo "== done $(date)"; exit 1; }
grep -v -i "redirect\|loading weights" data/runs/fu30_smoke.log | sed 's/^== done/FU30 smoke finished/' | tail -3
for p in 1 2 3; do
  echo "== FU30 wording $p $(date)"
  E125_PROMPT=$p uv run python scripts/fusion/fu30_wide.py look > data/runs/fu30_p$p.log 2>&1 || { echo "FAILED FU30 wording $p"; tail -5 data/runs/fu30_p$p.log; continue; }
  grep -v -i "redirect\|loading weights" data/runs/fu30_p$p.log | sed 's/^== done/FU30 wording finished/' | tail -3
done
echo "== done $(date)"
