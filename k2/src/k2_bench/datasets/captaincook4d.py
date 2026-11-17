"""
CaptainCook4D: fetch the egg recordings and convert their step annotations.

Only the files needed are downloaded: the step annotations, the task graphs of the
selected activities, and the GoPro 360p video of their recordings. Video comes from the
dataset's Box links (`download_links.json` in the official downloader repo).

Output, under data/datasets/captaincook4d/:
  annotations/complete_step_annotations.json
  annotations/task_graphs/{activity}.json
  video/{recording_id}_360p.mp4
  segments.csv        one row per step: video_id, entity_id=action, label, t_start, t_end
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import requests
from rich.console import Console
from rich.progress import Progress

from k2_bench.paths import DATASETS, load_config

console = Console()
OUT = DATASETS / "captaincook4d"
CHUNK = 1 << 20


def _cfg() -> dict:
    return load_config("datasets")["captaincook4d"]


def _get_json(url: str) -> dict:
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    return r.json()


def _task_graph_name(activity: str) -> str:
    return re.sub(r"[^a-z]", "", activity.lower())


def fetch_annotations() -> dict:
    cfg = _cfg()
    ann_dir = OUT / "annotations"
    (ann_dir / "task_graphs").mkdir(parents=True, exist_ok=True)
    steps = _get_json(f"{cfg['annotations_base']}/annotation_json/complete_step_annotations.json")
    (ann_dir / "complete_step_annotations.json").write_text(json.dumps(steps))
    errors = _get_json(f"{cfg['annotations_base']}/annotation_json/error_annotations.json")
    (ann_dir / "error_annotations.json").write_text(json.dumps(errors))
    for activity in cfg["activities"]:
        name = _task_graph_name(activity)
        graph = _get_json(f"{cfg['annotations_base']}/task_graphs/{name}.json")
        (ann_dir / "task_graphs" / f"{name}.json").write_text(json.dumps(graph, indent=1))
    return steps


def selected_recordings(steps: dict) -> list[str]:
    activities = set(_cfg()["activities"])
    return sorted(rid for rid, rec in steps.items() if rec["activity_name"] in activities)


def _download(url: str, dest: Path, progress: Progress) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0)) or None
        task = progress.add_task(dest.name, total=total)
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(CHUNK):
                f.write(chunk)
                progress.update(task, advance=len(chunk))
        progress.remove_task(task)
    tmp.rename(dest)


def fetch(limit: int | None = None) -> list[str]:
    """Download annotations and 360p video for the selected activities. Resumable."""
    steps = fetch_annotations()
    recordings = selected_recordings(steps)
    if limit:
        recordings = recordings[:limit]
    links = _get_json(_cfg()["links_url"])
    video_dir = OUT / "video"
    video_dir.mkdir(parents=True, exist_ok=True)
    console.print(f"CaptainCook4D: {len(recordings)} recordings")
    with Progress(console=console) as progress:
        for rid in recordings:
            entry = links.get(rid, {})
            # A few recordings have no GoPro 360p; the official downloader then uses
            # the Hololens view. Do the same and say so.
            url = entry.get("gopro_360p") or entry.get("hololens_sync_pv_video")
            if url is None:
                console.print(f"[yellow]{rid}: no 360p video, skipped[/yellow]")
                continue
            if "gopro_360p" not in entry:
                console.print(f"[yellow]{rid}: no GoPro 360p, using the Hololens view[/yellow]")
            _download(url, video_dir / f"{rid}_360p.mp4", progress)
    convert(steps, recordings)
    convert_errors(set(recordings))
    return recordings


def convert(steps: dict | None = None, recordings: list[str] | None = None) -> Path:
    """Write segments.csv in the one K2 annotation format (Notes/12, Annotation format)."""
    from k2_bench.labels import map_step_to_action

    if steps is None:
        steps = json.loads((OUT / "annotations" / "complete_step_annotations.json").read_text())
    if recordings is None:
        recordings = selected_recordings(steps)
    path = OUT / "segments.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["video_id", "entity_id", "label", "t_start", "t_end", "source_label", "has_errors"])
        for rid in recordings:
            for step in steps[rid]["steps"]:
                if step["start_time"] < 0 or step["end_time"] <= step["start_time"]:
                    continue  # steps that were skipped carry -1 times
                w.writerow([
                    rid, "action", map_step_to_action(step["description"]),
                    f"{step['start_time']:.3f}", f"{step['end_time']:.3f}",
                    step["description"], step.get("has_errors", False),
                ])
    return path


def convert_errors(recordings: list[str] | None = None) -> Path:
    """
    errors.csv: one row per annotated error (Notes/15, "events that matter"): video_id,
    t_start, t_end of the step it belongs to, step description, tag (category), description.
    """
    data = json.loads((OUT / "annotations" / "error_annotations.json").read_text())
    if recordings is None:
        recordings = set(list_videos())
    path = OUT / "errors.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["video_id", "t_start", "t_end", "step", "tag", "description"])
        for rec in data:
            if rec["recording_id"] not in recordings:
                continue
            for step in rec["step_annotations"]:
                for err in step.get("errors") or []:
                    t0, t1 = step.get("start_time", -1), step.get("end_time", -1)
                    w.writerow([rec["recording_id"], f"{t0:.3f}", f"{t1:.3f}",
                                step["description"], err.get("tag", ""),
                                (err.get("description") or "").strip()])
    return path


def video_path(recording_id: str) -> Path:
    return OUT / "video" / f"{recording_id}_360p.mp4"


def list_videos() -> list[str]:
    return sorted(p.name.removesuffix("_360p.mp4") for p in (OUT / "video").glob("*_360p.mp4"))
