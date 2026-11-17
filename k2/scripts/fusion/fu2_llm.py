"""FU2 arm D: a local LLM matches each distinct K2 note (Action + Food) to a K1 step. No API.

Qwen3.5 9B MLX 4-bit, text only, thinking off, temperature 0 (the E29 reader). One answer per
distinct (action, food) pair of the run's VLM calls on dev, cached in
results/fusion/fu2_llm_<run>.jsonl (resumes). Usage: uv run python scripts/fusion/fu2_llm.py [run]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import _local_chat  # noqa: E402

RUN = sys.argv[1] if len(sys.argv) > 1 else "dev38_clean"
M = "qwen35_4b_mlx4"
DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
CFG = {"local": "mlx-community/Qwen3.5-9B-MLX-4bit", "max_tokens": 12}
# the 11 K1 action classes of config/label_map.yaml, in recipe order: (class, short name, step).
# Named options, "none" first: a numbered menu with "0. none" last drew "4" for "holding laptop"
# (position bias; first 44 answers, discarded 2026-11-17).
STEPS = [("crack", "crack", "crack eggs into a bowl"),
         ("mix_eggs", "whisk", "whisk or beat the eggs in the bowl"),
         ("season", "season", "add salt or pepper"),
         ("fat_into_pan", "fat in pan", "put oil or butter into the pan"),
         ("heat_fat", "heat fat", "heat the oil or melt the butter in the pan"),
         ("pan_to_heat", "pan on stove", "put the pan on the stove"),
         ("eggs_into_pan", "eggs into pan", "pour the eggs into the pan"),
         ("cook", "cook eggs", "stir or cook the eggs in the pan"),
         ("remove_from_heat", "off heat", "take the pan off the heat"),
         ("finish_off_heat", "finish off heat", "let the eggs finish cooking off the heat"),
         ("plate", "plate", "put the eggs on a plate, garnish, serve")]
PROMPT = """A head camera in a kitchen wrote this note about one moment:
Action: {action}
Food: {food}

Is the person doing one of these egg-recipe steps right now? Steps:
none: not one of these steps (another food, another task, holding or reaching, or cannot tell)
{menu}

Answer with the step's name only (e.g. "none" or "whisk")."""
MENU = "\n".join(f"{n}: {d}" for _, n, d in STEPS)
BY_NAME = {n: c for c, n, _ in STEPS}

out = Path("results/fusion") / f"fu2_llm_{RUN}.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
done = {(r["action"], r["food"]) for r in map(json.loads, open(out))} if out.exists() else set()
pairs = []
for v in DEV:
    for r in map(json.loads, open(RUNS / RUN / M / f"{v}.jsonl")):
        if r.get("called") and r.get("obs"):
            tx = r["obs"].get("text") or {}
            p = (tx.get("action", ""), tx.get("food", ""))
            if p not in done and p not in pairs:
                pairs.append(p)
print(f"{len(done)} cached, {len(pairs)} to ask", flush=True)
with open(out, "a") as f:
    for i, (a, fo) in enumerate(pairs):
        ans = _local_chat(CFG, PROMPT.format(action=a, food=fo, menu=MENU)).strip()
        key = ans.lower().strip(' ."\'*`')
        cls = BY_NAME.get(key) or next((c for n, c in sorted(BY_NAME.items(), key=lambda x: -len(x[0]))
                                        if n in key), "other")
        f.write(json.dumps({"action": a, "food": fo, "answer": ans, "class": cls}) + "\n")
        f.flush()
        if i % 100 == 0:
            print(i, a, "|", fo, "→", cls, flush=True)
