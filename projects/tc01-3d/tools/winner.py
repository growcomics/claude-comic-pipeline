"""Orientation the judge picked for a beat, from qa/receipts/page_<id>.verdict.json + plan/variants.json.
fresh_only: ignore verdicts that predate a re-render (judge name must contain 'reground')."""
import json, os

def winner(bid, fresh_only=False):
    vf = f"qa/receipts/page_{bid}.verdict.json"
    if not os.path.exists(vf): return None
    v = json.load(open(vf))
    if fresh_only and "reground" not in v.get("judge", ""): return None
    key = v["winner_file"].split("/")[-2]
    info = json.load(open("plan/variants.json")).get(bid, {}).get(key)
    return info  # {"aspect", "camera_suffix" (None = base orientation), "prompt_sha"} or None
