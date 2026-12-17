#!/usr/bin/env python3
"""Bank every judged job whose verdict passes: copy the winner take to its canonical path, then run qa/bank.py
(which re-verifies receipt + audit + verdict). Already-banked jobs are skipped.
  python3 tools/bank_winners.py [job ...]     (no args = every *.verdict.json)
"""
import glob, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
specs = json.load(open("references/turnaround-specs.json"))
save = {s["id"]: s["save"] for s in specs["sheets"]}
man = json.load(open("_flow/manifest.json"))
full = {m["id"][:8]: m["id"] for m in man}

def ledger_key(sid):
    if sid.endswith("-face"): return sid[:-5] + ".face"
    if sid.endswith("-sheet"): return sid[:-6] + ".turnaround"
    if sid.endswith("-prop"): return sid[:-5] + ".turnaround_prop"
    cid, _, state = sid.partition("-")
    return f"{cid}.turnaround_{state.replace('-', '_')}"

jobs = sys.argv[1:] or [json.load(open(v))["job"] for v in sorted(glob.glob("qa/receipts/*.verdict.json"))]
led = json.dumps(json.load(open("references/ref-ledger.json")))
for job in jobs:
    v = json.load(open(f"qa/receipts/{job.replace(':', '_')}.verdict.json"))
    if not v.get("pass"):
        print(f"SKIP {job}: verdict FAIL {v.get('tags')}"); continue
    kind, _, ident = job.partition(":")
    key = job.replace(":", "__")
    stem = os.path.splitext(v["winner_file"].split("/")[-1])[0]
    src = f"_flow/{key}/{stem}.jpg"
    if kind == "page":
        dst, extra = f"renders/{ident}.jpg", []
    elif kind == "scene":
        loc, _, rung = ident.partition(":")
        dst, extra = f"references/locations/{loc}/{rung}.jpg", []
    else:
        dst, extra = save[ident], ["--ledger-key", ledger_key(ident)]
    log = open("pages-log.json").read() if os.path.exists("pages-log.json") else ""
    if f'"{dst}"' in led or f'"{dst}"' in log:
        print(f"ALREADY {job}"); continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(src, dst)
    r = subprocess.run([sys.executable, "qa/bank.py", "--job", job, "--flow-id", full.get(stem, stem), "--disk", dst]
                       + extra, capture_output=True, text=True)
    print((r.stdout or r.stderr).strip())
