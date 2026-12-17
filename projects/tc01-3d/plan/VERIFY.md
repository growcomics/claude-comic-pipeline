# Full-resolution winner verification (TC01 story panels)

Project root `~/Documents/claude-comic-pipeline/projects/tc01-3d`. Read `qa/judge-rubric.md` ("Story panels" hard gates).
For each panel id you are given:
1. Read `qa/receipts/page_<id>.verdict.json` → `winner_file`. Open that image DIRECTLY with Read (full resolution — never a
   contact sheet or a resize). Also open the attached turnaround/face refs listed in `_tools/jobs.json[<folder>].files`
   (folder = the directory part of winner_file under `_flow/`) and the original `source/panels/<id>-text.jpg`.
2. Check every hard gate carefully: legible text/HUD glyphs/logos; extra or missing limbs, fingers, heads; extra or missing
   cast; coverage (chest, hips AND buttocks always covered — any bare buttock or nipple = FAIL); identity vs face card;
   wardrobe/build vs the turnaround; 2D/ink look; mannequin/grid; key action readable.
3. If the winner passes: add `"verified_fullres": true` to the verdict JSON (change nothing else).
   If it fails: open the next-ranked takes (from `ranked`) one at a time at full resolution and promote the first that passes
   every gate (update `winner`, `winner_file`, `winner_aspect`, set `verified_fullres: true`, append a note to `notes_main`).
   If none pass: set `pass:false`, add failure tags.
Report one line per panel: `ok` / `promoted <file> (<reason>)` / `FAIL <tags>`.
