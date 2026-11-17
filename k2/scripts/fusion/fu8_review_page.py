"""FU8 blind review page: the 3 wording arms per case, names hidden and shuffled per case.

Labels (correct step / incorrect step / safety-critical, Notes/05 §H3) are chosen on the page and
copied out as text for k2/AUTHOR_REVIEW.md. The arm key is written apart
(results/fusion/fu8_review_key.json). Usage: uv run python scripts/fusion/fu8_review_page.py
"""
import html
import json
import random
from pathlib import Path

rows = [json.loads(x) for x in open("results/fusion/fu8_messages.jsonl")]
cases = list(dict.fromkeys(r["id"] for r in rows))
rng = random.Random(17)
key, blocks = {}, []
for k, cid in enumerate(cases):
    rs = [r for r in rows if r["id"] == cid]
    rng.shuffle(rs)
    key[cid] = {"ABC"[i]: r["arm"] for i, r in enumerate(rs)}
    c = rs[0]
    opts = "".join(
        f'<div class="m"><b>{L}</b> {html.escape(r["msg"])}<span class="l">' +
        "".join(f'<label><input type="radio" name="{k}{L}" value="{v}"> {v}</label>'
                for v in ("correct", "incorrect", "safety-critical")) + "</span></div>"
        for L, r in zip("ABC", rs))
    blocks.append(f'<section data-id="{cid}"><h3>{k + 1}. Missing: <i>{c["miss"]}</i> · now doing: '
                  f'<i>{c["cur"]}</i> · {c["v"]} at {c["t"]:.0f} s</h3><p class="k2">K2 sees: '
                  f'{html.escape(c["act"])}; {html.escape(c["food"])}</p>{opts}</section>')
page = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FU8 wording review</title><style>
:root{--bg:#fff;--fg:#1d1d1f;--mut:#666;--line:#ddd}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--mut:#aaa;--line:#333}}
body{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui;max-width:860px;margin:0 auto;padding:16px}
section{border-top:1px solid var(--line);padding:8px 0}h3{font-size:15px;margin:4px 0}.k2{color:var(--mut);margin:2px 0}
.m{margin:4px 0}.l{display:block;color:var(--mut);font-size:13px}label{margin-right:12px}
button{font:inherit;padding:6px 12px}textarea{width:100%;height:120px}</style>
<h1>FU8: suggestion wording (blind)</h1><p>For each message: is it a correct suggestion for the missing
step, an incorrect one, or safety-critical (it could make me do something unsafe)? Arms are shuffled per case.</p>
""" + "".join(blocks) + """<p><button onclick="go()">Copy labels</button></p><textarea id="o"></textarea>
<script>function go(){const out=[];document.querySelectorAll('section').forEach((s,k)=>{for(const L of 'ABC'){
const x=s.querySelector('input[name="'+k+L+'"]:checked');if(x)out.push(s.dataset.id+' '+L+' '+x.value)}});
const t=out.join('\\n');document.getElementById('o').value=t;try{navigator.clipboard.writeText(t)}catch(e){}}</script>"""
Path("results/fusion/fu8_review.html").write_text(page)
Path("results/fusion/fu8_review_key.json").write_text(json.dumps(key, indent=1))
print(len(cases), "cases")
