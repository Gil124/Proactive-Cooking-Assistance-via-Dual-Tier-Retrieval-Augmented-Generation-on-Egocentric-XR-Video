"""
Q2 offline: compare gate variants on a split, from cached signals (Notes/12, Q2).

Key moments = gold step starts (CaptainCook4D). Per variant:
  dropped          share of sampled frames not forwarded
  event recall     share of step starts with an event-driven forward (not heartbeat) within ±Δ
  recall (all)     same, counting heartbeat frames too (inflated by the heartbeat period)
  delay            median time from a step start to the first event-driven forward (≤ 10 s)
  cook coverage    forwards per minute and longest gap inside `cook` steps (slow egg changes)
Writes results/gate_eval/{split}.md and .json (committed).
"""

from __future__ import annotations

import copy
import glob
import json

import cv2
import numpy as np

from k2_bench import segments
from k2_bench.datasets import captaincook4d
from k2_bench.gate import GateSignals, decide_reasons, settle_reasons, union_reasons
from k2_bench.paths import CACHE, RESULTS, load_config
from k2_bench.video import sample_frames

TOLS = (0.5, 1.0, 1.5, 2.0, 3.0, 5.0)
EVENT = {"first", "ssim", "depth", "settle"}


def _variants(base: dict) -> dict[str, dict]:
    def v(**changes):
        c = copy.deepcopy(base)
        for k, val in changes.items():
            if isinstance(val, dict):
                c[k].update(val)
            else:
                c[k] = val
        return c
    off = float("inf")
    return {
        "PIC: SSIM + depth, 2 s heartbeat": v(mode="pic", max_gap_s=2.0),
        "PIC: SSIM + depth": v(mode="pic", max_gap_s=None),
        "depth score only": v(mode="pic", ssim={"tau": -1.0}, max_gap_s=None),
        "depth score, 2 s heartbeat": v(mode="pic", ssim={"tau": -1.0}, max_gap_s=2.0),
        "settle": v(mode="settle", max_gap_s=None, settle={"steady_heartbeat_s": off}),
        "settle, 3 s steady heartbeat": v(mode="settle", max_gap_s=6.0),
        "depth score + settle": v(mode="union", ssim={"tau": -1.0}, max_gap_s=None,
                                  settle={"steady_heartbeat_s": off}),
        "depth score + settle, 3 s heartbeat": v(mode="union", ssim={"tau": -1.0}, max_gap_s=3.0,
                                                 settle={"steady_heartbeat_s": off}),
    }


def _sweep(base: dict) -> dict[str, dict]:
    """Settle parameters, tuned on dev only."""
    out = {}
    for steady in (0.45, 0.55):
        for frames_ in (1, 2):
            for novelty in (0.4, 0.6):
                c = copy.deepcopy(base)
                c.update(mode="settle", max_gap_s=None)
                c["settle"].update(steady_above=steady, steady_frames=frames_,
                                   novelty_below=novelty, steady_heartbeat_s=float("inf"))
                out[f"settle s>={steady} n={frames_} nov<{novelty}"] = c
    return out


def _small_frames(vid: str, fps: float, width: int):
    out = []
    for t, f in sample_frames(captaincook4d.video_path(vid), fps):
        h = int(f.shape[0] * width / f.shape[1])
        out.append((t, cv2.resize(f, (width, h))))
    return out


def evaluate_gates(split: str = "dev", fps: float = 4.0, sweep: bool = False) -> str:
    base = load_config("gate")
    variants = _variants(base) | (_sweep(base) if sweep else {})
    vids = load_config("splits")["captaincook4d"][split]
    acc = {name: {"fwd": 0, "n": 0, "hits": {t: 0 for t in TOLS}, "hits_all": 0, "starts": 0,
                  "delays": [], "cook_fwd": 0, "cook_s": 0.0, "cook_gap": 0.0}
           for name in variants}
    for vid in vids:
        path = glob.glob(str(CACHE / "gate" / f"{vid}_{fps:g}fps_all_*.json"))
        if not path:
            raise SystemExit(f"{vid}: no cached gate signals at {fps:g} fps; run `k2 run` first")
        sig = GateSignals(**json.loads(open(path[0]).read()))
        frames = None
        t = np.asarray(sig.t)
        gold = segments.load().get(vid, [])
        for name, cfg in variants.items():
            if cfg["mode"] in ("settle", "union"):
                frames = frames or _small_frames(vid, fps, cfg["ssim"]["width"])
                if cfg["mode"] == "union":  # either detector fires; one shared heartbeat
                    nogap = {**cfg, "max_gap_s": None}
                    reasons = union_reasons(sig.t, [decide_reasons(sig, nogap),
                                                    settle_reasons(sig, frames, nogap)],
                                            cfg["max_gap_s"])
                else:
                    reasons = settle_reasons(sig, frames, cfg)
            else:
                reasons = decide_reasons(sig, cfg)
            a = acc[name]
            fwd = np.array([r is not None for r in reasons])
            ev = np.array([r in EVENT for r in reasons])
            a["fwd"] += int(fwd.sum())
            a["n"] += len(fwd)
            te, ta = t[ev], t[fwd]
            for seg in gold:
                st = seg["t_start"]
                if st > t[-1]:
                    continue
                a["starts"] += 1
                for tol in TOLS:
                    a["hits"][tol] += bool(np.any(np.abs(te - st) <= tol))
                a["hits_all"] += bool(np.any(np.abs(ta - st) <= 2.0))
                after = te[(te >= st - 0.5) & (te <= st + 10)]
                a["delays"].append(float(max(after[0] - st, 0)) if len(after) else None)
                if seg["label"] == "cook":
                    inside = ta[(ta >= st) & (ta < seg["t_end"])]
                    a["cook_fwd"] += len(inside)
                    a["cook_s"] += seg["t_end"] - st
                    pts = np.concatenate([[st], inside, [seg["t_end"]]])
                    a["cook_gap"] = max(a["cook_gap"], float(np.diff(pts).max()))
    result = {}
    for name, a in acc.items():
        d = [x for x in a["delays"] if x is not None]
        result[name] = {
            "dropped": 1 - a["fwd"] / a["n"],
            "event_recall": {f"±{tol:g}s": a["hits"][tol] / a["starts"] for tol in TOLS},
            "recall_all_2s": a["hits_all"] / a["starts"],
            "median_delay_s": float(np.median(d)) if d else None,
            "missed_within_10s": 1 - len(d) / len(a["delays"]),
            "cook_fwd_per_min": a["cook_fwd"] / (a["cook_s"] / 60) if a["cook_s"] else None,
            "cook_longest_gap_s": a["cook_gap"],
        }
    out = RESULTS / "gate_eval"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{split}.json").write_text(json.dumps(result, indent=1))
    lines = [f"# Gate variants on {split} ({len(vids)} videos, {fps:g} fps)", "",
             "Key moments = CaptainCook4D step starts. *Event recall* counts only frames the gate "
             "forwarded because something happened (not heartbeat frames); *recall (all)* also "
             "counts heartbeat frames and is inflated by the heartbeat period.", "",
             "| Gate | Dropped | Event recall ±1 s | ±2 s | ±3 s | Recall (all) ±2 s | "
             "Median delay | Missed (10 s) | Cook: frames/min | Cook: longest gap |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for name, r in result.items():
        er = " | ".join(f"{v:.0%}" for v in r["event_recall"].values())
        dl = f"{r['median_delay_s']:.1f} s" if r["median_delay_s"] is not None else "-"
        lines.append(f"| {name} | {r['dropped']:.0%} | {er} | {r['recall_all_2s']:.0%} | {dl} | "
                     f"{r['missed_within_10s']:.0%} | {r['cook_fwd_per_min']:.0f} | "
                     f"{r['cook_longest_gap_s']:.1f} s |")
    (out / f"{split}.md").write_text("\n".join(lines) + "\n")
    return str(out / f"{split}.md")
