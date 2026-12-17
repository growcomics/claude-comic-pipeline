#!/usr/bin/env python3
"""Build review/library.html: every BANKED asset (from references/ref-ledger.json) with its judged pick large and
the other takes small, plus the verdict note. Images go to review/lib/. Prints the artifact `files` map as JSON."""
import glob, html, json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
led = json.load(open("references/ref-ledger.json"))
os.makedirs("review/lib", exist_ok=True)
files = {}

def img(src, name, size):
    out = f"review/lib/{name}.jpg"
    if not os.path.exists(out):
        im = Image.open(src).convert("RGB"); im.thumbnail((size, size)); im.save(out, quality=80)
    files[f"lib/{name}.jpg"] = out
    return f"lib/{name}.jpg"

def card(title, sub, entry):
    if not entry:
        return (f'<article class="asset todo"><header><h3>{html.escape(title)}</h3><span class="chip">{sub}</span>'
                f'<span class="chip bad">not made yet</span></header></article>')
    v = json.load(open(entry["chain"]["verdict"]))
    key = v["job"].replace(":", "__")
    win = os.path.splitext(os.path.basename(v["winner_file"]))[0]
    big = img(entry["disk"], f"{key}-pick", 1600)
    alts = []
    for r in v.get("ranked", []):
        fid = os.path.splitext(os.path.basename(r.get("file") or r.get("flow_id", "")))[0]
        p = f"_flow/{key}/{fid}.jpg"
        if fid == win or not os.path.exists(p): continue
        u = img(p, f"{key}-{fid}", 900)
        cls = "alt" if r.get("pass") else "alt fail"
        alts.append(f'<button class="take {cls}" data-full="{u}" data-cap="{html.escape(title)} · alternate'
                    f'{"" if r.get("pass") else " (failed judge)"}"><img loading="lazy" src="{u}" alt="alternate take">'
                    f'{"" if r.get("pass") else "<span class=n>✕</span>"}</button>')
    note = html.escape((v.get("notes_main") or "")[:260])
    return (f'<article class="asset"><header><h3>{html.escape(title)}</h3><span class="chip">{sub}</span>'
            f'<span class="chip ok">banked</span></header>'
            f'<button class="take pick" data-full="{big}" data-cap="{html.escape(title)} · pick">'
            f'<img loading="lazy" src="{big}" alt="{html.escape(title)} pick"></button>'
            f'{"<div class=alts>" + "".join(alts) + "</div>" if alts else ""}'
            f'{"<p class=note>" + note + "</p>" if note else ""}</article>')

C = led["characters"]; S = led["scene_ladders"]
g = lambda c, k: C.get(c, {}).get(k)
sections = [
 ("tess", "Tess", "Face card, then one turnaround per costume and growth stage, in story order.", [
   ("Face card", "p02–p21", g("tess", "face")),
   ("T0 · Plain", "p01, p05–p09", g("tess", "turnaround_t0_plain")),
   ("T0 · Bar", "p02", g("tess", "turnaround_t0_bar")),
   ("T0 · Hoodie", "p03", g("tess", "turnaround_t0_hoodie")),
   ("T1 · first level-ups", "p10-07 → p14", g("tess", "turnaround_t1")),
   ("T2 · stronger", "p15–p16", g("tess", "turnaround_t2")),
   ("T3 · full power", "p17–p21", g("tess", "turnaround_t3"))]),
 ("nyx", "Nyx", "Vellari ally: face card and two build stages.", [
   ("Face card", "p13–p21", g("nyx", "face")),
   ("T0", "p13–p16", g("nyx", "turnaround_t0")),
   ("T1 · levelled up", "p17–p21", g("nyx", "turnaround_t1"))]),
 ("cast", "Supporting cast", "Face cards for the bar and TV scenes.", [
   ("Hank", "p02", g("hank", "face")), ("The Regular", "p02", g("regular", "face")),
   ("Sloane", "p02–p04", g("sloane", "face"))]),
 ("creatures", "Creatures", "Turnaround sheets with a 6 ft scale mannequin.", [
   ("Brood Mother", "p12, p14–p16", g("brood-mother", "turnaround")), ("Hollow", "p08–p11", g("hollow", "turnaround")),
   ("Crystalback & Drifter", "p07", g("crystalback-drifter", "turnaround")),
   ("Thul Khan, Kae'lic & Krom", "p12", g("warriors", "turnaround"))]),
 ("props", "Props", "Five-view prop sheets.", [
   ("Hollowfang Cleaver", "p10–p18", g("cleaver", "turnaround_prop")), ("Game setup", "p03–p04", g("game-setup", "turnaround_prop")),
   ("Framed photo", "p03–p04", g("photo", "turnaround_prop")), ("HUD panel", "p04–p21", g("hud", "turnaround_prop"))]),
]
locs = [("rustys-int", "Rusty's Tap"), ("apartment", "Apartment"), ("sky-islands", "Sky islands"),
        ("floor1-hills", "Floor 1 hills"), ("lake-island", "Lake island"), ("plateau", "Plateau"), ("lair", "Boss lair"),
        ("lair-shattered", "Boss lair, after the fight")]
sections.append(("locations", "Locations", "Empty plates, wide then medium. Each medium is built from its wide.",
                 [(f"{n} · {r}", r, S.get(l, {}).get(r)) for l, n in locs for r in ("wide", "medium")
                  if S.get(l, {}).get(r) or r == "wide"]))

body = []
banked = sum(1 for _, _, _, it in sections for x in it if x[2])
total = sum(len(it) for _, _, _, it in sections)
for sid, name, desc, items in sections:
    body.append(f'<section id="{sid}"><div class="sh"><h2>{name}</h2><p>{desc}</p></div><div class="grid">'
                + "".join(card(t, s, e) for t, s, e in items) + "</div></section>")
nav = "".join(f'<a href="#{s[0]}">{s[1]}</a>' for s in sections)
tpl = open("tools/library_template.html").read()
open("review/library.html", "w").write(tpl.replace("{{NAV}}", nav).replace("{{BODY}}", "".join(body))
                                       .replace("{{BANKED}}", str(banked)).replace("{{TOTAL}}", str(total)))
print(json.dumps(files))
