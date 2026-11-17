"""
Pages for judging K2's understanding by hand (Notes/15): one per video, comparing models.

results/runs/{run}/understanding/index.html   scores per model, links to the videos
results/runs/{run}/understanding/{video}.html video + timeline (gold vs each model's memory),
                                              "what K2 says now" panel synced to the video,
                                              every question with every model's answer,
                                              and a ranking form (saved in the browser,
                                              downloadable as JSON for
                                              results/runs/{run}/author/; a saved file is
                                              shown on the page and pre-fills the form).
"""

from __future__ import annotations

import html
import json

from k2_bench import segments
from k2_bench.paths import RESULTS, RUNS

E = html.escape

CSS = """
:root { --bg:#fbfbf9; --fg:#1b1b19; --muted:#6b6a65; --line:#e3e2dc; --gold:#2a78d6;
        --err:#d03b3b; --a:#e9eef6; --b:#f4f1ea; --ok:#d9f0dc; --part:#fbefc9; --bad:#f8d9d6; }
* { box-sizing:border-box } body { margin:0; font:14px/1.45 system-ui,-apple-system,sans-serif;
  background:var(--bg); color:var(--fg) }
main { max-width:1400px; margin:0 auto; padding:20px 16px 60px }
h1 { font-size:20px; margin:0 0 4px } h2 { font-size:16px; margin:28px 0 8px }
.sub { color:var(--muted); margin:0 0 16px } a { color:var(--gold) }
table { border-collapse:collapse; width:100% } th,td { border-bottom:1px solid var(--line);
  padding:6px 8px; text-align:left; vertical-align:top } th { font-weight:600; background:#f2f1ec }
.num { text-align:right; font-variant-numeric:tabular-nums }
.wrap { overflow-x:auto; border:1px solid var(--line); background:#fff }
.top { display:grid; grid-template-columns:minmax(0,1.1fr) minmax(0,1fr); gap:16px }
@media (max-width:900px){ .top { grid-template-columns:1fr } }
video { width:100%; max-height:460px; object-fit:contain; background:#000; border-radius:4px }
#now { background:#fff; border:1px solid var(--line); padding:8px 10px; max-height:420px;
  overflow:auto } #now .m { margin:0 0 8px } #now .k { color:var(--muted); font-size:12px }
#now .goldnow { color:var(--gold); font-weight:600; margin-bottom:8px }
svg text { font-size:11px; fill:var(--fg) } .lane-label { fill:var(--muted) }
.seg { cursor:pointer } .seg:hover { stroke:#000; stroke-width:1 }
.q td { font-size:13px } .q .ans { max-width:220px } .ok { background:var(--ok) }
.part { background:var(--part) } .bad { background:var(--bad) } .na { color:var(--muted) }
.badge { display:inline-block; font-size:11px; padding:1px 6px; border-radius:8px;
  background:#ecebe5; margin-right:4px } .gold { color:var(--gold) }
.rank select, .rank textarea { font:inherit } .rank textarea { width:100%; min-height:40px }
button { font:inherit; padding:6px 12px; border:1px solid var(--line); background:#fff;
  border-radius:4px; cursor:pointer }
"""

TYPE_HELP = {"now": "what is happening at a moment (judged 0 / ½ / 1)",
             "when": "when a gold step started (correct if within 10 s)",
             "order": "which of two steps came first (chance 50 %)",
             "presence": "did a step happen at all (half are from other videos)",
             "error": "is an annotated mistake visible in the record (half are decoys)"}


def _pct(v):
    return "–" if v is None else f"{v:.0%}"


def _cell_class(q, s):
    if s is None:
        return "bad"
    if q["type"] == "when":
        return "ok" if s <= 10 else "part" if s <= 30 else "bad"
    return "ok" if s >= 0.99 else "part" if s > 0 else "bad"


def write_pages(run_id, meta, qs, per_model, summary, sub="understanding", grid=True):
    from k2_bench.understanding import TYPES, _errors, clean, mmss, score_one

    out = RESULTS / "runs" / run_id / sub  # sub: a focused page set (scripts/focus_pages.py)
    out.mkdir(parents=True, exist_ok=True)
    models = sorted(per_model, key=lambda m: -(summary["models"][m]["understanding"] or 0))
    vids = sorted({q["video"] for q in qs})
    video_root = f"../../../../data/runs/{run_id}/videos"
    has_videos = grid and (RUNS / run_id / "videos").exists()
    source_root = "../../../../data/review_video"  # fallback: plain video, remuxed (faststart)

    # ---------------------------------------------------------------- index
    rows = []
    for m in models:
        s = summary["models"][m]
        rows.append(f"<tr><td>{E(m)}</td><td class=num><b>{_pct(s['understanding'])}</b></td>"
                    + "".join(f"<td class=num>{_pct(s[k])}</td>" for k in
                              ("now", "when_10s", "order", "presence", "error", "error_recall",
                               "abstain_rate")) + "</tr>")
    links = " · ".join(f"<a href='{v}.html'>{v}</a>" for v in vids)
    (out / "index.html").write_text(f"""<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>K2 understanding</title>
<style>{CSS}</style></head><body><main>
<h1>Does K2 understand what is happening? — run {E(run_id)}</h1>
<p class=sub>K2's memory (what each model wrote, in its own words) is read by a fixed text model
({E(summary['reader'])}) that never sees the video, the gold, or K1, and answers
{summary['n_questions']} questions made from CaptainCook4D's annotations. Higher is better.
Not step classification: see Notes/15.</p>
<div class=wrap><table><tr><th>Model</th><th class=num>Understanding</th><th class=num>Now</th>
<th class=num>When ±10 s</th><th class=num>Order</th><th class=num>Presence</th>
<th class=num>Error events</th><th class=num>Error recall</th><th class=num>Says unknown</th></tr>
{''.join(rows)}</table></div>
<h2>How to read</h2><ul>{''.join(f'<li><b>{t}</b>: {TYPE_HELP[t]}</li>' for t in TYPES)}
<li><b>Understanding</b>: mean of the five. Presence, order and errors are balanced, so 50 % is
guessing.</li></ul>
<h2>Videos</h2><p>Open a video to watch it with each model's memory and answers, and to rank
the models yourself: {links}</p>
</main></body></html>""")

    # ---------------------------------------------------------------- per video
    errs = _errors()
    for vid in vids:
        vqs = [q for q in qs if q["video"] == vid]
        gold = [s for s in segments.load().get(vid, [])]
        verr = [e for e in errs.get(vid, []) if e["t_start"] >= 0]
        mems = {m: json.loads((RUNS / run_id / m / f"{vid}.memory.json").read_text())
                for m in models if (RUNS / run_id / m / f"{vid}.memory.json").exists()}
        dur = max([s["t_end"] for s in gold] + [seg["t_end"] for mem in mems.values()
                   for tr in mem["tracks"].values() for seg in tr] + [1.0])
        data = {"dur": dur,
                "gold": [[s["t_start"], s["t_end"], clean(s["source_label"])] for s in gold],
                "err": [[e["t_start"], e["t_end"], f"{e['tag']}: {e['description']}"]
                        for e in verr],
                "models": {m: {tr: [[s["t_start"], s["t_end"], s.get("text", "")]
                                    for s in mems[m]["tracks"].get(tr, [])]
                               for tr in ("food", "action")} for m in mems}}
        # timeline svg
        W, L, H = 1360, 190, 20
        lanes = [("Gold step", "gold", data["gold"]), ("Gold errors", "err", data["err"])]
        for m in mems:
            lanes += [(f"{m} · food", "a", data["models"][m]["food"]),
                      (f"{m} · action", "b", data["models"][m]["action"])]
        svg = [f"<svg id=tl viewBox='0 0 {W} {len(lanes) * (H + 4) + 24}' width='100%'>"]
        x = lambda t: L + (W - L - 10) * t / dur  # noqa: E731
        for k, (name, kind, segs) in enumerate(lanes):
            y = k * (H + 4) + 4
            svg.append(f"<text class=lane-label x=4 y={y + 14}>{E(name[:30])}</text>")
            for i, (a, b, txt) in enumerate(segs):
                fill = {"gold": "#cfe0f6" if i % 2 else "#b7d3f6", "err": "#f2b8b5",
                        "a": "#e4e9f1" if i % 2 else "#d3dbe7",
                        "b": "#efe9dc" if i % 2 else "#e3dccb"}[kind]
                w = max(2.0, x(b) - x(a))
                svg.append(f"<rect class=seg data-t='{a:.2f}' x='{x(a):.1f}' y={y} width='{w:.1f}' "
                           f"height={H} fill='{fill}'><title>{mmss(a)}–{mmss(b)}  {E(txt)}"
                           f"</title></rect>")
                if w > 70:
                    svg.append(f"<text x='{x(a) + 3:.1f}' y={y + 14} pointer-events=none>"
                               f"{E(txt[: int(w / 6)])}</text>")
        ty = len(lanes) * (H + 4) + 18
        for t in range(0, int(dur) + 1, 60):
            svg.append(f"<text x='{x(t):.1f}' y={ty} fill='#6b6a65'>{t // 60}m</text>")
        svg.append(f"<line id=play x1={L} x2={L} y1=0 y2={ty - 10} stroke='#d03b3b' "
                   "stroke-width=1.5 /></svg>")
        # question matrix
        head = "".join(f"<th>{E(m)}</th>" for m in models)
        qrows = []
        for q in vqs:
            cells = []
            for m in models:
                r = per_model.get(m, {}).get(vid)
                if r is None:
                    cells.append("<td class=na>–</td>")
                    continue
                a, j = r["answers"].get(q["qid"]), r["judged"].get(q["qid"])
                s = score_one(q, a, j)
                ans = (a or {}).get("answer", "unknown")
                extra = ""
                if q["type"] == "when":
                    extra = f" (Δ {s:.0f} s)" if s is not None else " (no time)"
                elif q["type"] == "now" and j:
                    extra = f" [{j.get('score', 0)}/2: {j.get('why', '')}]"
                tip = f"Evidence: {(a or {}).get('evidence', '')}"
                cells.append(f"<td class='ans {_cell_class(q, s)}' title='{E(tip)}'>"
                             f"{E(str(ans)[:160])}{E(extra)}</td>")
            qrows.append(f"<tr class=q><td><span class=badge>{q['type']}</span>"
                         f"{E(q['question'])}<br><span class=gold>Gold: {E(str(q['gold']))}"
                         f"</span></td>{''.join(cells)}</tr>")
        video_tag = (f"<video id=v controls preload=metadata src='{video_root}/grid/{vid}.mp4'>"
                     "</video><p class=sub>All models side by side (grid). Per-model videos: "
                     + " · ".join(f"<a href='{video_root}/{m}/{vid}.mp4'>{E(m)}</a>"
                                  for m in models) + "</p>"
                     if has_videos else
                     f"<video id=v controls preload=metadata src='{source_root}/{vid}.mp4'>"
                     "</video><p class=sub>Original video (no overlays: `k2 render` adds "
                     "them). Click the timeline to jump; the panel shows each memory.</p>")
        rank_rows = "".join(
            f"<tr><td>{E(m)}</td><td><select data-m='{E(m)}'><option value=''>–</option>"
            + "".join(f"<option>{i}</option>" for i in range(1, len(models) + 1))
            + f"</select></td><td><textarea data-n='{E(m)}' placeholder='What it understood or "
            "missed'></textarea></td></tr>" for m in models)
        auth_path = RESULTS / "runs" / run_id / "author" / f"ranking_{run_id}_{vid}.json"
        auth = json.loads(auth_path.read_text()) if auth_path.exists() else {}
        auth_block = ("<div class=wrap><table class=rank><tr><th>Model</th><th>Author's rank</th>"
                      "<th>Author's notes</th></tr>" + "".join(
                          f"<tr><td>{E(m)}</td><td>{E(str(r))}</td>"
                          f"<td>{E(auth.get('notes', {}).get(m, ''))}</td></tr>"
                          for m, r in sorted(auth.get("ranks", {}).items(), key=lambda x: x[1]))
                      + "</table></div>" if auth.get("ranks") else "")
        page = f"""<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>K2 {E(vid)}</title>
<style>{CSS}</style></head><body><main>
<p><a href=index.html>← all videos</a></p>
<h1>{E(vid)} — what did each model understand?</h1>
<p class=sub>Run {E(run_id)}, {mmss(dur)} long. Gold = CaptainCook4D annotators. Each model's
lanes are K2's memory in that model's own words. Click the timeline to jump the video; the
panel shows what every model's memory says at that moment.</p>
<div class=top><div>{video_tag}</div><div id=now></div></div>
<h2>Timeline</h2><div class=wrap>{''.join(svg)}</div>
<h2>Questions</h2><p class=sub>Green correct, yellow partly (or time within 30 s), red wrong
or unknown. Hover a cell for the memory line the reader used.</p>
<div class=wrap><table><tr><th>Question and gold</th>{head}</tr>{''.join(qrows)}</table></div>
{'<h2>Author review (saved)</h2>' + auth_block if auth_block else ''}
<h2>Your ranking</h2><p class=sub>1 = understood best. Saved in this browser; download and put
the file in <code>k2/results/runs/{E(run_id)}/author/</code>.</p>
<div class=wrap><table class=rank><tr><th>Model</th><th>Rank</th><th>Notes</th></tr>
{rank_rows}</table></div><p><button id=dl>Download my ranking (JSON)</button></p>
<script>
const D={json.dumps(data)}, RUN={json.dumps(run_id)}, VID={json.dumps(vid)};
const key='k2-rank-'+RUN+'-'+VID, v=document.getElementById('v'), play=document.getElementById('play');
const L={L}, W={W};
function at(segs,t){{for(const s of segs) if(s[0]<=t&&t<s[1]) return s[2]; return '';}}
function mm(t){{t=Math.max(0,Math.round(t));return String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');}}
function show(t){{
  const x=L+(W-L-10)*t/D.dur; play.setAttribute('x1',x); play.setAttribute('x2',x);
  let h='<div class=goldnow>'+mm(t)+' · Gold: '+(at(D.gold,t)||'(between steps)')+'</div>';
  const e=at(D.err,t); if(e) h+='<div class=m style="color:#d03b3b">Annotated error: '+e+'</div>';
  for(const m in D.models){{h+='<div class=m><b>'+m+'</b><br><span class=k>food</span> '+
    (at(D.models[m].food,t)||'–')+'<br><span class=k>action</span> '+(at(D.models[m].action,t)||'–')+'</div>';}}
  document.getElementById('now').innerHTML=h;
}}
document.querySelectorAll('.seg').forEach(r=>r.addEventListener('click',()=>{{
  const t=parseFloat(r.dataset.t); if(v) v.currentTime=t; show(t);}}));
document.getElementById('tl').addEventListener('click',ev=>{{
  if(ev.target.classList.contains('seg')) return;
  const b=ev.currentTarget.getBoundingClientRect(), sx=W/b.width, x=(ev.clientX-b.left)*sx;
  if(x<L) return; const t=(x-L)/(W-L-10)*D.dur; if(v) v.currentTime=t; show(t);}});
if(v) v.addEventListener('timeupdate',()=>show(v.currentTime));
show(0);
let saved={json.dumps(auth)}; try{{const l=JSON.parse(localStorage.getItem(key)||'{{}}');
  if(l.ranks) saved=l;}}catch(e){{}}
function collect(){{const r={{run:RUN,video:VID,ranks:{{}},notes:{{}}}};
  document.querySelectorAll('select[data-m]').forEach(s=>r.ranks[s.dataset.m]=s.value);
  document.querySelectorAll('textarea[data-n]').forEach(t=>r.notes[t.dataset.n]=t.value);return r;}}
document.querySelectorAll('select[data-m]').forEach(s=>{{s.value=(saved.ranks||{{}})[s.dataset.m]||'';}});
document.querySelectorAll('textarea[data-n]').forEach(t=>{{t.value=(saved.notes||{{}})[t.dataset.n]||'';}});
document.querySelectorAll('select,textarea').forEach(el=>el.addEventListener('change',()=>{{
  try{{localStorage.setItem(key,JSON.stringify(collect()));}}catch(e){{}}}}));
document.getElementById('dl').onclick=()=>{{const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(collect(),null,1)],{{type:'application/json'}}));
  a.download='ranking_'+RUN+'_'+VID+'.json'; a.click();}};
</script></main></body></html>"""
        (out / f"{vid}.html").write_text(page)
