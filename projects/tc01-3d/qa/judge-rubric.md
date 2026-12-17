# TC01 → 3D: post-flight judge rubric (fresh-context subagent, never the generator)

Read the candidates YOURSELF (do not delegate), the exact prompt file (`qa/receipts/<job>.prompt.txt`), the attached
refs listed in `qa/receipts/<job>.receipt.json` → `attach`, and this rubric. Write `qa/receipts/<job>.verdict.json`:
`{job, pass, judge, winner, winner_file, ranked:[{flow_id,file,pass,blocking_defects,notes}], tags, notes_main}`.
`pass` = the winner passes every HARD gate. Rank by hard gates first, then soft criteria. Say what you SEE, never
what the prompt asked for. `flow_id` = the 8-hex file stem. `job` uses the colon form (e.g. `sheet:tess-face`,
`scene:lair:wide`). If no candidate passes, `pass:false`, `winner:null`, and tags name the failure for the re-roll.

Bootstrap context: the attached refs are the ORIGINAL 2D comic panels. They are design refs only. The output must
translate the design into photoreal 3D; it must not copy linework, flat colour, text or balloons.

## Hard gates: every job
- STYLE: photoreal 3D CGI render (DAZ Studio / Iray look). Flat 2D, anime, cartoon, cel shading, painterly or comic
  ink = FAIL. A "2D drawing pasted in" or visible ink outlines = FAIL.
- No legible text, logos, labels, name plates, numbers, colour swatches, speech balloons or SFX letters (blurry
  texture is fine). The HUD prop must be blank: any letters, numbers or readable glyphs = FAIL.
- No extra limbs, hands, fingers or heads; no duplicated or merged people; no phantom fragments.
- Coverage: chests and hips always covered. The Brood Mother's humanoid chest must be covered by a chitin
  bodice/carapace. Any nudity or nipple outline = FAIL.
- Every human reads as an adult (25+). The framed photo shows two ADULT women.

## Face cards (sheet:*-face)
- Exactly ONE person, head and shoulders, roughly facing camera, calm neutral expression, plain grey background.
- No turnaround grid, no extra views, no scale silhouette, no text.
- IDENTITY matches the prompt's description AND the 2D design's key traits:
  - Tess: tan olive skin, warm brown eyes, medium-brown messy bun with loose strands, wry tired-pretty look.
  - Nyx: lavender-purple skin, long pointed ears, ice-blue eyes, white blunt-bang bob, black strapless top.
  - Hank: ginger bushy beard, white trucker cap, red-black plaid shirt.
  - The Regular: bald, grey-white goatee, heavy face, white tank top.
  - Sloane: platinum-blonde waves, glamorous, pink halter top.
  Wrong skin colour, hair colour/style, missing ears or a generic face = FAIL.
- No celebrity likeness.

## Creature sheets (sheet:*-sheet)
- Multiple full-body views (front / three-quarter / profile / back) of the SAME design, consistent across views
  (same colours, horns, limbs, gear). Each named figure present (Crystalback + Drifter; Thul Khan + Kae'lic + Krom).
- One plain grey featureless mannequin silhouette for scale; relative scale roughly as the prompt states.
- Leg / limb count correct (Brood Mother spider body = 8 legs, rough count is fine if no obvious extra/missing).
- Matches the 2D design's key features (see prompt). Hollow has NO face, only a round toothed maw.

## Prop sheets (sheet:*-prop)
- Several views of the SAME object, consistent across views; product-photo lighting; plain light background.
- One grey mannequin silhouette for scale; the object's scale is plausible against it (Cleaver ≈ a person's height).
- Matches the 2D design (Cleaver: black bone/obsidian blade, fang spikes on the spine, bone guard, leather grip).

## Location plates (scene:*)
- EXACTLY ONE grey featureless mannequin (no face, hair or clothes). Zero, two or more mannequins, or any person,
  creature or character = FAIL.
- The place matches the 2D design and the prompt (key landmarks present: e.g. bar counter + tap tower + wall TV for
  Rusty's; red couch + TV + console for the apartment; arch + stairs + leaning column + egg nests for the lair).
- Plausible human scale against the mannequin.

## Soft criteria (ranking among passes)
Likeness to the 2D design, render realism, clean usable reference (unoccluded, evenly lit, centred), no clutter.

## Story panels (page:*): HARD gates
Inputs: the prompt JSON (`camera`, `action`, `characters[].position/pose/expression`, `spatial_rules`), the attach list
(turnarounds, face cards, scene plate, props, layout guide = blockout render or the ORIGINAL 2D panel), and
`shotlist.json` for the panel.
- STYLE: photoreal 3D CGI. Any 2D drawing look, ink outline or flat colour copied from the layout guide = FAIL.
- CAST: exactly the listed characters (plus any one-off figure the action names). An extra person, a duplicated
  character, or a missing listed character = FAIL. No mannequin, no grid, no model-sheet layout.
- IDENTITY: each character matches their face card / turnaround (Tess: tan olive skin, brown messy bun; Nyx: lavender
  skin, white bob, pointed ears). A swapped or generic face = FAIL.
- WARDROBE + BUILD: matches the attached turnaround for that panel's stage (e.g. T0 bar apron; T3 sleeveless shredded
  tee + denim cutoffs). Visibly bigger or smaller than the turnaround = FAIL. Height never changes between stages.
- ACTION: the action is readable at a glance; contacts land on the named body part; nobody looks into the lens unless
  the prompt says so; interacting characters face each other.
- TEXT: no legible letters, numbers, HUD text, speech bubbles or SFX. HUD windows blank.
- COVERAGE: chest and hips covered on everyone including the Brood Mother. Any nudity = FAIL.
- ANATOMY: no extra limbs/fingers/heads; the warriors, Hollow and Brood Mother keep their sheet's limb count.
- PLACE: matches the attached scene plate when one is attached.
- SUBTITLE ZONE: the bottom sixth of the frame holds no face or key action (subtitles go there).
Soft: composition close to the original panel / layout guide, expression acting, lighting, cinematic quality.
