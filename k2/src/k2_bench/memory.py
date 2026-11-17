"""
K2 memory: from per-frame observations to what happened and when (Notes/04 §4.7).

Tracks, each a list of segments {t_start, t_end, text}:
  food    — the food's look, from VLM descriptions
  action  — what the hands do, from VLM descriptions
  scene   — visual state, from encoder embeddings (no words; text is "state k")
Transitions: each boundary between two food (or scene) segments,
  {t, before, after, during}, during = the action segment active at t. This is the SES unit
  S_{t-1} --E_t--> S_t of the PIC, in K2's own words. K1 is not used.

Writes data/runs/{run}/{model}/{video}.memory.json.
"""

from __future__ import annotations

import json
import re

import numpy as np

from k2_bench import textenc
from k2_bench.paths import load_config


def _segments(times: list[float], vecs: np.ndarray, labels: list[str], new_below: float | None,
              min_s: float, end_t: float, margin: float | None = None,
              compare: str = "first", text: str = "first", dedupe: float = 0.8,
              max_claims: int = 3, min_support: int = 1, support_cos: float = 0.7) -> list[dict]:
    """new_below: fixed threshold; or margin: relative to the running median similarity.
    compare: a new segment when the observation moves away from the segment's `first` one, or
    from the `previous` one (E24).
    text: `first` = the segment says its first note; `claims` (E36) = its first note plus up to
    `max_claims` − 1 later notes that differ from those already kept (cosine < `dedupe`),
    including notes of short segments merged into it (otherwise their words are lost).
    min_support (E32a, claims only): a later claim is kept only if at least `min_support` notes
    of the segment (itself included) are within cosine `support_cos` of it (self-consistency)."""
    segs: list[dict] = []
    anchor, consecutive = None, []
    for k, (t, v, lab) in enumerate(zip(times, vecs, labels)):
        if k:
            consecutive.append(float(v @ vecs[k - 1]))
        tau = new_below if margin is None else (np.median(consecutive) - margin
                                                if consecutive else -1.0)
        if anchor is None or float(v @ anchor) < tau:
            segs.append({"t_start": t, "text": lab, "n": 1, "_notes": [(lab, v)]})
            anchor = v
        else:
            segs[-1]["n"] += 1
            segs[-1]["_notes"].append((lab, v))
            if compare == "previous":
                anchor = v
    for a, b in zip(segs, segs[1:]):
        a["t_end"] = b["t_start"]
    if segs:
        segs[-1]["t_end"] = end_t
    merged: list[dict] = []
    for s in segs:  # flicker: a short segment joins the previous one
        if merged and (s["t_end"] - s["t_start"] < min_s
                       or (s["text"] and merged[-1]["text"] == s["text"])):
            merged[-1]["t_end"] = s["t_end"]
            merged[-1]["n"] += s["n"]
            merged[-1]["_notes"] += s["_notes"]
        else:
            merged.append(s)
    for s in merged:
        notes = s.pop("_notes")
        if text == "claims" and s["text"]:
            kept = [notes[0]]
            for lab, v in notes[1:]:
                if min_support > 1 and sum(float(v @ w) >= support_cos for _, w in notes) < min_support:
                    continue
                if len(kept) < max_claims and lab and all(float(v @ w) < dedupe for _, w in kept):
                    kept.append((lab, v))
            s["text"] = " / then: ".join(lab.rstrip(". ") for lab, _ in kept) + "."
            s["claims"] = len(kept)
    return merged


def _segments_by_flag(times: list[float], labels: list[str], flags: list[bool],
                      end_t: float) -> list[dict]:
    """E14: a segment starts where the VLM said its note changed (and at the first note).
    No wording threshold and no flicker merge: the VLM decided; equal texts still join."""
    segs: list[dict] = []
    for t, lab, new in zip(times, labels, flags):
        if not segs or (new and lab != segs[-1]["text"]):
            segs.append({"t_start": t, "text": lab, "n": 1})
        else:
            segs[-1]["n"] += 1
    for a, b in zip(segs, segs[1:]):
        a["t_end"] = b["t_start"]
    if segs:
        segs[-1]["t_end"] = end_t
    return segs


def segments_at(times: list[float], labels: list[str], cuts: list[float],
                end_t: float) -> list[dict]:
    """E15b: segments cut at external boundaries (the light model's), text from the first
    VLM note at or after each cut. A cut with no note before the next cut is dropped."""
    edges = sorted(c for c in cuts if c > (times[0] if times else 0))
    segs: list[dict] = []
    k = 0
    for t, lab in zip(times, labels):
        while k < len(edges) and edges[k] <= t:
            k += 1
        start = edges[k - 1] if k else times[0]
        if not segs or start > segs[-1]["t_start"]:
            segs.append({"t_start": start, "text": lab, "n": 1})
        else:
            segs[-1]["n"] += 1
    merged: list[dict] = []
    for s_ in segs:  # equal texts on both sides of a cut: one segment
        if merged and merged[-1]["text"] == s_["text"]:
            merged[-1]["n"] += s_["n"]
        else:
            merged.append(s_)
    for a, b in zip(merged, merged[1:]):
        a["t_end"] = b["t_start"]
    if merged:
        merged[-1]["t_end"] = end_t
    return merged


def snap_starts(segs: list[dict], cuts: list[float], back_s: float = 4.0) -> list[dict]:
    """E15c: the VLM's text decides that something changed; the light model dates it. A
    segment start moves back to the latest vision boundary within back_s before it (and after
    the previous segment's start). Content and count of segments are unchanged."""
    cuts = sorted(cuts)
    out = [dict(x) for x in segs]
    for k in range(1, len(out)):
        lo = max(out[k]["t_start"] - back_s, out[k - 1]["t_start"])
        near = [c for c in cuts if lo < c <= out[k]["t_start"]]
        if near:
            out[k]["t_start"] = near[-1]
    for a, b in zip(out, out[1:]):
        a["t_end"] = b["t_start"]
    return out


def build_with_cuts(model_dir, vid: str, cuts: list[float]) -> dict:
    """K2 memory with text tracks cut at given boundary times (E15b); no scene track."""
    rows = [json.loads(line) for line in open(model_dir / f"{vid}.jsonl")]
    end_t = rows[-1]["t"] if rows else 0.0
    texts = [r for r in rows if r.get("called") and r.get("obs", {}).get("text")]
    fields = sorted({k for r in texts for k in r["obs"]["text"]
                     if k not in ("raw", "changed", "thing", "item")},
                    key=lambda k: (k == "action", k))
    tracks: dict[str, list[dict]] = {}
    for field in fields:
        items = [(r["t"], _clean(r["obs"]["text"].get(field, ""))) for r in texts]
        items = [(t, x) for t, x in items if x]
        if items:
            tracks[field] = segments_at([t for t, _ in items], [x for _, x in items], cuts, end_t)
    state_track = tracks.get("food") or tracks.get("items") or []
    transitions = [{"t": b["t_start"], "before": a["text"], "after": b["text"],
                    "during": _active(tracks.get("action", []), b["t_start"])}
                   for a, b in zip(state_track, state_track[1:])]
    mem = {"video": vid, "tracks": tracks, "transitions": transitions, "cuts": list(cuts)}
    (model_dir / f"{vid}.memory.json").write_text(json.dumps(mem, indent=1))
    return mem


def _active(segs: list[dict], t: float) -> str | None:
    for s in segs:
        if s["t_start"] <= t < s["t_end"]:
            return s["text"]
    return None


_POINTER = re.compile(r"\s*=\s*(\d+|new)\b\.?", re.I)


def _clean(x: str) -> str:
    """E38: the registry pointer ("= 3", "= new") belongs to the Thing line; drop it when the
    model copies it into another line."""
    return _POINTER.sub("", x).strip()


def build(model_dir, vid: str) -> dict:
    cfg = load_config("k2_memory")
    rows = [json.loads(line) for line in open(model_dir / f"{vid}.jsonl")]
    end_t = rows[-1]["t"] if rows else 0.0
    called = [r for r in rows if r.get("called")]
    tracks: dict[str, list[dict]] = {}

    texts = [r for r in called if r.get("obs", {}).get("text")]
    fields = sorted({k for r in texts for k in r["obs"]["text"]
                     if k not in ("raw", "changed", "thing", "item")},
                    key=lambda k: (k == "action", k))
    by_flag = any("changed" in r["obs"]["text"] for r in texts)  # E14 observer
    for field in fields:
        items = [(r["t"], _clean(r["obs"]["text"].get(field, "")),
                  r["obs"]["text"].get("changed", "").strip().lower().startswith("y"))
                 for r in texts]
        items = [(t, x, c) for t, x, c in items if x]
        if items and by_flag:
            tracks[field] = _segments_by_flag([t for t, _, _ in items], [x for _, x, _ in items],
                                              [c for _, _, c in items], end_t)
        elif items:
            items = [(t, x) for t, x, _ in items]
            vecs = textenc.embed([x for _, x in items], cfg["text_encoder"])
            tracks[field] = _segments([t for t, _ in items], vecs, [x for _, x in items],
                                      cfg["text_new_segment_below"], cfg["min_segment_s"], end_t,
                                      compare=cfg.get("text_compare", "first"),
                                      text=cfg.get("segment_text", "first"),
                                      dedupe=cfg.get("claims_dedupe", 0.8),
                                      max_claims=cfg.get("max_claims", 3),
                                      min_support=cfg.get("claims_min_support", 1),
                                      support_cos=cfg.get("claims_support_cos", 0.7))

    items = [(r["t"], r["obs"]["text"]["item"]) for r in texts if r["obs"]["text"].get("item")]
    if items:  # E21: the thing in focus, named by K2's registry; a new segment when it changes
        tracks["items"] = _segments_by_flag([t for t, _ in items], [x for _, x in items],
                                            [k == 0 or x != items[k - 1][1]
                                             for k, (_, x) in enumerate(items)], end_t)

    emb_path = model_dir / f"{vid}.emb.npy"
    if emb_path.exists():
        embs = np.load(emb_path).astype(np.float32)
        embs /= np.linalg.norm(embs, axis=1, keepdims=True) + 1e-8
        with_emb = [r for r in called if "emb_i" in r]
        vecs = embs[[r["emb_i"] for r in with_emb]]
        segs = _segments([r["t"] for r in with_emb], vecs, [""] * len(with_emb), None,
                         cfg["min_segment_s"], end_t, margin=cfg["emb_margin"])
        for k, s in enumerate(segs):
            s["text"] = f"state {k + 1}"
        tracks["scene"] = segs

    state_track = (tracks.get("food") or tracks.get("items") or tracks.get("scene") or [])
    transitions = [{"t": b["t_start"], "before": a["text"], "after": b["text"],
                    "during": _active(tracks.get("action", []), b["t_start"])}
                   for a, b in zip(state_track, state_track[1:])]
    mem = {"video": vid, "tracks": tracks, "transitions": transitions}
    (model_dir / f"{vid}.memory.json").write_text(json.dumps(mem, indent=1))
    return mem
