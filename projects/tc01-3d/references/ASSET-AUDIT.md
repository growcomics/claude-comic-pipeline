# TC01 → 3D — asset audit (2026-12-12)

Source: 22-page 2D comic "TC01" (Drive folders "NO LINES" + lettered). 82 panels → 81 story renders
(p22-01 is the credits page, skipped). Shotlist: `shotlist/shotlist-raw.json`. Panel crops (layout refs):
`source/panels/pPP-NN-{text,nolines}.jpg`.

Rule used: an asset that appears in **2+ panels** gets a sheet. One-panel assets are described in that panel's job.
Style: photoreal 3D CGI (DAZ/Iray look), `always_clothed: true`.

## Characters (sheets = face card + turnaround per STATE)

| Short name | State | Panels | Notes |
|---|---|---|---|
| TESS-T0 | base build | p02–p09 (+p01 cover?) | 3 costumes: BAR (black tee + green waist apron + jeans), HOODIE (purple hoodie over tee, red/white sneakers), PLAIN (black tee, jeans, belt, white sneakers) |
| TESS-T1 | Lv5 arms grown | p10-07 → p14 | tee tight, torn at shoulder seams/neckline, jeans intact |
| TESS-T2 | bigger, pre-boss-kill | p15–p16 | one sleeve gone, glutes/thighs straining jeans |
| TESS-T3 | Lv13 bodybuilder | p17–p21 | sleeveless shredded black tee, frayed denim cutoffs |
| NYX-T0 | curvy-slim Vellari | p13–p16 | purple skin, white bob, pointed ears, black strapless leotard, thigh-high boots, white fingerless gloves |
| NYX-T1 | Lv12 muscular | p17–p21 | same costume, boots torn at thighs, visible abs |
| HANK | — | p02 (3 panels) | ginger beard, white trucker cap, red plaid vest/flannel, white tee |
| REGULAR | — | p02 (3 panels) | bald, grey goatee, heavy, white tank |
| SLOANE | — | p02 TV, p03 photo, p04 screen, p21? | blonde, glamorous; also a "young" photo version |
| BROOD-MOTHER | Floor 1 boss | p12, p14–p16 (9 panels) | spider body, pale-pink horned humanoid torso. **Source is topless → 3D version gets a chitin bodice covering the chest (always_clothed).** |
| HOLLOW | creature | p08, p09, p11 | pale lanky, circular toothed maw |
| CRYSTALBACK / DRIFTER | creatures | p07 (2 panels) | one shared creature sheet |
| WARRIORS | Thul Khan, Kae'lic, Krom | p12 (2 panels) | one shared lineup sheet |

No sheet (single panel): red-hooded figure (p10-03), giant robot (p07-04), orc / tiefling / fin-eared survivors (p19),
TV infomercial host (p02-04).

## Locations (environment sheets)

| Short name | Panels | Notes |
|---|---|---|
| RUSTYS-INT | p02-02..04 | bar counter, beer tap, wall TV, red booths, blue windows |
| RUSTYS-EXT | p02-01 | single panel — plate only |
| APARTMENT | p03-02..p04-04 | hallway door + small living room: red couch, TV, shelf with framed photo |
| SKY-ISLANDS | p05, p17–p19 sky | floating green islands, crystal island, light beams |
| FLOOR1-HILLS | p06–p11 | grassy hills, rock clearing with ruins, red-rock cliffs, twin suns / two moons |
| LAKE-ISLAND | p08-01, p10-01, p10-03 | lake with island ruins and a pillar of light |
| PLATEAU | p12-04, p13 | cliff-top grass with chalk drop |
| LAIR | p12, p14–p16 | purple canyon, ruined sandstone arch + leaning column, egg nest in webbing, stairs |
| LAIR-SHATTERED | p19-01, p20-04 | variant of LAIR (attach LAIR when generating) |

## Props

| Short name | Panels | Notes |
|---|---|---|
| CLEAVER | p10-05 → p18-03 | Hollowfang Cleaver: huge black spiked bone greatsword; also a glitchy hologram state (p16-02) |
| HUD | p04–p21 | blue holographic game panels. Rendered as glowing in-world panels, **no text baked in**; text goes in the overlay |
| GAME-SETUP | p03-03..p04-04 | old console, controller, beer can, CRT/TV |
| EVICTION | p03-02 | single panel — no sheet |
| PHOTO | p03-04, p04-01 | framed selfie of young Tess + Sloane, Sloane's face scribbled out |

## Generation order
1. Face cards: TESS, NYX, HANK, REGULAR, SLOANE.
2. Turnarounds: TESS-T0 (PLAIN) → costume variants BAR/HOODIE → T1 → T2 → T3 (each attaches the previous one);
   NYX-T0 → NYX-T1; creatures; BROOD-MOTHER.
3. Environments: LAIR → LAIR-SHATTERED; others independent.
4. Props: CLEAVER (+ hologram state), GAME-SETUP, PHOTO, HUD style card.
5. Panels: each job attaches face/turnaround for every visible character + location sheet + props + the source
   panel crop (nolines) as a layout guide. Cap of 5 attachments.
