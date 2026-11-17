"""E18: look again at kept frames when asked (EXPERIMENTS.md E18). Needs E15e's keyframes
(data/keyframes) and, for arm s, SigLIP 2 frame embeddings (data/emb/siglip2_so400m).

For each dev question: `now` -> the 3 kept frames nearest its time; others -> top 3 kept frames by
text-to-frame similarity with the question text (frames >= 10 s apart). Each fetched frame is
described once by Qwen3.5 4B MLX with a generic prompt that never sees the question. The lines go
to {video}.look.json in a copy of dev06b's Qwen3.5 4B run (data/runs/dev18{s,g}); then
  K2_READER_LOG=look uv run k2 understand --run dev18s --passes 3
Usage: uv run --extra light --extra mlx python scripts/e18_look_again.py --arm s|g
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "src")
from k2_bench.models import load_model  # noqa: E402
from k2_bench.understanding import questions  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--arm", choices=["s", "g"], required=True)
ap.add_argument("--k", type=int, default=3)
args = ap.parse_args()
SRC, MID = Path("data/runs/dev06b"), "qwen35_4b_mlx4"
OUT = Path(f"data/runs/dev18{args.arm}")
KF = Path("data/keyframes")
DESC = Path("data/keyframes/descriptions_qwen35_4b.json")  # shared by both arms
PROMPT = ("You are looking through the eyes of a person cooking. In at most 15 words: what is "
          "the person doing, and with which food or object?")

meta = json.loads((SRC / "meta.json").read_text())
videos = meta["videos"]
meta.update(run_id=OUT.name, models={MID: meta["models"][MID]},
            note=f"E18{args.arm}: dev06b memory + kept frames looked at again ({args.k} per question)")
(OUT / MID).mkdir(parents=True, exist_ok=True)
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
shutil.copytree(SRC / "gate", OUT / "gate", dirs_exist_ok=True)
for v in videos:
    for suf in (".jsonl", ".aligned.jsonl", ".memory.json"):
        shutil.copy2(SRC / MID / f"{v}{suf}", OUT / MID / f"{v}{suf}")


def frames(v):
    files = sorted((KF / v).glob("*.jpg"))
    return np.array([float(f.stem) for f in files]), files


def query_text(q):
    t = re.sub(r"Answer yes or no\.?|Answer (A|B)\.?", "", q["question"]).strip()
    return t


# --- frame and query embeddings for retrieval
if args.arm == "s":
    enc = load_model("siglip2_so400m", "mps")
    femb = {v: np.load(Path("data/emb/siglip2_so400m") / f"{v}.npz") for v in videos}
    fvec = {v: femb[v]["e"] / np.linalg.norm(femb[v]["e"], axis=1, keepdims=True) for v in videos}
    embed_q = lambda texts: enc.embed_text(texts)  # noqa: E731
else:
    from sentence_transformers import SentenceTransformer

    st = SentenceTransformer("google/embeddinggemma-2", device="mps",
                             config_kwargs={"audio_config": None})
    fvec = {}
    for v in videos:
        dest = Path("data/emb/embeddinggemma2") / f"{v}.npz"
        if not dest.exists():
            _, files = frames(v)
            e = st.encode([{"image": [str(f)]} for f in files], normalize_embeddings=True,
                          batch_size=16)
            dest.parent.mkdir(parents=True, exist_ok=True)
            np.savez(dest, t=frames(v)[0], e=e)
        fvec[v] = np.load(dest)["e"]
    embed_q = lambda texts: st.encode(texts, prompt_name="SearchQuery",  # noqa: E731
                                      normalize_embeddings=True)

# --- retrieval
picked: dict[str, set[float]] = {v: set() for v in videos}
by_vid: dict[str, list] = {}
for q in questions("dev"):
    if q["video"] in picked:
        by_vid.setdefault(q["video"], []).append(q)
for v, qs in by_vid.items():
    ts, _ = frames(v)
    for q in [q for q in qs if q["type"] == "now"]:
        for i in np.argsort(np.abs(ts - q["t"]))[: args.k]:
            picked[v].add(float(ts[i]))
    rest = [q for q in qs if q["type"] != "now"]
    if rest:
        sims = fvec[v] @ np.asarray(embed_q([query_text(q) for q in rest])).T
        for j in range(len(rest)):
            chosen = []
            for i in np.argsort(-sims[:, j]):
                if all(abs(ts[i] - c) >= 10 for c in chosen):
                    chosen.append(float(ts[i]))
                if len(chosen) == args.k:
                    break
            picked[v].update(chosen)
del fvec

# --- describe each picked frame once (cached across arms)
desc = json.loads(DESC.read_text()) if DESC.exists() else {}
todo = [(v, t) for v in videos for t in sorted(picked[v]) if f"{v}@{t:.3f}" not in desc]
if todo:
    vlm = load_model(MID, "mps")
    for n, (v, t) in enumerate(todo):
        img = np.asarray(Image.open(KF / v / f"{t:09.3f}.jpg").convert("RGB"))
        desc[f"{v}@{t:.3f}"] = " ".join(vlm._ask(img, PROMPT).split())[:200]
        if n % 50 == 0:
            DESC.write_text(json.dumps(desc, indent=1))
            print(f"described {n}/{len(todo)}", flush=True)
    DESC.write_text(json.dumps(desc, indent=1))
for v in videos:
    look = [[t, desc[f"{v}@{t:.3f}"]] for t in sorted(picked[v])]
    (OUT / MID / f"{v}.look.json").write_text(json.dumps(look, indent=1))
print({v: len(picked[v]) for v in videos})
print(f"total frames looked at again: {sum(len(p) for p in picked.values())}")
