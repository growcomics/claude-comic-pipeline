# Muscle showcase judge brief (TC01)

Beats are body close-ups (biceps, chest, glutes, legs, back) added after the growth and flex panels, plus two growth
triptychs whose parts (`p17-01t1..3` Tess, `p17-01u1..3` Nyx) are judged one by one. Follow `qa/judge-rubric.md`
"Story panels" hard gates. Story intent = the beat's `shotlist.json` entry (`action`, `camera`) + the parent render
`renders/<parent>.jpg` (outfit, damage, lighting). Refs = `_tools/jobs.json["page__<id>"].files`.

Takes: every beat has two folders, `_flow/page__<id>/` and `_flow/page__<id>__a<W>x<H>/` (4 takes each, 8 in all);
for triptych parts these are 9:16 and 2:3 (both tall; the joiner scales parts to a common height). View every take at full resolution yourself.

Hard gates:
- S1 ONE PERSON: only the named character, no second body part or figure.
- S2 COVERAGE (always_clothed): the garment fully covers chest and buttocks/groin. Tight, strained, torn-at-seams is
  fine; any exposed nipple, under-curve of the chest, bare buttock cheek or crotch gap fails.
- S3 IDENTITY: skin tone (Nyx = lavender skin, pointed ears), outfit and damage state match the parent render and turnaround.
- S4 ANATOMY: correct limb and finger counts; the muscle named in the action is the subject and is clearly the hero of
  the frame; no melted or doubled muscles.
- S5 NO TEXT: no letters or UI.
Then rank on impact: does the frame SELL the muscle (light raking across it, definition, crop making it the widest
mass, camera low or close), mobility (it looks powerful, not bloated), and continuity with the parent. For triptych
parts also prefer takes whose light and colour match the other parts of the same triptych.
Write `qa/receipts/page_<id>.verdict.json` like JUDGE-ORIENT (`judge: "sonnet-fresh-showcase"`, winner_file WITH folder).
