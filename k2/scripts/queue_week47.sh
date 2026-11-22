#!/bin/zsh
# E104 (k2/EXPERIMENTS.md): zero-shot fine step log — embed the recipes' sub-step texts with Qwen3-VL-Embedding (MPS),
# then the CPU evaluation against the live memory's reader. One GPU job at a time.
cd "$(dirname "$0")/.."
echo "== e104 embed $(date)"
uv run python scripts/e104_zeroshot.py embed > data/runs/e104_embed.log 2>&1 || { echo FAILED; exit 1; }
tail -1 data/runs/e104_embed.log
uv run python scripts/e104_zeroshot.py eval | tail -9
echo "== done $(date)"
