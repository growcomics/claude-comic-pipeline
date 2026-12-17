#!/usr/bin/env python3
"""Gate chain → Flow Fleet bridge. For each job: qa/compose.py (Layer 0/1) → qa/audit_prompt.py (Layer 2) → write
the composed prompt + receipt attach list into _tools/prompts.json / _tools/jobs.json (the fleet's input).
The prompt is taken verbatim from compose's output; nothing here edits it.

  python3 tools/enqueue.py sheet:tess-face scene:lair:wide ...
Then: fleet go tc01-3d <keys>   (keys = job ids with ':' → '__')
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
os.makedirs("_tools", exist_ok=True)
J = json.load(open("_tools/jobs.json")) if os.path.exists("_tools/jobs.json") else {}
P = json.load(open("_tools/prompts.json")) if os.path.exists("_tools/prompts.json") else {}

LED = json.load(open("references/ref-ledger.json"))
def resolve(label):
    kind, _, rest = label.partition(":")
    C, S = LED["characters"], LED.get("scene_ladders", {})
    try:
        if kind == "turnaround":
            c, _, k = rest.partition(":"); return C[c][k]["disk"]
        if kind == "face": return C[rest]["face"]["disk"]
        if kind == "prop": return C[rest]["turnaround_prop"]["disk"]
        if kind == "scene":
            loc, _, rung = rest.partition(":"); return S[loc][rung]["disk"]
        if kind == "layout": return rest
        if kind == "prior":
            return json.load(open("pages-log.json"))["done"][rest]["disk"]
    except (KeyError, FileNotFoundError):
        return label
    return label

ok, bad = [], []
for job in sys.argv[1:]:
    r = subprocess.run([sys.executable, "qa/compose.py", "--job", job], capture_output=True, text=True)
    if r.returncode != 0:
        bad.append((job, r.stdout.strip() or r.stderr.strip())); continue
    out = r.stdout.rstrip("\n").split("\n")
    prompt = out[out.index("PROMPT (paste verbatim, single line):") + 1]
    receipt = out[0].split("receipt=")[1].strip()
    rec = json.load(open(receipt))
    pf = receipt.replace(".receipt.json", ".prompt.txt")
    open(pf, "w").write(prompt)
    a = subprocess.run([sys.executable, "qa/audit_prompt.py", "--receipt", receipt, "--prompt-file", pf],
                       capture_output=True, text=True)
    if a.returncode != 0:
        bad.append((job, a.stdout.strip())); continue
    # compose labels chained refs, e.g. "PARENT PLATE loc:wide (references/…/wide.jpg)": take the path in parens.
    # Page jobs use ledger labels (turnaround:tess:turnaround_t1, scene:lair:medium, prop:hud, layout:<path>, ...).
    paths = [resolve((re.search(r"\(([^()]+\.(?:jpg|jpeg|png|webp))\)$", f) or [None, f])[1]) for f in rec["attach"]]
    files = [f for f in paths if os.path.exists(f)]
    if len(files) != len(paths):
        bad.append((job, f"attach entries not on disk: {[f for f in paths if f not in files]}")); continue
    key = job.replace(":", "__")
    J[key] = {"files": files, "aspect": rec["aspect"], "count": "x4", "job": job}
    P[key] = prompt
    ok.append((key, out[0], a.stdout.strip().splitlines()[-1]))

json.dump(J, open("_tools/jobs.json", "w"), indent=1)
json.dump(P, open("_tools/prompts.json", "w"), indent=1)
for k, c, a in ok: print(f"QUEUED {k}\n   {c}\n   {a}")
for j, e in bad: print(f"REFUSED {j}\n   " + e.replace("\n", "\n   "))
