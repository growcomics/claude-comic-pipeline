#!/usr/bin/env python3
"""Build review/reader.html (+ review/read/*.jpg) from final/<panel>.jpg in story order. Prints the artifact files list."""
import json, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
shot = [p for pg in json.load(open("shotlist.json"))["pages"] for p in pg["panels"]]
plan = {e["id"]: e for e in json.load(open("pages-plan.json"))["pages"]}
os.makedirs("review/read", exist_ok=True)
files, cards, last = [], [], None
for p in shot:
    pid = p["panel_id"]; pg = pid[:3]
    if p.get("triptych"):  # show the joined image once, at the first part
        if not pid.endswith("1"): continue
        pid = p["triptych"]; plan.setdefault(pid, {"aspect": "triptych"})
    if pg != last: cards.append(f'<h2 id="{pg}">Page {int(pg[1:])}</h2>'); last = pg
    src = f"final/{pid}.jpg"
    if os.path.exists(src):
        im = Image.open(src); im.thumbnail((1600, 1600)); im.save(f"review/read/{pid}.jpg", quality=82)
        w, h = im.size; files.append({"path": f"read/{pid}.jpg"})
        cards.append(f'<figure><img loading="lazy" src="read/{pid}.jpg" width="{w}" height="{h}" alt="Panel {pid}">'
                     f'<figcaption>{pid} · {plan[pid]["aspect"]}</figcaption></figure>')
    else:
        cards.append(f'<figure class="todo"><div class="ph">{pid}<span>not rendered yet</span></div></figure>')
n = len(files)
shapes = {}
parts = {p["panel_id"] for p in shot if p.get("triptych")}
for e in (e for k, e in plan.items() if k not in parts): shapes[e["aspect"]] = shapes.get(e["aspect"], 0) + 1
shape_txt = " · ".join(f"{k} ×{v}" for k, v in sorted(shapes.items(), key=lambda x: -x[1]))
page = f'''<title>TC01 3D Reader</title>
<meta name="claude:search" content="A scrolling reader for a photoreal 3D comic remake, one subtitled image per story beat in page order. Readers scroll down through the panels, dialogue close-ups, muscle-growth triptychs and game pop-ups. Dark page with large images; a webcomic or graphic-novel reader.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;600&family=Inter:wght@400;500&display=swap">
<style>
/* Layout: single reading column, one panel per row at its own aspect, page dividers */
:root{{--bg:#0f1115;--fg:#e8eaee;--muted:#8d94a1;--line:#272c35;--accent:#ffb870;--display:"Oswald","Arial Narrow",sans-serif;--body:"Inter",system-ui,sans-serif;color-scheme:dark}}
body{{background:var(--bg);color:var(--fg);font-family:var(--body);margin:0}}
.wrap{{max-width:1100px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:28px 80px;display:flex;flex-direction:column;gap:22px}}
h1{{font-family:var(--display);font-weight:600;text-transform:uppercase;letter-spacing:.03em;font-size:clamp(30px,6vw,52px);margin:0;line-height:1}}
.meta{{color:var(--muted);font-size:14px;margin:0;max-width:70ch}}
.meta b{{color:var(--accent)}}
h2{{font-family:var(--display);font-weight:500;text-transform:uppercase;letter-spacing:.06em;font-size:18px;color:var(--muted);border-top:1px solid var(--line);padding-top:18px;margin:14px 0 0}}
figure{{margin:0;display:flex;flex-direction:column;align-items:center;gap:6px}}
figure img{{max-width:100%;max-height:90vh;width:auto;height:auto;border-radius:3px;display:block}}
figcaption{{font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}}
.ph{{width:100%;max-width:560px;aspect-ratio:16/9;border:1px dashed var(--line);border-radius:3px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;color:var(--muted);font-size:14px}}
.ph span{{font-size:12px}}
</style>
<div class="wrap">
<h1>TC01 · 3D</h1>
<p class="meta"><b>{n}</b> of {len(shot)} panels. One photoreal render per panel, read top to bottom. Each panel was rendered in two orientations and a judge kept the stronger picture, so frame shapes vary: {shape_txt}.</p>
{"".join(cards)}
</div>'''
open("review/reader.html", "w").write(page)
print(json.dumps(files))
