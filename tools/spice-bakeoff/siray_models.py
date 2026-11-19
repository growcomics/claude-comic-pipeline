#!/usr/bin/env python3
"""Run every redo job through Siray's other spicy models (1 image each, ~1k), for the comparison page.

Output per job folder (~/Downloads/beast/spice/redo/<job>/): m-<slug>.<ext>; times + failures in models_log.json.
Key: ~/.config/siray/key (never printed).
"""
import base64, io, json, math, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path.home() / "Downloads/beast/spice/redo"
API = "https://api.siray.ai"
KEY = (Path.home() / ".config/siray/key").read_text().strip()
MODELS = [  # slug, id, kind
    ("q3pro", "alibaba/qwen-image-3-pro-edit-spicy", "ar"),
    ("sd55", "bytedance/seedream-5.5-i2i-spicy", "wh"),
    ("sd50pro", "bytedance/seedream-5.0-pro-i2i-spicy", "wh"),
    ("wanpro", "alibaba/wan-2.7-image-pro-i2i-spicy", "ar"),
    ("wan", "alibaba/wan-2.7-image-i2i-spicy", "ar"),
]
WH = ["1024x1024", "1152x864", "864x1152", "1424x800", "800x1424", "1248x832", "832x1248", "1568x672"]
ASPECTS = ["1:1", "1:2", "2:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "9:21", "21:9"]
ONLY = sys.argv[1:]  # optional model slugs


def near(ar, opts, f):
    return min(opts, key=lambda s: abs(math.log(ar) - math.log(f(s))))


def call(path, body=None):
    req = urllib.request.Request(API + path, method="POST" if body else "GET", data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try: return e.code, json.load(e)
        except Exception: return e.code, {}
    except Exception as e:
        return 0, {"message": str(e)}


def size_of(png):
    b = png.read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        import struct; return struct.unpack(">II", b[16:24])
    from subprocess import run
    o = run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(png)], capture_output=True, text=True).stdout.split()
    return int(o[o.index("pixelWidth:") + 1]), int(o[o.index("pixelHeight:") + 1])


def one(job, slug, mid, kind):
    d = R / job
    if list(d.glob("m-%s.*" % slug)):
        return job, slug, "exists", None
    inp = d / "input.png"
    w, h = size_of(inp); ar = w / h
    raw = inp.read_bytes()
    mime = "image/png" if raw[:4] == b"\x89PNG" else "image/jpeg"
    body = {"model": mid, "prompt": json.loads((d / "meta.json").read_text())["prompt"][:4000],
            "images": ["data:%s;base64,%s" % (mime, base64.b64encode(raw).decode())]}
    if kind == "wh":
        body["size"] = near(ar, WH, lambda s: int(s.split("x")[0]) / int(s.split("x")[1])); body["output_format"] = "png"
    else:
        body["size"] = "1k"; body["aspect_ratio"] = near(ar, ASPECTS, lambda a: int(a.split(":")[0]) / int(a.split(":")[1])); body["n"] = 1
    t0 = time.time()
    st, r = call("/v1/images/generations/async", body)
    tid = (r.get("data") or {}).get("task_id")
    if not tid:
        return job, slug, "submit failed: %s %s" % (st, r.get("message") or r.get("error")), None
    while time.time() - t0 < 1200:
        time.sleep(6)
        st, r = call("/v1/images/generations/async/" + tid)
        dd = r.get("data") or {}
        if dd.get("status") == "SUCCESS":
            url = next((u for u in dd.get("outputs") or [] if isinstance(u, str)), None)
            if not url: return job, slug, "no output", None
            ext = ".png" if ".png" in url.lower() else ".webp" if ".webp" in url.lower() else ".jpg"
            with urllib.request.urlopen(url, timeout=180) as resp:
                (d / ("m-%s%s" % (slug, ext))).write_bytes(resp.read())
            return job, slug, "ok", round(time.time() - t0, 1)
        if dd.get("status") == "FAILURE" or st in (401, 403, 404):
            return job, slug, "failed: %s" % (dd.get("fail_reason") or r.get("message") or st), None
    return job, slug, "timeout", None


jobs = sorted(p.name for p in R.glob("sp_*") if (p / "meta.json").exists())
logf = R / "models_log.json"
log = json.loads(logf.read_text()) if logf.exists() else {}
prev = lambda j, s: ((log.get(j) or {}).get(s) or {}).get("status", "")
tasks = [(j, s, m, k) for j in jobs for (s, m, k) in MODELS if (not ONLY or s in ONLY) and (not prev(j, s) or "balance" in prev(j, s))]
print(len(tasks), "tasks", flush=True)
with ThreadPoolExecutor(2) as ex:
    for job, slug, status, secs in ex.map(lambda a: one(*a), tasks):
        log.setdefault(job, {})[slug] = {"status": status, "secs": secs}
        logf.write_text(json.dumps(log, indent=1))
        print(job, slug, status, secs, flush=True)
print("DONE", flush=True)
