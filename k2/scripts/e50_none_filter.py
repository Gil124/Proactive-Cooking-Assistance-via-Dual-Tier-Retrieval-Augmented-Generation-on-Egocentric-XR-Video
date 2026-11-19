"""E50: drop K2's "ACTION: none." segments from the memory the reader sees (k2/EXPERIMENTS.md E50). No API.

K2 v3 (`dev38_clean`) memory, local reader (E29). Arms, same questions (the frozen 618) and same reader:
`log` (memory as is) and `nonone` (action segments whose text is exactly "none." removed). Answers cached in
data/runs/dev38_clean/<model>/{v}.e50_{arm}{slug}.json. Writes results/e50_none_filter.md.
Usage: K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e50_none_filter.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench import understanding as U  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

RUN, M = "dev38_clean", "qwen35_4b_mlx4"
ARMS = ("log", "nonone")


def strip_none(mem):
    mem = json.loads(json.dumps(mem))
    mem["tracks"]["action"] = [s for s in mem["tracks"].get("action", [])
                               if (s.get("text") or "").strip().lower() != "none."]
    return mem


def answer(v, arm, qs):
    cfg = U._cfg()
    md = RUNS / RUN / M
    out = md / f"{v}.e50_{arm}{cfg.get('slug', '')}.json"
    tag = {"q": U._qhash(qs), "model": cfg["model"], "arm": arm}
    if out.exists() and json.loads(out.read_text()).get("tag") == tag:
        return json.loads(out.read_text())
    mem = json.loads((md / f"{v}.memory.json").read_text())
    log = U.memory_text(strip_none(mem) if arm == "nonone" else mem)
    raw = U._chat(U.READER.format(log=log, questions="\n".join(f"{q['qid']}: {q['question']}" for q in qs)))
    answers = {a.get("qid"): a for a in U.parse_json_list(raw)}
    now = [q for q in qs if q["type"] == "now"]
    items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: {answers.get(q['qid'], {}).get('answer', 'unknown')}"
                      for q in now)
    judged = {j.get("qid"): j for j in U.parse_json_list(U._chat(U.JUDGE.format(items=items)))} if now else {}
    r = {"tag": tag, "answers": answers, "judged": judged, "raw_reader": raw}
    out.write_text(json.dumps(r, indent=1))
    print(v, arm, len(answers), "answers", flush=True)
    return r


def main():
    base = U.questions("dev")
    vids = sorted({q["video"] for q in base})
    L = ["# E50 — K2 v3 memory without \"ACTION: none.\" segments (local reader)", "",
         f"Reader `{U._cfg()['model']}`; {len(base)} frozen questions.", "",
         "| Arm | understanding | now | when ≤ 10 s | order | presence | presence false-yes | error |", "|---|---|---|---|---|---|---|---|"]
    f = lambda x: "–" if x is None or x != x else f"{x:.0%}"
    for arm in ARMS:
        res = {v: answer(v, arm, [q for q in base if q["video"] == v]) for v in vids}
        s, ci = U.summarise(base, res), U.bootstrap(base, res)
        L.append(f"| {arm} | {f(s['understanding'])} ({f(ci[0])}–{f(ci[1])}) | {f(s['now'])} | {f(s['when_10s'])} | "
                 f"{f(s['order'])} | {f(s['presence'])} | {f(s['presence_false_yes'])} | {f(s['error'])} |")
    L += ["", "Rule (EXPERIMENTS.md E50, fixed before): adopt if nonone ≥ log + 3 overall and `now` not worse by more than 3."]
    Path("results/e50_none_filter.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
