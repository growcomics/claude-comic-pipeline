# Dialogue close-up judge brief (TC01)

Follow `plan/JUDGE-ORIENT.md` exactly (two orientations: `_flow/page__<id>/` = 16:9 and `_flow/page__<id>__a4x5/` = 4:5,
4 takes each) and the "Story panels" hard gates in `qa/judge-rubric.md`. These beats are NEW: there is no original
panel. Instead, the story intent is the beat's `shotlist.json` entry (its `dialogue` line and `action`) plus its parent
panel's banked render `renders/<parent>.jpg` (`parent` field), which shows the outfit, lighting and moment.

Extra hard gates for a dialogue close-up:
- C1 ONE PERSON: only the speaker is in frame (no second face, no partial figure, no extras).
- C2 IDENTITY: the face matches the speaker's face card (`_tools/jobs.json[<key>].files`, the `face`/turnaround refs)
  and the outfit/damage state matches the parent render.
- C3 TALKING: mouth visibly open mid-word or mid-shout (not closed, not a frozen grimace with no speech).
- C4 COVERAGE: always_clothed — chest and torso covered in whatever part of the body is visible.
- C5 NO TEXT: no letters, speech balloons or UI text in the image.
Then rank on: expression matching the spoken line (read it), eye-line toward the listener off frame, likeness,
lighting continuity with the parent, and room for the subtitle in the bottom sixth without covering the mouth.
Write `qa/receipts/page_<id>.verdict.json` in the JUDGE-ORIENT format (judge: "sonnet-fresh-closeup").
