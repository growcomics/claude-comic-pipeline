# Orientation bake-off judge brief (TC01 story panels)

Project root: `~/Documents/claude-comic-pipeline/projects/tc01-3d`. Read `qa/judge-rubric.md` first (the "Story panels"
hard gates apply to every take) and follow it exactly.

Each panel `<id>` was rendered in TWO orientations, 4 takes each:
- `_flow/page__<id>/*.jpg` = 16:9 landscape (prompt: `_tools/prompts.json["page__<id>"]`)
- `_flow/page__<id>__a<W>x<H>/*.jpg` = the alternate ratio closest to the original panel's shape
  (prompt: `_tools/prompts.json["page__<id>__a<W>x<H>"]`)
`plan/variants.json[<id>]` lists both folders. Attached refs: `_tools/jobs.json[<key>].files`.
Story intent: `source/panels/<id>-text.jpg` (the original 2D panel, with its dialogue).
If `pages-log.json.done[<id>]` exists, that panel was already banked from the 16:9 set; it competes like any other take.

For each panel:
1. View all 8 takes yourself (both folders) plus the original panel.
2. Hard gates first (rubric). A take that fails any hard gate cannot win.
3. Among passing takes, pick the single best IMAGE for this beat of the story, judging:
   - how well the frame shape serves the moment (a tall fall, a looming monster or a full-body hero pose may read
     better tall; an establishing vista, a two-shot or a confrontation may read better wide),
   - action and staging clarity, likeness, composition, lighting,
   - and room for 2–3 lines of subtitles in the bottom sixth without covering a face or the key action.
   Do NOT prefer an orientation just because it matches the original panel; prefer the best picture.
4. Write `qa/receipts/page_<id>.verdict.json`:
   `{job:"page:<id>", pass, judge:"sonnet-fresh-orient", winner, winner_file:"_flow/<folder>/<file>.jpg",
     winner_aspect, ranked:[{flow_id,file,aspect,pass,blocking_defects,notes}], tags, notes_main}`
   `winner_file` MUST include the folder. `pass` = the winner passes every hard gate. If no take passes, pass:false and
   tags name the failure.
Final report: one line per panel: winner_aspect, winner file, why that orientation won (≤12 words), or the failure tags.
