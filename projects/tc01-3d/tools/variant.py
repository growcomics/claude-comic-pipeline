#!/usr/bin/env python3
"""Orientation bake-off for story panels. The 16:9 job is fleet key page__<id>; the alternate orientation is fleet key
page__<id>__a<W>x<H>. Both go through the real gates: the plan entry is temporarily switched to the alternate aspect
(camera line notes the frame, so the prompt differs and the fleet can tell the takes apart), composed + audited, then the
plan is restored and the base job recomposed. finalize() switches the plan to the WINNING orientation, recomposes and
re-audits, checks the prompt hash equals the one that was rendered, and only then banks.

  python3 tools/variant.py queue p02-03 p05-01 ...     # write alternate jobs into _tools/jobs.json + prompts.json
  python3 tools/variant.py finalize p02-03 ...         # after the judge wrote qa/receipts/page_<id>.verdict.json
"""
import hashlib, json, math, os, shutil, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
RATIOS = ["21:9", "16:9", "3:2", "4:3", "5:4", "1:1", "4:5", "3:4", "2:3", "9:16"]
SUFFIX = " — composed for a {a} frame"
VAR = "plan/variants.json"

def ratio(a): w, h = a.split(":"); return int(w) / int(h)
def alt_for(pid):
    if not os.path.exists(f"source/panels/{pid}-nolines.jpg"):  # dialogue close-up beats: no source panel
        e = next(x for x in json.load(open("pages-plan.json"))["pages"] if x["id"] == pid)
        return e.get("alt_aspect", "4:5")
    w, h = Image.open(f"source/panels/{pid}-nolines.jpg").size
    r = w / h
    return min((c for c in RATIOS if c != "16:9"), key=lambda c: abs(math.log(r) - math.log(ratio(c))))

def load(p, d): return json.load(open(p)) if os.path.exists(p) else d
def save(p, x): json.dump(x, open(p, "w"), indent=1)

def compose(pid):
    r = subprocess.run([sys.executable, "qa/compose.py", "--job", f"page:{pid}"], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"COMPOSE REFUSED {pid}\n{r.stdout}")
    out = r.stdout.rstrip("\n").split("\n")
    prompt = out[out.index("PROMPT (paste verbatim, single line):") + 1]
    rec_path = f"qa/receipts/page_{pid}.receipt.json"
    open(rec_path.replace(".receipt.json", ".prompt.txt"), "w").write(prompt)
    a = subprocess.run([sys.executable, "qa/audit_prompt.py", "--receipt", rec_path, "--prompt-file",
                        rec_path.replace(".receipt.json", ".prompt.txt")], capture_output=True, text=True)
    if a.returncode: raise SystemExit(f"AUDIT FAIL {pid}\n{a.stdout}")
    return prompt, json.load(open(rec_path))

def with_plan(pid, aspect, camera_suffix):
    plan = json.load(open("pages-plan.json"))
    e = next(x for x in plan["pages"] if x["id"] == pid)
    base = {"aspect": e["aspect"], "camera": e.get("camera", "")}
    e["aspect"] = aspect
    e["camera"] = base["camera"].split(" — ")[0] + camera_suffix
    save("pages-plan.json", plan)
    return base

def restore(pid, base):
    plan = json.load(open("pages-plan.json"))
    e = next(x for x in plan["pages"] if x["id"] == pid); e.update(base); save("pages-plan.json", plan)

def queue(pids):
    sys.path.insert(0, "tools"); from enqueue_resolve import resolve  # noqa
    J, P, V = load("_tools/jobs.json", {}), load("_tools/prompts.json", {}), load(VAR, {})
    for pid in pids:
        alt = alt_for(pid); key = f"page__{pid}__a{alt.replace(':', 'x')}"
        base = with_plan(pid, alt, SUFFIX.format(a=alt))
        try:
            prompt, rec = compose(pid)
        finally:
            restore(pid, base)
        compose(pid)  # base receipt back in place
        files = [resolve(f) for f in rec["attach"]]
        miss = [f for f in files if not os.path.exists(f)]
        if miss: print("SKIP", pid, "missing", miss); continue
        J[key] = {"files": files, "aspect": alt, "count": "x4", "job": f"page:{pid}"}; P[key] = prompt
        V.setdefault(pid, {})[key] = {"aspect": alt, "camera_suffix": SUFFIX.format(a=alt),
                                       "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()}
        base_key = f"page__{pid}"
        if base_key in P:
            V[pid][base_key] = {"aspect": base["aspect"], "camera_suffix": None,
                                "prompt_sha": hashlib.sha256(P[base_key].encode()).hexdigest()}
        print("QUEUED", key, alt)
    save("_tools/jobs.json", J); save("_tools/prompts.json", P); save(VAR, V)

def finalize(pids):
    V = load(VAR, {})
    for pid in pids:
        v = json.load(open(f"qa/receipts/page_{pid}.verdict.json"))
        if not v.get("pass"): print("SKIP", pid, "verdict FAIL"); continue
        wf = v["winner_file"]; key = wf.split("/")[-2]
        info = V.get(pid, {}).get(key)
        if not info: print("SKIP", pid, "unknown winner folder", key); continue
        if info["camera_suffix"]:
            with_plan(pid, info["aspect"], info["camera_suffix"])
        prompt, rec = compose(pid)
        if hashlib.sha256(prompt.encode()).hexdigest() != info["prompt_sha"]:
            print("SKIP", pid, "recomposed prompt differs from the rendered one — re-render needed"); continue
        stem = os.path.splitext(os.path.basename(wf))[0]
        man = {m["id"][:8]: m["id"] for m in load("_flow/manifest.json", [])}
        dst = f"renders/{pid}.jpg"; os.makedirs("renders", exist_ok=True); shutil.copy(wf, dst)
        r = subprocess.run([sys.executable, "qa/bank.py", "--job", f"page:{pid}", "--flow-id", man.get(stem, stem),
                            "--disk", dst], capture_output=True, text=True)
        print((r.stdout or r.stderr).strip(), "·", info["aspect"])

if __name__ == "__main__":
    {"queue": queue, "finalize": finalize}[sys.argv[1]](sys.argv[2:])
