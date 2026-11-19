#!/usr/bin/env python3
"""Redo every past Siray Spice job on beast: same input image, same prompt, self-hosted Qwen-Image-Edit-2511.

Layout (~/Downloads/beast/spice/redo/<job id>/): input.png, siray-N.<ext>, beast-N.png, meta.json
usage: python3 redo_on_beast.py [MP] [TAKES]   (defaults 2 MP, 1 take)
"""
import json, subprocess, sys, time, urllib.request
from pathlib import Path

SP = Path.home() / "Downloads/beast/spice"
R = SP / "redo"
MP = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
TAKES = int(sys.argv[2]) if len(sys.argv) > 2 else 1


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def get(url, dest):
    if dest.exists():
        return True
    try:
        with urllib.request.urlopen(url, timeout=120) as r:
            dest.write_bytes(r.read())
        return True
    except Exception as e:
        log("download failed", dest.name, e)
        return False


jobs = [j for j in json.load(open(R / "jobs.json")) if j["status"] == "SUCCESS"]
chain = json.load(open(R / "chain_inputs.json"))
stage = R / "_stage"; stage.mkdir(exist_ok=True)
todo = []
for j in reversed(jobs):  # oldest first
    d = R / j["id"]; d.mkdir(exist_ok=True)
    inp = d / "input.png"
    if j["src"].get("fromJob"):
        ok = get(chain.get(j["id"], ""), inp)
    else:
        s = SP / "sources" / (j["src"]["id"] + ".png")
        ok = s.exists() and (inp.exists() or inp.write_bytes(s.read_bytes()) or True)
    if not ok:
        log("skip (no input)", j["id"]); continue
    for i, u in enumerate(j.get("outputs") or []):
        ext = ".png" if ".png" in u.lower() else ".webp" if ".webp" in u.lower() else ".jpg"
        get(u, d / ("siray-%d%s" % (i + 1, ext)))
    (d / "meta.json").write_text(json.dumps({"id": j["id"], "prompt": j["prompt"], "fromJob": j["src"].get("fromJob"), "at": j["at"]}, indent=1))
    (stage / (j["id"] + ".png")).write_bytes(inp.read_bytes())
    (stage / (j["id"] + ".txt")).write_text(j["prompt"])
    todo.append(j["id"])
log(len(todo), "jobs staged; uploading to beast")

BEAST_LOOP = r"""
set -e
cd ~/work/qwen-edit
(curl -s localhost:8188/system_stats >/dev/null || setsid bash start.sh </dev/null >/dev/null 2>&1)
for i in $(seq 90); do curl -s localhost:8188/system_stats >/dev/null && break; sleep 2; done
cp redo_in/*.png ComfyUI/input/
mkdir -p redo_out
for f in redo_in/*.txt; do id=$(basename $f .txt)
  for t in $(seq %(takes)d); do
    out=$(venv/bin/python spice.py $id.png $f %(mp)s $((RANDOM+t)) redo_${id}_$t | tail -1)
    file=$(echo "$out" | python3 -c 'import sys,json;print(json.load(sys.stdin)["file"])')
    secs=$(echo "$out" | python3 -c 'import sys,json;print(json.load(sys.stdin)["secs"])')
    cp "$file" redo_out/${id}-beast-$t.png; echo "$id $t $secs" | tee -a redo_out/times.txt
  done
done
echo LOOP_DONE
"""
t0 = time.time()
subprocess.run(["ssh", "beast", "rm -rf ~/work/qwen-edit/redo_in ~/work/qwen-edit/redo_out; mkdir -p ~/work/qwen-edit/redo_in"], check=True)
subprocess.run(["scp", "-q"] + [str(p) for p in stage.iterdir()] + ["beast:work/qwen-edit/redo_in/"], check=True)
log("uploaded; running %d jobs x %d take(s) at %.0f MP" % (len(todo), TAKES, MP))
p = subprocess.Popen(["ssh", "beast", "bash -s"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
p.stdin.write(BEAST_LOOP % {"takes": TAKES, "mp": MP}); p.stdin.close()
for line in p.stdout:
    log("beast:", line.rstrip())
p.wait()
subprocess.run(["scp", "-q", "-r", "beast:work/qwen-edit/redo_out", str(R / "_out")])
times = {}
for line in (R / "_out/times.txt").read_text().split("\n") if (R / "_out/times.txt").exists() else []:
    if line.strip():
        i, t, s = line.split(); times.setdefault(i, []).append(float(s))
for f in (R / "_out").glob("*-beast-*.png"):
    jid, n = f.stem.split("-beast-")
    f.replace(R / jid / ("beast-%s.png" % n))
(R / "beast_times.json").write_text(json.dumps(times, indent=1))
log("done in %.0f s; results in %s" % (time.time() - t0, R))
