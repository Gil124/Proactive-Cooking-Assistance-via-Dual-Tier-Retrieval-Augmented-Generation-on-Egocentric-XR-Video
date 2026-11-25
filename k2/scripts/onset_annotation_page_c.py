"""Onset annotation, Part C (protocol 2026-11-25, Notes/24 §2: ≈ 100 more onsets, spread over the dev videos).

Same rule and page as `onset_annotation_page.py` (no system times shown; mark the first instant the step's defining
action is observably in progress, or "not in this clip"). Clips: dev *when* questions not yet labelled (not in the E125
review nor in Parts A / B), up to 7 per video (seed 1), 90 s windows from a jittered start near the dataset's time, so
the window does not reveal it. The first 30 (2–3 per video) are also the second-annotator set. Dev only, never test.
Writes results/understanding/onset_annotation_c_clips.json and onset_annotation_c.html (labels download as
onset_annotation_c.json; keep it in data/author/).
Usage: python3 scripts/onset_annotation_page_c.py
"""
import json
import random
import re
from pathlib import Path

OUT = Path("results/understanding")
qs = [json.loads(line) for line in open(OUT / "questions_dev.jsonl")]
qs = [q for q in qs if q["type"] == "when"]
done = {c["id"] for c in json.load(open(OUT / "e125_review_clips.json"))} | {c["id"] for c in json.load(open(OUT / "onset_annotation_clips.json"))}
rng = random.Random(1)
clips = []
for v in dict.fromkeys(q["video"] for q in qs):
    pool = [q for q in qs if q["video"] == v and q["qid"] not in done]
    rng.shuffle(pool)
    for k, q in enumerate(sorted(pool[:7], key=lambda q: q["t"])):
        t0 = max(0.0, q["t"] - 30 + rng.uniform(-10, 10))
        step = re.search(r'"(.+)"', q["question"])[1]
        clips.append({"id": q["qid"], "part": "C", "video": v, "t0": round(t0, 1), "t1": round(t0 + 90, 1),
                      "question": f'When does this start: "{step}"?', "second": False})
# the second-annotator set: 2–3 per video, spread
byv = {}
for c in clips:
    byv.setdefault(c["video"], []).append(c)
n = 0
for k in range(3):
    for v, cs in byv.items():
        if n < 30 and k < len(cs):
            cs[k]["second"] = True
            n += 1
json.dump(clips, open(OUT / "onset_annotation_c_clips.json", "w"), indent=1)
page = (OUT / "onset_annotation.html").read_text()
a = page.index("const C=") + len("const C=")
b = page.index(', KEY="onset_annotation"')
page = page[:a] + json.dumps(clips) + ', KEY="onset_annotation_c"' + page[b + len(', KEY="onset_annotation"'):]
page = page.replace("<h2>Part B: unfiltered sample</h2>", "<h2>Part C: more onsets (unfiltered)</h2>")
page = page.replace("<title>Step onset annotation</title>", "<title>Step onset annotation C</title>").replace("<h1>Step onset annotation</h1>", "<h1>Step onset annotation, part C</h1>")
(OUT / "onset_annotation_c.html").write_text(page)
print(f"Wrote {OUT / 'onset_annotation_c.html'}: {len(clips)} clips over {len(byv)} videos; {n} in the second-annotator set")
# the second annotator's own page (own storage key, only their 30 clips; no labels from the author shown)
sec = [c for c in clips if c["second"]] + []
page2 = (OUT / "onset_annotation_c.html").read_text()
a = page2.index("const C=") + len("const C=")
b = page2.index(', KEY="onset_annotation_c"')
page2 = page2[:a] + json.dumps(sec) + ', KEY="onset_annotation_c2"' + page2[b + len(', KEY="onset_annotation_c"'):]
page2 = page2.replace("<h1>Step onset annotation, part C</h1>", "<h1>Step onset annotation (second annotator)</h1>")
(OUT / "onset_annotation_c2.html").write_text(page2)
print(f"Wrote {OUT / 'onset_annotation_c2.html'}: {len(sec)} clips for the second annotator")
