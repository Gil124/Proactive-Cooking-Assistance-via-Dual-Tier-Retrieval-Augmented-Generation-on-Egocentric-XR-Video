#!/bin/zsh
# Week plan: E44c (2) Qwen3-VL-Embedding-2B features (MPS), then FU9 head, E44 arms (a)/(b)/(b'), tracker on (a) and (b').
cd "$(dirname "$0")/.."
E=qwen3vl_emb2b
echo "== E44c (2) embed $(date)"
uv run python scripts/e44c_qwen3vl_embed.py > data/runs/e44c2_embed.log 2>&1 || { echo "FAILED embed"; tail -5 data/runs/e44c2_embed.log; exit 1; }
grep " ms$" data/runs/e44c2_embed.log | tail -3
uv run python scripts/fusion/fu9_soft.py $E > data/runs/e44c2_fu9.log 2>&1 || echo "FAILED fu9"
uv run python scripts/fusion/e44_retrieval.py $E > data/runs/e44c2_ret.log 2>&1 || echo "FAILED ret"
for a in a b2; do
  uv run python scripts/fusion/fu9_soft.py $E post:data/e44_post/${E}_$a > data/runs/e44c2_fu9_$a.log 2>&1 || echo "FAILED fu9 $a"
done
echo "== queue_week5 done $(date)"
