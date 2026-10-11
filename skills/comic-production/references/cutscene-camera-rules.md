# Cutscene camera rules — kill the full-body default

*Created 2026-10-11. Registry rows CAM-11 to CAM-14. Read it before writing any panel prompt, shot list or re-shoot.*

The owner has raised this six times (09-28, 09-30, 10-01, 10-02, 10-05, 10-11). On 10-11 he asked for a structural fix, not more prompt wording:

> "in these comics there's a lot of full-body … cutscenes from a video game: you'll see a lot of over-the-shoulder, torso-looking-up, and torso-side. It's not like a million full-body images."

This doc is the fix. It is measured on Three Wishes and on the owner's own action tests from 10-07. It pairs with `cinematic-framing.md`, which holds the view vocabulary and rhythm, and with L40 body-to-camera staging.

---

## 1. Why our panels come out wide (measured, not guessed)

**The Three Wishes audit (44 kept pages, 10-11):**
- Only 4 pages were true full-body.
- 19 pages were knees-up "cowboy" framing.
- Only 2 were close-ups.
- The same centred three-in-a-row line-up repeated on p31, p37, p39, p41 and p43.

Every cause sat in our own inputs:

| Cause | Where it lives | Effect |
|---|---|---|
| A camera block that hard-codes **"Framed from mid-thigh up"** | Troupe `block-camera-lighting.txt`; the Flow Studio Tools "Cine+Light" button (`content.js`) | every page lands on the same knees-up framing |
| **Distance in feet** ("Camera at chest height about 5–8 feet away") and **"All heads fully in frame"** | page prompts | the camera pulls back far enough to fit everyone |
| **Staging by position** ("the redhead in the middle, the other two on either side") | page prompts | a symmetric line-up (CAM-03) |
| **Head-to-toe wardrobe lists** ("ripped jeans, white sneakers"), plus "about 7 ft tall" and "exactly as in her turnaround sheet" | character blocks (LINA × DAMND Part 6) | the model shows everything it's told about, including the shoes |
| **Full-body turnaround sheets and wide empty plates** as refs | every page | the refs carry composition, not just appearance (CAM-11) |
| **The previous page attached as a ref** | Troupe `page_refs()` "prev" | layout copies forward; p38→p39→p41 even share foreground crates (CAM-11) |

---

## 2. The shot-first prompt

Write the camera before anything else. Order:

1. The style line.
2. The **SHOT NAME in capitals**, then the camera position: how far from which body part, the height, and the angle.
3. **Depth:** who is nearest the lens, who is further back, and the foreground object soft at the frame edge.
4. **The crop line**, in the wording from §3.
5. The action and the **expressions, different per person**.
6. **Wardrobe only for what is in frame.** A chest-up shot names face, hair and top. No pants, shoes or height.
7. The lettering.
8. The negatives.

**Always include, verbatim:** `References define appearance, not camera placement.` This one sentence is what freed the owner's 10-07 tests from the full-body refs.

---

## 3. Crop wording: what works and what doesn't

| Wording | Result |
|---|---|
| "Cropped at the waist; no legs." | **ignored on ~60% of takes** (Three Wishes round 1) |
| "The bottom edge of the image cuts across her chest / ribs; stomachs, hips, legs and feet are completely outside the frame." | worked on the round-2 re-rolls |
| "Crop through the top of his cap and just below his chin; her body stays outside the frame." | owner 10-07: 8–9 of 12 usable |
| "Crop both heads and all legs completely outside the frame." | owner 10-07, glove-to-abs insert: every take checked was clean |

The rule: name the **edge** and the **body line it cuts**, then list what is **completely outside**. "No X" alone is weak.

---

## 4. The cutscene shot menu

Pick one per panel. Never repeat the same distance and angle back to back (CAM-10).

| Shot | Prompt seed |
|---|---|
| **OVER THE SHOULDER** | "Camera just behind A's shoulder: her shoulder and the back of her head big and soft in the left foreground. Beyond her, B is seen from the chest up…" |
| **TORSO FROM BELOW** | "Camera at the height of her navel, about eighteen inches away, pointing steeply UP; chest fills the middle, face at the very top…" |
| **TORSO SIDE PROFILE** | "Pure side-profile medium close-up: camera at shoulder height about three feet from her right side; her shoulder and upper arm fill the near half…" |
| **LOW HERO, BIGGEST NEAREST** | "Camera low and close in front of A, looking up. She is NEAREST the lens and clearly the BIGGEST in frame…; B and C crowd in behind her shoulders, smaller because they are further back." |
| **HIGH, DOWN A STAIRWELL / DOWN ON A SCENE** | "Camera at the top of the stairs looking DOWN over the couch; three clear depth layers…" |
| **LOW OVER A FOREGROUND OBJECT** | "Camera low at the far corner of the dresser, two feet from her gripping hands; the corner big and soft in the lower-left foreground…" |
| **INSERT ECU** | hands on a prop, a phone screen, a face; one subject fills the frame |

**Action set** (the owner's 10-07 Flow project "Cinematic action framing tests", GrowComics `5ff7f944`; full prompts in `3dmc-final-fight/cinematic-action/flow-action-examples.md`):

- **IMPACT STUDY:** "Extreme close-up in side profile at the exact instant A's right fist strikes B's left cheek. Her fist and forearm enter from frame left; B's face fills the right two-thirds. Knuckles visibly compress his cheek… frozen high-speed photography. Crop through the top of his cap and just below his chin; A's body stays outside the frame. One fist, one receiving face; no full bodies, no lettering."
- **WHIPLASH IMPACT:** "Freeze the split second AFTER the hook… extreme close-up from just behind the path of her fist, looking along her forearm; his head violently TURNED away…" This was the best of the set: it shows the hit and its consequence.
- **REAR FOLLOW-THROUGH:** an OTS behind the striker as the arc continues, with the target chest-up, recoiling.
- **NEAR-LENS PARRY:** the incoming fist is huge in the foreground, a hand clamps the wrist, and the defender's face is further back.
- **BODY-IMPACT INSERT:** only the glove and forearm against rigid abs; heads and legs are cropped out, and the source panel's screen direction is kept.
- **FALLEN-OPPONENT POV:** a steep worm's-eye from the loser up to the victor leaning in.
- **REALIZATION CLOSE-UP:** an ECU of the face as confidence breaks, with the attacker's shoulder soft at the frame edge.

Pace a fight as **wind-up → impact ECU → reaction or whiplash → wide aftermath**. The wide shot is the payoff, not the default.

---

## 5. Sequence budget (QA gate)

- **Full-body and wide shots: at most 1 panel in 8**, and only for an establishing shot or a size reveal.
- **No centred, symmetric row of 2–3 characters** (CAM-03). The owner said on 10-11, reviewing p39: "generally too symmetrical."
- **No two consecutive panels with the same distance and angle** (CAM-10).
- **Group shots:** a different expression per person ("smiles too repetitive", owner 10-11).
- **Audit any finished sequence** with a spotter table (page · shot · feet visible · angle · staging · expressions · verdict) before calling it done. The shot types are ECU / CU / MCU / MS / COWBOY / FULL / WIDE.

---

## 6. Refs without their camera

- **Character sheets are full-body.** Either attach a bust or torso crop for close shots, or keep the sheet and say "References define appearance, not camera placement".
- **Never chain the previous page for framing.** If it's needed for clothes or size continuity, say so: "use the previous page only for clothes and size, not its composition."
- **A wide location plate pulls the camera back.** For close shots, use a tight crop of the plate or none.
- **Size by perspective (CAM-13).** A low or worm's-eye camera makes the character FURTHEST from the lens look smallest. On Three Wishes p39, Viv, who must read biggest, shrank in all three worm's-eye takes. Put the character who must read biggest NEAREST the lens.

---

## 7. Re-shooting an approved panel (camera-only edit)

This is the cheapest fix for an existing comic. It attaches the approved panel plus the face sheets, and runs at 0 credits on Nano Banana 2.1.

> RE-SHOOT THIS PANEL WITH A NEW CAMERA. The first attached image is an approved page of this comic: keep the same moment — the same characters, faces, hair, bodies and size, clothes, action, background, lighting and time of day. Only the camera moves. References define appearance, not camera placement — do NOT copy the first image's framing, and never line the characters up side by side facing the camera.
> NEW SHOT — ‹NAME›. ‹camera position + depth›. ‹crop line per §3›.
> ‹lettering restated exactly, with a single tail to the speaker›. No other text.

**Three Wishes 10-11:**
- 11 pages, 64 takes. All 11 got a pick that beat the current page, and the owner kept all 11.
- 4 pages needed a second round with the §3 crop wording.
- p39 needed a third round, with the biggest character nearest the lens.

**The owner's own variant:** "Keep the exact characters… Move the camera right up to the same punch, keeping the original left-to-right screen direction."

**Rules for re-shoots:**
- **Restate the dialogue text.** The balloon is re-rendered, and double tails reappear on about half the takes.
- **Keep sound effects out of impact inserts.** Letter them in post, because generated SFX get clipped or misspelled.
- **Never edit a prompt that has already generated.** Harvest files takes by prompt text, so make a new key instead (p39f → p39g → p39h).

---

## 8. Spotter checks per take

1. **Shot:** hit, partial or miss against the spec.
2. **Legs or feet** visible when they were banned → CAM-12.
3. **Symmetric line-up** → CAM-03.
4. **The same layout as an attached ref** or the previous page → CAM-11.
5. **The biggest character reads smaller** → CAM-13.
6. **An offscreen character leaks in** (in inserts) → CAM-14.
7. **Lettering:** exact text, a single tail, sound effects off skin.
