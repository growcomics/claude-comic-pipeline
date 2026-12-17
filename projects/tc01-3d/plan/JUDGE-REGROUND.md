# Re-grounded beats judge brief (TC01, 2026-12-16)

These beats were re-rendered because their old background was a 2D comic graphic (flat colour, void, halftone, starfield,
radial burst) or jumped to the wrong place (sky islands instead of the canyon). Follow `plan/JUDGE-ORIENT.md` exactly
(two orientation folders, 4 takes each; `plan/JUDGE-CLOSEUP.md` / `plan/JUDGE-SHOWCASE.md` gates also apply to close-up
and body-showcase beats) and `qa/judge-rubric.md` hard gates, PLUS:

- B1 REAL PLACE: the background is the beat's `location` (compare `references/locations/<loc>/*.jpg`): a real 3D
  environment, never a flat colour field, void, starfield, halftone, graphic burst or studio backdrop.
- B2 CONTINUITY: it continues from the attached prior panel (`continuity_refs` in shotlist.json → `renders/<id>.jpg`):
  same place, time of day and light direction. For close-ups/showcase beats the prior is their (newly banked) parent.
- B3 ANATOMY: every limb attached at the right joint (p18-02 was rejected for an arm growing out of the chest).
Write the verdict with `judge: "sonnet-fresh-reground"` (the plan only honours verdicts whose judge name contains
"reground"). Final report: one line per beat with winner_aspect, winner_file, ≤12-word reason, or failure tags.

## Survivor portrait cards (sheet:surv-*-face)
`_flow/sheet__surv-<x>-face/*.jpg`, 4 takes each. Spec: `references/turnaround-specs.json` (prompt + attach; the attached
leaderboard drawing `source/panels/p21-01-nolines.jpg` names which card). Pass = photoreal 3D (not 2D), head-and-shoulders,
matches that card's design (skin colour, hair, horns/fins/helmet), plain grey background, no text, chest covered,
exactly one person (exactly two for surv-twins). surv-tiefling must match `renders/p19-03.jpg`, surv-siren `renders/p19-04.jpg`.
Write `qa/receipts/sheet_surv-<x>-face.verdict.json` ({job:"sheet:surv-<x>-face", pass, judge, winner, winner_file:"_flow/sheet__surv-<x>-face/<file>.jpg", ranked, notes_main}).
