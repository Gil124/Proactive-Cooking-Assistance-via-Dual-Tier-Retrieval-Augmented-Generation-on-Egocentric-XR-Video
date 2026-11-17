"""
Replay benchmark, K2 side: decode (~8 fps) → gate → observer → per-frame observations.

K2 records what the model sees, in the model's own form, and never sees K1 (Notes/04 §4.7).
Writes, per model and video, under data/runs/{run_id}/{model_id}/:
  {video}.jsonl     one row per sampled frame: t, forwarded, called, ms, obs {text, measures}
  {video}.emb.npy   image embeddings of the called frames (encoders), row `emb_i` points here
and data/runs/{run_id}/meta.json with the environment, gate config and skipped models.
Fusion's alignment with K1 is a separate step (k2_bench.fusion_align).

Only CUDA runs on the 5090 are reportable (Notes/12, Q3); others are marked development.
"""

from __future__ import annotations

import gc
import json
import os
import platform
import time
import uuid
from datetime import datetime, timezone

from rich.console import Console

from k2_bench import gate as gate_mod
from k2_bench.datasets import captaincook4d
from k2_bench.models import load_model, registry, resolve_ids
from k2_bench.models.base import ModelNotAvailable
from k2_bench.paths import RUNS, load_config
from k2_bench.video import sample_frames

console = Console()


def pick_device() -> str:
    import torch

    # K2_DEVICE=cpu keeps post-processing off the GPU while an MLX run holds it.
    if os.environ.get("K2_DEVICE"):
        return os.environ["K2_DEVICE"]
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def environment(device: str) -> dict:
    import torch
    import transformers

    env = {"device": device, "platform": platform.platform(), "python": platform.python_version(),
           "torch": torch.__version__, "transformers": transformers.__version__,
           "reportable": device == "cuda"}
    if device == "cuda":
        env["gpu"] = torch.cuda.get_device_name(0)
        env["cuda"] = torch.version.cuda
    return env


def run_models(model_ids, videos, fps=8.0, max_seconds=None, gate=True, run_id=None,
               vlm_rate=None, resume=False, observe: str = "default",
               schedule: str = "cap", max_idle_s: float = 8.0) -> str:
    run_id = run_id or uuid.uuid4().hex[:8]
    out_dir = RUNS / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    device = pick_device()
    ids = resolve_ids(model_ids)
    split = videos or "dev"  # test only on purpose: one frozen run per model
    if split in ("dev", "test"):
        video_ids = load_config("splits")["captaincook4d"][split]
        if not all(isinstance(v, str) for v in video_ids):
            # YAML reads an unquoted 16_3 as the integer 163
            raise SystemExit("config/splits.yaml: quote every video id")
    else:
        video_ids, split = videos.split(","), "custom"
    fetched = set(captaincook4d.list_videos())
    missing = [v for v in video_ids if v not in fetched]
    if missing:
        raise SystemExit(f"Not downloaded: {', '.join(missing)}. Run `k2 fetch` first.")

    meta_path = out_dir / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {
        "run_id": run_id, "created": datetime.now(timezone.utc).isoformat(),
        "dataset": "captaincook4d", "split": split, "splits_sha256": _splits_hash(), "fps": fps, "max_seconds": max_seconds, "gated": gate,
        "gate": load_config("gate"), "k2_observe": load_config("k2_observe"),
        "observe_variant": observe, "schedule": {"mode": schedule, "max_idle_s": max_idle_s},
        "env": environment(device),
        "videos": video_ids, "models": {}, "skipped": {}}
    meta_path.write_text(json.dumps(meta, indent=1))

    # A run keeps its prompt variant, like its gate (resume included).
    os.environ["K2_OBSERVE"] = meta.get("observe_variant", "default")
    if not meta["env"]["reportable"]:
        console.print(f"[yellow]Device {device}: development run, latency not reportable[/yellow]")

    # A run keeps the gate it started with: a resumed run must not pick up a later gate.yaml
    # (E04: SigLIP 2, DINOv2 and four MLX models were resumed under a different gate).
    gate_cfg = meta["gate"]
    if gate_cfg != load_config("gate"):
        console.print(f"[yellow]gate.yaml changed since {run_id} started; using the run's "
                      f"gate (mode {gate_cfg.get('mode')})[/yellow]")

    # Gate decisions do not depend on the model: compute once per video.
    decisions = {}
    for vid in video_ids:
        path = captaincook4d.video_path(vid)
        sig = gate_mod.load_or_compute(
            vid, fps, max_seconds, lambda p=path: sample_frames(p, fps, max_seconds), device)
        reasons = (gate_mod.gate_reasons(sig, lambda p=path: sample_frames(p, fps, max_seconds),
                                           gate_cfg)
                   if gate else ["ungated"] * len(sig.t))
        decisions[vid] = (sig, [r is not None for r in reasons], reasons)
        (out_dir / "gate").mkdir(exist_ok=True)
        (out_dir / "gate" / f"{vid}.json").write_text(json.dumps(
            {"signals": sig.__dict__, "forwarded": decisions[vid][1], "reasons": reasons}))

    public = load_config("datasets")[meta["dataset"]].get("public", False)
    for mid in ids:
        spec = registry()[mid]
        if spec.get("device") == "cuda" and device != "cuda":
            meta["skipped"][mid] = "needs CUDA (the 5090)"
            console.print(f"[yellow]skip {mid}: needs CUDA[/yellow]")
            continue
        if spec.get("device") == "mlx" and not (platform.system() == "Darwin"
                                                and platform.machine() == "arm64"):
            meta["skipped"][mid] = "MLX runs on Apple silicon only"
            continue
        if spec.get("device") == "api" and not public:
            meta["skipped"][mid] = "API model: dataset is not public, frames are never sent"
            console.print(f"[yellow]skip {mid}: dataset not public[/yellow]")
            continue
        try:
            t0 = time.perf_counter()
            model = load_model(mid, device)
            load_s = time.perf_counter() - t0
        except ModelNotAvailable as e:
            meta["skipped"][mid] = str(e)
            console.print(f"[yellow]skip {mid}: {e}[/yellow]")
            continue
        console.print(f"[bold]{mid}[/bold] loaded in {load_s:.1f}s on {device}")
        max_rate = spec.get("max_rate_fps")
        if max_rate is not None and vlm_rate is not None:
            max_rate = vlm_rate
        model_dir = out_dir / mid
        model_dir.mkdir(exist_ok=True)
        # A model that reads its previous note (E14) must see the frames in order.
        workers = 1 if getattr(model, "sequential", False) else getattr(model, "concurrency", 1)
        for vid in video_ids:
            sig, fwd, reasons = decisions[vid]
            done = model_dir / f"{vid}.jsonl"
            if resume and done.exists() and sum(1 for _ in open(done)) == len(sig.t):
                console.print(f"  {vid}: done, skipped")
                continue
            sched = meta.get("schedule", {"mode": "cap"})  # a run keeps its schedule
            if hasattr(model, "video"):
                model.video = vid  # E33: per-video item list
            if hasattr(model, "reset"):
                model.reset()
            to_call = call_schedule(sig.t, fwd, max_rate, reasons if sched["mode"] == "events"
                                    else None, sched.get("max_idle_s"))
            frames = sample_frames(captaincook4d.video_path(vid), fps, max_seconds)
            if workers > 1:
                results = _observe_parallel(model, frames, to_call, workers)
            elif getattr(model, "grid", None):
                results = _with_history(model, frames, to_call)
            else:
                results = (_timed(model, frame, t) if i in to_call else None
                           for i, (t, frame) in enumerate(frames))
            _write_rows(model_dir, vid, sig.t, fwd, results)
            console.print(f"  {vid}: {len(to_call)} calls")
        ran_on = {"api": "OpenRouter", "mlx": "Mac (MLX)"}.get(spec.get("device"), device)
        meta["models"][mid] = {"load_s": round(load_s, 1), "info": model.info(),
                               "max_rate_fps": max_rate, "ran_on": ran_on}
        meta_path.write_text(json.dumps(meta, indent=1))
        del model
        gc.collect()
        _empty_cache(device)
    meta_path.write_text(json.dumps(meta, indent=1))
    return run_id


HEARTBEAT = ("heartbeat", "ungated")


def call_schedule(ts: list[float], fwd: list[bool], max_rate: float | None,
                  reasons: list | None = None, max_idle_s: float | None = None) -> set[int]:
    """Frames the model is called on: forwarded by the gate and within the rate budget.

    reasons given (schedule `events`, E13): after the cooldown only a frame forwarded for an
    event is called; a heartbeat frame only once nothing was called for max_idle_s."""
    out, last_t = set(), None
    for i, t in enumerate(ts):
        if not fwd[i] or (max_rate is not None and last_t is not None
                          and t - last_t < 1 / max_rate):
            continue
        if (reasons is not None and reasons[i] in HEARTBEAT and last_t is not None
                and t - last_t < (max_idle_s or 0)):
            continue
        out.add(i)
        last_t = t
    return out


def _timed(model, frame, t=None):
    if t is not None and hasattr(model, "t_now"):
        model.t_now = t  # video time, for observers that keep state (E21 registry)
    t1 = time.perf_counter()
    obs = model.observe(frame)
    return obs, (time.perf_counter() - t1) * 1000


def _with_history(model, frames, to_call: set[int], keep_s: float = 4.0):
    """E37d: the model also gets the last keep_s seconds of sampled frames (for a 2×2 grid)."""
    from collections import deque

    hist: deque = deque()
    for i, (t, frame) in enumerate(frames):
        hist.append((t, frame))
        while hist and hist[0][0] < t - keep_s:
            hist.popleft()
        if i in to_call:
            model.history = list(hist)
            yield _timed(model, frame, t)
        else:
            yield None


def _observe_parallel(model, frames, to_call: set[int], workers: int):
    """Hosted models: send the scheduled frames concurrently, then yield in frame order."""
    from collections import deque
    from concurrent.futures import ThreadPoolExecutor

    window = workers * 4  # frames in flight; bounds memory
    with ThreadPoolExecutor(workers) as pool:
        pending: deque = deque()  # (index, future or None), in frame order
        for i, (_, frame) in enumerate(frames):
            pending.append((i, pool.submit(_timed, model, frame) if i in to_call else None))
            while len(pending) > window or (pending and pending[0][1] is None):
                _, fut = pending.popleft()
                yield fut.result() if fut is not None else None
        while pending:
            _, fut = pending.popleft()
            yield fut.result() if fut is not None else None


def _write_rows(model_dir, vid, ts, fwd, results) -> None:
    """One row per sampled frame; observations only on called frames."""
    import numpy as np

    embs = []
    results = iter(results)
    with open(model_dir / f"{vid}.jsonl", "w") as f:
        for i, t in enumerate(ts):
            res = next(results, None)
            row = {"t": round(t, 3), "forwarded": fwd[i], "called": res is not None}
            if res is not None:
                obs, ms = res
                row["ms"] = round(ms, 2)
                row["obs"] = {k: v for k, v in (("text", obs.text), ("measures", obs.measures))
                              if v}
                if obs.emb is not None:
                    row["emb_i"] = len(embs)
                    embs.append(obs.emb.astype(np.float16))
            f.write(json.dumps(row) + "\n")
    if embs:
        np.save(model_dir / f"{vid}.emb.npy", np.stack(embs))


def _splits_hash() -> str:
    import hashlib

    from k2_bench.paths import CONFIG

    return hashlib.sha256((CONFIG / "splits.yaml").read_bytes()).hexdigest()[:16]


def _empty_cache(device: str) -> None:
    import torch

    if device == "cuda":
        torch.cuda.empty_cache()
    elif device == "mps":
        torch.mps.empty_cache()
        try:  # MLX keeps its own buffer cache
            import mlx.core as mx

            mx.clear_cache()
        except ImportError:
            pass
