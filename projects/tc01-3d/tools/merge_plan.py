#!/usr/bin/env python3
"""Merge plan/batch-*.json into shotlist.json, pages-plan.json and qa/staging/<panel>.json (the files compose reads)."""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
rows = [r for f in sorted(glob.glob("plan/batch-*.json")) for r in json.load(open(f))]
rows.sort(key=lambda r: r["panel_id"])
pages = {}
for r in rows: pages.setdefault(r["panel_id"][:3], []).append(r["shot"])
json.dump({"_note": "TC01 3D shotlist, merged from plan/batch-*.json by tools/merge_plan.py",
           "pages": [{"page": k, "panels": v} for k, v in sorted(pages.items())]}, open("shotlist.json", "w"), indent=1)
json.dump({"pages": [r["plan"] for r in rows]}, open("pages-plan.json", "w"), indent=1)
os.makedirs("qa/staging", exist_ok=True)
for r in rows: json.dump(r["staging"], open(f"qa/staging/{r['panel_id']}.json", "w"), indent=1)
if not os.path.exists("pages-log.json"): json.dump({"done": {}, "pending": [r["panel_id"] for r in rows]}, open("pages-log.json", "w"), indent=1)
print(len(rows), "panels merged")
