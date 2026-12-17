#!/usr/bin/env python3
"""Floor 1 Top 10 Survivors board for p21-01 (owner 2026-12-16: the board needs the faces of the survivors).
Drawn as the game's broadcast HUD over the banked sky render (lettering/HUD layer, like the subtitles). Portraits
come from banked face cards (references/characters/surv-*/face-card.jpg, sloane) and banked panels (the orc from
p19-02). Card #9 is the human from Earth: face pixel-scrambled, name glitched (p21-02's dialogue).
  python3 tools/leaderboard.py      # writes a preview to review/leaderboard-preview.jpg"""
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F = "/System/Library/Fonts/Supplemental/"
FACE = "references/characters/{}/face-card.jpg"
# rank: (source, crop box as fractions, origin line)
CARDS = [
    ("surv-pale", None, "???"), ("surv-sprite", None, "???"), ("surv-tiefling", None, "???"),
    ("surv-viper", None, "???"), ("surv-twins", None, "???"), ("surv-siren", None, "???"),
    ("surv-lounger", None, "???"), ("surv-helm", None, "???"),
    ("sloane", "scramble", "HUMAN · EARTH"),
    ("renders/p19-02.jpg", (.12, .36, .88, .63), "???"),
]
GOLD, GOLD_D, INK = (255, 212, 92), (196, 140, 30), (24, 18, 6)

def portrait(src, box, size):
    path = src if src.endswith(".jpg") else FACE.format(src)
    im = Image.open(path).convert("RGB"); W, H = im.size
    if isinstance(box, tuple): im = im.crop((int(W * box[0]), int(H * box[1]), int(W * box[2]), int(H * box[3])))
    else:  # face card: head-and-shoulders centred; take the head band
        w = W * .44; h = w * size[1] / size[0]
        im = im.crop((int(W / 2 - w / 2), int(H * .04), int(W / 2 + w / 2), int(H * .04 + h)))
    im = im.resize(size, Image.LANCZOS)
    if box == "scramble":  # pixel-scramble the face, keep hair and outline readable
        sm = im.resize((size[0] // 14, size[1] // 14), Image.NEAREST).resize(size, Image.NEAREST)
        m = Image.new("L", size, 0); ImageDraw.Draw(m).ellipse([size[0] * .3, size[1] * .12, size[0] * .7, size[1] * 1.05], fill=255)
        im.paste(sm, (0, 0), m.filter(ImageFilter.GaussianBlur(3)))
    return im

def glitch(n, rng):
    return "".join(rng.choice("#@%&$▓▒░¥Ø§¿") for _ in range(n))

PLATE = "references/locations/lair-shattered/wide.jpg"  # the broadcast hangs over the shattered plateau (p20-p21)

def draw(bg):
    rng = random.Random(9)
    W, H = bg.size
    if os.path.exists(PLATE):  # sky above the plateau where Tess and Nyx stand, cropped to the panel's shape
        p = Image.open(PLATE).convert("RGB"); pw, ph = p.size; s = max(W / pw, H / ph) * 1.6  # zoom to the sky and upper rock
        p = p.resize((round(pw * s), round(ph * s)), Image.LANCZOS)
        bg = p.crop(((p.size[0] - W) // 2, 0, (p.size[0] - W) // 2 + W, H))
    im = bg.convert("RGB").filter(ImageFilter.GaussianBlur(5)).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    m = int(W * .04); top = int(H * .05)
    # header banner
    hh = int(H * .15)
    d.rounded_rectangle([m, top, W - m, top + hh], radius=int(hh * .12), fill=GOLD + (235,), outline=GOLD_D + (255,), width=4)
    f1 = ImageFont.truetype(F + "DIN Condensed Bold.ttf", int(hh * .2)); f2 = ImageFont.truetype(F + "Impact.ttf", int(hh * .5))
    for t, f, y in (("GLOBAL BROADCAST", f1, top + hh * .1), ("FLOOR 1 · TOP 10 SURVIVORS", f2, top + hh * .36)):
        d.text(((W - f.getlength(t)) / 2, y), t, font=f, fill=INK)
    # 5 x 2 cards
    cols, rows, g = 5, 2, int(W * .018)
    y0 = top + hh + g * 1.5; cw = (W - 2 * m - g * (cols - 1)) / cols; ch = (H - y0 - int(H * .2) - g) / rows
    fr = ImageFont.truetype(F + "Impact.ttf", int(cw * .17)); fo = ImageFont.truetype(F + "DIN Condensed Bold.ttf", int(cw * .12))
    late = []
    for i, (src, box, origin) in enumerate(CARDS):
        cx = m + (i % cols) * (cw + g); cy = y0 + (i // cols) * (ch + g)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=int(cw * .06), fill=GOLD + (230,), outline=GOLD_D + (255,), width=3)
        pad = int(cw * .06); pw, ph = int(cw - 2 * pad), int(ch * .55)
        late.append((portrait(src, box, (pw, ph)), int(cx + pad), int(cy + pad), pw, ph, i))
        by = cy + pad * 1.6 + ph
        name = glitch(9, rng) if box == "scramble" else None
        for k in range(3):  # info bars: unreadable (as in the original) except the human's origin
            bh = (ch - (by - cy) - pad) / 3 - pad * .4
            yy = by + k * (bh + pad * .4)
            d.rounded_rectangle([cx + pad, yy, cx + cw - pad, yy + bh], radius=int(bh * .3), fill=(250, 232, 150, 255), outline=GOLD_D + (255,), width=2)
            txt = name if (k == 0 and name) else (origin if (k == 1 and origin != "???") else None)
            if txt:
                f = fo if k else ImageFont.truetype(F + "Menlo.ttc", int(cw * .1))
                d.text((cx + cw / 2 - f.getlength(txt) / 2, yy + (bh - f.size) / 2 - 2), txt, font=f,
                       fill=(200, 30, 30) if k == 0 else INK)
            else:
                for j in range(int((cw - 2 * pad) / 12)):  # blurred data strokes
                    if rng.random() < .55:
                        x = cx + pad * 1.4 + j * 12
                        d.rectangle([x, yy + bh * .3, x + 8, yy + bh * .7], fill=GOLD_D + (140,))
    lay2 = lay.filter(ImageFilter.GaussianBlur(.6))
    im = Image.alpha_composite(im, lay2).convert("RGB"); d2 = ImageDraw.Draw(im)
    for por, x, y, pw, ph, i in late:
        im.paste(por, (x, y))
        d2.rectangle([x, y, x + pw, y + ph], outline=GOLD_D, width=3)
        d2.text((x + pw * .04, y + ph * .03), f"#{i + 1}", font=fr, fill=GOLD, stroke_width=3, stroke_fill=INK)
    return im

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    draw(Image.open("renders/p21-01.jpg")).save("review/leaderboard-preview.jpg", quality=90)
    print("review/leaderboard-preview.jpg")
