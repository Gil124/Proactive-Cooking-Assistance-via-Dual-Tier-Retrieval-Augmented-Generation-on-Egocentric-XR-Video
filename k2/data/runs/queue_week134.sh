#!/bin/zsh
# Smoke tests before the observer-bottleneck chain (EXPERIMENTS.md E216, E217, E220, E221), then E218 (CPU). After E215.
cd "$(dirname $0)/../.."
until grep -qE "^== done|FAILED" data/runs/queue_week131.log; do sleep 120; done
echo "== smoke $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(videos()[0])" 2>/dev/null)
for a in back ago1; do uv run python scripts/e217_look_back.py look $a $V 120 2>&1 | grep -E "looks|Error|error" | tail -3; done
uv run python scripts/e221_probes.py look $V 120 2>&1 | grep -E "looks|Error|error" | tail -3
uv run python scripts/e220_hand_zoom.py look $V 120 2>&1 | grep -E "looks|Error|error" | tail -3
for m in qwen3vl_2b_mlx4 gemma4_e2b_mlx4; do uv run python scripts/e216_swap.py check $m 2>&1 | grep -E "reuse|failed|Error" | tail -4; done
echo "== E218 $(date)"
uv run python scripts/e218_learned_gate.py 2>&1 | grep -v -i "redirect\|loading weights" | tail -30
echo "== done $(date)"
