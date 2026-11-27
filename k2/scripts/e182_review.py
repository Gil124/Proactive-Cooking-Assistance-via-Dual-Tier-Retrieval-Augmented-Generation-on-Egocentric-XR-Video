"""E182 author check: the 2B met the rule (understanding within 3 points of the 4B, model-judged). Does its memory
describe the video as well as the 4B's, by eye? Two moments per dev video (seed 0) where the two memories' food and
action entries differ; a 6 s clip around each; options: the 4B's and the 2B's entries active at that moment (names
hidden, order shuffled). The author ticks every option that is right.
Writes results/understanding/e182_review_clips.json and e182_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e182_review.py
"""
import json
import random
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench.memory import _active  # noqa: E402

TAG = "e182"
RUNS = {"4B observer (dev38_clean)": "data/runs/dev38_clean/qwen35_4b_mlx4",
        "2B observer (e182_models)": "data/runs/e182_models/qwen35_2b_mlx4"}


def note(mem: dict, t: float) -> str | None:
    f, a = _active(mem["tracks"]["food"], t), _active(mem["tracks"]["action"], t)
    if not f and not a:
        return None
    return f"Food: {f or '(none)'}\nAction: {a or '(none)'}"


def main():
    rng, clips = random.Random(0), []
    vids = sorted(p.name.split(".")[0] for p in Path(RUNS["2B observer (e182_models)"]).glob("*.memory.json"))
    for v in vids:
        mems = {k: json.load(open(f"{d}/{v}.memory.json")) for k, d in RUNS.items()}
        end = min(max(s["t_end"] for s in m["tracks"]["food"] + m["tracks"]["action"]) for m in mems.values())
        cand = []
        for t in range(10, int(end) - 5, 5):
            ns = {k: note(m, t) for k, m in mems.items()}
            if all(ns.values()) and len(set(ns.values())) == 2:
                cand.append((t, ns))
        rng.shuffle(cand)
        for t, ns in sorted(cand[:2]):
            clips.append({"id": f"{v}|{t}", "video": v, "t0": max(0.0, t - 3), "t1": t + 3,
                          "question": "Which memory entry describes what is happening in the middle of this clip?",
                          "options": [{"src": k, "text": n} for k, n in ns.items()]})
    out = Path(f"results/understanding/{TAG}_review_clips.json")
    out.write_text(json.dumps(clips, indent=1))
    subprocess.run([sys.executable, "scripts/claim_review_page.py", str(out),
                    f"results/understanding/{TAG}_review.html", "Which memory is right here?",
                    "Each clip is 6 s around a moment where two versions of K2's memory disagree. Tick every option "
                    "that describes the middle of the clip correctly (or none / unsure)."], check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
