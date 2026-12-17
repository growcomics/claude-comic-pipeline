#!/usr/bin/env python3
"""Re-ground beats that inherited a 2D comic's graphic backdrop (flat orange/green/black, halftone, starfield, radial
burst) or jumped location (TC01's p17-p21 drifted into the sky islands although Tess and Nyx never leave the canyon).
Owner request 2026-12-16. Each fix sets the real location, rewrites the backdrop clause of the action, sets diegetic
lighting and attaches a STABLE prior panel (one that is not itself being re-rendered) so the background continues
from it. Idempotent: rebuilt from the originals kept in plan/reground-orig.json. Run before split_dialogue/showcase:
  python3 tools/reground.py && python3 tools/split_dialogue.py && python3 tools/showcase.py && python3 tools/merge_plan.py"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from winner import winner
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)

DUSK_MEADOW = "warm late-afternoon daylight across the meadow, clear blue sky, the low sun as a rim light"
CANYON_AFTER = "canyon daylight with settling dust haze, warm rim light, cool bounce from the purple rock walls"
PLATEAU_AFTER = "canyon daylight with dust haze and cool shadows; the cyan glow of the floating panel above adds a cool fill"
FIX = {
 # id: (location, action, lighting, prior)
 "p08-04": ("floor1-hills", "On the grassy dusk hillside below the red cliffs, Tess glances back over her shoulder as a blank glowing red warning panel pops up beside her.",
            "dusk light raking the hillside, red glow from the warning panel on her cheek", "p08-03"),
 "p10-02": ("floor1-hills", "In the open meadow, Tess narrows her eyes as she focuses on something far away across the valley.", DUSK_MEADOW, "p10-05"),
 "p10-04": ("floor1-hills", "In the open meadow, Tess grimaces then grins in amazement, eyes wide as she stares into the distance across the valley.", DUSK_MEADOW, "p10-05"),
 "p10-06": ("floor1-hills", "In the meadow, Tess stands at left seen from behind and taps a blank glowing cyan menu panel with one finger; a large cleaver rests at her hip.",
            DUSK_MEADOW + "; cyan menu glow on her hand", "p10-05"),
 "p10-07": ("floor1-hills", "In the meadow, Tess hoists the big cleaver onto her shoulder with one hand and flexes her other arm, testing the weight.", DUSK_MEADOW, "p10-05"),
 "p11-04": ("floor1-hills", "On the rocky hillside where she fought the Hollows, Tess grins and flexes a huge bicep, her shirt seams straining and splitting at the shoulders.",
            "late daylight, warm rim light on her arm, dust still hanging in the air", "p11-03"),
 "p14-02": ("lair", "On the canyon ledge, Nyx protests and tugs her top straight with both hands while Tess, shoulder in the left foreground, gestures toward a blank glowing cyan bonus panel.",
            "canyon daylight, purple rock shade, cyan glow from the bonus panel", "p14-01"),
 "p17-01": ("lair", "On the canyon floor beside the fallen column, Nyx and Tess level up in a burst of golden light; Nyx smirks with hands clasped behind her head while Tess laughs, fists flexed and the cleaver resting at her side; their clothes stretch and rip as their bodies grow.",
            "radiant golden level-up glow around the figures, canyon daylight and settling dust behind, strong rim light", "p16-05"),
 "p18-01": ("lair", "Nyx and Tess stand facing each other on the canyon floor in the settling dust, admiring each other's new bodies; Nyx plants a hand on her hip while Tess gestures toward her with an open hand.",
            CANYON_AFTER, "p16-04"),
 "p18-02": ("lair", "On the canyon floor in the settling dust, Tess flexes a giant bicep toward the lens and grins, bragging. The flexed arm grows from her shoulder; both arms clearly attached at the shoulders, other hand on her hip.",
            CANYON_AFTER, "p16-04"),
 "p18-03": ("lair", "On the canyon floor, Nyx leaps high across the upper half of the frame, arms flung wide; below her Tess swings the spiked cleaver one-handed and rests it across her thighs, grinning up at Nyx.",
            CANYON_AFTER, "p16-04"),
 "p20-01": ("lair-shattered", "From behind, Nyx and Tess stand on the broken edge of the shattered plateau looking up at a large glowing stat panel floating in the sky; Tess recoils slightly as the numbers resolve. Seen from behind, Nyx's leotard fully covers her hips and buttocks (a full-coverage cut, no bare skin below the waist except her legs).",
            PLATEAU_AFTER, "p19-05"),
 "p20-02": ("lair-shattered", "On the shattered plateau, Tess tilts her head up toward the floating stat panel and shouts in protest, one fist clenched.", PLATEAU_AFTER, "p19-05"),
 "p20-03": ("lair-shattered", "On the shattered plateau, Nyx looks up at the floating panel with a wry smile and shrugs, making a joke.", PLATEAU_AFTER, "p19-05"),
 "p20-04": ("lair-shattered", "Nyx and Tess descend the purple rock stairwell of the shattered plateau toward the camera, the open blue daytime sky above them and a faint cyan glow rising from the stairwell's depths below; Nyx glances sideways at Tess as she speaks, and Tess walks forward with determination.",
            "canyon daylight from the open blue sky above, cool cyan glow rising from below, purple rock rimlit", "p19-05"),
 "p21-02": ("lair-shattered", "On the shattered plateau, Nyx and Tess tilt their heads up toward a leaderboard floating in the sky; Tess frowns and says she dislikes it while Nyx points up questioningly.",
            PLATEAU_AFTER, "p19-05"),
}
files = sorted(glob.glob("plan/batch-[0-9].json"))
data = {f: json.load(open(f)) for f in files}
op = "plan/reground-orig.json"
orig = json.load(open(op)) if os.path.exists(op) else {}
for f in files:
    for r in data[f]:
        pid = r["panel_id"]
        if pid not in FIX: continue
        orig.setdefault(pid, {"location": r["shot"].get("location"), "action": r["shot"]["action"],
                              "lighting": r["staging"].get("lighting"), "continuity_refs": r["shot"].get("continuity_refs", [])})
        loc, action, light, prior = FIX[pid]
        r["shot"]["location"] = loc; r["shot"]["action"] = action
        r["staging"]["lighting"] = light; r["shot"]["continuity_refs"] = [prior]
        r["shot"]["source_flag"] = "regrounded"
        cam = r["plan"]["camera"].split(" — ")[0]
        w = winner(pid, fresh_only=True)
        if w and w["camera_suffix"]: r["plan"]["aspect"], r["plan"]["camera"] = w["aspect"], cam + w["camera_suffix"]
        else: r["plan"]["aspect"], r["plan"]["camera"] = "16:9", cam
    json.dump(data[f], open(f, "w"), indent=1)
json.dump(orig, open(op, "w"), indent=1)
print(len(FIX), "beats re-grounded")
