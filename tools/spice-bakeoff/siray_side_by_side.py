#!/usr/bin/env python3
"""Run the beast self-host test's 4 SFW edits through Siray (Qwen Image 3 Edit spicy) for a side-by-side.

Key: read from $SIRAY_API_KEY or ~/.config/siray/key (never printed).
Outputs: ~/Downloads/beast/qwen-selfhost-test/siray/
"""
import base64, json, os, sys, time, urllib.request, urllib.error
from pathlib import Path

API = "https://api.siray.ai"
MODEL = "alibaba/qwen-image-3-edit-spicy"
DIR = Path.home() / "Downloads/beast/qwen-selfhost-test"
OUT = DIR / "siray"
JOBS = [
    ("out1_red_tank", "1k", "Change the character's top to a red tank top. Keep the face, pose, background and lighting identical."),
    ("out2_neon", "1k", "Relight the scene as night with pink and blue neon light from the left. Keep everything else identical."),
    ("out3_look_camera", "1k", "Make the character turn their head to look directly at the camera. Keep everything else identical."),
    ("out4_red_tank_2mp", "2k", "Change the character's top to a red tank top. Keep the face, pose, background and lighting identical."),
]


def key():
    k = os.environ.get("SIRAY_API_KEY", "").strip()
    p = Path.home() / ".config/siray/key"
    if not k and p.exists():
        k = p.read_text().strip()
    if not k:
        sys.exit("No Siray key: put it in ~/.config/siray/key or $SIRAY_API_KEY")
    return k


def call(path, k, body=None):
    req = urllib.request.Request(API + path, method="POST" if body else "GET",
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": "Bearer " + k, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {}


def main():
    k = key()
    OUT.mkdir(parents=True, exist_ok=True)
    st, pr = call("/v1/models/pricing/" + MODEL, k)
    if st == 200:
        (OUT / "pricing.json").write_text(json.dumps(pr.get("data", {}), indent=2))
        print("pricing saved:", (pr.get("data") or {}).get("output_price"))
    else:
        print("pricing lookup failed:", st)
    img = "data:image/png;base64," + base64.b64encode((DIR / "input_ref.png").read_bytes()).decode()
    tasks = {}
    for name, size, prompt in JOBS:
        st, r = call("/v1/images/generations/async", k,
                     {"model": MODEL, "prompt": prompt, "images": [img], "size": size, "aspect_ratio": "16:9", "n": 1})
        tid = (r.get("data") or {}).get("task_id")
        if not tid:
            print(name, "submit failed:", st, r.get("message") or r.get("error"))
            continue
        tasks[name] = (tid, time.time())
        print(name, "submitted", tid)
    timings = {}
    while tasks:
        time.sleep(5)
        for name, (tid, t0) in list(tasks.items()):
            st, r = call("/v1/images/generations/async/" + tid, k)
            d = r.get("data") or {}
            if d.get("status") == "SUCCESS":
                url = next(u for u in d.get("outputs", []) if isinstance(u, str))
                ext = ".png" if ".png" in url.lower() else ".jpg" if ".jp" in url.lower() else ".webp" if ".webp" in url.lower() else ".png"
                with urllib.request.urlopen(url, timeout=120) as resp:
                    (OUT / (name + ext)).write_bytes(resp.read())
                timings[name] = round(time.time() - t0, 1)
                print(name, "done in", timings[name], "s")
                del tasks[name]
            elif d.get("status") == "FAILURE" or st in (401, 403, 404):
                print(name, "failed:", d.get("fail_reason") or r.get("message") or st)
                del tasks[name]
            elif time.time() - t0 > 1200:
                print(name, "timed out")
                del tasks[name]
    (OUT / "timings.json").write_text(json.dumps(timings, indent=2))


if __name__ == "__main__":
    main()
