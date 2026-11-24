#!/bin/zsh
# E160a / E160b (k2/EXPERIMENTS.md): retrieve-then-look with SigLIP 2 as the retriever (when, order). One GPU job.
cd "$(dirname "$0")/.."
echo "== e160a when, siglip2 retrieval $(date)"
E154_ENC=siglip2 uv run python scripts/e154_when_retrieve.py > data/runs/e160a.log 2>&1 || { echo FAILED; exit 1; }
tail -2 data/runs/e160a.log
echo "== e160b order, siglip2 retrieval $(date)"
E154_ENC=siglip2 uv run python scripts/e158_order_retrieve.py > data/runs/e160b.log 2>&1 || { echo FAILED; exit 1; }
tail -2 data/runs/e160b.log
echo "== done $(date)"
