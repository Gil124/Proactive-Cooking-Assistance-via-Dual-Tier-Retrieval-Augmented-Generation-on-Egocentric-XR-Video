"""E21: how well does K2's registry anchor things over time? (EXPERIMENTS.md E21)

Replays each video's `Thing:` lines through k2_bench.anchor.Registry (deterministic, so it
reproduces the run's registry exactly) and reports, without any API:
  entries / video, sightings per entry, % of entries seen again > 2 min after first sighting,
  NEW lines merged by the matcher, menu references, bad references, unparsed lines.
Then writes an author audit page for the review videos: per entry with >= 2 sightings, the
frame at its first sighting and at up to 3 later ones, with K2's state; the author marks each
later sighting "same thing / different / can't tell" and may mark an entry as a duplicate of
another (names per physical object, FOLIO's audit [T46]).
Usage: uv run python scripts/e21_anchor_audit.py dev21 qwen35_4b_mlx4 [--videos 22_137 16_44 22_26]
Open: http://127.0.0.1:8765/results/runs/{run}/anchor/review.html (scripts/serve_review.py)
"""
import argparse
import html
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import cv2

sys.path.insert(0, "src")
from k2_bench.anchor import Registry  # noqa: E402
from k2_bench.models.vlm import observe_config  # noqa: E402
from k2_bench.paths import RESULTS, RUNS  # noqa: E402
from k2_bench.understanding import mmss  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("model")
ap.add_argument("--videos", nargs="+", default=["22_137", "16_44", "22_26"])
args = ap.parse_args()
run_dir = RUNS / args.run / args.model
meta = json.loads((RUNS / args.run / "meta.json").read_text())
acfg = observe_config(meta.get("observe_variant", "anchor")).get("anchor") or {}


def replay(vid):
    reg = Registry(**acfg)
    calls = []
    for line in open(run_dir / f"{vid}.jsonl"):
        r = json.loads(line)
        txt = (r.get("obs") or {}).get("text") or {}
        if not r.get("called") or "thing" not in txt and "item" not in txt:
            continue
        reg.menu(r["t"])  # the menu the model saw (numbering), if the code is unchanged
        e = reg.update(r["t"], txt.get("thing", ""))
        live = (txt.get("item") or "").split(" (")[0] or None
        calls.append((r["t"], txt.get("thing", ""), e.id if e else None, txt.get("action", ""),
                      live))
    return reg, calls


def live_entries(vid):
    """Entries as the run stored them: each call's `item` field, 'bowl-1 (bowl): white, …'."""
    out = {}
    for line in open(run_dir / f"{vid}.jsonl"):
        r = json.loads(line)
        it = ((r.get("obs") or {}).get("text") or {}).get("item") if r.get("called") else None
        if not it:
            continue
        head, _, state = it.partition(": ")
        eid, _, noun = head.partition(" (")
        e = out.setdefault(eid, SimpleNamespace(id=eid, noun=noun.rstrip(")"), history=[]))
        e.history.append((r["t"], state))
    for e in out.values():
        e.first_t, e.last_t = e.history[0][0], e.history[-1][0]
    return list(out.values())


rows, per_video = [], {}
echo = {"echo": 0, "frozen": 0, "pairs": 0, "agree": 0, "calls": 0}
for vid in meta["videos"]:
    if not (run_dir / f"{vid}.jsonl").exists():
        continue
    reg, calls = replay(vid)
    per_video[vid] = (reg, calls)
    ents = reg.entries
    n = len(calls)
    later = [e for e in ents if any(t - e.first_t > 120 for t, _ in e.history)]
    rows.append((vid, n, len(ents), sum(e.refs for e in ents) / max(len(ents), 1),
                 len(later) / max(len(ents), 1), reg.stats))
    # echo: the Thing line is word for word the previous one; frozen: ... while the Action changed
    things = [(c[1].strip().lower(), c[3].strip().lower()) for c in calls]
    pairs = [(a, b) for a, b in zip(things, things[1:]) if b[0] and not b[0].startswith("none")]
    echo["echo"] += sum(a[0] == b[0] for a, b in pairs)
    echo["frozen"] += sum(a[0] == b[0] and a[1] != b[1] for a, b in pairs)
    echo["pairs"] += len(pairs)
    echo["agree"] += sum(c[2] == c[4] for c in calls)
    echo["calls"] += len(calls)

lines = [f"# E21 anchoring — {args.run} / {args.model} (no API; counts from the registry replayed with the current code; audit page from the run's stored items)", "",
         "| Video | Calls | Entries | Sightings / entry | Entries seen again > 2 min later | "
         "Menu refs | refs vetoed | NEW | NEW merged by matcher | none | bad ref | unparsed |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
tot = {k: 0 for k in ("ref", "ref_vetoed", "new", "merged_new", "none", "bad_ref", "unparsed")}
for vid, n, ne, spe, lat, st in rows:
    for k in tot:
        tot[k] += st.get(k, 0)
    lines.append(f"| {vid} | {n} | {ne} | {spe:.1f} | {lat:.0%} | {st['ref']} | {st.get('ref_vetoed', 0)} | {st['new']} | "
                 f"{st['merged_new']} | {st['none']} | {st['bad_ref']} | {st['unparsed']} |")
calls_all = sum(r[1] for r in rows)
lines += ["", f"All: {calls_all} calls; menu references {tot['ref'] / max(calls_all, 1):.0%}, "
          f"vetoed {tot['ref_vetoed'] / max(calls_all, 1):.0%}, new {tot['new'] / max(calls_all, 1):.0%}, matcher merges "
          f"{tot['merged_new'] / max(calls_all, 1):.0%}, none {tot['none'] / max(calls_all, 1):.0%}, "
          f"bad references {tot['bad_ref'] / max(calls_all, 1):.0%}, unparsed "
          f"{tot['unparsed'] / max(calls_all, 1):.0%}."]
ech = {"echo": echo["echo"] / max(echo["pairs"], 1), "frozen": echo["frozen"] / max(echo["pairs"], 1),
       "replay_agrees_live": echo["agree"] / max(echo["calls"], 1)}
lines += ["", f"Echo (Thing line word for word the previous one): {ech['echo']:.0%}; frozen (same "
          f"Thing line while the Action changed): {ech['frozen']:.0%}. Replay agrees with the live "
          f"run's item on {ech['replay_agrees_live']:.0%} of calls (< 100 %: the registry code "
          "changed after the run; the menus shown to the model came from the run's code)."]
(RESULTS / f"e21_anchor_{args.run}.json").write_text(json.dumps(
    {"stats": tot, "calls": calls_all, **ech}, indent=1))
out_md = RESULTS / f"e21_anchor_{args.run}.md"
out_md.write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# ---------------------------------------------------------------- author audit page
page_dir = RESULTS / "runs" / args.run / "anchor"
(page_dir / "frames").mkdir(parents=True, exist_ok=True)
E = html.escape
cards = []
for vid in args.videos:
    if vid not in per_video:
        continue
    reg, calls = per_video[vid]
    live = live_entries(vid)  # what the run stored (the replay can differ if the code changed)
    cap = cv2.VideoCapture(f"data/review_video/{vid}.mp4")

    def grab(t):
        p = page_dir / "frames" / f"{vid}_{t:.1f}.jpg"
        if not p.exists():
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, fr = cap.read()
            if ok:
                fr = cv2.resize(fr, (fr.shape[1] // 2, fr.shape[0] // 2))
                cv2.imwrite(str(p), fr, [cv2.IMWRITE_JPEG_QUALITY, 75])
        return f"frames/{p.name}"

    ents = [e for e in live if len(e.history) >= 2]
    ids = [e.id for e in live]
    for e in ents:
        hist = e.history
        picks = [hist[0]] + ([hist[i] for i in sorted({len(hist) // 3, 2 * len(hist) // 3,
                                                        len(hist) - 1}) if i > 0])
        sights = []
        for k, (t, state) in enumerate(picks):
            key = f"{vid}|{e.id}|{t:.1f}"
            ctl = "" if k == 0 else (
                f"<div class=ctl>"
                + "".join(f"<label><input type=radio name='{E(key)}' value={v}> {lab}</label>"
                          for v, lab in (("same", "same thing"), ("different", "different"),
                                         ("unclear", "can't tell")))
                + "</div>")
            sights.append(f"<div class=s><img loading=lazy src='{grab(t)}'><div><b>{mmss(t)}</b> "
                          f"{'first seen' if k == 0 else ''}<br>{E(state)}</div>{ctl}</div>")
        dup = "".join(f"<option>{E(i)}</option>" for i in ids if i != e.id)
        cards.append(f"""<div class=card><h3>{E(vid)} · <code>{E(e.id)}</code> · "{E(e.noun)}" ·
{len(hist)} sightings, {mmss(e.first_t)}–{mmss(e.last_t)}</h3><div class=row>{''.join(sights)}</div>
<p>Is this the same physical thing as another entry? <select data-k="{E(vid)}|{E(e.id)}" class=dup>
<option value="">no</option>{dup}</select></p></div>""")
    cap.release()
(page_dir / "review.html").write_text(f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Anchoring check</title>
<style>:root{{--bg:#fafaf7;--fg:#1d1d1b;--mut:#666;--card:#fff;--line:#ddd}}
@media (prefers-color-scheme:dark){{:root{{--bg:#161615;--fg:#eee;--mut:#aaa;--card:#222;--line:#444}}}}
body{{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui;margin:0 auto;max-width:1100px;padding:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;margin:12px 0}}
.row{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}}
@media (max-width:760px){{.row{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
img{{width:100%;border-radius:4px}} h3{{font-size:1rem;margin:0 0 8px}} .ctl{{font-size:.9rem}}
select,button{{font:inherit}}</style></head><body>
<h1>Anchoring check — {E(args.run)}</h1>
<p>Each card is one thing K2's registry named (for example <code>bowl-1</code>). The first frame is
when it was first named; the others are later moments when K2 said the hands were working with
the <i>same</i> thing. For each later frame: is it the same physical thing? If two cards are the
same object under two names, pick the other name in the box. Saved in this browser;
<button id=dl>Download my labels</button> when done. <span id=n></span></p>
{''.join(cards) or '<p>No entries with two or more sightings.</p>'}
<script>
const K='anchor-{E(args.run)}';let L={{}};try{{L=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
const save=()=>{{try{{localStorage.setItem(K,JSON.stringify(L))}}catch(e){{}};
 document.getElementById('n').textContent=Object.keys(L).length+' marked'}};
document.querySelectorAll('input[type=radio]').forEach(i=>{{if(L[i.name]===i.value)i.checked=true;
 i.onchange=()=>{{L[i.name]=i.value;save()}}}});
document.querySelectorAll('select.dup').forEach(s=>{{s.value=L['dup|'+s.dataset.k]||'';
 s.onchange=()=>{{L['dup|'+s.dataset.k]=s.value;save()}}}});
document.getElementById('dl').onclick=()=>{{const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(L,null,1)],{{type:'application/json'}}));
 a.download='anchor_{E(args.run)}.json';a.click()}};save();
</script></body></html>""")
print(f"Wrote {out_md} and {page_dir / 'review.html'} ({len(cards)} entries)")
