"""Attach-label → file path for page jobs (shared by enqueue.py and variant.py)."""
import json, re
def resolve(label):
    m = re.search(r"\(([^()]+\.(?:jpg|jpeg|png|webp))\)$", label)
    if m: return m[1]
    led = json.load(open("references/ref-ledger.json")); C, S = led["characters"], led.get("scene_ladders", {})
    kind, _, rest = label.partition(":")
    try:
        if kind == "turnaround": c, _, k = rest.partition(":"); return C[c][k]["disk"]
        if kind == "face": return C[rest]["face"]["disk"]
        if kind == "prop": return C[rest]["turnaround_prop"]["disk"]
        if kind == "scene": loc, _, rung = rest.partition(":"); return S[loc][rung]["disk"]
        if kind == "layout": return rest
        if kind == "prior": return json.load(open("pages-log.json"))["done"][rest]["disk"]
    except (KeyError, FileNotFoundError):
        pass
    return label
