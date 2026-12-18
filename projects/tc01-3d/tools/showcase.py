#!/usr/bin/env python3
"""Muscle showcase beats (owner request 2026-12-16): tight body close-ups and growth triptychs inserted after the growth
and flex panels. Singles are normal beats (orientation bake-off via tools/variant.py, alt_aspect). A triptych is three
9:16 beats <group>1..3 rendered and judged separately; tools/subtitle.py joins them side by side into final/<group>.jpg
and the reader shows that one image. always_clothed holds: every crop keeps the garment over chest and hips.
  python3 tools/showcase.py && python3 tools/merge_plan.py"""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from winner import winner
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)

# id, parent, char, camera, action, position, pose, expression, dialogue, sfx, triptych group, aspect, alt
B = [
 ("p10-07b", "p10-07", "tess", "extreme close-up on the upper arm, 85mm, slightly low angle",
  "Body close-up: Tess's bicep swelling for the first time as she curls her arm, the torn tee sleeve riding up and "
  "pulling tight around it, her other hand pressing the new muscle in disbelief. Skin sheen, veins faint.",
  "arm fills the frame, shoulder at top edge", "slow curl, other hand on the bicep", "face out of frame",
  [], "", None, "4:5", "16:9"),
 ("p11-04b", "p11-04", "tess", "extreme close-up, low angle looking up at the flexed arm, 50mm",
  "Body close-up: Tess's flexed bicep peak at the moment the tee's shoulder seam splits, threads popping, "
  "the muscle round and hard under warm rim light; her grin just visible at the top edge.",
  "flexed arm dominant in the foreground, face small at the top edge", "full bicep flex, fist by her ear",
  "cocky grin", [], "seam rips", None, "4:5", "16:9"),
 ("p17-01t1", "p17-01", "tess", "tight vertical close-up, 85mm, eye-level",
  "Growth triptych 1 of 3: Tess's bicep and shoulder swelling in the golden burst, the shredded sleeve splitting off "
  "the arm.", "arm and shoulder fill the frame", "arm bent, fist clenched, muscle swelling", "face out of frame",
  [], "", "p17-01t", "9:16", "2:3"),
 ("p17-01t2", "p17-01", "tess", "tight vertical close-up on the torso, 85mm, eye-level",
  "Growth triptych 2 of 3: Tess's chest and abs from collarbone to belt, the ripped black tee stretched taut across "
  "her chest and fully covering it, a hem tear showing hard abs; golden light behind.",
  "torso fills the frame, from collarbone to belt", "chest lifted mid-breath", "face out of frame",
  [], "", "p17-01t", "9:16", "2:3"),
 ("p17-01t3", "p17-01", "tess", "tight vertical close-up from behind, rear three-quarter, 85mm, hip height",
  "Growth triptych 3 of 3: rear three-quarter view of Tess from waist to mid-thigh, glutes and thighs swelling "
  "inside the torn denim cutoffs, frayed hems splitting at the sides; the denim fully covers her seat.",
  "hips and thighs fill the frame, seen from behind", "weight on one leg, glutes flexed", "face out of frame",
  [], "denim tearing", "p17-01t", "9:16", "2:3"),
 ("p17-01u1", "p17-01", "nyx", "tight vertical close-up on the leg, 85mm, knee height",
  "Growth triptych 1 of 3: Nyx's thigh swelling against the thigh-high boot, the boot top tearing open at the thigh "
  "and knee in the golden burst.", "one leg fills the frame, hip to knee", "leg braced, thigh flexed",
  "face out of frame", [], "", "p17-01u", "9:16", "2:3"),
 ("p17-01u2", "p17-01", "nyx", "tight vertical close-up from behind, rear three-quarter, 85mm, hip height",
  "Growth triptych 2 of 3: rear three-quarter view of Nyx from waist to mid-thigh, glutes rounding out inside the "
  "full-seat leotard, which fully covers her seat; thigh-high boot tops below.",
  "hips and thighs fill the frame, seen from behind", "hip cocked, glutes flexed", "face out of frame",
  [], "", "p17-01u", "9:16", "2:3"),
 ("p17-01u3", "p17-01", "nyx", "tight vertical close-up on the upper body, 85mm, eye-level",
  "Growth triptych 3 of 3: Nyx's shoulders, chest and toned arms as she arches back with hands behind her head, the "
  "strapless leotard stretched across her chest and fully covering it; golden light behind.",
  "upper body from chin to waist fills the frame", "hands clasped behind her head, back arched", "smirk at the top edge",
  [], "", "p17-01u", "9:16", "2:3"),
 ("p18-01c", "p18-01", "nyx", "low-angle close-up from behind, rear three-quarter, 35mm, knee height",
  "Body close-up: Nyx shows off her new legs from behind, one boot planted on a mossy rock, long powerful thighs "
  "and calves, glutes covered by the full-seat leotard, the purple canyon walls and fallen column soft behind.",
  "legs and hips fill the frame, seen from behind, looking back over her shoulder", "one foot up on the rock, hand on hip",
  "proud grin, looking back over her shoulder", [], "", None, "4:5", "9:16"),
 ("p18-02b", "p18-02", "tess", "medium close-up from behind, 50mm, eye-level",
  "Body close-up: Tess hits a back double-biceps pose seen from behind, the sleeveless torn tee stretched over a "
  "broad muscular back, both biceps peaked, denim cutoffs below; the purple canyon and stone arch behind.",
  "back to camera, centred, head to hips", "back double-biceps flex", "face turned in profile, grinning",
  [], "", None, "4:5", "16:9"),
]
rows = {r["panel_id"]: r for f in glob.glob("plan/batch-[0-9].json") for r in json.load(open(f))}
out = []
for (bid, par, cid, cam, action, pos, pose, expr, dia, sfx, grp, asp, alt) in B:
    r = rows[par]
    cs = "; ".join(s.strip() for s in (r["shot"].get("costume_state") or "").split(";") if s.strip().lower().startswith(cid + ":"))
    shot = {"panel_id": bid, "characters": [cid], "location": r["shot"].get("location"), "camera": cam,
            "action": action + " No text, no lettering.", "costume_state": cs, "continuity_refs": [par],
            "dialogue": dia, "sfx": sfx, "source_flag": "muscle-showcase", "parent": par}
    if grp: shot["triptych"] = grp
    plan = {"id": bid, "aspect": asp, "camera": cam, "turnarounds": {cid: r["plan"]["turnarounds"][cid]}, "props": []}
    if alt: plan["alt_aspect"] = alt
    info = winner(bid, fresh_only=r["shot"].get("source_flag") == "regrounded")  # orientation the judge picked
    if info:
        if info["camera_suffix"]:
            plan["aspect"] = info["aspect"]; plan["camera"] = cam + info["camera_suffix"]
    staging = {"staging_type": "single-subject", cid: {"position": pos, "pose": pose, "expression": expr},
               "spatial_rules": [f"Only {cid.capitalize()} in frame; nobody else visible",
                                 "clothing covers chest and hips completely"],
               "lighting": r["staging"].get("lighting", "")}
    out.append({"panel_id": bid, "shot": shot, "plan": plan, "staging": staging})
json.dump(out, open("plan/batch-5-showcase.json", "w"), indent=1)
print(len(out), "showcase beats")
