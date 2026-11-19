#!/bin/zsh
# Week queue 8 (2026-11-19): SigLIP 2 1 fps features of the non-egg CaptainCook4D recordings (one GPU job,
# resumable; ≈ 21 h at 240 ms/frame) for E47's cross-recipe pretraining. Log: results/queue_week8.log
cd "$(dirname "$0")/.."
echo "== E47 SigLIP 2 other-recipe embedding $(date)" >> results/queue_week8.log
uv run --extra light python scripts/e39_embed.py siglip2_so400m --device mps > data/runs/e47_embed_siglip.log 2>&1
tail -1 data/runs/e47_embed_siglip.log >> results/queue_week8.log
echo "== queue_week8 done $(date)" >> results/queue_week8.log
