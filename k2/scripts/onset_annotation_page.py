"""Onset annotation page (author 2026-11-24: a step starts at its onset, AUTHOR_REVIEW.md §10).

No candidate times are shown. The author watches the clip, presses "Mark start here" at the first instant the
step's defining action is observably in progress and recognisable (or types mm:ss), or ticks "not in this clip".
  Part A: the clips of the E125 review that need a time (ticked an option but wrote no time, plus four to settle).
  Part B: an unfiltered sample of dev *when* questions (not in E125's review; up to 2 per video, seed 0), window
          90 s from a jittered start near the dataset's time, so the window does not reveal it.
Writes results/understanding/onset_annotation_clips.json and onset_annotation.html. Labels save in the browser and
download as JSON ({id: {t, absent, note}}); keep the download in data/author/.
Usage: python3 scripts/onset_annotation_page.py /path/to/e125_review.json
"""
import html
import json
import random
import re
import sys
from pathlib import Path

REVIEW = json.load(open(sys.argv[1]))
SETTLE = ["16_3/when/0", "16_44/when/7", "22_21/when/0", "22_37/when/2"]  # note times that need one rule
OUT = Path("results/understanding")
qs = [json.loads(line) for line in open(OUT / "questions_dev.jsonl")]
qs = [q for q in qs if q["type"] == "when"]
byid = {q["qid"]: q for q in qs}
review = {c["id"]: c for c in json.load(open(OUT / "e125_review_clips.json"))}


def question(q):
    step = re.search(r'"(.+)"', q["question"])[1]
    return f'When does this start: "{step}"?'


clips = []
tick_only = [i for i, v in REVIEW["labels"].items()
             if not v["none"] and any(v["ok"].values()) and not re.search(r"\d\d[:;]\d\d", v["note"])]
for i in dict.fromkeys(tick_only + SETTLE):
    c = review[i]
    clips.append({"id": i, "part": "A", "video": c["video"], "t0": c["t0"], "t1": c["t1"], "question": c["question"]})
rng = random.Random(0)
done = set(review)
for v in dict.fromkeys(q["video"] for q in qs):
    pool = [q for q in qs if q["video"] == v and q["qid"] not in done]
    rng.shuffle(pool)
    for q in sorted(pool[:2], key=lambda q: q["t"]):
        t0 = max(0.0, q["t"] - 30 + rng.uniform(-10, 10))
        clips.append({"id": q["qid"], "part": "B", "video": v, "t0": round(t0, 1), "t1": round(t0 + 90, 1),
                      "question": question(q)})
json.dump(clips, open(OUT / "onset_annotation_clips.json", "w"), indent=1)

E = html.escape
(OUT / "onset_annotation.html").write_text(f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Step onset annotation</title>
<style>
:root {{ --bg:#fbfbf9; --fg:#1b1b19; --muted:#6b6a65; --line:#e3e2dc; --acc:#2a78d6; --card:#fff }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#161614; --fg:#ecebe5; --muted:#9a998f; --line:#33322d;
  --acc:#6aa5ee; --card:#1f1f1c }} }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.45 system-ui,sans-serif; margin:0 }}
main {{ max-width:1000px; margin:0 auto; padding:16px }} .sub {{ color:var(--muted) }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px; margin:14px 0 }}
.card.done {{ border-color:var(--acc) }} video {{ width:100%; border-radius:6px; background:#000 }}
.ctl {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin:8px 0 }}
input[type=text] {{ width:7em; font:inherit; padding:3px 6px }} textarea {{ width:100%; font:inherit; box-sizing:border-box }}
button {{ font:inherit; padding:4px 10px }} .clock {{ font-variant-numeric:tabular-nums; color:var(--muted) }}
h2 {{ margin-top:28px }}
</style></head><body><main>
<h1>Step onset annotation</h1>
<p><b>Rule.</b> The step starts at the first instant its defining action is <b>observably in progress and you
can recognise it</b>, not guess it. Fetching, opening, measuring or filling a utensil is preparation, not the step.
If the action is interrupted and resumed, mark where the sustained action begins. If the step is not in the clip,
tick <i>not in this clip</i>. Times are the video clock shown beside the player.</p>
<p class=sub>No times from any system are shown. Progress saves in this browser. <span id=prog></span></p>
<p><button id=dl>Download my labels</button></p><div id=list></div></main>
<script>
const C={json.dumps(clips)}, KEY="onset_annotation"; let S={{}};
try {{ S=JSON.parse(localStorage.getItem(KEY)||'{{}}') }} catch(e){{}}
const mm=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')+'.'+Math.floor((t%1)*10);
const parse=s=>{{ const m=String(s).trim().replace(';',':').match(/^(\\d+):(\\d{{1,2}})(?:\\.(\\d+))?$/); return m?(+m[1]*60+ +m[2]+(m[3]?+('0.'+m[3]):0)):null }};
const esc=s=>String(s).replace(/[&<>]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;'}}[c]));
function save(){{ try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}} prog() }}
const isdone=c=>S[c.id]&&(S[c.id].t!=null||S[c.id].absent);
function prog(){{ document.getElementById('prog').textContent=' Done '+C.filter(isdone).length+' / '+C.length+'.';
  document.querySelectorAll('.card').forEach((el,i)=>el.classList.toggle('done',!!isdone(C[i]))) }}
let part='';
document.getElementById('list').innerHTML=C.map((c,i)=>{{ let h=''; if(c.part!==part){{ part=c.part;
  h=part==='A'?'<h2>Part A: settle these first</h2><p class=sub>Clips from the earlier review that need a time.</p>':'<h2>Part B: unfiltered sample</h2><p class=sub>Clips are 90 s; the step may start anywhere in them, or not at all.</p>'}}
  return h+`<div class=card><b>Clip ${{i+1}}</b> <span class=sub>· video ${{c.video}} · clip ${{mm(c.t0)}}–${{mm(c.t1)}}</span>
<p><b>${{esc(c.question)}}</b></p>
<video preload=none controls playsinline src="../../data/review_video/${{c.video}}.mp4#t=${{c.t0}},${{c.t1}}"></video>
<div class=ctl><span class=clock>video clock <b class=ck>${{mm(c.t0)}}</b></span>
<button class=mark>Mark start here</button> or type <input type=text class=tm placeholder="mm:ss">
<label><input type=checkbox class=abs> not in this clip</label></div>
<textarea class=nt rows=1 placeholder="Note (optional)"></textarea></div>`}}).join('');
document.querySelectorAll('.card').forEach((el,i)=>{{
  const c=C[i], v=el.querySelector('video'), tm=el.querySelector('.tm'), ab=el.querySelector('.abs'), nt=el.querySelector('.nt');
  S[c.id]=S[c.id]||{{t:null,absent:false,note:''}};
  tm.value=S[c.id].t!=null?mm(S[c.id].t):''; ab.checked=S[c.id].absent; nt.value=S[c.id].note||'';
  v.addEventListener('timeupdate',()=>{{ el.querySelector('.ck').textContent=mm(v.currentTime); if(v.currentTime>c.t1) v.pause() }});
  el.querySelector('.mark').onclick=()=>{{ S[c.id].t=Math.round(v.currentTime*10)/10; S[c.id].absent=false; ab.checked=false; tm.value=mm(S[c.id].t); save() }};
  tm.onchange=()=>{{ const t=parse(tm.value); S[c.id].t=t; if(t!=null){{S[c.id].absent=false; ab.checked=false}} save() }};
  ab.onchange=()=>{{ S[c.id].absent=ab.checked; if(ab.checked){{S[c.id].t=null; tm.value=''}} save() }};
  nt.oninput=()=>{{ S[c.id].note=nt.value; save() }};
}});
document.getElementById('dl').onclick=()=>{{ const b=new Blob([JSON.stringify({{page:KEY,clips:C,labels:S}},null,1)],{{type:'application/json'}});
  const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=KEY+'.json'; a.click() }};
prog();
</script></body></html>""")
print(f"Wrote {OUT/'onset_annotation.html'}: {sum(c['part']=='A' for c in clips)} in part A, {sum(c['part']=='B' for c in clips)} in part B")
