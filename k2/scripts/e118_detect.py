"""E118: unprompted error detection — a 4B look at each finished step of the live fine log (k2/EXPERIMENTS.md E118).
No API; Mac (MLX).

For every segment of the live fine step log (E100c's; 14 dev videos; ≥ 5 s, not "other"), the observer's 4B (thinking
off) sees 6 frames evenly spaced over it (as E107's frames, 448 px) and is asked whether the person made a mistake in
that step. Gold yes: an annotated visual error (the benchmark's VISUAL_ERRORS) of that step in that video overlaps the
segment in time. Balanced accuracy (chance 50 %), precision, recall; paired video bootstrap (10,000, seed 0).
Writes data/runs/e118_detect.json and results/understanding/e118_detect.md.
Usage: uv run python scripts/e118_detect.py [--dry]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, fine_logs  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import VISUAL_ERRORS, _errors, clean  # noqa: E402

OUT = Path("data/runs/e118_detect.json")


def prompt(step):
    return ("These 6 frames, in time order, are from an egocentric cooking video, during the step "
            f"\"{step}\". Did the person make a mistake in this step (for example a wrong amount, a wrong technique, a "
            "wrong or missed preparation, the wrong heat or timing)? Answer yes or no.")


def items():
    logs, _ = fine_logs()
    errs = _errors()
    out = []
    for v in DEV:
        E = [e for e in errs.get(v, []) if e["tag"] in VISUAL_ERRORS and e["t_start"] >= 0]
        for i, s in enumerate(logs[v]):
            if s["t_end"] - s["t_start"] < 5 or s["text"] == "other":
                continue
            gold = any(clean(e["step"]) == s["text"] and e["t_start"] < s["t_end"] and e["t_end"] > s["t_start"] for e in E)
            out.append({"id": f"{v}/{i}", "video": v, "step": s["text"],
                        "w": (int(s["t_start"]), int(np.ceil(s["t_end"]))), "gold": "yes" if gold else "no"})
    return out


def bal(it, ok, pick):
    s = {"yes": [], "no": []}
    for v in pick:
        for x in it:
            if x["video"] == v:
                s[x["gold"]].append(ok[x["id"]])
    return (np.mean(s["yes"]) + np.mean(s["no"])) / 2 if s["yes"] and s["no"] else 0.5


def main(dry):
    it = items()
    print(len(it), "segments,", sum(x["gold"] == "yes" for x in it), "with an annotated error", flush=True)
    if dry:
        print(it[0], prompt(it[0]["step"]))
        return
    from k2_bench.models import load_model
    m = load_model("qwen35_4b_mlx4", "mps")
    ans = json.loads(OUT.read_text()) if OUT.exists() else {}
    for v in DEV:
        vi = [x for x in it if x["video"] == v and x["id"] not in ans]
        if not vi:
            continue
        fr = frames(v, {x["w"] for x in vi})
        for x in vi:
            ims = fr[x["w"]]
            p = m._template(m.processor, m.config, prompt(x["step"]), num_images=len(ims), enable_thinking=False)
            out = m._generate(m.model, m.processor, p, image=ims, max_tokens=8, temperature=0.0, verbose=False)
            ans[x["id"]] = str(getattr(out, "text", out)).split("</think>")[-1].strip()
        OUT.write_text(json.dumps(ans, indent=1))
        print(v, len(vi), "segments looked at", flush=True)
    said = {x["id"]: "yes" if ans[x["id"]].lower().startswith("yes") else "no" for x in it}
    ok = {x["id"]: float(said[x["id"]] == x["gold"]) for x in it}
    tp = sum(said[x["id"]] == "yes" and x["gold"] == "yes" for x in it)
    py, gy = sum(said[x["id"]] == "yes" for x in it), sum(x["gold"] == "yes" for x in it)
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([bal(it, ok, p) - 0.5 for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    b = bal(it, ok, DEV)
    L = ["# E118 — unprompted error detection: a 4B look at each finished step of the live fine log", "",
         f"{len(it)} segments (≥ 5 s) of the live fine log on {len(DEV)} dev videos; {gy} overlap an annotated visual error of that step. Objective.", "",
         "| Measure | value |", "|---|---|", f"| balanced accuracy | {b:.1%} |", f"| said yes | {py} ({py / len(it):.0%}) |",
         f"| precision | {tp / py if py else 0:.1%} ({tp} / {py}) |", f"| recall | {tp / gy:.1%} ({tp} / {gy}) |", "",
         f"Balanced − chance: {(b - 0.5) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md E118, fixed before): a look at each finished step detects errors if balanced accuracy − 50 % is ≥ +5 points "
         f"with the interval excluding 0: {'met' if b - 0.5 >= 0.05 and lo > 0 else 'not met'}."]
    Path("results/understanding/e118_detect.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv)
