"""E79: the 9B judges smaller readers' `now` answers (k2/EXPERIMENTS.md E79). Local only, no API.

For RUN@SLUG (answers cached by another local reader, E78), the `now` answers are scored again with K2's JUDGE prompt by the
local 9B (temperature 0), so every reader is judged by the same model. Writes {v}.understanding.L{SLUG}j9.json beside the
original (answers unchanged, `judged` replaced); score with E73_PAIRS=e79 in scripts/e73_paired.py.
`RUN@qwen359bmlx4bit` re-judges the 9B's own answers (should reproduce the cache: determinism check).
Usage: uv run python scripts/e79_rejudge.py e76_plain_step@qwen354bmlx4bit ...
"""
import json
import os
import sys

os.environ["K2_READER"] = "local:mlx-community/Qwen3.5-9B-MLX-4bit"
sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import JUDGE, _chat, parse_json_list, questions  # noqa: E402

M = "qwen35_4b_mlx4"


def main():
    qs = questions("dev")
    for spec in sys.argv[1:]:
        run, slug = spec.split("@")
        same = n = 0
        for v in sorted({q["video"] for q in qs}):
            src = RUNS / run / M / f"{v}.understanding.L{slug}.json"
            res = json.loads(src.read_text())
            now = [q for q in qs if q["video"] == v and q["type"] == "now"]
            items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: "
                              f"{res['answers'].get(q['qid'], {}).get('answer', 'unknown')}" for q in now)
            raw_j = _chat(JUDGE.format(items=items)) if now else ""
            judged = {j.get("qid"): j for j in parse_json_list(raw_j)}
            for q in now:
                n += 1
                same += (judged.get(q["qid"]) or {}).get("score") == (res["judged"].get(q["qid"]) or {}).get("score")
            out = {**res, "judged": judged, "raw_judge": raw_j, "e79_judge": os.environ["K2_READER"], "e79_from": src.name}
            (RUNS / run / M / f"{v}.understanding.L{slug}j9.json").write_text(json.dumps(out, indent=1))
            print(spec, v, flush=True)
        print(f"{spec}: 9B judge agrees with the original judge on {same} / {n} `now` scores")


if __name__ == "__main__":
    main()
