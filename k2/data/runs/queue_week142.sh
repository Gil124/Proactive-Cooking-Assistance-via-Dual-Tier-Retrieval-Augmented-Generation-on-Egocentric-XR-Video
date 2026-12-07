#!/bin/zsh
# E222 (EXPERIMENTS.md E222): closing audit. (b) Qwen3.5 9B in E204's form on the first 10 dev videos (smoke first),
# then (a) + (c) + (b) scored on CPU. After queue_week140 (E216).
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week140.log; do sleep 120; done
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()[:10]))" 2>/dev/null)
echo "== E222 smoke $(date)"
if uv run python scripts/e222_closing_audit.py look9b ${${=V}[1]} 120 > data/runs/e222_smoke.log 2>&1; then
  grep looks data/runs/e222_smoke.log
  echo "== E222 9B $(date)"
  for v in ${=V}; do
    uv run python scripts/e222_closing_audit.py look9b $v > data/runs/prog_last.log 2>&1 || { echo "FAILED E222 9B $v"; tail -5 data/runs/prog_last.log; break; }
    grep looks data/runs/prog_last.log
  done
else
  echo "FAILED E222 smoke"; tail -5 data/runs/e222_smoke.log
fi
echo "== E222 score $(date)"
uv run python scripts/e222_closing_audit.py score e204_defs 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
