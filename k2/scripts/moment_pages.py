"""Blind moment review: the author ranks up to three models at short clips spread over each
video, instead of once per whole video (a model can be good at the start and worse in the
middle). Per video and third of the video: one key moment (a gold step start, else a change in
any model's memory) and one random moment, seed fixed. Models are shown as A / B / C in a new
random order per moment; names are revealed only on request.
Writes results/runs/{run}/{sub}/moments.html; labels download as moments_{run}_{sub}.json.
Usage: uv run python scripts/moment_pages.py devall01 focus qwen35_4b_mlx4 qwen3vl_8b_or \
         gemini_flash_ceiling --videos 22_137 16_44 22_26
"""
import argparse
import html
import json
import random
import sys

sys.path.insert(0, "src")
from k2_bench import segments  # noqa: E402
from k2_bench.paths import RESULTS, RUNS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("sub")
ap.add_argument("models", nargs="+")
ap.add_argument("--videos", nargs="+", required=True)
ap.add_argument("--before", type=float, default=3.0)
ap.add_argument("--after", type=float, default=12.0)
ap.add_argument("--seed", type=int, default=0)
args = ap.parse_args()
assert len(args.models) <= 3, "at most three models per page (author)"
rng = random.Random(args.seed)
gold_all = segments.load()


def memory(m, v):
    p = RUNS / args.run / m / f"{v}.memory.json"
    return json.loads(p.read_text())["tracks"] if p.exists() else None


def pick(v, mems):
    """Two moments per third: key (gold step start, else a memory change) and random."""
    dur = max(s["t_end"] for tr in mems.values() for k in tr.values() for s in k)
    starts = [s["t_start"] for s in gold_all.get(v, [])]
    changes = [s["t_start"] for tr in mems.values() for k in tr.values() for s in k]
    out = []
    for i in range(3):
        lo, hi = dur * i / 3 + args.before, dur * (i + 1) / 3 - args.after
        key = [t for t in starts if lo <= t <= hi] or [t for t in changes if lo <= t <= hi]
        if key:
            out.append(("key", round(rng.choice(key), 1)))
        out.append(("random", round(rng.uniform(lo, hi), 1)))
    return sorted(out, key=lambda x: x[1])


def window(track, t0, t1):
    return [[round(s["t_start"], 1), round(s["t_end"], 1), s.get("text", "")]
            for s in track if s["t_end"] > t0 and s["t_start"] < t1]


moments = []
for v in args.videos:
    mems = {m: memory(m, v) for m in args.models}
    mems = {m: tr for m, tr in mems.items() if tr}
    for kind, t in pick(v, mems):
        t0, t1 = max(0.0, t - args.before), t + args.after
        order = list(mems)
        rng.shuffle(order)
        moments.append({"id": f"{v}@{t}", "video": v, "t": t, "t0": t0, "t1": t1, "kind": kind,
                        "lanes": [{"model": m,
                                   "action": window(mems[m].get("action", []), t0, t1),
                                   "food": window(mems[m].get("food", []), t0, t1)}
                                  for m in order]})

out = RESULTS / "runs" / args.run / args.sub
out.mkdir(parents=True, exist_ok=True)
fname = f"moments_{args.run}_{args.sub}.json"
saved = out.parent / "author" / fname
saved = json.loads(saved.read_text()) if saved.exists() else {}
E = html.escape
(out / "moments.html").write_text(f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Moment review</title>
<style>
:root {{ --bg:#fbfbf9; --fg:#1b1b19; --muted:#6b6a65; --line:#e3e2dc; --acc:#2a78d6; --card:#fff }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#161614; --fg:#ecebe5; --muted:#9a998f;
  --line:#33322d; --acc:#6aa5ee; --card:#1f1f1c }} }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.45 system-ui,sans-serif; margin:0 }}
main {{ max-width:1100px; margin:0 auto; padding:16px }}
.sub {{ color:var(--muted) }} .card {{ background:var(--card); border:1px solid var(--line);
  border-radius:8px; padding:12px; margin:14px 0 }}
.row {{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.1fr); gap:14px }}
@media (max-width:760px) {{ .row {{ grid-template-columns:1fr }} }}
video {{ width:100%; border-radius:6px; background:#000 }}
.lane {{ border-top:1px solid var(--line); padding:8px 0 }} .lane b {{ color:var(--acc) }}
.seg {{ margin:2px 0 }} .seg.on {{ font-weight:600 }} .t {{ color:var(--muted);
  font-variant-numeric:tabular-nums; margin-right:6px }}
.name {{ color:var(--muted); display:none }} body.reveal .name {{ display:inline }}
select,input,button {{ font:inherit }} .ctl {{ display:flex; gap:10px; flex-wrap:wrap;
  align-items:center; margin-top:4px }} textarea {{ width:100%; font:inherit; box-sizing:border-box }}
.done {{ color:var(--acc) }}
</style></head><body><main>
<h1>Moment review — {E(args.run)} / {E(args.sub)}</h1>
<p class=sub>{len(moments)} clips of {args.before + args.after:.0f} s from {len(args.videos)} videos,
two per third of each video (one key, one random; which is which is hidden). The models are
<b>A / B / C</b> in a different order at every clip. For each clip: press play, then rank the
models (1 = best; ties allowed) and tick any that say something false. Judge whether what each
says is true and whether it notices a change quickly. Progress saves in this browser; press
<b>Download my labels</b> at the end and send the file. <span id=prog></span></p>
<p><label><input type=checkbox id=rev> Reveal model names (only after ranking)</label>
<button id=dl>Download my labels</button></p>
<div id=list></div></main>
<script>
const M={json.dumps(moments)}, RUN={json.dumps(args.run)}, SUB={json.dumps(args.sub)};
const KEY='moments_'+RUN+'_'+SUB; let S={json.dumps(saved.get("labels", {}))};
try {{ const l=JSON.parse(localStorage.getItem(KEY)||'{{}}'); if(Object.keys(l).length) S=l }} catch(e){{}}
const mm=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const esc=s=>s.replace(/[&<>]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;'}}[c]));
function save(){{ try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}} prog() }}
function prog(){{ const n=M.filter(m=>S[m.id]&&m.lanes.every(l=>S[m.id].rank[l.model])).length;
  document.getElementById('prog').textContent=' Ranked '+n+' / '+M.length+'.' }}
const L='ABC';
document.getElementById('list').innerHTML=M.map((m,i)=>`<div class=card id=c${{i}}>
<b>Clip ${{i+1}}</b> <span class=sub>· video ${{m.video}} · ${{mm(m.t0)}}–${{mm(m.t1)}}</span>
<div class=row><div><video preload=none controls playsinline
 src="../../../../data/review_video/${{m.video}}.mp4#t=${{m.t0}},${{m.t1}}"></video></div><div>
${{m.lanes.map((l,j)=>`<div class=lane><b>${{L[j]}}</b> <span class=name>(${{l.model}})</span>
${{[['action','Action'],['food','Food']].map(([k,h])=>l[k].map(s=>`<div class=seg data-a=${{s[0]}} data-b=${{s[1]}}>
<span class=t>${{h}} ${{mm(s[0])}}</span>${{esc(s[2])}}</div>`).join('')).join('')}}
<div class=ctl>Rank <select data-i=${{i}} data-m="${{l.model}}" class=rk><option value="">–</option>
<option>1</option><option>2</option><option>3</option></select>
<label><input type=checkbox data-i=${{i}} data-m="${{l.model}}" class=wr> says something false</label></div></div>`).join('')}}
<textarea data-i=${{i}} class=nt rows=1 placeholder="Note (optional)"></textarea></div></div></div>`).join('');
document.querySelectorAll('.card').forEach((c,i)=>{{
  const m=M[i], v=c.querySelector('video'); S[m.id]=S[m.id]||{{rank:{{}},wrong:{{}},note:''}};
  v.addEventListener('timeupdate',()=>{{ if(v.currentTime>m.t1) v.pause();
    c.querySelectorAll('.seg').forEach(s=>s.classList.toggle('on',
      v.currentTime>=+s.dataset.a&&v.currentTime<+s.dataset.b)) }});
  c.querySelectorAll('.rk').forEach(s=>{{ s.value=S[m.id].rank[s.dataset.m]||'';
    s.onchange=()=>{{S[m.id].rank[s.dataset.m]=s.value; save()}} }});
  c.querySelectorAll('.wr').forEach(s=>{{ s.checked=!!S[m.id].wrong[s.dataset.m];
    s.onchange=()=>{{S[m.id].wrong[s.dataset.m]=s.checked; save()}} }});
  const n=c.querySelector('.nt'); n.value=S[m.id].note||''; n.oninput=()=>{{S[m.id].note=n.value; save()}};
}});
document.getElementById('rev').onchange=e=>document.body.classList.toggle('reveal',e.target.checked);
document.getElementById('dl').onclick=()=>{{
  const b=new Blob([JSON.stringify({{run:RUN,sub:SUB,
    moments:M.map(m=>({{id:m.id,video:m.video,t:m.t,kind:m.kind,order:m.lanes.map(l=>l.model)}})),
    labels:S}},null,1)],{{type:'application/json'}});
  const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=KEY+'.json'; a.click() }};
prog();
</script></body></html>""")
print(f"Wrote {out / 'moments.html'} ({len(moments)} clips)")
