#!/bin/zsh
# FU22 (Fusion session, k2/EXPERIMENTS.md FU22; requested 2026-12-05): K2's newest look on CaptainCook4D dev. After queue_week135.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week135.log; do sleep 120; done
echo "== FU22 smoke $(date)"
uv run python scripts/fusion/fu22_cc4d_look.py --smoke > data/runs/fu22_smoke.log 2>&1 || { echo "FAILED FU22 smoke"; tail -5 data/runs/fu22_smoke.log; exit 1; }
grep -v -i "redirect\|loading weights" data/runs/fu22_smoke.log | sed 's/^== done/FU22 smoke finished/' | tail -5
echo "== FU22 full $(date)"
uv run python scripts/fusion/fu22_cc4d_look.py > data/runs/fu22_full.log 2>&1 || { echo "FAILED FU22"; tail -5 data/runs/fu22_full.log; exit 1; }
grep -v -i "redirect\|loading weights" data/runs/fu22_full.log | sed 's/^== done/FU22 finished/' | tail -20
echo "== done $(date)"
