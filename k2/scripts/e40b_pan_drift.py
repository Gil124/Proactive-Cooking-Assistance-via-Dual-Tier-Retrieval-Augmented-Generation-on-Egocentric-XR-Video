"""E40b: doneness as drift of the *pan region* since the pour (k2/EXPERIMENTS.md E40b). No VLM, no API. Mac (MPS).

E40's cases (dev videos with `eggs_into_pan` and a later `cook`). At the 1 fps times of data/emb1/siglip2_so400m
in [pour, cook end + 60 s]: OWLv2 [google/owlv2-base-patch16-ensemble] "a frying pan" (score ≥ 0.1); first
frame = top box with both sides ≥ 0.12 × width, then the top box whose centre is within 0.3 × width of the last one (tracks the egg pan, not a
second pan), else none (lost 3 s → re-acquire). Crop = inner 70 % of the box (pan surface, less rim / handle). Signals on the crop:
SigLIP 2 so400m and DINOv2-L embeddings, mean + std of CIELAB. Writes data/e40b/{v}.npz (t, found, boxes,
siglip, dino, lab). Scoring: `--score` → results/e40b_pan_drift.md.
Usage: uv run python scripts/e40b_pan_drift.py [--smoke OUTDIR] | --score
"""
import csv
import sys
import time
from pathlib import Path

import numpy as np

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
OUT = Path("data/e40b")
OWL = "google/owlv2-base-patch16-ensemble"
TAIL, REF, MED, FRAC, INNER, MIN_SIDE = 60, 5, 9, 0.9, 0.7, 0.12


def cases():
    seg = {v: [] for v in DEV}
    for r in csv.DictReader(open(D / "segments.csv")):
        if r["video_id"] in DEV:
            seg[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), r["label"], r["source_label"]))
    out = []
    for v in DEV:  # as E40
        pours = [s for s in seg[v] if s[2] == "eggs_into_pan"]
        cooks = [s for s in seg[v] if s[2] == "cook"]
        if not pours or not cooks:
            continue
        p0 = pours[0][0]
        after = [s for s in cooks if s[1] > p0]
        if after:
            out.append({"v": v, "pour": p0, "cook_end": max(s[1] for s in after)})
    return out


def lab_stats(rgb):
    from skimage.color import rgb2lab
    L = rgb2lab(rgb.astype(np.float32) / 255.0).reshape(-1, 3)
    return np.concatenate([L.mean(0), L.std(0)])


def extract(smoke=None):
    import torch
    from PIL import Image
    from transformers import Owlv2ForObjectDetection, Owlv2Processor

    sys.path.insert(0, "src")
    from k2_bench.datasets import captaincook4d
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames

    dev = "mps"
    proc = Owlv2Processor.from_pretrained(OWL)
    owl = Owlv2ForObjectDetection.from_pretrained(OWL, use_safetensors=True).to(dev).eval()
    enc = {"siglip": load_model("siglip2_so400m", dev), "dino": load_model("dinov2_l14", dev)}
    OUT.mkdir(parents=True, exist_ok=True)
    for c in cases()[:1] if smoke else cases():
        v = c["v"]
        if not smoke and (OUT / f"{v}.npz").exists():
            continue
        T = np.load(f"data/emb1/siglip2_so400m/{v}.npz")["t"]
        T = T[(T >= c["pour"]) & (T <= c["cook_end"] + TAIL)]
        rec = {k: [] for k in ("t", "found", "boxes", "siglip", "dino", "lab")}
        last, miss, ms, done = None, 0, [], set()
        for t, frame in sample_frames(captaincook4d.video_path(v), 4.0):
            if t > T[-1] + 1:
                break
            k = int(np.argmin(np.abs(T - t)))
            if abs(T[k] - t) > 0.01 or k in done:
                continue
            done.add(k)
            t0 = time.perf_counter()
            h, w = frame.shape[:2]
            with torch.no_grad():
                x = proc(text=[["a photo of a frying pan"]], images=Image.fromarray(frame), return_tensors="pt").to(dev)
                r = proc.post_process_grounded_object_detection(owl(**x), threshold=0.1,
                                                                target_sizes=torch.tensor([[max(h, w), max(h, w)]]))[0]
            sc, bx = r["scores"].cpu().numpy(), r["boxes"].cpu().numpy()
            b = None
            for j in np.argsort(-sc):
                cx = (bx[j, 0] + bx[j, 2]) / 2
                cy = (bx[j, 1] + bx[j, 3]) / 2
                if min(bx[j, 2] - bx[j, 0], bx[j, 3] - bx[j, 1]) < MIN_SIDE * w:
                    continue
                if last is None or np.hypot(cx - last[0], cy - last[1]) <= 0.3 * w:
                    b, last, miss = bx[j], (cx, cy), 0
                    break
            if b is None:
                miss += 1
                if miss >= 3:
                    last = None  # lost for 3 s: re-acquire the top box
            rec["t"].append(T[k])
            rec["found"].append(b is not None)
            if b is None:
                rec["boxes"].append(np.zeros(4))
                for s in ("siglip", "dino", "lab"):
                    rec[s].append(None)
                continue
            x0, y0, x1, y1 = b
            mx, my = (1 - INNER) / 2 * (x1 - x0), (1 - INNER) / 2 * (y1 - y0)
            bb = [int(max(0, x0 + mx)), int(max(0, y0 + my)), int(min(w, x1 - mx)), int(min(h, y1 - my))]
            crop = frame[bb[1]:bb[3], bb[0]:bb[2]]
            rec["boxes"].append(np.array(bb))
            for s, m in enc.items():
                rec[s].append(m.observe(crop).emb)
            rec["lab"].append(lab_stats(crop))
            ms.append((time.perf_counter() - t0) * 1000)
            if smoke:
                Image.fromarray(crop).save(f"{smoke}/{v}_{T[k] - c['pour']:04.0f}.jpg")
                if len(rec["t"]) >= 40:
                    break
        dims = {s: len(next(e for e in rec[s] if e is not None)) for s in ("siglip", "dino", "lab")}
        arr = {s: np.stack([e if e is not None else np.full(dims[s], np.nan) for e in rec[s]]).astype(np.float32)
               for s in dims}
        msg = f"{v} {len(rec['t'])} pan found {np.mean(rec['found']):.0%} {np.median(ms):.0f} ms"
        if smoke:
            print(msg)
            return
        np.savez(OUT / f"{v}.npz", t=np.array(rec["t"]), found=np.array(rec["found"]), boxes=np.stack(rec["boxes"]),
                 ms=np.array(ms), **arr)
        print(msg, flush=True)


def curve(t, X, p0, kind):
    """Drift from the first REF seconds with a pan after the pour; NaN seconds (no pan) dropped; median over MED s."""
    from scipy.ndimage import median_filter
    ok = ~np.isnan(X).any(1)
    t, X = t[ok] - p0, X[ok]
    if kind == "lab":
        Z = (X - X[:REF].mean(0)) / (X.std(0) + 1e-6)
        d = np.linalg.norm(Z[:, :3], axis=1)  # mean colour only
    else:
        X = X / np.linalg.norm(X, axis=1, keepdims=True)
        ref = X[:REF].mean(0)
        d = 1 - X @ (ref / np.linalg.norm(ref))
    return t, median_filter(d, size=MED, mode="nearest")


def score():
    from scipy.stats import spearmanr

    cs = [c for c in cases() if (OUT / f"{c['v']}.npz").exists()]
    L = ["# E40b — doneness as pan-region drift since the pour", "",
         f"{len(cs)} dev videos (E40's cases). Within-cook trend = Spearman ρ(time, drift) over "
         f"[pour + {REF} s, cook end] per video; control = whole-frame SigLIP 2 (E40's features) on the same seconds.", "",
         "| Signal | median within-cook ρ | videos with ρ ≥ 0.5 | median ρ − whole frame | plateau: median abs error (s) | Spearman (estimate, cook end) |",
         "|---|---|---|---|---|---|"]
    rows, per = {}, []
    for c in cs:
        z = np.load(OUT / f"{c['v']}.npz")
        true = c["cook_end"] - c["pour"]
        w = np.load(f"data/emb1/siglip2_so400m/{c['v']}.npz")
        W = w["e"].astype(np.float32)
        sel = np.isin(w["t"], z["t"])
        sig = {"whole frame (SigLIP 2, control)": curve(w["t"][sel], W[sel], c["pour"], "emb"),
               "pan SigLIP 2 (primary)": curve(z["t"], z["siglip"], c["pour"], "emb"),
               "pan DINOv2-L": curve(z["t"], z["dino"], c["pour"], "emb"),
               "pan colour (CIELAB mean)": curve(z["t"], z["lab"], c["pour"], "lab")}
        row = {"v": c["v"], "found": float(z["found"].mean()), "true": true}
        for name, (t, d) in sig.items():
            m = (t >= REF) & (t <= true)
            rho = spearmanr(t[m], d[m])[0] if m.sum() > 5 else np.nan
            i = int(np.argmax(d >= FRAC * d.max()))
            rows.setdefault(name, []).append((rho, float(t[i]), true))
            row[name] = rho
        per.append(row)
    base = [abs(np.mean([o["true"] for o in per if o is not r]) - r["true"]) for r in per]
    ctrl = np.array([r[0] for r in rows["whole frame (SigLIP 2, control)"]])
    for name, rs in rows.items():
        rho = np.array([r[0] for r in rs])
        err = [abs(e - tr) for _, e, tr in rs]
        rs_ = spearmanr([e for _, e, _ in rs], [tr for _, _, tr in rs])[0]
        L.append(f"| {name} | {np.nanmedian(rho):.2f} | {int(np.nansum(rho >= 0.5))} / {len(rho)} | "
                 f"{np.nanmedian(rho - ctrl):+.2f} | {np.median(err):.0f} | {rs_:.2f} |")
    L += ["", f"Baseline for the plateau (pour + mean cook duration, leave one out): median abs error {np.median(base):.0f} s.", "",
          "| video | pan found | cook end − pour (s) | " + " | ".join(rows) + " |", "|---|---|---|" + "---|" * len(rows)]
    for r in per:
        L.append(f"| {r['v']} | {r['found']:.0%} | {r['true']:.0f} | " + " | ".join(f"{r[n]:.2f}" for n in rows) + " |")
    L += ["", "Rule (EXPERIMENTS.md E40b, fixed before): a within-cook trend exists if pan SigLIP 2 median ρ ≥ 0.5, "
          "≥ 8 of the videos at ρ ≥ 0.5, and median ρ − whole frame ≥ + 0.2."]
    Path("results/e40b_pan_drift.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if "--score" in sys.argv:
        score()
    else:
        extract(sys.argv[sys.argv.index("--smoke") + 1] if "--smoke" in sys.argv else None)
