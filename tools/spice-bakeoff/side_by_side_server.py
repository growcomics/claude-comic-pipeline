#!/usr/bin/env python3
"""Local page (http://localhost:8770): enter the Siray key, run the 4 test edits, compare beast vs Siray.

The key is saved to ~/.config/siray/key (mode 600) and never echoed back or logged.
"""
import json, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIR = Path.home() / "Downloads/beast/qwen-selfhost-test"
KEYF = Path.home() / ".config/siray/key"
NAMES = ["out1_red_tank", "out2_neon", "out3_look_camera", "out4_red_tank_2mp"]
LABELS = ["Red tank top · 1k", "Neon relight · 1k", "Look at camera · 1k", "Red tank top · 2k"]
state = {"running": False, "log": []}


def find(folder, name):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = folder / (name + ext)
        if p.exists():
            return p
    return None


def run():
    state["running"], state["log"] = True, []
    p = subprocess.Popen([sys.executable, "-u", str(HERE / "siray_side_by_side.py")],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        state["log"].append(line.rstrip())
    p.wait()
    state["log"].append("finished (exit %d)" % p.returncode)
    state["running"] = False


SPICE = Path.home() / "Downloads/beast/spice"
beast = {"running": False, "log": [], "times": {}}


def sh(cmd, timeout=600):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def run_beast(prompt, mp, n, img_bytes):
    import base64, time, tempfile
    beast["running"], beast["log"] = True, []
    L = beast["log"].append
    try:
        SPICE.mkdir(parents=True, exist_ok=True)
        ts = time.strftime("%Y%m%d-%H%M%S")
        src = SPICE / ("in-%s.png" % ts)
        src.write_bytes(img_bytes if img_bytes else (DIR / "input_ref.png").read_bytes())
        pf = Path(tempfile.mkstemp(suffix=".txt")[1]); pf.write_text(prompt)
        t0 = time.time()
        L("waking beast (≈45 s if it was stopped)…")
        r = sh(["ssh", "beast", "cd ~/work/qwen-edit && (curl -s localhost:8188/system_stats >/dev/null || setsid bash start.sh </dev/null >/dev/null 2>&1); "
                "for i in $(seq 60); do curl -s localhost:8188/system_stats >/dev/null && echo UP && exit 0; sleep 2; done; echo DOWN"])
        if "UP" not in r.stdout:
            L("ComfyUI didn't come up: " + (r.stderr or r.stdout)[-300:]); return
        L("beast + ComfyUI ready in %.0f s; uploading image + prompt" % (time.time() - t0))
        sh(["scp", "-q", str(src), "beast:work/qwen-edit/ComfyUI/input/spice_in.png"])
        sh(["scp", "-q", str(pf), "beast:work/qwen-edit/spice_prompt.txt"]); pf.unlink()
        for i in range(n):
            seed = int(time.time()) % 100000 + i
            L("image %d/%d at %.0f MP (first one of a session also loads the model, ~2 min)…" % (i + 1, n, mp))
            r = sh(["ssh", "beast", "cd ~/work/qwen-edit && venv/bin/python spice.py spice_in.png spice_prompt.txt %s %d spice_%s_%d" % (mp, seed, ts, i)])
            try:
                j = json.loads(r.stdout.strip().splitlines()[-1])
            except Exception:
                L("failed: " + (r.stderr or r.stdout)[-300:]); continue
            out = SPICE / ("%s-%d.png" % (ts, i + 1))
            sh(["scp", "-q", "beast:work/qwen-edit/" + j["file"], str(out)])
            beast["times"][out.name] = j["secs"]
            L("image %d done in %s s → %s" % (i + 1, j["secs"], out))
        L("all done in %.0f s total. beast idle-stops itself after 15 min." % (time.time() - t0))
    except Exception as e:
        L("error: %s" % e)
    finally:
        beast["running"] = False


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Beast vs Siray</title><style>
:root{--bg:#f6f6f4;--card:#fff;--fg:#1d1d1b;--mut:#6b6b66;--line:#ddddd8;--acc:#c2410c}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#1f1f1d;--fg:#ecece8;--mut:#9a9a93;--line:#33332f;--acc:#fb923c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif}
main{max-width:1500px;margin:0 auto;padding:24px 16px}h1{font-size:22px;margin:0 0 4px}p{color:var(--mut);margin:0 0 16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin-bottom:16px}
form{display:flex;gap:8px;flex-wrap:wrap}input{flex:1;min-width:220px;padding:9px 11px;border:1px solid var(--line);border-radius:7px;background:var(--bg);color:var(--fg);font:inherit}
button{padding:9px 16px;border:0;border-radius:7px;background:var(--acc);color:#fff;font:inherit;font-weight:600;cursor:pointer}button:disabled{opacity:.5;cursor:default}
#msg{margin-top:8px;color:var(--mut);font-size:13px}pre{margin:8px 0 0;font-size:12px;color:var(--mut);white-space:pre-wrap;max-height:160px;overflow:auto}
.row h2{font-size:16px;margin:0 0 10px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
@media (max-width:800px){.grid{grid-template-columns:1fr}}
figure{margin:0}figure img{width:100%;border-radius:6px;border:1px solid var(--line);display:block;cursor:zoom-in}
figcaption{font-size:12px;color:var(--mut);margin-top:4px}.empty{aspect-ratio:16/9;border:1px dashed var(--line);border-radius:6px;display:grid;place-items:center;color:var(--mut);font-size:13px}
</style></head><body><main>
<p style="margin:0 0 12px"><a href="#redoh" style="color:var(--acc)">↓ Jump to your Siray jobs redone on beast</a></p>
<h1>🌶 Spice on beast</h1>
<p>Runs your prompt on the self-hosted Qwen-Image-Edit-2511 on beast, with no content filter. Each warm image takes about 26 s at 1 MP and 37 s at 2 MP; the first image of a session adds about 2½ min for start-up. Results save to ~/Downloads/beast/spice/.</p>
<div class="card"><form id="bf" style="flex-direction:column;align-items:stretch">
<textarea id="bp" rows="3" placeholder="Edit prompt, e.g. what to change and 'keep the face, pose and background identical'" style="padding:9px 11px;border:1px solid var(--line);border-radius:7px;background:var(--bg);color:var(--fg);font:inherit"></textarea>
<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
<label style="font-size:13px;color:var(--mut)">Image <input id="bi" type="file" accept="image/*" style="min-width:0"></label>
<span id="bn" style="font-size:12px;color:var(--mut)">(blank = the Catwoman test panel)</span>
<select id="bm" style="padding:8px;border-radius:7px;border:1px solid var(--line);background:var(--bg);color:var(--fg)"><option value="2">2 MP (better)</option><option value="1">1 MP (faster)</option></select>
<select id="bc" style="padding:8px;border-radius:7px;border:1px solid var(--line);background:var(--bg);color:var(--fg)"><option>1</option><option selected>2</option><option>3</option><option>4</option></select><span style="font-size:13px;color:var(--mut)">takes</span>
<button id="bgo">🌶 Spice it on beast</button></div></form><pre id="blog"></pre><div id="bres" class="grid" style="margin-top:10px"></div></div>
<h1 id="redoh" style="margin-top:28px">Your Siray jobs, redone on beast</h1>
<p>Same input image and prompt as each past 🌶 job. Siray used Qwen Image 3 Edit 🌶 at 1k; beast used self-hosted Qwen-Image-Edit-2511 at 2 MP. <span id="rstat"></span></p>
<div id="redo"></div>
<h1 style="margin-top:28px">Beast vs Siray: Qwen edit side by side</h1>
<p>Self-hosted Qwen-Image-Edit-2511 on beast compared with Siray's Qwen Image 3 Edit 🌶, using the same panel and prompts.</p>
<div class="card"><form id="f"><input id="k" type="password" autocomplete="off" placeholder="Siray API key (KEYSTATE)">
<button id="go">Save key &amp; run Siray (4 images)</button></form><div id="msg"></div><pre id="log"></pre></div>
<div id="rows"></div></main><script>
const $=id=>document.getElementById(id);
$('f').onsubmit=async e=>{e.preventDefault();const k=$('k').value.trim();$('go').disabled=true;
 const r=await fetch('/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:k})});const j=await r.json();
 $('k').value='';$('msg').textContent=j.msg;if(!j.ok)$('go').disabled=false;};
$('bf').onsubmit=async e=>{e.preventDefault();const p=$('bp').value.trim();if(!p){$('blog').textContent='Write a prompt first.';return;}
 $('bgo').disabled=true;let img='';const f=$('bi').files[0];
 if(f)img=await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(f);});
 const r=await (await fetch('/beast',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:p,mp:+$('bm').value,n:+$('bc').value,image:img})})).json();
 $('blog').textContent=r.msg;};
let lastRedo='';
const MODELS=[['q3pro','Siray · Qwen 3 Pro Edit 🌶 · $0.050'],['sd55','Siray · Seedream 5.5 🌶 · $0.028'],['sd50pro','Siray · Seedream 5.0 Pro 🌶 · $0.045'],['wanpro','Siray · Wan 2.7 Pro 🌶 · $0.075'],['wan','Siray · Wan 2.7 🌶 · $0.030']];
async function redo(){const s=await (await fetch('/redo')).json();$('rstat').textContent=s.status;
 const key=JSON.stringify(s.jobs);if(key===lastRedo){setTimeout(redo,15000);return;}lastRedo=key;
 const fig=(u,c)=>u?`<figure><a href="${u}" target="_blank"><img src="${u}" loading="lazy"></a><figcaption>${c}</figcaption></figure>`:`<figure><div class="empty">${c.startsWith('Beast')?'queued…':'missing'}</div><figcaption>${c}</figcaption></figure>`;
 $('redo').innerHTML=s.jobs.map(j=>`<div class="card row"><h2 style="font-weight:500">${j.prompt.replace(/</g,'&lt;')}</h2><div class="grid">
 ${fig(j.input,'Input'+(j.chained?' (an earlier Siray result)':' (Flow original)'))}${fig(j.siray[0],'Siray · Qwen 3 Edit 🌶 (your default) · $0.039'+(j.siray.length>1?' · '+j.siray.slice(1).map((u,i)=>`<a href="${u}" target="_blank">take ${i+2}</a>`).join(' '):''))}${fig(j.beast[0],'Beast · 2511 self-hosted · $0.005'+(j.bt?' · '+j.bt+' s':''))}${MODELS.map(([s,l])=>j.models[s]?fig(j.models[s],l):`<figure><div class="empty">${j.mstat[s]&&j.mstat[s]!=='ok'?j.mstat[s].replace(/</g,'&lt;').slice(0,90):'running…'}</div><figcaption>${l}</figcaption></figure>`).join('')}${j.lora.length?j.lora.map((u,i)=>fig(u,'Beast + LoRA'+(j.lora.length>1?' '+(i+1):''))).join(''):''}</div></div>`).join('');
 document.querySelectorAll('#redo .grid').forEach(g=>{const n=g.children.length;if(n>3&&innerWidth>800)g.style.gridTemplateColumns='repeat(4,1fr)';});
 setTimeout(redo,15000);}
redo();
async function poll(){const s=await (await fetch('/status')).json();$('log').textContent=s.log.join('\n');$('go').disabled=s.running;
 $('blog').textContent=s.beast.log.join('\n')||$('blog').textContent;$('bgo').disabled=s.beast.running;
 $('bres').innerHTML=s.beast.files.map(f=>`<figure><a href="/s/${f.name}" target="_blank"><img src="/s/${f.name}" loading="lazy"></a><figcaption>${f.name}${f.secs?' · '+f.secs+' s':''}</figcaption></figure>`).join('');
 if(s.beast.running){setTimeout(poll,2000);}
 $('rows').innerHTML=s.rows.map(r=>`<div class="card row"><h2>${r.label}</h2><div class="grid">
 ${[['input','Input panel'],['beast','Beast · self-hosted 2511'+(r.bt?' · '+r.bt:'')],['siray','Siray · Qwen Image 3 Edit 🌶'+(r.st?' · '+r.st+' s':'')]].map(([k,c])=>
 r[k]?`<figure><a href="${r[k]}" target="_blank"><img src="${r[k]}" loading="lazy"></a><figcaption>${c}</figcaption></figure>`:`<figure><div class="empty">${k==='siray'?(s.running?'running…':'not run yet'):'missing'}</div><figcaption>${c}</figcaption></figure>`).join('')}
 </div></div>`).join('');if(!s.beast.running)setTimeout(poll,s.running?2000:6000);}
poll();</script></body></html>"""

BEAST_T = {"out1_red_tank": "113.6 s cold", "out2_neon": "25.6 s", "out3_look_camera": "26.1 s", "out4_red_tank_2mp": "37.4 s"}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path == "/":
            return self.send(200, PAGE.replace("KEYSTATE", "saved, leave blank to reuse" if KEYF.exists() and KEYF.read_text().strip() else "paste it here"), "text/html; charset=utf-8")
        if self.path == "/status":
            t = {}
            try: t = json.loads((DIR / "siray/timings.json").read_text())
            except Exception: pass
            rows = []
            for n, l in zip(NAMES, LABELS):
                b, s = find(DIR, n), find(DIR / "siray", n)
                rows.append({"label": l, "input": "/f/input_ref.png", "beast": b and "/f/" + b.name, "bt": BEAST_T.get(n),
                             "siray": s and "/f/siray/" + s.name, "st": t.get(n)})
            files = sorted([p for p in SPICE.glob("*.png") if not p.name.startswith("in-")], key=lambda p: p.stat().st_mtime, reverse=True)[:24] if SPICE.exists() else []
            bs = {"running": beast["running"], "log": beast["log"][-30:], "files": [{"name": p.name, "secs": beast["times"].get(p.name)} for p in files]}
            return self.send(200, json.dumps({"running": state["running"], "log": state["log"][-40:], "rows": rows, "beast": bs}))
        if self.path == "/redo":
            R = SPICE / "redo"; out = []
            try: bt = json.loads((R / "beast_times.json").read_text())
            except Exception: bt = {}
            try: mlog = json.loads((R / "models_log.json").read_text())
            except Exception: mlog = {}
            log = (R / "run.log").read_text().strip().split("\n")[-1] if (R / "run.log").exists() else "not started"
            for d in sorted([p for p in R.glob("sp_*") if (p / "meta.json").exists()], key=lambda p: -json.loads((p / "meta.json").read_text())["at"]):
                m = json.loads((d / "meta.json").read_text()); rel = "/s/redo/" + d.name + "/"
                out.append({"prompt": m["prompt"], "chained": bool(m.get("fromJob")), "input": rel + "input.png" if (d / "input.png").exists() else None,
                            "siray": [rel + p.name for p in sorted(d.glob("siray-*"))], "beast": [rel + p.name for p in sorted(d.glob("beast-[0-9]*"))],
                            "lora": [rel + p.name for p in sorted(d.glob("beast-lora*"))],
                            "models": {s: next((rel + p.name for p in d.glob("m-%s.*" % s)), None) for s in ("q3pro", "sd55", "sd50pro", "wanpro", "wan")},
                            "mstat": {s: v.get("status") for s, v in (mlog.get(d.name) or {}).items()},
                            "bt": (bt.get(d.name) or [None])[0]})
            return self.send(200, json.dumps({"status": "Run status: " + log, "jobs": out}))
        if self.path.startswith("/s/"):
            p = (SPICE / self.path[3:].split("?")[0]).resolve()
            if SPICE.resolve() in p.parents and p.is_file():
                return self.send(200, p.read_bytes(), "image/png")
        if self.path.startswith("/f/"):
            p = (DIR / self.path[3:].split("?")[0]).resolve()
            if DIR.resolve() in p.parents and p.is_file():
                ct = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(p.suffix.lower(), "application/octet-stream")
                return self.send(200, p.read_bytes(), ct)
        self.send(404, "{}")

    def do_OPTIONS(self):
        self.send_response(204)
        for h, v in (("Access-Control-Allow-Origin", "https://flow.google.com"), ("Access-Control-Allow-Methods", "POST"),
                     ("Access-Control-Allow-Headers", "Content-Type"), ("Access-Control-Allow-Private-Network", "true")):
            self.send_header(h, v)
        self.end_headers()

    def do_POST(self):
        if self.path == "/upload":  # source originals pushed from the user's Flow tab
            import base64, re
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            name = re.sub(r"[^a-zA-Z0-9-]", "", d.get("name", ""))[:64]
            src = SPICE / "sources"; src.mkdir(parents=True, exist_ok=True)
            data = base64.b64decode(d.get("data", "").split(",", 1)[-1])
            (src / (name + ".png")).write_bytes(data)
            self.send_response(200); self.send_header("Access-Control-Allow-Origin", "https://flow.google.com")
            self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(json.dumps({"ok": True, "bytes": len(data)}).encode())
            return
        if self.path == "/beast":
            if beast["running"]:
                return self.send(200, json.dumps({"ok": True, "msg": "beast is already working…"}))
            import base64
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            img = d.get("image") or ""
            raw = base64.b64decode(img.split(",", 1)[1]) if img.startswith("data:") else None
            mp = 1.0 if float(d.get("mp") or 2) <= 1 else 2.0
            n = max(1, min(4, int(d.get("n") or 1)))
            threading.Thread(target=run_beast, args=(str(d.get("prompt", ""))[:4000], mp, n, raw), daemon=True).start()
            return self.send(200, json.dumps({"ok": True, "msg": "Sent to beast…"}))
        if self.path != "/run":
            return self.send(404, "{}")
        if state["running"]:
            return self.send(200, json.dumps({"ok": True, "msg": "Already running."}))
        k = (json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}").get("key") or "").strip()
        if k:
            KEYF.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            KEYF.write_text(k + "\n"); KEYF.chmod(0o600)
        elif not (KEYF.exists() and KEYF.read_text().strip()):
            return self.send(200, json.dumps({"ok": False, "msg": "Enter your key first."}))
        threading.Thread(target=run, daemon=True).start()
        self.send(200, json.dumps({"ok": True, "msg": "Key saved to ~/.config/siray/key. Running 4 Siray edits…" if k else "Using the saved key. Running…"}))


if __name__ == "__main__":
    import os
    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8770"))), H).serve_forever()
