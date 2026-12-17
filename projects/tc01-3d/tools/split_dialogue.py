#!/usr/bin/env python3
"""Dialogue close-ups: turn multi-speaker panels into a conversation. The parent panel keeps its first spoken line
(plus HUD/caption/broadcast text unless moved); every later spoken line becomes its own beat <parent><letter>: a
close-up of the speaker's face, mouth open mid-word, expression matching the line. Writes plan/batch-4-closeups.json
and strips the moved lines from the parents in plan/batch-1..3.json. Idempotent (re-running rebuilds from BEATS).
  python3 tools/split_dialogue.py && python3 tools/merge_plan.py"""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)

# (beat id, parent, speaker, char id, line text(s) moved, extra non-speech lines moved, look, location override, prior override)
BEATS = [
 ("p02-02b", "p02-02", "Regular", "regular", ["Damn! She looks like a million bucks!"], [], "impressed whistle-grin, eyebrows raised, eyes on the TV just off frame", None, None),
 ("p02-03b", "p02-03", "Tess", "tess", ["That was a long time ago, Hank... Last call, guys!"], [], "wistful half-smile turning brisk, eyes sliding away from the TV", None, None),
 ("p10-06b", "p10-06", "Tess", "tess", ["Fine. If MIGHT makes you stronger, then everything goes into MIGHT!"], ["MIGHT 1 → 5"], "jaw set, eyes narrowed in decision, green menu glow on her face", None, None),
 ("p13-03b", "p13-03", "Tess", "tess", ["Tess... Tess Rourke. Where did YOU come from?!?"], [], "wide-eyed and startled, whispering hoarsely, still catching her breath", None, None),
 ("p13-04b", "p13-04", "Tess", "tess", ["No way! I was tending bar when it got me!"], [], "delighted disbelief, laughing as she talks", None, None),
 ("p13-04c", "p13-04", "Nyx", "nyx", ["Ha! Well Tess, that makes us practically sisters! Except I'm the pretty one."], [], "teasing grin, one eyebrow cocked, playful", None, None),
 ("p13-04d", "p13-04", "Tess", "tess", ["Hey!"], [], "mock-indignant, mouth open in protest but fighting a smile", None, None),
 ("p14-02b", "p14-02", "Tess", "tess", ["See? Bonus XP! The game WANTS us to do it!"], [], "eager reckless grin, eyes bright with the idea", None, None),
 ("p14-03b", "p14-03", "Tess", "tess", ["Deal. Just watch your step..."], [], "focused confident smirk, whispering, eyes on the ledge ahead", None, None),
 ("p15-03b", "p15-03", "Nyx", "nyx", ["TESS! DON'T LET GO!"], [], "terrified, screaming upward, eyes locked on Tess above frame", None, None),
 ("p15-06b", "p15-06", "Nyx", "nyx", ["I AM PUSHING! IT'S A COLUMN, TESS! IT DOESN'T MOVE!"], [], "straining and exasperated, teeth gritted between shouted words, cheek against the stone", None, None),
 ("p17-01b", "p17-01", "Tess", "tess", ["OHHHHHH!!! I'M GROWING! I CAN FEEL IT!"], [], "ecstatic shout, head tipped back in the golden light", None, None),
 ("p17-01c", "p17-01", "Nyx", "nyx", ["ME TOO! TESS, LOOK AT US!!!"], [], "thrilled, laughing shout, eyes wide with wonder", None, None),
 ("p18-01b", "p18-01", "Tess", "tess", ["Look at YOU, Nyx! Your legs are incredible!"], [], "beaming, amazed, looking Nyx up and down off frame", None, None),
 ("p18-03b", "p18-03", "Tess", "tess", ["And now I can swing this thing with one hand! Let's go, Nyx!"], ["HOLLOWFANG CLEAVER · RARE / REQUIREMENT MET"], "fierce eager grin, battle-ready, cleaver hilt resting on her shoulder", None, None),
 ("p19-06b", "p19-06", "Tess", "tess", ["Nine hundred thousand dead... in ONE day..."], [], "stunned and hollow, staring up at the sky, speaking quietly", "lair-shattered", "p19-05"),
 ("p19-06c", "p19-06", "Nyx", "nyx", ["And somehow we're still alive..."], [], "shaken, a small disbelieving breath, eyes glistening, looking up", "lair-shattered", "p19-05"),
 ("p20-04b", "p20-04", "Tess", "tess", ["We get stronger. A LOT stronger."], [], "steely resolve, low voice, eyes hard and forward", None, None),
 ("p21-02b", "p21-02", "Nyx", "nyx", ["Why is her name all scrambled?"], [], "puzzled frown, squinting at the glowing board off frame", None, None),
 ("p21-02c", "p21-02", "Tess", "tess", ["I don't know... but I don't like it..."], ["FLOOR 2 BEGINS IN 00:10:00", "to be continued..."], "wary and grim, eyes narrowed, lips tight between words", None, None),
]
TURN = {"p19-06": {"tess": "turnaround_t3", "nyx": "turnaround_t1b"}}

files = sorted(f for f in glob.glob("plan/batch-*.json") if "closeups" not in f)
data = {f: json.load(open(f)) for f in files}
rows = {r["panel_id"]: r for f in files for r in data[f]}
# originals kept once so re-runs are idempotent
orig_path = "plan/dialogue-orig.json"
orig = json.load(open(orig_path)) if os.path.exists(orig_path) else {}
out = []
for bid, par, speaker, cid, lines, extra, look, loc_over, prior_over in BEATS:
    r = rows[par]; orig.setdefault(par, r["shot"]["dialogue"])
    od = orig[par]
    moved = [d for d in od if d["text"] in lines or d["text"] in extra]
    assert len(moved) == len(lines) + len(extra), (bid, moved)
    turn = (TURN.get(par) or r["plan"].get("turnarounds") or {})
    loc = loc_over or r["shot"].get("location")
    cs = "; ".join(s.strip() for s in (r["shot"].get("costume_state") or "").split(";") if s.strip().lower().startswith(cid + ":"))
    who = {"regular": "the bar regular"}.get(cid, speaker)
    shot = {"panel_id": bid, "characters": [cid], "location": loc,
            "camera": "dialogue close-up, head and shoulders, 85mm, eye-level, shallow depth of field",
            "action": f"Dialogue close-up of {who} speaking: mouth open mid-word, lips and jaw caught in natural speech; {look}. "
                      f"Background soft and out of focus. No text, no speech balloon, no lettering.",
            "costume_state": cs, "continuity_refs": [prior_over or par],
            "dialogue": [{"speaker": "Regular" if cid == "regular" else d["speaker"], "text": d["text"]} if d["text"] in lines else d for d in moved],
            "sfx": "", "source_flag": "dialogue-closeup", "parent": par}
    plan = {"id": bid, "aspect": "16:9", "camera": shot["camera"],
            "turnarounds": {cid: turn[cid]} if cid in turn else {}, "props": [], "alt_aspect": "4:5"}
    vf = f"qa/receipts/page_{bid}.verdict.json"  # keep the orientation the judge picked (tools/variant.py)
    if os.path.exists(vf):
        win = json.load(open(vf))["winner_file"].split("/")[-2]
        info = json.load(open("plan/variants.json")).get(bid, {}).get(win)
        if info and info["camera_suffix"]:
            plan["aspect"] = info["aspect"]; plan["camera"] = plan["camera"] + info["camera_suffix"]
    staging = {"staging_type": "single-subject",
               cid: {"position": "centre-left of frame, face turned three-quarters toward the listener off frame",
                     "pose": "head and shoulders, speaking", "expression": look},
               "spatial_rules": ["Only " + who + " in frame; nobody else visible"],
               "lighting": r["staging"].get("lighting", "")}
    if par == "p19-06": staging["lighting"] = rows["p19-05"]["staging"].get("lighting", "")
    out.append({"panel_id": bid, "shot": shot, "plan": plan, "staging": staging})
# strip moved lines from parents
moved_txt = {}
for b in BEATS: moved_txt.setdefault(b[1], set()).update(b[4] + b[5])
for f in files:
    for r in data[f]:
        if r["panel_id"] in moved_txt:
            r["shot"]["dialogue"] = [d for d in orig[r["panel_id"]] if d["text"] not in moved_txt[r["panel_id"]]]
    json.dump(data[f], open(f, "w"), indent=1)
json.dump(orig, open(orig_path, "w"), indent=1)
json.dump(out, open("plan/batch-4-closeups.json", "w"), indent=1)
print(len(out), "close-up beats;", len(moved_txt), "parents trimmed")
