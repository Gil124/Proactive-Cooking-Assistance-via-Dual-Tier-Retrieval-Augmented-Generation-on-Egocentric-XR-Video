"""
Overlay a run's predictions on the video, for manual review.

Per model and video: data/runs/{run}/videos/{model}/{video}.mp4
  left: the frame (dot: green = model called on this frame, grey = last observation held)
  right: K2 — the model's own observation (words, measures, or "embedding") and its memory
         segment; FUSION — that observation aligned to K1 (egg state, action); GOLD step
Grid: data/runs/{run}/videos/grid/{video}.mp4, all models side by side, same timeline.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

from k2_bench import segments
from k2_bench.datasets import captaincook4d
from k2_bench.paths import RUNS
from k2_bench.video import Mp4Writer, sample_frames

W, H, PANEL = 640, 360, 360
EGG_ORDER = ["liquid", "coagulating", "solid", "scorched", "none"]
EGG_COLOURS = {"liquid": (250, 220, 90), "coagulating": (245, 170, 60), "solid": (240, 240, 210),
               "scorched": (150, 80, 40), "none": (120, 120, 120), "unknown": (120, 120, 120)}
FONT = cv2.FONT_HERSHEY_SIMPLEX


def _text(img, s, x, y, scale=0.45, colour=(235, 235, 235), bold=False):
    cv2.putText(img, s, (x, y), FONT, scale, colour, 2 if bold else 1, cv2.LINE_AA)


def _bar(img, x, y, w, frac, colour):
    cv2.rectangle(img, (x, y), (x + w, y + 10), (60, 60, 60), -1)
    cv2.rectangle(img, (x, y), (x + int(w * max(0.0, min(1.0, frac))), y + 10), colour, -1)


def _wrap(s: str, width: int) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


def _segment_at(mem: dict, track: str, t: float) -> dict | None:
    for seg in mem.get("tracks", {}).get(track, []):
        if seg["t_start"] <= t < seg["t_end"]:
            return seg
    return None


def _panel(row, obs, aligned, mem, model_id, video_id, last_ms, device):
    p = np.full((H, PANEL, 3), 28, np.uint8)
    _text(p, model_id, 12, 20, 0.55, bold=True)
    _text(p, f"{video_id}  t={row['t']:6.1f}s  [{device}]", 12, 38, 0.38, (170, 170, 170))

    # ── K2: what the model observes, in its own terms ──
    y = 60
    _text(p, "K2  observation", 12, y, 0.42, (120, 200, 255), bold=True)
    if obs.get("text"):
        for field in ("food", "action"):
            lines = _wrap(f"{field}: {obs['text'].get(field) or '-'}", 46)[:2]
            for ln in lines:
                y += 15
                _text(p, ln, 12, y, 0.36)
    elif obs.get("measures"):
        y += 15
        _text(p, "  ".join(f"{k} {v:.3f}" for k, v in obs["measures"].items()), 12, y, 0.36)
    elif row.get("emb_i") is not None or obs.get("emb"):
        y += 15
        _text(p, "image embedding (no words)", 12, y, 0.36, (170, 170, 170))
    seg = _segment_at(mem, "food", row["t"]) or _segment_at(mem, "scene", row["t"])
    if seg:
        y += 15
        _text(p, f"memory: same since {seg['t_start']:.0f}s ({row['t'] - seg['t_start']:.0f}s)",
              12, y, 0.36, (170, 170, 170))

    # ── Fusion: alignment with K1 ──
    y = 152
    _text(p, "FUSION  aligned to K1", 12, y, 0.42, (255, 200, 120), bold=True)
    k1 = aligned.get("k1_egg", "unknown")
    cv2.rectangle(p, (200, y - 12), (348, y + 4), EGG_COLOURS.get(k1, (120, 120, 120)), -1)
    _text(p, f"egg: {k1}", 204, y, 0.42, (20, 20, 20), bold=True)
    probs = (aligned.get("egg") or {}).get("probs", {})
    for lab in EGG_ORDER:
        y += 15
        v = float(probs.get(lab, 0.0))
        _text(p, lab, 12, y + 8, 0.34)
        _bar(p, 100, y, 190, v, EGG_COLOURS[lab])
        _text(p, f"{v:.2f}", 296, y + 8, 0.34)
    act = aligned.get("action") or {}
    top = sorted(act.get("probs", {}).items(), key=lambda kv: -kv[1])[:2]
    for lab, v in top:
        y += 15
        _text(p, lab, 12, y + 8, 0.34)
        _bar(p, 120, y, 170, v, (110, 170, 240))
        _text(p, f"{v:.2f}", 296, y + 8, 0.34)

    # ── Gold ──
    gold = segments.at(video_id, row["t"])
    y = H - 44
    _text(p, "GOLD STEP", 12, y, 0.4, (170, 170, 170))
    if gold:
        if not act:
            colour = (220, 220, 220)
        elif act.get("label") == gold["label"]:
            colour = (120, 230, 120)
        else:
            colour = (240, 120, 120)
        _text(p, gold["label"], 100, y, 0.45, colour, bold=True)
        _text(p, gold["source_label"][:52], 12, y + 15, 0.32, (190, 190, 190))
    else:
        _text(p, "(between steps)", 100, y, 0.4, (150, 150, 150))
    gate = "CALLED" if row.get("called") else ("forwarded" if row.get("forwarded") else "held")
    ms = f"{last_ms:.0f} ms" if last_ms is not None else "-"
    _text(p, f"gate: {gate}   last call: {ms}", 12, H - 8, 0.36, (170, 170, 170))
    return p


def render_video(run_dir: Path, model_id: str, video_id: str, fps: float, max_seconds,
                 device: str) -> Path:
    mdir = run_dir / model_id
    rows = [json.loads(line) for line in open(mdir / f"{video_id}.jsonl")]
    aligned = [json.loads(line) for line in open(mdir / f"{video_id}.aligned.jsonl")]
    mem_path = mdir / f"{video_id}.memory.json"
    mem = json.loads(mem_path.read_text()) if mem_path.exists() else {}
    out = run_dir / "videos" / model_id / f"{video_id}.mp4"
    writer = Mp4Writer(out, W + PANEL, H, fps)
    last_ms, obs = None, {}
    frames = sample_frames(captaincook4d.video_path(video_id), fps, max_seconds)
    for row, al, (_, frame) in zip(rows, aligned, frames):
        if row.get("called"):
            last_ms = row.get("ms")
            obs = {**row.get("obs", {}), "emb": "emb_i" in row}
        img = cv2.resize(frame, (W, H))
        colour = (60, 220, 90) if row.get("called") else (130, 130, 130)
        cv2.circle(img, (W - 18, 18), 8, colour, -1)
        writer.write(np.hstack([img, _panel(row, obs, al, mem, model_id, video_id, last_ms,
                                            device)]))
    writer.close()
    return out


def _grid(paths: list[Path], out: Path) -> Path:
    n = len(paths)
    cols = 1 if n == 1 else 2
    w, h = W + PANEL, H
    inputs = sum((["-i", str(p)] for p in paths), [])
    if n == 1:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-c", "copy", str(out)]
    else:
        layout = "|".join(f"{(i % cols) * w}_{(i // cols) * h}" for i in range(n))
        filt = f"xstack=inputs={n}:layout={layout}:fill=black"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", filt,
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
               "-movflags", "+faststart", str(out)]
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True)
    return out


def render_run(run_id: str, grid: bool = True) -> list[Path]:
    run_dir = RUNS / run_id
    meta = json.loads((run_dir / "meta.json").read_text())
    written = []
    for vid in meta["videos"]:
        per_video = []
        for mid in meta["models"]:
            if (run_dir / mid / f"{vid}.jsonl").exists():
                p = render_video(run_dir, mid, vid, meta["fps"], meta["max_seconds"],
                                 meta["env"]["device"])
                per_video.append(p)
                written.append(p)
        if grid and len(per_video) > 1:
            written.append(_grid(per_video, run_dir / "videos" / "grid" / f"{vid}.mp4"))
    return written
