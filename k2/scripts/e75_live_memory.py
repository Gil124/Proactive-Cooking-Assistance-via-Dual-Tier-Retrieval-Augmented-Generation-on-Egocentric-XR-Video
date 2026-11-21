"""E75: K2's memory from what the live prototype actually produced (k2/EXPERIMENTS.md E75). No VLM calls here.

From data/e62/{v}_deg_3h_trig32.jsonl (proto_live.py, E68's design, whole video): the observer's notes become K2 calls
(memory.build, as K2 v3), and the live tracker's per-second steps become the `step` track (as E70). Writes data/runs/e75_live/
for `k2 understand --run e75_live`; then compares with the offline simulations on the same videos
(results/understanding/e75_compare.md).
Usage: uv run python scripts/e75_live_memory.py build V1 V2 ... | compare
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench import memory  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

M, OUT = "qwen35_4b_mlx4", RUNS / os.environ.get("E75_OUT", "e75_live")  # E93: e93_live, all 14 dev videos
PHRASE = {"crack": "cracking eggs", "mix_eggs": "whisking / beating the eggs", "season": "adding salt or pepper",
          "heat_fat": "heating oil or butter in the pan", "eggs_into_pan": "pouring the eggs into the pan",
          "cook": "cooking / stirring the eggs in the pan", "plate": "putting the food on a plate / serving"}  # as e70_steps.py


def build(vids):
    meta = json.loads((RUNS / "dev38_clean" / "meta.json").read_text())
    (OUT / M).mkdir(parents=True, exist_ok=True)
    for v in vids:
        lines = [json.loads(x) for x in open(f"data/e62/{v}{os.environ.get('E75_SRC', '_deg_3h_trig32')}.jsonl")]  # E94: replayed notes
        secs = [r for r in lines if "note" not in r]
        notes = [r["note"] for r in lines if "note" in r]
        rows = sorted([{"t": n["t"], "forwarded": True, "called": True, "obs": {"text": n["text"]}} for n in notes],
                      key=lambda r: r["t"]) + [{"t": secs[-1]["t"], "forwarded": False, "called": False}]
        with open(OUT / M / f"{v}.jsonl", "w") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in rows)
        mem = memory.build(OUT / M, v)
        segs = []
        for k, r in enumerate(secs):
            if k and r["step"] == secs[k - 1]["step"]:
                continue
            end = next((j for j in range(k + 1, len(secs)) if secs[j]["step"] != r["step"]), len(secs))
            if r["step"] != "bg":
                segs.append({"t_start": r["t"], "t_end": secs[end - 1]["t"] + 1.0, "text": PHRASE[r["step"]], "n": end - k})
        mem["tracks"]["step"] = segs
        (OUT / M / f"{v}.memory.json").write_text(json.dumps(mem, indent=1))
        print(v, len(notes), "notes,", len(segs), "step segments", flush=True)
    (OUT / "meta.json").write_text(json.dumps({**meta, "run_id": OUT.name, "videos": vids,
                                               "e75": "live prototype output (proto_live.py E68 design)"}, indent=1))


def compare():
    from k2_bench.understanding import questions, summarise
    vids = json.loads((OUT / "meta.json").read_text())["videos"]
    qs = [q for q in questions("dev") if q["video"] in vids]
    L = ["# E75 — K2 memory from the live prototype vs the offline simulations (same videos)", "",
         f"Videos: {', '.join(vids)} ({len(qs)} questions); local 9B reader.", "",
         "| Memory | Understanding | Now | When ±10 s | Order | Presence (bal.) | Error events (bal.) |", "|---|---|---|---|---|---|---|"]
    out = {}
    for name, run in (("live prototype (E75)", "e75_live"), ("offline sparse + steps (E70)", "e70_trig_step"),
                      ("offline sparse (E66)", "e66_trig"), ("offline dense (dev38_clean)", "dev38_clean")):
        res = {v: json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bit.json")) for v in vids}
        s = summarise(qs, res)
        out[run] = s["understanding"]
        L.append(f"| {name} | {s['understanding']:.1%} | {s['now']:.1%} | {s['when_10s']:.1%} | {s['order']:.1%} | "
                 f"{s['presence']:.1%} | {s['error']:.1%} |")
    ok = out["e75_live"] >= out["e70_trig_step"] - 0.08
    L += ["", f"Rule (EXPERIMENTS.md E75, fixed before): live ≥ offline E70 − 8 points on the same videos: {'met' if ok else 'not met'}."]
    Path("results/understanding/e75_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    build(sys.argv[2:]) if sys.argv[1] == "build" else compare()
