# k2 — replay benchmark

Step 5 of [`Notes/11-k2-plan.md`](../Notes/11-k2-plan.md). Evaluation protocol:
[`Notes/12-k2-evaluation.md`](../Notes/12-k2-evaluation.md). Candidates:
[`Notes/13-k2-model-candidates.md`](../Notes/13-k2-model-candidates.md).

Decode a video at ~8 fps → Proactive Gate (SSIM + ViT depth score) → **K2 observer** → per-frame
observations → **K2 memory** (what happened, when) → **Fusion alignment** with K1 → metrics and
overlay videos for manual review.

**K2 does not know K1** (`Notes/04-architecture.md` §4.5, 2026-10-25). Models report what they
see in their own form: VLMs in words (`config/k2_observe.yaml`), encoders as embeddings, the
floor as measures. Only the Fusion side (`fusion_align.py`, `config/fusion_vocab.yaml`) uses
K1's vocabulary.

```bash
uv sync
uv run k2 fetch                                  # CaptainCook4D egg recordings (33, 360p, ~5 GB)
uv run k2 models                                 # registry: config/models.yaml
uv run k2 run --model minimum --run devA         # dev split by default
uv run k2 post --run devA                        # K2 memory + Fusion alignment (render/eval do it too)
uv run k2 merge --runs devA,devB --into devAll   # models from Mac, MLX, OpenRouter in one comparison
uv run k2 render --run devAll                    # overlay videos + side-by-side grid
uv run k2 eval --run devAll                      # data/runs/devAll/eval/report.md
uv run k2 review                                 # watch and rate each model
```

## Records

| File | What |
|---|---|
| [`EXPERIMENTS.md`](EXPERIMENTS.md) | Every experiment: question, setup, command, numbers, decision, artifacts |
| [`CHANGELOG.md`](CHANGELOG.md) | Changes to code, configuration and decisions |
| [`TODO.md`](TODO.md) | Status, author steps, open items |
| `results/` (committed) | Reports and run metadata from `k2 eval`, `k2 gate-eval`, `scripts/` |

Update the three files in the same commit as the change or result they describe.

## Files

| Path | What |
|---|---|
| `config/models.yaml` | Model registry. Add a model here; nothing else changes |
| `config/k2_observe.yaml` | What K2 asks VLMs about the world (no K1 words) |
| `config/k2_memory.yaml` | When K2 starts a new segment (what happened, when) |
| `config/fusion_vocab.yaml` | Fusion side: K1 labels as plain descriptions, for alignment |
| `config/label_map.yaml` | Egg-state labels; CaptainCook4D steps → K1 action classes (frozen) |
| `config/gate.yaml` | Gate thresholds (signals cached, so sweeps need no re-run) |
| `config/splits.yaml` | Dev / test by cook, fixed before any run |
| `data/runs/{run}/{model}/` | `{video}.jsonl` observations, `.emb.npy` embeddings, `.memory.json` K2 memory, `.aligned.jsonl` Fusion alignment |
| `data/runs/{run}/` | `meta.json`, `gate/`, `videos/`, `eval/` |
| `data/review/ratings.jsonl` | Manual ratings from `k2 review` (committed) |

## What is scored today

- **Step recognition** against CaptainCook4D's steps, mapped to K1 action classes.
- **Gate**: frames dropped, onset recall, longest gap.
- **Latency**: recorded on every call; reportable only from CUDA runs on the RTX 5090.
- **Egg state: not scored** until egg-state gold exists (Notes/12 annotation format). The
  report shows the predicted egg label per gold step as a sanity view, and the overlay videos
  are for manual judgement.

## Running on the RTX 5090

```bash
uv sync --extra cuda          # bitsandbytes for 4-bit VLMs; CUDA >= 12.8 PyTorch for Blackwell
uv run k2 run --model minimum --model qwen35_4b --run 5090-devA
K2_PRECISION=4bit uv run k2 run --model gemma4_e4b --run 5090-devA-4bit
```

Models marked `device: cuda` are skipped elsewhere and listed under "Not run" in the report.
`needs_probe` models wait for egg-state gold on dev; `todo` models need an adapter
(VidOSC, DART). The proprietary ceiling sends frames to an external API and runs only with
`K2_ALLOW_API=1`.
