"""E49: manipulation-anchored DINOv2 features, after VidParse [T30] (k2/EXPERIMENTS.md E49). No API; Mac (MPS).

At FU9's 1 fps DINOv2-L times: one DINOv2-L pass on the whole frame (same preprocessing as data/emb1/dinov2_l14:
short side 256, centre crop 224 → 16 × 16 patches); patch tokens whose centres fall inside E41's OWLv2 hand box
(data/emb1/dinov2_l14_hand boxes, grown 1.5×; lower-centre box where no hand) are averaged. Unlike E41, the
patches come from the full frame, so attention keeps the scene context. No box patch inside the crop → mean of
all patches. Writes data/emb1/dinov2_l14_anc/{v}.npz (pooled only) and dinov2_l14_cls_anc ([CLS, pooled]).
Usage: uv run python scripts/e49_anchored.py [--smoke]
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, "src")
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
EMB = Path("data/emb1")


def grid_mask(box, h, w, n=16, crop=224, short=256):
    """Patch-centre mask (n × n) of `box` (frame pixels) after resize(short side) + centre crop."""
    s = short / min(h, w)
    H, W = round(h * s), round(w * s)
    oy, ox = (H - crop) / 2, (W - crop) / 2
    c = (np.arange(n) + 0.5) * crop / n
    cy, cx = (c + oy) / s, (c + ox) / s  # patch centres back in frame pixels
    x0, y0, x1, y1 = box
    return ((cy[:, None] >= y0) & (cy[:, None] <= y1)) & ((cx[None, :] >= x0) & (cx[None, :] <= x1))


def main():
    from transformers import AutoImageProcessor, AutoModel

    smoke = "--smoke" in sys.argv
    dev = "mps"
    proc = AutoImageProcessor.from_pretrained("facebook/dinov2-large")
    model = AutoModel.from_pretrained("facebook/dinov2-large").to(dev).eval()
    for v in DEV[:1] if smoke else DEV:
        dests = {k: EMB / f"dinov2_l14_{k}" / f"{v}.npz" for k in ("anc", "cls_anc")}
        if not smoke and all(d.exists() for d in dests.values()):
            continue
        z = np.load(EMB / "dinov2_l14_hand" / f"{v}.npz")
        T, boxes = z["t"], z["boxes"]
        cls_, anc = [None] * len(T), [None] * len(T)
        ms, empty, n = [], 0, 0
        for t, frame in sample_frames(captaincook4d.video_path(v), 4.0):
            k = int(np.argmin(np.abs(T - t)))
            if abs(T[k] - t) > 0.01 or cls_[k] is not None:
                continue
            t0 = time.perf_counter()
            h, w = frame.shape[:2]
            with torch.no_grad():
                hs = model(**proc(images=frame, return_tensors="pt").to(dev)).last_hidden_state[0].float().cpu().numpy()
            P = hs[1:].reshape(16, 16, -1)
            m = grid_mask(boxes[k], h, w)
            if not m.any():
                empty += 1
                m[:] = True
            cls_[k], anc[k] = hs[0], P[m].mean(0)
            ms.append((time.perf_counter() - t0) * 1000)
            n += 1
            if smoke and n == 20:
                ref = np.load(EMB / "dinov2_l14" / f"{v}.npz")["e"].astype(np.float32)
                cos = [float(ref[j] @ cls_[j] / np.linalg.norm(ref[j]) / np.linalg.norm(cls_[j]))
                       for j in range(len(T)) if cls_[j] is not None]
                print("smoke", n, "frames, empty masks", empty, f"{np.median(ms):.0f} ms",
                      f"CLS cos to data/emb1/dinov2_l14 min {min(cos):.3f}")
                return
        assert all(c is not None for c in cls_), v
        C, A = np.stack(cls_), np.stack(anc)
        C /= np.linalg.norm(C, axis=1, keepdims=True)
        A /= np.linalg.norm(A, axis=1, keepdims=True)
        for d, e in ((dests["anc"], A), (dests["cls_anc"], np.hstack([C, A]))):
            d.parent.mkdir(parents=True, exist_ok=True)
            np.savez(d, t=T, e=e.astype(np.float16), ms=np.array(ms))
        print(v, n, f"empty masks {empty}", f"{np.median(ms):.0f} ms", flush=True)


if __name__ == "__main__":
    main()
