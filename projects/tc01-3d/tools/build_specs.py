#!/usr/bin/env python3
"""Author references/turnaround-specs.json for TC01 → 3D (the data compose.py reads).
Run from the project root: python3 tools/build_specs.py
Bootstrap sheets attach the ORIGINAL 2D panel crops (source/panels/*-nolines.jpg) as design refs only."""
import json

STYLE = ("Photorealistic 3D CGI render, DAZ Studio Iray render-engine look, photoreal CGI. "
         "NOT illustrated, NOT anime, NOT cartoon, NOT 2D.")
FROM_2D = ("The attached images are 2D comic drawings of this design: translate the design faithfully into a "
           "photoreal 3D render, copying no linework, flat colour, text or speech balloons from them.")
NOTEXT = "No text, no labels, no swatches, no name plate anywhere."
P = lambda *ids: [f"source/panels/{i}-nolines.jpg" for i in ids]

def face(cid, desc, refs, extra=""):
    return {"id": f"{cid}-face", "save": f"references/characters/{cid}/face-card.jpg", "gate": "face",
            "attach": P(*refs),
            "prompt": (f"Close-up portrait reference card, {STYLE} Head and shoulders, facing the camera, of {desc} "
                       f"{extra}Calm neutral expression, mouth closed, eyes just past camera; soft even studio lighting; "
                       f"plain mid-grey studio background; sharp focus on the eyes. {FROM_2D} A portrait card, not a "
                       f"turnaround: no scale silhouette and no grid on this card. {NOTEXT}")}

def creature(cid, name, desc, refs, scale):
    return {"id": f"{cid}-sheet", "save": f"references/characters/{cid}/turnaround.jpg", "gate": "creature",
            "attach": P(*refs),
            "prompt": (f"Creature turnaround model sheet of {name}, {STYLE} {desc} Shown in four full-body views side by "
                       f"side at identical scale: front view, three-quarter view, profile view, back view, neutral "
                       f"standing pose. {FROM_2D} A plain flat grey 6-foot mannequin scale silhouette stands at the far "
                       f"right of the sheet for scale; {scale} Faint horizontal grid lines across a plain mid-grey studio "
                       f"cyclorama, even lighting. {NOTEXT}")}

def prop(pid, name, desc, refs):
    return {"id": f"{pid}-prop", "save": f"references/props/{pid}/turnaround.jpg", "gate": "prop",
            "attach": P(*refs),
            "prompt": (f"Prop turnaround reference sheet of {name}, {STYLE} {desc} Shown as five views on a plain light "
                       f"grey background with product-photography lighting: left profile, right profile, front, top-down, "
                       f"and one close-up detail inset. {FROM_2D} A plain flat grey 6-foot mannequin scale silhouette "
                       f"stands at the far right for scale. {NOTEXT}")}

def scene(loc, desc, refs, scale, aspect="16:9"):
    return {"id": f"{loc}:wide", "aspect": aspect, "attach": P(*refs),
            "prompt": (f"Empty location reference plate, wide establishing shot, of {desc} {FROM_2D} No people, no "
                       f"characters, no creatures, no figures other than exactly one plain matte-grey featureless 6-foot "
                       f"mannequin silhouette standing in the scene for scale; {scale} {STYLE} Physically based "
                       f"materials, realistic architectural scale. No text, no signage lettering, no UI.")}

def turnaround(cid, state, who, outfit, build, height, refs, prev=None):
    """Wardrobe/tier-state turnaround. Attaches the banked face card (+ the previous state's turnaround) as identity
    truth and 2D panel crops as costume design refs. Max 5 attachments."""
    attach = [f"references/characters/{cid}/face-card.jpg"]
    if prev: attach.append(f"references/characters/{cid}/turnaround-{prev}.jpg")
    attach += P(*refs)
    chain = ("The first attached image is this character's face card: keep EXACTLY that face, hair and skin. "
             + ("The second attached image is her previous turnaround: keep the same face, height and proportions "
                "except for the changes described here. " if prev else ""))
    return {"id": f"{cid}-{state}", "save": f"references/characters/{cid}/turnaround-{state}.jpg", "gate": "turnaround",
            "attach": attach[:5],
            "prompt": (f"Character turnaround model sheet, {STYLE} The same adult woman, {who}, shown in four full-body "
                       f"views side by side at identical scale: front view, three-quarter view, profile view, back view, "
                       f"relaxed neutral standing pose, arms slightly away from the body, calm neutral expression. "
                       f"Build: {build} Outfit: {outfit} Fully clothed: chest and hips always covered; any tears are "
                       f"small and at seams only. {chain}The remaining attached images are 2D comic drawings of this "
                       f"costume and build: translate them faithfully into photoreal 3D, copying no linework, flat "
                       f"colour, text or speech balloons. A plain flat grey 6-foot mannequin scale silhouette stands at "
                       f"the far right of the sheet for scale; {height} She is a normal human height, not oversized. "
                       f"Faint horizontal grid lines across a plain mid-grey studio cyclorama, flat even studio "
                       f"lighting. {NOTEXT}")}

TESS_H = "her head reaches about 93 percent of the silhouette's height (she is 5 ft 7)."
NYX_H = "her head reaches about 90 percent of the silhouette's height (she is 5 ft 5)."
JEANS = "blue high-waist jeans, a black belt with a silver buckle, white sneakers with red accents."
TURNAROUNDS = [
    turnaround("tess", "t0-plain", "Tess", f"a black fitted short-sleeve crew-neck tee, {JEANS} Hair in a loose messy bun.",
               "slim, average fit build, normal proportions.", TESS_H, ["p01-01", "p05-01", "p06-01"]),
    turnaround("tess", "t0-bar", "Tess at work as a bartender",
               f"a black fitted short-sleeve tee, a dark green bar apron tied at the waist covering the front of the "
               f"thighs, {JEANS} Hair in a loose messy bun.", "slim, average fit build, normal proportions.", TESS_H,
               ["p02-02", "p02-03"], prev="t0-plain"),
    turnaround("tess", "t0-hoodie", "Tess in a hoodie",
               f"an oversized purple pullover hoodie with the hood down, over a black tee, {JEANS} Hair in a loose "
               f"messy bun.", "slim, average fit build, normal proportions.", TESS_H, ["p03-01", "p03-02"],
               prev="t0-plain"),
    turnaround("tess", "t1", "Tess after her first level-ups",
               f"the same black tee, now stretched tight over her chest and shoulders and torn open along both "
               f"shoulder seams and a little at the neckline, {JEANS}",
               "visibly muscular, toned athletic arms and shoulders with defined biceps; rest of the body athletic.",
               TESS_H, ["p10-07", "p11-04", "p12-04"], prev="t0-plain"),
    turnaround("tess", "t2", "Tess, stronger again",
               f"the same black tee with the left sleeve torn completely off and the right shoulder seam split, the "
               f"jeans straining tight over the hips and thighs, black belt, white sneakers.",
               "strongly muscular: oversized biceps and rounded shoulders, a broad back, large glutes and powerful "
               "thighs, a defined but still feminine figure.", TESS_H, ["p15-02", "p16-02", "p16-03"], prev="t1"),
    turnaround("tess", "t3", "Tess at full power",
               "a sleeveless black tee shredded at the hem and armholes but still covering the whole chest and "
               "stomach to the waist, frayed denim cut-off shorts with white pocket lining showing at the hem, "
               "white sneakers.",
               "a female bodybuilder: massive capped shoulders, huge biceps and forearms, a broad V-taper back, "
               "thick muscular thighs and calves, visible veins; same height as before.",
               TESS_H, ["p18-03", "p18-01", "p18-02"], prev="t2"),
    turnaround("nyx", "t0", "Nyx, a Vellari alien",
               "a black strapless leotard with a high leg line, thigh-high black boots, white fingerless gloves.",
               "slim and curvy, a small waist, long legs.", NYX_H, ["p14-03", "p15-03", "p13-02"]),
    turnaround("nyx", "t1", "Nyx after levelling up",
               "the same black strapless leotard, thigh-high black boots with a few torn holes at the thighs, white "
               "fingerless gloves.", "athletic and muscular: toned arms and shoulders, visible abdominal definition "
               "through the leotard, strong thighs.", NYX_H, ["p18-01", "p20-04", "p18-03"], prev="t0"),
    # 12-13: the first Nyx sheets came back with a thong-cut back (bare buttocks), which breaks always_clothed and leaked
    # into every rear/prone panel. These replace them; the gate forbids re-bootstrapping a banked sheet, hence new ids.
    turnaround("nyx", "t0b", "Nyx, a Vellari alien",
               "a black strapless one-piece leotard with a MODEST FULL-COVERAGE cut: the leg openings sit at the hip "
               "crease in front, and the back is a full-seat swimsuit back that completely covers the buttocks (no "
               "high-cut, no thong, no cheeky cut); thigh-high black boots; white fingerless gloves. In the back view the "
               "black fabric covers her entire seat down to the top of the thighs.",
               "slim and curvy, a small waist, long legs.", NYX_H, ["p14-03", "p15-03", "p13-02"]),
    turnaround("nyx", "t1b", "Nyx after levelling up",
               "the same black strapless one-piece leotard with the full-coverage seat (back completely covers the "
               "buttocks, leg openings at the hip crease), thigh-high black boots with a few torn holes at the thighs, "
               "white fingerless gloves.", "athletic and muscular: toned arms and shoulders, visible abdominal definition "
               "through the leotard, strong thighs.", NYX_H, ["p18-01", "p20-04", "p18-03"], prev="t0b"),
]

TESS = ("an adult woman about twenty-eight years old: tan olive skin, an oval face with defined cheekbones, warm brown "
        "eyes, straight dark brows, a wry confident mouth, medium-brown hair pulled up in a loose messy bun with a few "
        "loose face-framing strands. Pretty, tired, sardonic. An original character with no celebrity likeness.")
NYX = ("an adult alien woman about twenty-six years old of the Vellari species: smooth lavender-purple skin, long "
       "pointed elf-like ears, large pale ice-blue eyes, a heart-shaped face, a playful lopsided grin, and a short sleek "
       "white bob with blunt bangs. Bare shoulders above a black strapless top. An original character.")
HANK = ("an adult man about forty-five years old: a stocky ruddy face, a full bushy ginger beard, small friendly eyes, "
        "a white trucker cap worn slightly back, a red-and-black buffalo-plaid shirt over a white tee. A cheerful "
        "bar regular. An original character.")
REG = ("an adult man about sixty years old: a heavy round face, completely bald head, a thick grey-white goatee, "
       "bushy grey brows, a white ribbed tank top. A gruff bar regular. An original character.")
SLOANE = ("an adult woman about twenty-eight years old: long glossy platinum-blonde hair in soft waves, a polished "
          "glamorous influencer look, bright blue eyes, perfect brows, a bright camera-ready smile, light makeup with "
          "pink lips, small gold earrings, a pink halter top. An original character with no celebrity likeness.")

sheets = TURNAROUNDS + [
    face("tess", TESS, ["p02-03", "p04-03", "p13-03"]),
    face("nyx", NYX, ["p13-03", "p20-03", "p16-01"]),
    face("hank", HANK, ["p02-03", "p02-02"]),
    face("regular", REG, ["p02-02", "p02-04"]),
    face("sloane", SLOANE, ["p03-04", "p02-02"]),
    creature("brood-mother", "the Brood Mother, a Floor 1 dungeon boss",
             "A giant spider monster the size of a house: a huge glossy black chitin spider body with red spots and "
             "eight long jointed legs, rising at the front into the upper body of a monstrous pale-pink humanoid woman "
             "with long white hair, curved black horns, a fanged mouth and clawed hands. Her humanoid chest and torso "
             "are fully armoured in a fitted black chitin carapace bodice that covers the whole chest, like a "
             "breastplate grown from her shell.", ["p15-01", "p12-03", "p16-04"],
             "the spider body is about four times the silhouette's height."),
    creature("hollow", "a Hollow", "A lanky hunched humanoid monster: pale sandy-grey hairless skin stretched over a "
             "starved frame, long thin arms ending in clawed hands, digitigrade legs, and no face, only a round "
             "lamprey-like mouth of concentric needle teeth where the face should be. It moves on all fours or hunched.",
             ["p08-03", "p09-01", "p11-01"], "standing upright it is about as tall as the silhouette."),
    creature("crystalback-drifter", "two rival monsters, Crystalback and Drifter, side by side",
             "Left: Crystalback, a hulking humanoid made of translucent blue crystal growing in faceted plates, wearing "
             "a black tank top and black trousers, with huge crystal fists. Right: Drifter, a lean red-scaled lizard-man "
             "with a long tail, yellow reptile eyes, a loincloth and leather wrist bands.", ["p07-01", "p07-02"],
             "Crystalback is about 1.4 times the silhouette's height and Drifter about the same height as it."),
    creature("warriors", "three fantasy warriors side by side: Thul Khan, Kae'lic and Krom",
             "Left: Thul Khan, in heavy silver plate armour with a horned gold-trimmed helmet, glowing yellow eyes and a "
             "large gold scimitar. Centre: Kae'lic, a muscular purple-skinned bald fighter in an open black cloak with a "
             "gold arm band, a red monocle lens and a blue energy-blade sword. Right: Krom, a huge red-skinned brute with "
             "a leather cross-harness and a big double-headed axe. Every warrior has exactly two arms and two legs. Show "
             "each warrior ONCE in a front view and ONCE in a profile view (six figures in total), with exactly one "
             "scale silhouette on the whole sheet.", ["p12-02", "p12-03"],
             "Thul Khan and Kae'lic are about the silhouette's height; Krom is about 1.3 times it."),
    prop("cleaver", "the Hollowfang Cleaver",
         "An enormous two-handed fantasy greatsword-cleaver about as long as a person is tall: a broad black blade of "
         "fossilised bone and obsidian with a row of jagged fang-like spikes along the spine, a chipped cutting edge, a "
         "bone cross-guard, and a long grip wrapped in dark leather with a fang pommel.", ["p10-05", "p18-03", "p16-03"]),
    prop("game-setup", "a retro home gaming setup",
         "A chunky old grey home video-game console with a cartridge slot, a wired grey controller, a slightly "
         "scuffed widescreen TV on a low wooden stand, and a crushed beer can, arranged on a coffee table in front "
         "of the TV.", ["p03-03", "p04-04"]),
    prop("photo", "a framed photograph",
         "A cheap black photo frame holding a real glossy colour photograph (a photo, not a drawing) of two adult women in "
         "their twenties laughing cheek to cheek in a casual selfie (one brunette, one blonde); the blonde woman's face "
         "is angrily scribbled out with white marker scribbles. There is NO handwriting, caption, writing or letters "
         "anywhere on the photo or frame: ignore the handwritten caption in the drawings.",
         ["p03-04", "p04-01"]),
    prop("hud", "a holographic game interface panel",
         "A floating translucent sci-fi game interface window: a rounded rectangle of glowing cyan light with a thin "
         "bright border, soft inner glow, faint scan lines, a header bar and placeholder rows of blank glowing bars and "
         "icons. It hovers in mid-air and casts cyan light on nearby surfaces. Blank: no letters or numbers anywhere.",
         ["p06-02", "p06-03"]),
]


def rung(loc, r, view, scale, aspect="16:9"):
    """Medium/close rung: compose.py prepends the banked parent plate; this text only says where the camera moved."""
    return {"id": f"{loc}:{r}", "aspect": aspect, "attach": [],
            "prompt": (f"Empty location reference plate, {r} shot, of EXACTLY the same place as the attached parent "
                       f"plate (same architecture, materials, colours, props and lighting), with the camera moved "
                       f"closer: {view} No people, no characters, no creatures, no figures other than exactly one "
                       f"plain matte-grey featureless 6-foot mannequin silhouette standing in the scene for scale; "
                       f"{scale} {STYLE} Physically based materials, realistic scale. No text, no signage lettering, "
                       f"no UI.")}

RUNGS = [
    rung("rustys-int", "medium", "a waist-height view across the bar counter from the customer side, the beer tap "
         "tower and the bartender's work area in the middle, the wall TV high on the right, shelves of bottles behind.",
         "the mannequin stands behind the counter, which reaches its waist."),
    rung("apartment", "medium", "a view from beside the TV looking back at the worn red couch and coffee table with "
         "the game console, the bookshelf with the framed photo at the side.",
         "the mannequin stands beside the couch, whose back reaches its hip."),
    rung("floor1-hills", "medium", "a view inside the grassy clearing among the mossy stone ruins and boulders, "
         "red-rock cliffs behind.", "the mannequin stands among the ruins."),
    rung("plateau", "medium", "a low view across the short grass towards the chalk cliff edge, the canyon far below.",
         "the mannequin stands a few steps from the edge."),
    rung("lake-island", "medium", "a view from the island steps up to the ruined temple with broken columns, the "
         "column of pale light rising from it.", "the mannequin stands on the temple steps."),
    rung("lair", "medium", "a view from the top of the staircase under the ruined arch, looking down into the arena "
         "with the egg nests in white webbing and the leaning column.", "the mannequin stands on the stairs."),
]
LAIR_SHATTERED = scene("lair-shattered", "the SAME boss lair as the first attached plate (same purple canyon, arch, "
    "stairs and column) after a huge battle: the leaning column has fallen and broken into pieces, the arch is cracked "
    "with chunks missing, the egg nests are smashed and scattered, rubble and dust everywhere, a hole of blue sky above.",
    ["p19-01", "p20-04"], "the mannequin stands in the rubble of the arena floor.")
LAIR_SHATTERED["attach"] = ["references/locations/lair/wide.jpg"] + LAIR_SHATTERED["attach"]

RUSTYS_EXT = scene("rustys-ext", "the outside of Rusty's Tap at night: a small brick-fronted corner dive bar with warm "
    "glowing yellow windows, a blank unlit sign board above the door, wet dark pavement reflecting the light, a dark "
    "city skyline behind under a deep blue night sky.", ["p02-01"], "the silhouette stands on the sidewalk by the door.")
scenes = RUNGS + [LAIR_SHATTERED, RUSTYS_EXT] + [
    scene("rustys-int", "the inside of Rusty's Tap, a small worn neighbourhood dive bar at night: a long dark wood bar "
          "counter with a chrome beer tap tower, a stainless bar top section, red vinyl booths along a brown wood-panelled "
          "wall, a flat-screen TV mounted high on the wall, tall windows and a glass door glowing deep night blue, warm "
          "yellow pendant light over the bar.", ["p02-02", "p02-03"], "the bar counter reaches its waist."),
    scene("apartment", "a small cramped city studio apartment living room at night: a worn red fabric couch facing a TV "
          "on a low stand, a coffee table with a game console, a bookshelf with a framed photo, a front door with peeling "
          "paint, cold blue TV light and one warm lamp.", ["p03-03", "p04-04", "p03-02"], "the couch back reaches its hip."),
    scene("sky-islands", "a vast fantasy sky world: dozens of floating green grassy islands with waterfalls pouring off "
          "their edges, one jagged floating island of pale blue ice crystal, shafts of golden light between clouds, a "
          "bright blue sky with two suns, seen from high in the air.", ["p05-01", "p18-01"],
          "the silhouette stands on the nearest floating island in the foreground."),
    scene("floor1-hills", "Floor 1 of a fantasy game world in daylight: rolling bright green grassy hills, scattered "
          "mossy stone ruins and boulders in a clearing, red-rock cliffs to one side, a lake in a valley and distant "
          "floating islands in a blue sky with two small suns.", ["p06-01", "p07-01", "p07-04"],
          "the silhouette stands on the grass in the foreground clearing."),
    scene("lake-island", "a calm dark lake at dusk with a small rocky island in the middle carrying a ruined stone temple "
          "with broken columns and a stair, a thin column of pale light rising from it into the sky, mountains behind, "
          "two crescent moons.", ["p10-01", "p10-03", "p08-01"], "the silhouette stands on the near shore."),
    scene("plateau", "a high cliff-top plateau of short green grass ending at a sheer white chalk cliff edge, a vast drop "
          "and a purple rock canyon far below, bright blue sky with clouds.", ["p12-04", "p13-01"],
          "the silhouette stands near the cliff edge."),
    scene("lair", "the Floor 1 boss lair in a deep canyon of purple-violet rock: a ruined sandstone arch over a wide stone "
          "staircase descending into darkness, a tall broken stone column leaning over the arena, clusters of pale eggs "
          "in thick white web nests, loose boulders and rubble, harsh daylight from above.", ["p14-03", "p19-01"],
          "the silhouette stands on the arena floor and the arch is about six times its height."),
]


# Floor 1 top-10 survivors (p21-01 leaderboard). Owner 2026-12-16: the board needs the real faces. Each card's design
# comes from one tile of the original board drawing; tiefling and siren also attach their banked 3D panel for continuity.
BOARD = ["source/panels/p21-01-nolines.jpg", "source/panels/p21-01-text.jpg"]
def survivor(cid, tile, desc, extra_refs=()):
    f = face(cid, desc, [])
    f["attach"] = list(extra_refs) + BOARD
    f["prompt"] = f["prompt"].replace("of " + desc, f"of {desc} This is the character drawn in the {tile} card of the "
                                      "attached leaderboard drawing; ignore every other card.")
    return f
SURVIVORS = [
    survivor("surv-pale", "top-left", "an adult woman with pale ice-white skin, long wavy silver-white hair, cool pale "
             "eyes and a cold, haughty expression. An original fantasy character."),
    survivor("surv-sprite", "top-middle", "an adult woman with bright lime-green skin, a huge mane of curly copper-orange "
             "hair and golden eyes, a sly playful smile. An original fantasy character."),
    survivor("surv-tiefling", "top-right", "an adult tiefling woman with crimson-red skin, two curved red horns, pointed "
             "ears, long straight black hair with teal-green inner streaks, a wide delighted laugh. An original "
             "fantasy character.", ["renders/p19-03.jpg"]),
    survivor("surv-viper", "middle-left", "an adult woman with deep green skin, straight glossy dark-blue hair with a "
             "centre part, amber-yellow reptile eyes and faint dark scale markings on the cheeks, a cool confident look. "
             "An original fantasy character."),
    survivor("surv-twins", "centre", "two identical adult twin sisters side by side, cheek to cheek, both with pale "
             "cyan-blue skin and long pale blue hair, the same calm half-smile. Original fantasy characters; exactly "
             "two people."),
    survivor("surv-siren", "middle-right", "an adult siren woman with pale aqua-lavender skin, long white hair, fin-like "
             "ears, sea-green eyes, a proud distant look. An original fantasy character.", ["renders/p19-04.jpg"]),
    survivor("surv-lounger", "bottom-left", "an adult woman with lightly tanned skin, a voluminous swept wave of golden "
             "blonde hair covering one eye, red lips and a languid, bored half-smile. An original character."),
    survivor("surv-helm", "bottom-right", "an adult woman with pale blue skin and violet eyes wearing a sleek white "
             "sci-fi armour helmet with an open face and swept-back fins, a serious soldier's stare. An original "
             "fantasy character."),
]
sheets += SURVIVORS

json.dump({"_note": "TC01 3D sheet + scene specs. Written by tools/build_specs.py; read by qa/compose.py.",
           "sheets": sheets, "scenes": scenes},
          open("references/turnaround-specs.json", "w"), indent=1)
print(len(sheets), "sheets,", len(scenes), "scenes")
