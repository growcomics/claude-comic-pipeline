#!/usr/bin/env python3
"""Burn the panel's dialogue into the bottom of its banked render as film-style subtitles (the TC01 lettering rule:
no balloons). Reads shotlist.json (dialogue[], sfx) + pages-log.json (banked render), writes final/<panel>.jpg.
  python3 tools/subtitle.py            # every banked panel
  python3 tools/subtitle.py p02-02 ... # just these
Conventions: spoken line = coloured speaker name + white text; thought = italic; TV/phone = italic;
CAPTION = italic, set off with dashes; HUD = cyan in brackets; SFX = grey italic in brackets (closed-caption style)."""
import json, os, re, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
F = "/System/Library/Fonts/Supplemental/"
COL = {"Tess": (255, 196, 120), "Nyx": (205, 170, 255), "Hank": (255, 150, 110), "Regular": (190, 200, 210),
       "Sloane": (255, 170, 210), "Brood Mother": (255, 110, 110)}
ALIAS = {"bald man": "Regular", "bald bearded man": "Regular", "regular": "Regular", "brood mother": "Brood Mother"}

def kind_of(speaker):
    s = speaker.lower()
    if s.startswith("caption") or s.startswith("narration"): return "caption", ""
    if s.startswith("hud") or "system" in s: return "hud", ""
    if s.startswith("sfx"): return "sfx", ""
    name = re.sub(r"\s*\(.*?\)", "", speaker).strip()
    name = ALIAS.get(name.lower(), name)
    if "thought" in s or "think" in s: return "thought", name
    if s.startswith("tv") or "(tv)" in s or "phone" in s or "(off" in s: return "remote", name
    return "speech", name

def lines_for(panel):
    out = []
    drawn = set(panel.get("popups") or []) | set(panel.get("drawn_text") or [])
    for d in panel.get("dialogue") or []:
        k, name = kind_of(d.get("speaker", ""))
        t = " ".join(d.get("text", "").split())
        if not t or t in drawn: continue
        if k == "caption": out.append(("italic", None, f"— {t} —"))
        elif k == "hud": out.append(("hud", None, f"[ {t} ]"))
        elif k == "sfx": out.append(("sfx", None, f"[{t}]"))
        elif k == "thought": out.append(("italic", name, t))
        elif k == "remote": out.append(("italic", name, t))
        else: out.append(("regular", name, t))
    sfx = (panel.get("sfx") or "").strip()
    if sfx: out.append(("sfx", None, f"[{sfx}]"))
    return out

def trim_black(im, thresh=10, max_frac=.12):
    """Cut solid near-black bars off any edge (Flow occasionally letterboxes a take)."""
    from PIL import ImageStat
    W, H = im.size; box = [0, 0, W, H]
    def dark(b): return ImageStat.Stat(im.crop(b).convert("L")).mean[0] < thresh
    while box[3] - box[1] > H * (1 - max_frac) and dark((0, box[3] - 2, W, box[3])): box[3] -= 2
    while box[3] - box[1] > H * (1 - max_frac) and dark((0, box[1], W, box[1] + 2)): box[1] += 2
    while box[2] - box[0] > W * (1 - max_frac) and dark((box[2] - 2, 0, box[2], H)): box[2] -= 2
    while box[2] - box[0] > W * (1 - max_frac) and dark((box[0], 0, box[0] + 2, H)): box[0] += 2
    return im.crop(tuple(box)) if box != [0, 0, W, H] else im

def popups(im, texts):
    """Floating game toasts (LEVEL UP / POWER UP / stat gains) stacked in the upper right, with a soft glow."""
    if not texts: return im
    from PIL import ImageFilter
    W, H = im.size; base = max(22, int(min(W, H) / 16))
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    y = int(H * .06)
    for t in texts:
        big = any(k in t for k in ("LEVEL", "POWER UP"))
        f = ImageFont.truetype(F + "Impact.ttf", int(base * (1.15 if big else .85)))
        col = (255, 214, 90) if big else (120, 255, 190)
        tw = f.getlength(t); pad = int(base * .35)
        x = W - tw - pad * 2 - int(W * .04)
        d.rounded_rectangle([x, y, x + tw + pad * 2, y + f.size + pad * 1.4], radius=pad, fill=(10, 16, 30, 150),
                            outline=col + (220,), width=max(2, base // 14))
        d.text((x + pad, y + pad * .55), t, font=f, fill=col + (255,), stroke_width=max(2, base // 12), stroke_fill=(0, 0, 0, 255))
        y += int(f.size + pad * 2.2)
    glow = layer.filter(ImageFilter.GaussianBlur(base / 5))
    out = Image.alpha_composite(im.convert("RGBA"), glow); out = Image.alpha_composite(out, layer)
    return out.convert("RGB")

def triptych(srcs, gutter=10, pops=None):
    """Join the parts side by side at a common height with black gutters (TC01 growth triptychs)."""
    ims = [trim_black(Image.open(s).convert("RGB")) for s in srcs]
    ims = [popups(i, p) for i, p in zip(ims, pops or [None] * len(ims))]
    h = min(i.size[1] for i in ims)
    ims = [i.resize((round(i.size[0] * h / i.size[1]), h), Image.LANCZOS) for i in ims]
    out = Image.new("RGB", (sum(i.size[0] for i in ims) + gutter * (len(ims) - 1), h), (0, 0, 0))
    x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.size[0] + gutter
    return out

def sfx_fx(im, fx):
    """Lettered comic SFX (L19 2D layer): big hand-lettered-style word, yellow-to-orange fill, thick black outline,
    tilted, in the corner named by fx["at"] (tl/tr/bl/br), kept clear of the subtitle band."""
    if not fx: return im
    W, H = im.size; t = fx["text"]; at = fx.get("at", "tr")
    size = int(min(W, H) / (5.2 if len(t) <= 6 else 6.5))
    f = ImageFont.truetype(F + "Impact.ttf", size); sw = max(4, size // 9)
    tw, th = int(f.getlength(t)) + sw * 4, int(size * 1.35) + sw * 4
    txt = Image.new("L", (tw, th), 0); ImageDraw.Draw(txt).text((sw * 2, sw), t, font=f, fill=255)
    outl = Image.new("L", (tw, th), 0); ImageDraw.Draw(outl).text((sw * 2, sw), t, font=f, fill=255, stroke_width=sw, stroke_fill=255)
    grad = Image.new("RGB", (tw, th)); gd = ImageDraw.Draw(grad)
    for yy in range(th):
        k = yy / th; gd.line([(0, yy), (tw, yy)], fill=(255, int(236 - 120 * k), int(80 - 60 * k)))
    tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    tile.paste((15, 10, 10, 255), (0, 0), outl); tile.paste(grad, (0, 0), txt)
    tile = tile.rotate(-9 if at in ("tl", "br") else 9, expand=True, resample=Image.BICUBIC)
    if tile.width > W * .62: tile = tile.resize((int(W * .62), int(tile.height * W * .62 / tile.width)), Image.LANCZOS)
    mx, my = int(W * .04), int(H * .05)
    x = mx if at[1] == "l" else W - tile.width - mx
    y = my if at[0] == "t" else int(H * .80) - tile.height  # bottom SFX sit above the subtitle band
    out = im.convert("RGBA"); out.alpha_composite(tile, (max(0, x), max(0, y)))
    return out.convert("RGB")

def render(pid, panel, src, dst):
    im = src if isinstance(src, Image.Image) else trim_black(Image.open(src).convert("RGB"))
    if panel.get("board"):
        sys.path.insert(0, "tools"); import leaderboard; im = leaderboard.draw(im)
    im = popups(im, panel.get("popups")); im = sfx_fx(im, panel.get("sfx_fx")); W, H = im.size
    items = lines_for(panel)
    if not items:
        im.save(dst, quality=92); return
    size = max(18, int(min(W, H * 16 / 9) / 42))
    while True:
        fonts = {"regular": ImageFont.truetype(F + "Arial Bold.ttf", size),
                 "italic": ImageFont.truetype(F + "Arial Bold Italic.ttf", size),
                 "hud": ImageFont.truetype(F + "Arial Bold.ttf", int(size * .9)),
                 "sfx": ImageFont.truetype(F + "Arial Bold Italic.ttf", int(size * .85))}
        maxw = int(W * .88); rows = []
        for style, name, text in items:
            f = fonts[style]; prefix = f"{name}: " if name else ""
            avg = f.getlength("abcdefghijklmnopqrstuvwxyz") / 26
            wrapped = textwrap.wrap(prefix + text, max(10, int(maxw / avg)))
            for i, w in enumerate(wrapped):
                rows.append((style, name if (i == 0 and name) else None, w, f))
        lh = int(size * 1.32); block = lh * len(rows) + int(size * .8)
        if block <= H * .30 or size <= 14: break
        size -= 2
    d = ImageDraw.Draw(im, "RGBA")
    top = H - block - int(H * .025)
    d.rectangle([0, top - int(size * .4), W, H], fill=(0, 0, 0, 120))
    y = top
    for style, name, text, f in rows:
        x = (W - f.getlength(text)) / 2
        fill = {"hud": (120, 235, 255), "sfx": (200, 200, 200)}.get(style, (255, 255, 255))
        if name and text.startswith(name + ": "):
            tag = name + ": "
            d.text((x, y), tag, font=f, fill=COL.get(name, (255, 230, 140)), stroke_width=max(2, size // 12), stroke_fill=(0, 0, 0))
            d.text((x + f.getlength(tag), y), text[len(tag):], font=f, fill=fill, stroke_width=max(2, size // 12), stroke_fill=(0, 0, 0))
        else:
            d.text((x, y), text, font=f, fill=fill, stroke_width=max(2, size // 12), stroke_fill=(0, 0, 0))
        y += lh
    im.save(dst, quality=92)

shot = {p["panel_id"]: p for pg in json.load(open("shotlist.json"))["pages"] for p in pg["panels"]}
done = json.load(open("pages-log.json"))["done"]
want = sys.argv[1:] or sorted(done)
os.makedirs("final", exist_ok=True)
for pid in want:
    if pid not in done: print("not banked:", pid); continue
    render(pid, shot[pid], done[pid]["disk"], f"final/{pid}.jpg"); print("final/" + pid + ".jpg")
groups = {}
for p in shot.values():
    if p.get("triptych"): groups.setdefault(p["triptych"], []).append(p["panel_id"])
for g, parts in sorted(groups.items()):
    parts.sort()
    if sys.argv[1:] and not set(parts) & set(want): continue
    if not all(x in done for x in parts): print("triptych incomplete:", g); continue
    combo = {"dialogue": [d for x in parts for d in shot[x].get("dialogue") or []],
             "sfx": " · ".join(shot[x]["sfx"] for x in parts if shot[x].get("sfx"))}
    render(g, combo, triptych([done[x]["disk"] for x in parts], pops=[shot[x].get("popups") for x in parts]), f"final/{g}.jpg"); print("final/" + g + ".jpg (triptych)")
