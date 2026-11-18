"""E41: hand-region features for FU9's per-second step head (k2/EXPERIMENTS.md E41). No API; Mac (MPS).

At the 1 fps times of data/emb1/dinov2_l14 (FU9's primary features), two crops of the 360p frame:
(i) `lowc` a fixed lower-centre box (rows 35–100 %, columns 15–85 %; egocentric hands sit there), no
detector; (ii) `hand` OWLv2 [google/owlv2-base-patch16-ensemble] boxes for "a hand" (score ≥ 0.1,
top 2), their union grown 1.5× and to ≥ 128 px; no hand → the `lowc` box (share recorded).
Each crop → DINOv2-L CLS (same encoder as the frame). Writes data/emb1/dinov2_l14_{lowc,hand}/{v}.npz
(crop only) and data/emb1/dinov2_l14_fr_{lowc,hand}/{v}.npz ([frame, crop], each unit-norm).
Usage: uv run python scripts/e41_hand_crops.py [--smoke]
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, "src")
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.models import load_model  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
EMB = Path("data/emb1")
OWL = "google/owlv2-base-patch16-ensemble"


def lowc(h, w):
    return int(0.15 * w), int(0.35 * h), int(0.85 * w), h


def grow(b, h, w):
    x0, y0, x1, y1 = b
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0, 85) * 1.5  # ≥ 128 px after growth
    return (int(max(0, cx - s / 2)), int(max(0, cy - s / 2)), int(min(w, cx + s / 2)), int(min(h, cy + s / 2)))


def main():
    from transformers import Owlv2ForObjectDetection, Owlv2Processor

    smoke = "--smoke" in sys.argv
    dev = "mps"
    proc = Owlv2Processor.from_pretrained(OWL)
    owl = Owlv2ForObjectDetection.from_pretrained(OWL, use_safetensors=True).to(dev).eval()
    dino = load_model("dinov2_l14", dev)
    for v in DEV[:1] if smoke else DEV:
        dests = {k: EMB / f"dinov2_l14_{k}" / f"{v}.npz" for k in ("lowc", "hand", "fr_lowc", "fr_hand")}
        if not smoke and all(d.exists() for d in dests.values()):
            continue
        z = np.load(EMB / "dinov2_l14" / f"{v}.npz")
        T, F = z["t"], z["e"].astype(np.float32)
        F /= np.linalg.norm(F, axis=1, keepdims=True)
        out = {"lowc": [None] * len(T), "hand": [None] * len(T)}
        boxes, found, ms = np.zeros((len(T), 4), int), np.zeros(len(T), bool), []
        n = 0
        for t, frame in sample_frames(captaincook4d.video_path(v), 4.0):
            k = int(np.argmin(np.abs(T - t)))  # same 4 fps decode: times agree to < 1 ms
            if abs(T[k] - t) > 0.01 or out["lowc"][k] is not None:
                continue
            t0 = time.perf_counter()
            h, w = frame.shape[:2]
            img = Image.fromarray(frame)
            with torch.no_grad():
                x = proc(text=[["a photo of a hand"]], images=img, return_tensors="pt").to(dev)
                r = proc.post_process_grounded_object_detection(owl(**x), threshold=0.1,
                                                       target_sizes=torch.tensor([[max(h, w), max(h, w)]]))[0]
            sc, bx = r["scores"].cpu().numpy(), r["boxes"].cpu().numpy()
            if len(sc):
                top = bx[np.argsort(-sc)[:2]]
                b = grow((top[:, 0].min(), top[:, 1].min(), top[:, 2].max(), top[:, 3].max()), h, w)
                found[k] = True
            else:
                b = lowc(h, w)
            boxes[k] = b
            for name, bb in (("lowc", lowc(h, w)), ("hand", b)):
                out[name][k] = dino.observe(frame[bb[1]:bb[3], bb[0]:bb[2]]).emb
            ms.append((time.perf_counter() - t0) * 1000)
            n += 1
            if smoke:
                if sys.argv[-1] != "--smoke":
                    img.crop(b).save(f"{sys.argv[-1]}/crop_{n}.jpg")
                if n == 12:
                    print("hand found", int(found.sum()), "of", n, f"{np.median(ms):.0f} ms")
                    return
        miss = [k for k, e in enumerate(out["lowc"]) if e is None]
        assert not miss, (v, len(miss))
        for name in ("lowc", "hand"):
            C = np.stack(out[name]).astype(np.float32)
            C /= np.linalg.norm(C, axis=1, keepdims=True)
            for d, e in ((dests[name], C), (dests["fr_" + name], np.hstack([F, C]))):
                d.parent.mkdir(parents=True, exist_ok=True)
                np.savez(d, t=T, e=e.astype(np.float16), ms=np.array(ms), boxes=boxes, found=found)
        print(v, n, f"hand found {found.mean():.0%}", f"{np.median(ms):.0f} ms", flush=True)


if __name__ == "__main__":
    main()
