"""E30b: the identity questions (E30) scored by code from the items track, no reader.

For each question ("is the <thing> at A the same physical object as the <thing> at B?"), take the
item entries within ±W s of A and of B whose noun shares a word with <thing> (or a container word
for container-like things). Same if one id appears at both times; different if both times have a
matching item and no id is shared; unknown otherwise. Scored like E30 (balanced accuracy over the
answered yes/no, recall of same / different, unknown rate).
Usage: uv run python scripts/e30b_identity_code.py dev21c dev37a_cl1 dev38 [--w 4]
"""
import json
import re
import sys
from pathlib import Path

M = "qwen35_4b_mlx4"
W = float(sys.argv[sys.argv.index("--w") + 1]) if "--w" in sys.argv else 4.0
runs = [a for a in sys.argv[1:] if not a.startswith("--") and not re.fullmatch(r"[\d.]+", a)]
Q = [json.loads(line) for line in open("results/understanding/questions_identity_dev.jsonl")]
VESSEL = {"container", "bowl", "jar", "box", "tub", "carton", "bottle", "jug", "cup", "plate", "bag"}


def sec(x):
    m, s = x.split(":")
    return int(m) * 60 + int(s)


def words(x):
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", x.lower())}


def ids_at(items, t, noun):
    nw = words(noun)
    out = set()
    for s in items:
        if s["t_start"] - W <= t <= s["t_end"] + W:
            m = re.match(r"([\w-]+) \(([^)]*)\)", s["text"])
            if not m:
                continue
            iw = words(m[2]) | words(m[1].rsplit("-", 1)[0])
            if iw & nw or (iw & VESSEL and nw & VESSEL):
                out.add(m[1])
    return out


def answer(run, q):
    items = json.loads((Path("data/runs") / run / M / f"{q['video']}.memory.json").read_text())[
        "tracks"].get("items", [])
    a, b = re.findall(r"\d\d:\d\d", q["question"])[:2]
    noun = re.search(r"Is the (.+?) the person", q["question"])[1]
    x, y = ids_at(items, sec(a), noun), ids_at(items, sec(b), noun)
    if not x or not y:
        return "unknown"
    return "yes" if x & y else "no"


lines = ["# E30b — identity questions scored from the items track by code (no reader)", "",
         f"{len(Q)} questions (E30), ±{W:g} s around each time, noun-matched item ids.", "",
         "| Run | Balanced (answered) | Same recall | Different recall | Unknown |", "|---|---|---|---|---|"]
for run in runs:
    ans = [(q["gold"], answer(run, q)) for q in Q]
    same = [a for g, a in ans if g == "yes"]
    diff = [a for g, a in ans if g == "no"]
    rs = sum(a == "yes" for a in same) / len(same)
    rd = sum(a == "no" for a in diff) / len(diff)
    ok = [(g, a) for g, a in ans if a != "unknown"]
    s_ok = [a for g, a in ok if g == "yes"]
    d_ok = [a for g, a in ok if g == "no"]
    bal = (sum(a == "yes" for a in s_ok) / max(len(s_ok), 1) + sum(a == "no" for a in d_ok) / max(len(d_ok), 1)) / 2
    unk = sum(a == "unknown" for _, a in ans) / len(ans)
    lines.append(f"| {run} | {bal:.0%} ({len(s_ok)} same / {len(d_ok)} diff answered) | {rs:.0%} | "
                 f"{rd:.0%} ({sum(a == 'no' for a in diff)} / {len(diff)}) | {unk:.0%} |")
Path("results/e30b_identity_code.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
