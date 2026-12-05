"""FU22 (GPU, queued by the K2 session): K2's newest look (E207: two frames 1 s apart + motion-verb definitions, live
whenever free) on CaptainCook4D dev, the dev set with real omissions and errors (k2/EXPERIMENTS.md FU22).

Runs scripts/e207_live_defs.py's own look() unchanged: only its module paths are pointed at CaptainCook4D (a folder of
links V.mp4 → the 360p video) and at this run's output folder. Writes data/runs/fu22{_smoke}/e207_live_defs/V.jsonl.
Usage: uv run python scripts/fusion/fu22_cc4d_look.py [--smoke]   (--smoke: the first 120 s of the first dev video)
"""
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts"]
import e207_live_defs as e  # noqa: E402
import k2_bench.video as kv  # noqa: E402
from e100_fine_steps import DEV  # noqa: E402
from k2_bench.datasets import captaincook4d  # noqa: E402

LINKS = Path("data/runs/fu22_cc4d_links")


def main(smoke):
    LINKS.mkdir(parents=True, exist_ok=True)
    for v in DEV:
        ln = LINKS / f"{v}.mp4"
        if not ln.exists():
            ln.symlink_to(captaincook4d.video_path(v).resolve())
    e.SMALL = LINKS
    e.OUT = Path("data/runs/fu22_smoke" if smoke else "data/runs/fu22")
    vids = DEV[:1] if smoke else DEV
    if smoke:
        full = kv.sample_frames
        kv.sample_frames = lambda path, fps, max_seconds=None: full(path, fps, 120.0)
    for v in vids:
        e.look(v)
    print("== done", flush=True)


if __name__ == "__main__":
    main("--smoke" in sys.argv)
