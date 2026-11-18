"""Blind clip review for a claim (week plan, author 2026-11-17: "prepare the parts of the evaluation that
need me reviewing the actual improvements in the video").

Input: a JSON list of clips {id, video, t0, t1, question, options: [{src, text}], ...} (≤ 3 options).
Each clip shows the video span and the options as A / B / C in a new random order per clip; the
source of each option (which system, or the dataset's annotation) is hidden until "reveal" is ticked.
The author ticks every option that is right (or "none" / "unsure") and may add a note. Labels save in
the browser and download as JSON; the key (option order per clip) is in the download, not on screen.
Usage: uv run python scripts/claim_review_page.py clips.json out.html "Title" "instructions"
"""
import html
import json
import random
import sys
from pathlib import Path

clips = json.loads(Path(sys.argv[1]).read_text())
out, title, how = Path(sys.argv[2]), sys.argv[3], sys.argv[4]
rng = random.Random(0)
for c in clips:
    assert len(c["options"]) <= 3, "at most three options per clip (author)"
    rng.shuffle(c["options"])
key = out.stem
depth = len(out.resolve().relative_to(Path("results").resolve().parent).parts) - 1
up = "../" * depth
E = html.escape
out.write_text(f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>{E(title)}</title>
<style>
:root {{ --bg:#fbfbf9; --fg:#1b1b19; --muted:#6b6a65; --line:#e3e2dc; --acc:#2a78d6; --card:#fff }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#161614; --fg:#ecebe5; --muted:#9a998f;
  --line:#33322d; --acc:#6aa5ee; --card:#1f1f1c }} }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.45 system-ui,sans-serif; margin:0 }}
main {{ max-width:1100px; margin:0 auto; padding:16px }}
.sub {{ color:var(--muted) }} .card {{ background:var(--card); border:1px solid var(--line);
  border-radius:8px; padding:12px; margin:14px 0 }}
.row {{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:14px }}
@media (max-width:760px) {{ .row {{ grid-template-columns:1fr }} }}
video {{ width:100%; border-radius:6px; background:#000 }}
.opt {{ border-top:1px solid var(--line); padding:8px 0 }} .opt b {{ color:var(--acc) }}
.src {{ color:var(--muted); display:none }} body.reveal .src {{ display:inline }}
label {{ cursor:pointer }} textarea {{ width:100%; font:inherit; box-sizing:border-box }}
button,input {{ font:inherit }}
</style></head><body><main>
<h1>{E(title)}</h1>
<p class=sub>{E(how)} {len(clips)} clips. Progress saves in this browser; press <b>Download my labels</b>
when done and send me the file. <span id=prog></span></p>
<p><label><input type=checkbox id=rev> Reveal sources (only after labelling)</label>
<button id=dl>Download my labels</button></p>
<div id=list></div></main>
<script>
const C={json.dumps(clips)}, KEY={json.dumps(key)}; let S={{}};
try {{ S=JSON.parse(localStorage.getItem(KEY)||'{{}}') }} catch(e){{}}
const mm=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const esc=s=>String(s).replace(/[&<>]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;'}}[c]));
function save(){{ try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}} prog() }}
function prog(){{ const n=C.filter(c=>S[c.id]&&(Object.values(S[c.id].ok||{{}}).some(x=>x)||S[c.id].none||S[c.id].unsure)).length;
  document.getElementById('prog').textContent=' Labelled '+n+' / '+C.length+'.' }}
const L='ABC';
document.getElementById('list').innerHTML=C.map((c,i)=>`<div class=card>
<b>Clip ${{i+1}}</b> <span class=sub>· video ${{c.video}} · ${{mm(c.t0)}}–${{mm(c.t1)}}</span>
<div class=row><div><video preload=none controls playsinline
 src="{up}data/review_video/${{c.video}}.mp4#t=${{c.t0}},${{c.t1}}"></video></div><div>
<p><b>${{esc(c.question)}}</b></p>
${{c.options.map((o,j)=>`<div class=opt><label><input type=checkbox class=ok data-i=${{i}} data-s="${{o.src}}">
<b>${{L[j]}}</b> ${{esc(o.text)}}</label> <span class=src>(${{esc(o.src)}})</span></div>`).join('')}}
<div class=opt><label><input type=checkbox class=none data-i=${{i}}> none of these is right</label>
&nbsp; <label><input type=checkbox class=uns data-i=${{i}}> can't tell from the clip</label></div>
<textarea data-i=${{i}} class=nt rows=1 placeholder="Note (optional)"></textarea></div></div></div>`).join('');
document.querySelectorAll('.card').forEach((el,i)=>{{
  const c=C[i], v=el.querySelector('video'); S[c.id]=S[c.id]||{{ok:{{}},none:false,unsure:false,note:''}};
  v.addEventListener('timeupdate',()=>{{ if(v.currentTime>c.t1) v.pause() }});
  el.querySelectorAll('.ok').forEach(b=>{{ b.checked=!!S[c.id].ok[b.dataset.s];
    b.onchange=()=>{{S[c.id].ok[b.dataset.s]=b.checked; save()}} }});
  const n=el.querySelector('.none'), u=el.querySelector('.uns'), t=el.querySelector('.nt');
  n.checked=S[c.id].none; u.checked=S[c.id].unsure; t.value=S[c.id].note||'';
  n.onchange=()=>{{S[c.id].none=n.checked; save()}}; u.onchange=()=>{{S[c.id].unsure=u.checked; save()}};
  t.oninput=()=>{{S[c.id].note=t.value; save()}};
}});
document.getElementById('rev').onchange=e=>document.body.classList.toggle('reveal',e.target.checked);
document.getElementById('dl').onclick=()=>{{
  const b=new Blob([JSON.stringify({{page:KEY,clips:C.map(c=>({{id:c.id,video:c.video,t0:c.t0,t1:c.t1,
    order:c.options.map(o=>o.src)}})),labels:S}},null,1)],{{type:'application/json'}});
  const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=KEY+'.json'; a.click() }};
prog();
</script></body></html>""")
print(f"Wrote {out} ({len(clips)} clips)")
