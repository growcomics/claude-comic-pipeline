#!/usr/bin/env python3
"""Expanded p17 growth sequence (owner request 2026-12-17, "more Gribble-like"). Applies the corpus escalation devices
(skills/comic-production/references/escalation-devices.md): multi-panel-progressive (the same body part across three
stages), zoom-escalation (medium -> medium close-up -> extreme close-up), clothing-destruction, reaction-intercut (the
other woman's face between growth runs), a growth-peak face, and a full-body reveal with the fallen column as scale.
Beats p17-01d..p17-01n sort after the two shout close-ups (b, c) and before the result triptychs (t, u).
Muscle grows, height never changes; always_clothed holds on every crop. `sfx_fx` is a lettered 2D SFX overlay drawn
by tools/subtitle.py (L19 lettering layer), never part of the render.
  python3 tools/growth_seq.py && python3 tools/merge_plan.py   (or tools/rebuild_plan.sh)"""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from winner import winner
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)

PAR = "p17-01"
GLOW = ("radiant golden level-up glow pouring off her body, sparks drifting, canyon daylight and settling dust behind, "
        "strong warm rim light")
# id, chars, camera, action, staging per char {position, pose, expression}, dialogue, sfx_fx, aspect, alt
B = [
 ("p17-01d", ["tess"], "medium shot, waist up, 50mm, slightly low angle",
  "Growth stage 1 of 3: Tess lifts her right arm and stares at it as the golden glow gathers around the bicep; the muscle "
  "tenses and starts to swell, the black tee sleeve stump pulling tight around it. Her left hand hovers near the arm.",
  {"tess": ("centred, angled three-quarter to camera", "right arm raised and bent at the elbow, fist loosely closed, "
            "left hand hovering near the right bicep", "wide-eyed, lips parted in disbelief, eyes on her own arm")},
  [{"speaker": "Tess", "text": "Nyx... it's WORKING!"}], {"text": "THROB", "at": "tr"}, "4:5", "16:9"),
 ("p17-01e", ["tess"], "medium close-up on the right arm and shoulder, 85mm, slightly low angle",
  "Growth stage 2 of 3: the same raised arm, visibly bigger now; the bicep rounds out and the sleeve seam stretches "
  "open, threads starting to pop, veins surfacing along the forearm and over the bicep, skin sheened with sweat in "
  "the golden light.",
  {"tess": ("arm and shoulder fill the frame, jaw and grin just visible at the top edge", "same raised flexed arm, fist "
            "clenching harder", "gritted-teeth grin")},
  [], {"text": "CREEEAK", "at": "bl"}, "4:5", "2:3"),
 ("p17-01f", ["tess"], "extreme close-up on the bicep peak, 100mm, low angle",
  "Growth stage 3 of 3: the bicep peaks hard and huge, the last of the sleeve bursting apart, torn black fabric and "
  "threads flying off the arm, a ripple of displaced air and golden sparks around the muscle; thick veins, hard sheen.",
  {"tess": ("bicep peak fills the frame, shoulder at the top edge", "full flex at peak", "face out of frame")},
  [], {"text": "RRRIP!", "at": "tr"}, "4:5", "16:9"),
 ("p17-01g", ["nyx"], "reaction close-up, head and shoulders, 85mm, eye-level, shallow depth of field",
  "Reaction close-up of Nyx watching Tess grow just off frame: eyes blown wide, one hand flying to her open mouth, "
  "golden light on her face, sparks drifting past. Background soft and out of focus.",
  {"nyx": ("head and shoulders centred, looking off frame right", "one hand at her mouth", "stunned, delighted, "
           "mouth open mid-word")},
  [{"speaker": "Nyx", "text": "TESS!!! Your ARMS!"}], None, "4:5", "16:9"),
 ("p17-01h", ["nyx"], "medium shot from hip to boot, 50mm, knee height",
  "Growth stage 1 of 3: Nyx's legs brace as the golden glow climbs them; her thighs tense and start to swell, the "
  "thigh-high boot leather tightening and creasing around the thigh.",
  {"nyx": ("legs fill the frame from hip to boot, three-quarter to camera", "feet planted wide, knees slightly bent",
           "face out of frame")},
  [], {"text": "CREAK", "at": "tl"}, "4:5", "2:3"),
 ("p17-01i", ["nyx"], "medium close-up on one thigh and the boot top, 85mm, knee height",
  "Growth stage 2 of 3: the same thigh, visibly thicker, the quad separating into hard teardrop muscle; the boot top "
  "splits along its seam, leather peeling back, lavender skin sheened in the golden light.",
  {"nyx": ("one thigh and the boot top fill the frame", "same braced stance, thigh flexed", "face out of frame")},
  [], {"text": "SKRITCH", "at": "tr"}, "4:5", "2:3"),
 ("p17-01j", ["nyx"], "extreme close-up on the thigh, 100mm, low angle",
  "Growth stage 3 of 3: the thigh at full peak, the boot top bursting open in a spray of leather scraps and golden "
  "sparks, buckles snapping loose, the quad huge, striated and hard.",
  {"nyx": ("thigh fills the frame", "full quad flex at peak", "face out of frame")},
  [], {"text": "POP! POP!", "at": "tl"}, "4:5", "16:9"),
 ("p17-01k", ["tess"], "reaction close-up, head and shoulders, 85mm, eye-level, shallow depth of field",
  "Reaction close-up of Tess watching Nyx grow just off frame: laughing out loud, eyebrows up, pointing off frame with "
  "one finger, golden light on her face. Background soft and out of focus.",
  {"tess": ("head and shoulders centred, looking off frame left", "pointing off frame left", "laughing, mouth open "
            "mid-word, thrilled")},
  [{"speaker": "Tess", "text": "Nyx, your LEGS! HAHAHA!"}], None, "4:5", "16:9"),
 ("p17-01m", ["tess"], "close-up, low angle, 35mm, looking up at the face and shoulders",
  "Growth peak: Tess throws her head back and roars as the last surge hits, golden light blazing up from her body, "
  "neck and shoulder muscles corded and straining, the shredded tee collar pulling tight, sweat flying.",
  {"tess": ("face and shoulders fill the frame from below", "head thrown back, shoulders flexed", "roaring, eyes "
            "squeezed shut, mouth wide open")},
  [{"speaker": "Tess", "text": "AAAAAAHHHHHH!!!"}], {"text": "THOOOM", "at": "bl"}, "4:5", "2:3"),
 ("p17-01n", ["tess", "nyx"], "low-angle full shot, 24mm, hero angle, both figures head to boot",
  "Full-body reveal as the golden light fades: Tess and Nyx stand transformed on the canyon floor beside the fallen "
  "column, dust and the last sparks settling around them; Tess's arms and shoulders thick with new muscle in the torn "
  "tee and cutoffs, Nyx's thighs powerful above the burst boots. Both are their usual height; the fallen column and "
  "the cleaver keep the scale.",
  {"tess": ("right, a step closer to camera", "fists at her sides, chest out, cleaver leaning against her leg",
            "breathless grin, looking down at her own body"),
   "nyx": ("left, a step further back, angled toward Tess", "one hand on her hip, weight on one leg",
           "proud smirk, looking at Tess")},
  [], None, "2:3", "16:9"),
]
rows = {r["panel_id"]: r for f in glob.glob("plan/batch-[0-9].json") for r in json.load(open(f))}
r = rows[PAR]
out = []
for (bid, chars, cam, action, stg, dia, fx, asp, alt) in B:
    cs = "; ".join(s.strip() for s in (r["shot"].get("costume_state") or "").split(";")
                   if s.strip().split(":")[0].strip().lower() in chars)
    shot = {"panel_id": bid, "characters": chars, "location": r["shot"].get("location"), "camera": cam,
            "action": action + " No text, no lettering.", "costume_state": cs, "continuity_refs": [PAR],
            "dialogue": dia, "sfx": "", "source_flag": "growth-sequence", "parent": PAR}
    if fx: shot["sfx_fx"] = fx
    plan = {"id": bid, "aspect": asp, "camera": cam, "turnarounds": {c: r["plan"]["turnarounds"][c] for c in chars},
            "props": ["cleaver"] if bid == "p17-01n" else [], "alt_aspect": alt}
    info = winner(bid, fresh_only=False)  # orientation the judge picked
    if info and info["camera_suffix"]:
        plan["aspect"] = info["aspect"]; plan["camera"] = cam + info["camera_suffix"]
    who = " and ".join(c.capitalize() for c in chars)
    rules = [f"Only {who} in frame; nobody else visible", "clothing covers chest and hips completely",
             "muscle grows but height does not change"]
    if len(chars) == 2:
        rules.append("Tess: 2 hands at her sides; Nyx: 1 hand on hip, 1 relaxed; total 4 hands")
    staging = {"staging_type": "depth-staged" if len(chars) == 2 else "single-subject",
               **{c: {"position": p, "pose": po, "expression": e} for c, (p, po, e) in stg.items()},
               "spatial_rules": rules, "lighting": GLOW if bid != "p17-01n" else
               "fading golden glow around both figures, canyon daylight, dust settling, warm rim light"}
    out.append({"panel_id": bid, "shot": shot, "plan": plan, "staging": staging})
json.dump(out, open("plan/batch-6-growth.json", "w"), indent=1)
print(len(out), "growth-sequence beats")
