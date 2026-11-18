"""E42 (1): the 4B observer's hidden states over its own notes, for a truth probe (k2/EXPERIMENTS.md E42). No API.

For every call of K2 v3 (`dev38_clean`, variant food_any) that opens a judged segment (local judge,
data/e20/judgments_dev38_clean_…), the exact prompt is rebuilt (the E21 menu replayed from the run's
own Thing lines), and the frame + prompt + the note the model wrote are run once, teacher-forced,
through Qwen3.5 4B (mlx-vlm). Saved per call: the residual stream after layers 8 / 16 / 24 and the final
norm, mean-pooled over the Action line's tokens and over the Food line's tokens.
Writes data/e42/states.npz. `--smoke`: 3 calls, also regenerates greedily to check the replay is exact.
Usage: uv run python scripts/e42_probe_states.py [--smoke]
"""
import json
import sys
from pathlib import Path

import mlx.core as mx
import numpy as np
from PIL import Image

sys.path.insert(0, "src")
from k2_bench.anchor import Registry  # noqa: E402
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.models.vlm import observe_config  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

RUN, M = "dev38_clean", "qwen35_4b_mlx4"
J = Path(f"data/e20/judgments_{RUN}_{M}_author_Lqwen359bmlx4bit.jsonl")
LAYERS = [8, 16, 24]  # 0-based indices into the 32 decoder layers; plus the final norm output
OUT = Path("data/e42/states.npz")


def prompts(vid, cfg):
    """(row index, t, prompt, raw answer) for every call of the run, menu replayed as the run built it."""
    reg, out = Registry(**cfg["anchor"]), []
    rows = [json.loads(x) for x in open(f"data/runs/{RUN}/{M}/{vid}.jsonl")]
    for i, r in enumerate(rows):
        if not r.get("called"):
            continue
        txt = r["obs"]["text"]
        out.append((i, r["t"], cfg["vlm_prompt"].replace("{menu}", reg.menu(r["t"])), txt.get("raw", "")))
        if "thing" in txt:  # a failed call has no fields and leaves the registry alone (vlm.py)
            reg.update(r["t"], txt.get("thing", ""))
    return out


def main():
    from mlx_vlm import generate, load
    from mlx_vlm.prompt_utils import apply_chat_template
    from mlx_vlm.utils import prepare_inputs

    smoke = "--smoke" in sys.argv
    cfg = observe_config("food_any")
    model, proc = load("mlx-community/Qwen3.5-4B-MLX-4bit")
    tok = proc.tokenizer if hasattr(proc, "tokenizer") else proc
    segs = [json.loads(x) for x in open(J)]
    by_vid = {}
    for s in segs:
        by_vid.setdefault(s["vid"], []).append(s)
    keys, feats, meta = [], {f"{ln}_{L}": [] for ln in ("action", "food") for L in LAYERS + ["norm"]}, []
    done = 0
    for vid, ss in by_vid.items():
        calls = prompts(vid, cfg)
        want = {}
        for s in ss:  # the call that opened the segment (nearest call to its start, as E32b)
            c = min(calls, key=lambda c: abs(c[1] - s["a"]))
            want.setdefault(c[0], []).append((s, c))
        for i, (t, frame) in enumerate(sample_frames(captaincook4d.video_path(vid), 4.0)):
            if i not in want:
                continue
            _, tc, prompt, raw = want[i][0][1]
            assert abs(t - tc) < 1e-3, (vid, i, t, tc)
            img = Image.fromarray(frame)
            chat = apply_chat_template(proc, model.config, prompt, num_images=1)
            if smoke:
                g = generate(model, proc, chat, image=[img], max_tokens=cfg["vlm_max_tokens"], temperature=0.0, verbose=False)
                print("replay exact:", getattr(g, "text", g).strip()[:400] == raw, "|", raw[:80].replace("\n", " / "))
            x = prepare_inputs(proc, images=[img], prompts=[chat], image_token_index=model.config.image_token_index)
            ans = tok.encode(raw, add_special_tokens=False)
            ids = mx.concatenate([x["input_ids"], mx.array([ans], dtype=x["input_ids"].dtype)], 1)
            n0 = x["input_ids"].shape[1]
            emb = model.get_input_embeddings(ids, x["pixel_values"], mask=None, image_grid_thw=x["image_grid_thw"])
            kw = {k: v for k, v in emb.to_dict().items() if k != "inputs_embeds" and v is not None}
            out = model.language_model(ids, inputs_embeds=emb.inputs_embeds, capture_layer_ids=LAYERS,
                                       return_hidden=True, image_grid_thw=x["image_grid_thw"], **kw)
            hs = out.hidden_states  # LAYERS in order, then the final norm output
            # token span of each line: decode the answer prefix token by token
            spans, text = {"food": [], "action": []}, ""
            for k, a in enumerate(ans):
                line = text.rsplit("\n", 1)[-1].split(":", 1)[0].strip().lower()
                if line in spans and ":" in text.rsplit("\n", 1)[-1]:
                    spans[line].append(n0 + k)
                text = tok.decode(ans[:k + 1])
            for ln, pos in spans.items():
                for L, h in zip(LAYERS + ["norm"], hs):
                    v = mx.mean(h[0, pos].astype(mx.float32), axis=0) if pos else mx.zeros(h.shape[-1])
                    feats[f"{ln}_{L}"].append(np.array(v))
            for s, _ in want[i]:
                keys.append(s["key"])
            meta.append({"vid": vid, "row": i, "t": t, "segs": [s["key"] for s, _ in want[i]],
                         "n_action": len(spans["action"]), "n_food": len(spans["food"])})
            done += 1
            print(vid, f"{t:.1f}", len(spans["action"]), len(spans["food"]), flush=True)
            if smoke and done == 3:
                return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez(OUT, **{k: np.stack(v).astype(np.float16) for k, v in feats.items()},
             meta=np.array(json.dumps(meta)))
    print("wrote", OUT, done, "calls for", len(keys), "segments")


if __name__ == "__main__":
    main()
