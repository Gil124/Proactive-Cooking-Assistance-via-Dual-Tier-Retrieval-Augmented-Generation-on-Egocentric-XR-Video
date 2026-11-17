"""
Score a run against the gold segments (Notes/12). Writes data/runs/{run}/eval/report.md and
metrics.json.

What can be scored now, on CaptainCook4D:
  - K2 on its own (no K1): boundary recall, precision and F1 at ±2 / 5 / 10 s against gold
    step starts, each with a chance level (K2's boundaries shifted at random); segments and
    transitions per minute.
  - K2 + Fusion alignment: step recognition, frame-level macro-F1 against the dataset's
    steps mapped to K1 classes (config/label_map.yaml). Frames between steps are left out.
  - Gate (Q2): frames dropped; onset recall = share of step starts with a forwarded frame
    within ±Δ; longest gap between forwarded frames.
  - Runtime (Q3): latency of model calls. Reportable only for CUDA runs on the 5090.
Egg state has no gold yet (annotation pending), so it is NOT scored: the report shows the
predicted K2 egg label per gold step instead, as a sanity view.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict

import numpy as np
from sklearn.metrics import f1_score

from k2_bench import segments
from k2_bench.labels import action_classes
from k2_bench.paths import RESULTS, RUNS

ONSET_TOL_S = (0.5, 1.0, 2.0)


def _rows(run_dir, mid, vid):
    return [json.loads(line) for line in open(run_dir / mid / f"{vid}.jsonl")]


def _gate_metrics(run_dir, videos):
    out = {}
    dropped, recalls, gaps = [], {tol: [] for tol in ONSET_TOL_S}, []
    for vid in videos:
        g = json.loads((run_dir / "gate" / f"{vid}.json").read_text())
        t = np.asarray(g["signals"]["t"])
        fwd = np.asarray(g["forwarded"])
        dropped.append(1 - fwd.mean())
        ft = t[fwd]
        gaps.append(float(np.diff(ft).max()) if len(ft) > 1 else float(t[-1]))
        end = t[-1]
        for seg in segments.load().get(vid, []):
            if seg["t_start"] > end:
                continue
            for tol in ONSET_TOL_S:
                recalls[tol].append(bool(np.any(np.abs(ft - seg["t_start"]) <= tol)))
    out["frames_dropped"] = float(np.mean(dropped))
    out["onset_recall"] = {f"±{tol}s": float(np.mean(v)) if v else None for tol, v in recalls.items()}
    out["longest_gap_s"] = float(np.max(gaps))
    return out


BOUNDARY_TOL_S = (2.0, 5.0, 10.0)  # wider windows are fair to models called every few seconds


CHANCE_SHIFTS = 200  # random circular shifts of K2's boundaries per video (seeded)


def _hits(b: np.ndarray, g: np.ndarray, tol: float) -> tuple[int, int]:
    """(gold starts with a K2 boundary within tol, K2 boundaries with a gold start within tol)"""
    if not len(b) or not len(g):
        return 0, 0
    d = np.abs(b[:, None] - g[None, :]) <= tol
    return int(d.any(axis=0).sum()), int(d.any(axis=1).sum())


def _k2_memory_metrics(run_dir, mid, videos):
    """
    Boundary recall alone rewards over-segmentation (more boundaries, more lucky hits), so
    also: precision (share of K2 boundaries near a gold start), F1, and a chance level from
    K2's own boundaries shifted circularly at random within each video (same count and
    spacing, timing destroyed).
    """
    rng = np.random.default_rng(0)
    tols = BOUNDARY_TOL_S
    hit_g, hit_b = dict.fromkeys(tols, 0), dict.fromkeys(tols, 0)
    ch_g, ch_b = dict.fromkeys(tols, 0.0), dict.fromkeys(tols, 0.0)
    n_gold, n_bound, n_seg, n_trans, minutes = 0, 0, 0, 0, 0.0
    for vid in videos:
        path = run_dir / mid / f"{vid}.memory.json"
        if not path.exists():
            continue
        mem = json.loads(path.read_text())
        bounds = sorted({s["t_start"] for track in ("action", "food", "scene")
                         for s in mem["tracks"].get(track, [])[1:]})
        rows = _rows(run_dir, mid, vid)
        end = rows[-1]["t"] if rows else 0.0
        minutes += end / 60
        b = np.asarray(bounds, dtype=float)
        g = np.asarray([seg["t_start"] for seg in segments.load().get(vid, [])[1:]
                        if seg["t_start"] <= end], dtype=float)
        n_gold += len(g)
        n_bound += len(b)
        shifts = rng.uniform(0, end, CHANCE_SHIFTS) if end else []
        for tol in tols:
            hg, hb = _hits(b, g, tol)
            hit_g[tol] += hg
            hit_b[tol] += hb
            for sh in shifts:
                cg, cb = _hits((b + sh) % end, g, tol)
                ch_g[tol] += cg / CHANCE_SHIFTS
                ch_b[tol] += cb / CHANCE_SHIFTS
        n_seg += sum(len(v) for v in mem["tracks"].values())
        n_trans += len(mem["transitions"])
    if not minutes:
        return None

    def prf(hg, hb):
        r = hg / n_gold if n_gold else None
        p = hb / n_bound if n_bound else None
        f = 2 * p * r / (p + r) if r and p else 0.0
        return r, p, f
    out = {"boundary_recall": {}, "boundary_precision": {}, "boundary_f1": {},
           "chance_recall": {}, "chance_precision": {}, "chance_f1": {}}
    for tol in tols:
        k = f"±{tol:g}s"
        (out["boundary_recall"][k], out["boundary_precision"][k],
         out["boundary_f1"][k]) = prf(hit_g[tol], hit_b[tol])
        (out["chance_recall"][k], out["chance_precision"][k],
         out["chance_f1"][k]) = prf(ch_g[tol], ch_b[tol])
    return {**out, "boundaries_per_min": n_bound / minutes,
            "segments_per_min": n_seg / minutes, "transitions_per_min": n_trans / minutes,
            "tracks": sorted({t for v in videos
                              if (run_dir / mid / f"{v}.memory.json").exists()
                              for t in json.loads((run_dir / mid / f"{v}.memory.json")
                                                  .read_text())["tracks"]})}


def _model_metrics(run_dir, mid, videos):
    y_true, y_pred, ms = [], [], []
    egg_by_step = defaultdict(Counter)
    for vid in videos:
        path = run_dir / mid / f"{vid}.jsonl"
        if not path.exists():
            continue
        ms += [r["ms"] for r in _rows(run_dir, mid, vid) if r.get("called") and "ms" in r]
        aligned = run_dir / mid / f"{vid}.aligned.jsonl"
        if not aligned.exists():
            continue
        for row in map(json.loads, open(aligned)):
            seg = segments.at(vid, row["t"])
            if seg is None:
                continue
            egg_by_step[seg["label"]][row.get("k1_egg", "unknown")] += 1
            if "action" in row:
                y_true.append(seg["label"])
                y_pred.append(row["action"]["label"])
    m = {"calls": len(ms), "k2_memory": _k2_memory_metrics(run_dir, mid, videos)}
    if ms:
        m["latency_ms"] = {"p50": float(np.percentile(ms, 50)), "p95": float(np.percentile(ms, 95)),
                           "p99": float(np.percentile(ms, 99))}
    if y_true:
        present = [c for c in action_classes() if c in set(y_true)]
        m["action"] = {
            "frames": len(y_true),
            "macro_f1": float(f1_score(y_true, y_pred, labels=present, average="macro",
                                       zero_division=0)),
            "accuracy": float(np.mean(np.asarray(y_true) == np.asarray(y_pred))),
            "per_class_f1": dict(zip(present, map(float, f1_score(
                y_true, y_pred, labels=present, average=None, zero_division=0)))),
        }
    m["egg_by_gold_step"] = {k: dict(v) for k, v in egg_by_step.items()}
    return m


def evaluate_run(run_id: str):
    run_dir = RUNS / run_id
    meta = json.loads((run_dir / "meta.json").read_text())
    videos = meta["videos"]
    result = {"run_id": run_id, "env": meta["env"], "gate": _gate_metrics(run_dir, videos),
              "models": {mid: _model_metrics(run_dir, mid, videos) for mid in meta["models"]},
              "skipped": meta["skipped"]}
    out = run_dir / "eval"
    out.mkdir(exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(result, indent=1))
    (out / "report.md").write_text(_report(meta, result))
    # Committed copy: the run folder is git-ignored, the record must not be.
    keep = RESULTS / "runs" / run_id
    keep.mkdir(parents=True, exist_ok=True)
    for name in ("report.md", "metrics.json"):
        (keep / name).write_text((out / name).read_text())
    (keep / "meta.json").write_text(json.dumps(meta, indent=1))
    return out / "report.md"


def _report(meta, r) -> str:
    env = r["env"]
    lines = [f"# K2 run {r['run_id']}", "",
             f"Dataset: {meta['dataset']}, {len(meta['videos'])} videos, "
             f"{meta['fps']} fps, gated: {meta['gated']}, first {meta['max_seconds'] or 'all'} s.",
             f"Device: {env['device']} ({env['platform']}), torch {env['torch']}.", ""]
    if not env["reportable"]:
        lines += ["> **Development run.** Latency is not reportable: only CUDA runs on the "
                  "RTX 5090 are (Notes/12, Q3).", ""]
    g = r["gate"]
    lines += ["## Gate (Q2)", "", "| Frames dropped | Onset recall ±0.5 s | ±1 s | ±2 s | "
              "Longest gap |", "|---|---|---|---|---|",
              f"| {g['frames_dropped']:.1%} | " + " | ".join(
                  f"{v:.1%}" if v is not None else "-" for v in g["onset_recall"].values())
              + f" | {g['longest_gap_s']:.1f} s |", ""]
    lines += ["## K2 on its own (no K1)", "",
              "Boundaries: starts of K2 segments (action, food or scene track). Recall: share "
              "of gold step starts with a K2 boundary within the tolerance. Precision: share of "
              "K2 boundaries with a gold step start within it. Chance: the model's own "
              f"boundaries shifted at random within each video ({CHANCE_SHIFTS} shifts), same "
              "count and spacing. Recall alone rewards making many boundaries; compare F1 with "
              "its chance level.", "",
              "| Model | Tracks | Boundaries / min | Recall ±2 s | ±5 s | ±10 s | "
              "Precision ±5 s | F1 ±5 s | Chance F1 ±5 s | Recall ±5 s chance |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    pct = lambda v: f"{v:.1%}" if v is not None else "-"  # noqa: E731
    for mid, m in r["models"].items():
        k = m.get("k2_memory")
        if k:
            br = " | ".join(pct(v) for v in k["boundary_recall"].values())
            lines.append(
                f"| {mid} | {', '.join(k['tracks']) or '-'} | {k['boundaries_per_min']:.1f} | "
                f"{br} | {pct(k['boundary_precision']['±5s'])} | "
                f"{k['boundary_f1']['±5s']:.2f} | {k['chance_f1']['±5s']:.2f} | "
                f"{pct(k['chance_recall']['±5s'])} |")
    lines += ["", "## Step recognition: K2 + Fusion alignment (frame level, against "
              "CaptainCook4D steps mapped to K1)", "",
              "Latency is where the model ran (column \"Ran on\"); none of it is K2 latency "
              "unless the run is on the 5090.", "",
              "| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |",
              "|---|---|---|---|---|---|---|---|---|"]
    for mid, m in r["models"].items():
        a, lat = m.get("action"), m.get("latency_ms")
        acc = f"{a['frames']} | {a['macro_f1']:.3f} | {a['accuracy']:.3f}" if a else "- | - | -"
        ms = f"{lat['p50']:.0f} | {lat['p95']:.0f}" if lat else "- | -"
        info = meta["models"][mid]
        from k2_bench.models import registry

        spec_device = registry().get(mid, {}).get("device")
        where = info.get("ran_on") or {"api": "OpenRouter", "mlx": "Mac (MLX)"}.get(
            spec_device, meta["env"]["device"])
        providers = info.get("info", {}).get("providers")
        if providers:
            where += " (" + ", ".join(sorted(providers)) + ")"
        rate = info.get("max_rate_fps") or meta["fps"]
        lines.append(f"| {mid} | {where} | {acc} | {rate:g} | {m['calls']} | {ms} |")
    lines += ["", "## Egg state", "",
              "Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per "
              "gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` "
              "or `liquid`; during `cook` it should move towards `coagulating` / `solid`.", ""]
    for mid, m in r["models"].items():
        if not m["egg_by_gold_step"]:
            continue
        lines += [f"**{mid}**", "", "| Gold step | " + " | ".join(
            ["liquid", "coagulating", "solid", "scorched", "unknown"]) + " |",
            "|---|---|---|---|---|---|"]
        for step, counts in sorted(m["egg_by_gold_step"].items()):
            n = sum(counts.values())
            lines.append(f"| {step} | " + " | ".join(
                f"{counts.get(k, 0) / n:.0%}" for k in
                ["liquid", "coagulating", "solid", "scorched", "unknown"]) + " |")
        lines.append("")
    if r["skipped"]:
        lines += ["## Not run", "", "| Model | Why |", "|---|---|"]
        lines += [f"| {k} | {v} |" for k, v in r["skipped"].items()]
    return "\n".join(lines) + "\n"
