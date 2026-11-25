#!/bin/zsh
# E177 (k2/EXPERIMENTS.md): note-truth judge check; Gemma 4 E4B judges the author's 56 segments (local, author's standard). One GPU job.
cd "$(dirname "$0")/.."
echo "== e177 $(date)"
uv run python scripts/e20_note_truth.py --judge local:lmstudio-community/gemma-4-E4B-it-MLX-4bit --run dev06b --standard author --only-author-keys > data/runs/e177.log 2>&1 || { echo FAILED; tail -5 data/runs/e177.log; exit 1; }
uv run python scripts/e177_note_judge_check.py >> data/runs/e177.log 2>&1 || { echo FAILED; exit 1; }
tail -2 data/runs/e177.log
echo "== done $(date)"
