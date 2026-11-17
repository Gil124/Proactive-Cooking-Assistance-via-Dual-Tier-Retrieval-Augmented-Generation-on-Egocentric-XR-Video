"""E15e: which light model marks *when* best, at what cost (EXPERIMENTS.md E15e, E19).

1. Cache the E03b gate's forwarded frames of every dev video as JPEG
   (data/keyframes/{video}/{t}.jpg; also E18's kept frames).
2. Embed them with each encoder (V-JEPA 2.1: the 4 sampled frames of the last second),
   timing each forward pass -> data/emb/{encoder}/{video}.npz (t, e, ms).
3. Boundaries with E15's rule fixed before running (w = 2 s, z = 3) and F1 vs chance.
--uniform (E15e run 2): embed a steady 1 fps stream instead of the gate's frames, which are too
sparse and irregular for the rule (run 1: margin +0.09 on gate frames vs +0.16 to +0.18 for the
same encoders at 1 fps). CLIP / SigLIP 2 / DINOv2 then come from E04's 4 fps embeddings
(devmac02) taken at 1 fps; output data/emb1/, results/e15e_light_models_1fps.md.
Usage: uv run --extra light python scripts/e15e_light_models.py [--device mps|cpu] [--only ENC]
       [--uniform]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "src")
from k2_bench import segments  # noqa: E402
from k2_bench.boundaries import boundaries, score  # noqa: E402
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.models import load_model  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

GATE = Path("data/runs/dev06b/gate")
KF, EMB = Path("data/keyframes"), Path("data/emb")
ENCODERS = ["clip_l14", "siglip2_so400m", "dinov2_l14", "cradio4_so400m", "eupe_vits16",
            "eupe_vitb16", "vjepa21_vitl"]
ap = argparse.ArgumentParser()
ap.add_argument("--device", default="mps")
ap.add_argument("--only", action="append")
ap.add_argument("--uniform", action="store_true")
args = ap.parse_args()
if args.uniform:
    EMB = Path("data/emb1")
videos = json.loads(Path("data/runs/dev06b/meta.json").read_text())["videos"]


def cache_keyframes(vid):
    out = KF / vid
    if out.exists() and any(out.iterdir()):
        return
    out.mkdir(parents=True, exist_ok=True)
    fwd = json.loads((GATE / f"{vid}.json").read_text())["forwarded"]
    for i, (t, frame) in enumerate(sample_frames(captaincook4d.video_path(vid), 4.0)):
        if i < len(fwd) and fwd[i]:
            Image.fromarray(frame).save(out / f"{t:09.3f}.jpg", quality=90)


def keyframes(vid):
    files = sorted((KF / vid).glob("*.jpg"))
    return [float(f.stem) for f in files], files


def uniform_frames(vid):
    """Every 4th frame of the 4 fps decode (1 fps), with the 4 frames up to it (V-JEPA's clip)."""
    buf = []
    for i, (t, frame) in enumerate(sample_frames(captaincook4d.video_path(vid), 4.0)):
        buf = (buf + [frame])[-4:]
        if i % 4 == 3:
            yield t, buf


def from_devmac02(enc, vid):
    run = Path("data/runs/devmac02") / enc
    rows = [r for r in map(json.loads, open(run / f"{vid}.jsonl")) if "emb_i" in r]
    e = np.load(run / f"{vid}.emb.npy").astype(np.float32)
    t = np.array([r["t"] for r in rows])
    keep = np.unique(np.searchsorted(t, np.arange(0, t[-1], 1.0)).clip(0, len(t) - 1))
    ms = np.array([r["ms"] for r in rows])[keep]
    dest = EMB / enc / f"{vid}.npz"
    dest.parent.mkdir(parents=True, exist_ok=True)
    np.savez(dest, t=t[keep], e=e[[rows[i]["emb_i"] for i in keep]], ms=ms)


def embed_images(enc):
    if args.uniform and enc in ("clip_l14", "siglip2_so400m", "dinov2_l14"):
        for vid in videos:
            from_devmac02(enc, vid)
        return
    model = load_model(enc, args.device)
    for vid in videos:
        dest = EMB / enc / f"{vid}.npz"
        if dest.exists():
            continue
        ts, es, ms = [], [], []
        src = (((t, buf[-1]) for t, buf in uniform_frames(vid)) if args.uniform else
               ((t, np.asarray(Image.open(f).convert("RGB"))) for t, f in zip(*keyframes(vid))))
        for t, frame in src:
            t0 = time.perf_counter()
            es.append(model.observe(frame).emb)
            ms.append((time.perf_counter() - t0) * 1000)
            ts.append(t)
        dest.parent.mkdir(parents=True, exist_ok=True)
        np.savez(dest, t=np.array(ts), e=np.array(es), ms=np.array(ms))
        print(enc, vid, len(ts), f"{np.median(ms):.0f} ms", flush=True)


def embed_vjepa():
    from k2_bench.models.encoders import VJepaClipEncoder

    model = VJepaClipEncoder("vjepa2_1_vit_large_384", args.device)
    for vid in videos:
        dest = EMB / "vjepa21_vitl" / f"{vid}.npz"
        if dest.exists():
            continue
        fwd = json.loads((GATE / f"{vid}.json").read_text())["forwarded"]
        buf, ts, es, ms = [], [], [], []
        clips = (uniform_frames(vid) if args.uniform else
                 _gate_clips(vid, fwd))
        for t, buf in clips:
            if len(buf) == 4:
                t0 = time.perf_counter()
                es.append(model.embed_clip(buf))
                ms.append((time.perf_counter() - t0) * 1000)
                ts.append(t)
        dest.parent.mkdir(parents=True, exist_ok=True)
        np.savez(dest, t=np.array(ts), e=np.array(es), ms=np.array(ms))
        print("vjepa21_vitl", vid, len(ts), f"{np.median(ms):.0f} ms", flush=True)


def _gate_clips(vid, fwd):
    buf = []
    for i, (t, frame) in enumerate(sample_frames(captaincook4d.video_path(vid), 4.0)):
        buf = (buf + [frame])[-4:]
        if i < len(fwd) and fwd[i]:
            yield t, buf


for vid in videos:
    cache_keyframes(vid)
gold = {v: [s["t_start"] for s in segs[1:]] for v, segs in segments.load().items()}
rows = []
for enc in args.only or ENCODERS:
    try:
        embed_vjepa() if enc == "vjepa21_vitl" else embed_images(enc)
    except Exception as e:  # report and go on: one failed loader must not stop the bake-off
        print(f"{enc}: FAILED {type(e).__name__}: {e}", flush=True)
        continue
    data = {v: np.load(EMB / enc / f"{v}.npz") for v in videos}
    ends = {v: float(d["t"][-1]) for v, d in data.items()}
    b = {}
    for v, d in data.items():
        e = d["e"] / (np.linalg.norm(d["e"], axis=1, keepdims=True) + 1e-8)
        b[v] = boundaries(d["t"], e, w=2.0, z=3.0)
    r = score(b, ends, gold)
    ms = np.median(np.concatenate([d["ms"] for d in data.values()]))
    rows.append((enc, r, ms, sum(len(d["t"]) for d in data.values())))
    print(f"{enc}: F1±5 {r[5.0]['f1']:.2f} (chance {r[5.0]['chance']:.2f}), {ms:.0f} ms", flush=True)

lines = ["| Light model | Frames | ms / frame (Mac, indicative) | Boundaries / min | F1 ±2 s (chance) "
         "| F1 ±5 s (chance) | Margin ±5 s |", "|---|---|---|---|---|---|---|"]
for enc, r, ms, n in rows:
    lines.append(f"| {enc} | {n} | {ms:.0f} | {r['per_min']:.1f} | {r[2.0]['f1']:.2f} "
                 f"({r[2.0]['chance']:.2f}) | {r[5.0]['f1']:.2f} ({r[5.0]['chance']:.2f}) | "
                 f"{r[5.0]['f1'] - r[5.0]['chance']:+.2f} |")
out = Path("results/e15e_light_models_1fps.md" if args.uniform else "results/e15e_light_models.md")
out.write_text("\n".join(lines) + "\n")
print(out.read_text())
