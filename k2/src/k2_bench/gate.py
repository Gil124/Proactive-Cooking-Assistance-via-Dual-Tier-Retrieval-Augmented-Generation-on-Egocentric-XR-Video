"""
Proactive Gate (Notes/04 §4.4): SSIM between consecutive frames + ViT depth score.

    d_i = (c_l + c_r - 2 c_i) / 2

c_i is the [CLS] cosine similarity of frames i and i+1; c_l / c_r are the highest
similarities within w/2 frames to the left / right (StreamRAG, after TextTiling). The score
of frame i needs w/2 later frames, so the gate decides with a delay of w/2 frames; that
delay is recorded in the run metadata. Signals are computed once per (video, fps) and cached.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import cv2
import numpy as np
from skimage.metrics import structural_similarity

from k2_bench.paths import CACHE, load_config


@dataclass
class GateSignals:
    t: list[float]
    ssim: list[float]       # vs previous frame; 1.0 for the first
    cls_sim: list[float]    # c_i, frame i vs i+1; last frame repeats
    depth: list[float]


def _ssim_grey(a: np.ndarray, b: np.ndarray, width: int) -> float:
    def prep(x):
        h = int(x.shape[0] * width / x.shape[1])
        return cv2.cvtColor(cv2.resize(x, (width, h)), cv2.COLOR_RGB2GRAY)
    return float(structural_similarity(prep(a), prep(b), data_range=255))


def depth_scores(c: np.ndarray, window: int) -> np.ndarray:
    half = window // 2
    d = np.zeros_like(c)
    for i in range(len(c)):
        left = c[max(0, i - half): i]
        right = c[i + 1: i + 1 + half]
        cl = left.max() if len(left) else c[i]
        cr = right.max() if len(right) else c[i]
        d[i] = (cl + cr - 2 * c[i]) / 2
    return d


class _ClsEncoder:
    def __init__(self, hf_id: str, device: str):
        import torch
        from transformers import AutoImageProcessor, AutoModel

        self.torch = torch
        self.device = device
        self.proc = AutoImageProcessor.from_pretrained(hf_id)
        self.model = AutoModel.from_pretrained(hf_id).to(device).eval()

    def __call__(self, frame_rgb: np.ndarray) -> np.ndarray:
        with self.torch.no_grad():
            x = self.proc(images=frame_rgb, return_tensors="pt").to(self.device)
            cls = self.model(**x).last_hidden_state[:, 0]
            cls = self.torch.nn.functional.normalize(cls, dim=-1)
        return cls.float().cpu().numpy().ravel()


def compute_signals(frames, cfg: dict, device: str) -> GateSignals:
    enc = _ClsEncoder(cfg["depth"]["encoder"], device)
    ts, ssims, embs = [], [], []
    prev = None
    for t, frame in frames:
        ts.append(t)
        ssims.append(1.0 if prev is None else _ssim_grey(prev, frame, cfg["ssim"]["width"]))
        embs.append(enc(frame))
        prev = frame
    e = np.stack(embs)
    c = np.append((e[:-1] * e[1:]).sum(1), (e[-1] * e[-1]).sum()) if len(e) > 1 else np.ones(1)
    d = depth_scores(c, cfg["depth"]["window"])
    return GateSignals(ts, ssims, c.tolist(), d.tolist())


def load_or_compute(video_id: str, fps: float, max_seconds, frames_fn, device: str
                    ) -> GateSignals:
    cfg = load_config("gate")
    key = f"{video_id}_{fps:g}fps_{max_seconds or 'all'}_{cfg['depth']['encoder'].replace('/', '-')}"
    path = CACHE / "gate" / f"{key}.json"
    if path.exists():
        return GateSignals(**json.loads(path.read_text()))
    sig = compute_signals(frames_fn(), cfg, device)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sig.__dict__))
    return sig


def decide_reasons(sig: GateSignals, cfg: dict | None = None) -> list[str | None]:
    """
    PIC gate (§4.4). Per frame, why it is forwarded — "first", "ssim" (changed vs the previous
    frame: SSIM < tau, as in YETI), "depth" (local peak of the depth score), "heartbeat"
    (max_gap_s reached) — or None if dropped. Causal: running mean and std of the depth score.
    """
    cfg = cfg or load_config("gate")
    tau_s, tau_d, max_gap = cfg["ssim"]["tau"], cfg["depth"]["tau"], cfg.get("max_gap_s")
    d = np.asarray(sig.depth)
    csum, csum2 = np.cumsum(d), np.cumsum(d * d)
    out, last_t = [], None
    for i, t in enumerate(sig.t):
        n = i + 1
        mu = csum[i] / n
        sd = np.sqrt(max(csum2[i] / n - mu * mu, 0.0))
        is_peak = (d[i] > mu + tau_d * sd and (i == 0 or d[i] >= d[i - 1])
                   and (i + 1 >= len(d) or d[i] >= d[i + 1]))
        reason = ("first" if i == 0 else "ssim" if sig.ssim[i] < tau_s
                  else "depth" if is_peak else None)
        if reason is None and max_gap and last_t is not None and t - last_t >= max_gap:
            reason = "heartbeat"
        if reason:
            last_t = t
        out.append(reason)
    return out


def decide(sig: GateSignals, cfg: dict | None = None) -> list[bool]:
    """Forward / drop per frame, for the configured mode."""
    cfg = cfg or load_config("gate")
    return [r is not None for r in decide_reasons(sig, cfg)]


def settle_reasons(sig: GateSignals, frames, cfg: dict) -> list[str | None]:
    """
    Settle gate (k2 addition, 2026-10-25; Notes/12 Q2). Egocentric step changes are bursts of
    head movement; the informative frame is the one where the view settles afterwards.
    Forward when, after movement (consecutive SSIM < moving_below), the view has been steady
    for `steady_frames` (SSIM >= steady_above) AND differs from the last forwarded frame
    (SSIM to it < novelty_below) — reason "settle". During long steady phases, one frame every
    `steady_heartbeat_s` (slow changes: egg setting while the cook watches) — "heartbeat".
    CPU only: grey downscaled SSIM, no model.
    """
    c = cfg["settle"]
    width = cfg["ssim"]["width"]
    out: list[str | None] = []
    last_fwd_frame, last_t = None, None
    moved, steady_run = False, 0
    for i, (t, frame) in enumerate(frames):
        s = sig.ssim[i] if i < len(sig.ssim) else 1.0
        if i == 0:
            reason = "first"
        else:
            if s < c["moving_below"]:
                moved, steady_run = True, 0
            elif s >= c["steady_above"]:
                steady_run += 1
            reason = None
            if moved and steady_run >= c["steady_frames"]:
                moved = False
                if _ssim_grey(last_fwd_frame, frame, width) < c["novelty_below"]:
                    reason = "settle"
            if reason is None and steady_run > 0 and t - last_t >= c["steady_heartbeat_s"]:
                reason = "heartbeat"
            if reason is None and cfg.get("max_gap_s") and t - last_t >= cfg["max_gap_s"]:
                reason = "heartbeat"
        if reason:
            last_fwd_frame, last_t = frame, t
        out.append(reason)
    return out


def union_reasons(t, branches, max_gap_s) -> list[str | None]:
    """
    Combine detectors: an event reason (any branch) wins over a heartbeat, then ONE heartbeat
    on the combined stream (forward when max_gap_s has passed since any forward). Branches must
    run without their own heartbeat: per-branch heartbeats fired on separate clocks (twice the
    heartbeat frames), masked events as "heartbeat", and reset the settle gate's novelty
    reference (EXPERIMENTS.md E03b).
    """
    out, last = [], None
    for i, ti in enumerate(t):
        rs = [b[i] for b in branches]
        r = next((x for x in rs if x is not None), None)
        if r is None and max_gap_s and last is not None and ti - last >= max_gap_s:
            r = "heartbeat"
        if r is not None:
            last = ti
        out.append(r)
    return out


def gate_reasons(sig: GateSignals, frames_fn, cfg: dict | None = None) -> list[str | None]:
    """The configured gate. `pic`: SSIM + depth score (§4.4 as written). `depth_settle`: depth
    score + settle gate + heartbeat (dev operating point, 04 §4.4 revision)."""
    cfg = cfg or load_config("gate")
    if cfg["mode"] in ("pic", "ssim_or_depth"):  # ssim_or_depth: name before E03
        return decide_reasons(sig, cfg)
    if cfg["mode"] == "depth_settle":
        import copy

        import cv2 as _cv2

        c = copy.deepcopy(cfg)
        c["ssim"]["tau"] = -1.0  # the SSIM-change rule is replaced by the settle rule
        c["settle"]["steady_heartbeat_s"] = float("inf")
        c["max_gap_s"] = None  # one shared heartbeat, applied after the union
        width = c["ssim"]["width"]
        small = [(t, _cv2.resize(f, (width, int(f.shape[0] * width / f.shape[1]))))
                 for t, f in frames_fn()]
        return union_reasons(sig.t, [decide_reasons(sig, c), settle_reasons(sig, small, c)],
                             cfg.get("max_gap_s"))
    raise ValueError(f"gate mode {cfg['mode']!r}")
