# TC01 → 3D: panel authoring brief (for plan-batch agents)

Project root: `~/Documents/claude-comic-pipeline/projects/tc01-3d`. We are remaking a 2D comic as ONE photoreal 3D render
per panel (no page layouts). Every render is composed by the gate `qa/compose.py` (read `compose_page()` to see exactly
which fields it reads). You author the DATA it reads, for your page range only, and write it to
`plan/batch-<N>.json` (N given in your task). Do not write anywhere else. Do not run compose.py.

## Inputs
- `shotlist/shotlist-raw.json` → `panels[]` (id, box, location text, characters text, camera, action, wardrobe_changes,
  dialogue[], sfx, content_flag, notes). Skip `p22-01` (credits).
- `source/panels/<id>-nolines.jpg` = the original 2D panel (art only). `<id>-text.jpg` = with lettering.
- `references/ref-ledger.json` → banked ids. Characters: tess, nyx, hank, regular, sloane, brood-mother, hollow,
  crystalback-drifter (ONE id covering both Crystalback and Drifter), warriors (ONE id covering Thul Khan, Kae'lic and
  Krom). Props: cleaver, hud, game-setup, photo. Location ladders: rustys-int, apartment, sky-islands, floor1-hills,
  lake-island, plateau, lair, lair-shattered.
- 3D blockout renders: `references/locations/<loc>/cams/<panel>.png` (grey proxy figures in the set).

## Output: `plan/batch-<N>.json` = a JSON list, one object per panel, in panel order:
```json
{"panel_id":"p15-02",
 "shot":{"panel_id":"p15-02","characters":["tess","nyx"],"location":"lair","camera":"...","action":"...",
         "costume_state":"tess: torn tee; nyx: leotard","continuity_refs":[],"dialogue":[...copied verbatim from raw...],
         "sfx":"...copied...","source_flag":"none"},
 "plan":{"id":"p15-02","aspect":"16:9","camera":"...","turnarounds":{"tess":"turnaround_t2","nyx":"turnaround_t0"},
         "props":["cleaver"],"layout":"source/panels/p15-02-nolines.jpg"},
 "staging":{"staging_type":"depth-staged",
            "tess":{"position":"...","pose":"...","expression":"..."},
            "nyx":{"position":"...","pose":"...","expression":"..."},
            "spatial_rules":["Tess: 2 hands ...; Nyx: 2 hands ...; total 4 hands"],
            "lighting":"..."}}
```

## Rules
1. **characters** = ledger ids actually visible in frame. A character not in the ledger (red-hooded figure, giant robot,
   orc / tiefling / fin-eared survivors, TV host) is NOT listed; describe them briefly inside `action` instead.
   Sloane on a TV screen or in a photo counts as visible (list `sloane`). The framed photo itself = prop `photo`.
   A hand-only shot still lists the character.
2. **location** = one ledger ladder id, or `null` if none fits (Rusty's exterior, rainy street, hallway, etc.).
   When `null`, put a one-sentence environment description at the start of `action` (materials, light, time of day).
   The canyon ledge beside the lair and the stair descent belong to `lair` (before the fight, ≤p16) or
   `lair-shattered` (after, p19+). The Floor 1 summit/sky after the fight → `sky-islands` if it is mostly sky, else `plateau`.
3. **turnarounds** (required for tess and nyx whenever listed): Tess p01 → judge from the drawing (T0 plain unless she is
   visibly muscular; then t3); p02 → `turnaround_t0_bar`; p03-01..p03-02 → `turnaround_t0_hoodie`; p03-03..p10-06 →
   `turnaround_t0_plain`; p10-07..p14 → `turnaround_t1`; p15..p16 → `turnaround_t2`; p17..p21 → `turnaround_t3`.
   Nyx p13..p16 → `turnaround_t0`; p17..p21 → `turnaround_t1`. Other characters: omit (they have one sheet).
4. **action** = what HAPPENS (verbs, contact points, direction of motion, what each hand does), never appearance
   (no hair/skin/costume/build words — refs carry those). No text: HUD windows are "blank glowing cyan interface
   panels". No speech bubbles. Brood Mother: never mention bare skin; she is armoured. Nothing sexual; Nyx's slipping
   top etc. becomes a neutral beat ("Nyx tugs her top straight"). Keep it under ~60 words.
5. **camera** (both in shot and plan): shot size + angle + lens feel, e.g. "low-angle medium close-up, 35mm, slight
   Dutch tilt". Use these distance words so the right plate is chosen: wide/establish/splash = wide;
   full/cowboy/medium/over-shoulder = medium; mcu/ecu/close = close.
6. **aspect**: `16:9` if the panel crop is wider than tall, else `9:16` (Flow supports only these two).
7. **props**: add `cleaver` whenever the sword is visible, `hud` when a HUD window is visible, `game-setup` /
   `photo` when those appear. Max 2 props.
8. **layout**: if `references/locations/<loc>/cams/<id>.png` exists, VIEW it: use it only if it reads as a usable
   composition guide (camera not blocked by rocks/ledge, subjects visible). Otherwise use
   `source/panels/<id>-nolines.jpg`, EXCEPT for p12-01, p14-01, p14-04, p15-05, p15-06, p17-01 (Flow rejects those
   crops): for those use the cam render if it exists and is usable, else omit `layout`.
9. **staging**: always present, with position/pose/expression for EVERY listed character (creatures too).
   2+ characters → `staging_type` from: tension-block, depth-staged, triangular, negative-space-asymmetric,
   foreground-occlusion, parallel-acceptable. Under tension-block / depth-staged / triangular never use the words
   "facing the camera", "side by side", "in a row", "lined up", "parallel to the camera", "level eyeline".
   Characters interacting face EACH OTHER, not the lens; nobody looks into the lens unless the drawing does.
   `spatial_rules`: for 2+ characters, account for every hand and end with a total-hands count.
   `lighting`: motivated by the location (bar pendants + TV glow; night rain; sunlit hills; canyon daylight...).
10. **dialogue / sfx**: copy verbatim from raw (they become subtitles later). `source_flag` = raw `content_flag`.
11. `continuity_refs`: always `[]`.

Look at each `<id>-nolines.jpg` before writing its entry so camera, placement and poses follow the original panel.
Final report: one line per panel (id, characters, location, aspect, layout kind) plus any panel you were unsure about.
