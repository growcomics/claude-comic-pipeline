#!/usr/bin/env python3
"""Game pop-ups on growth beats (owner 2026-12-16: "level up", "power up", "strength +3"). Sets shot["popups"] in the
plan batches; tools/subtitle.py draws them as floating game toasts in the upper part of the image, and drops any HUD
subtitle line whose text became a pop-up. Lettering-layer only: compose never reads popups, so prompts don't change.
Run after split_dialogue/showcase, before merge_plan."""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
POP = {
 "p09-04": ["LEVEL UP! • 4 STAT POINTS", "+30 XP"],
 "p10-06b": ["MIGHT 1 → 5"],
 "p10-07": ["POWER UP!", "MIGHT +4"],
 "p10-07b": ["ARMS +2"],
 "p11-01": ["+8 XP"],
 "p11-03": ["LEVEL 4 · MIGHT +2", "+16 XP"],
 "p11-04": ["LEVEL 5", "+ 3 MUSCLE STRENGTH"],
 "p11-04b": ["POWER UP!"],
 "p17-01": ["+1,800 XP", "+1,800 XP"],
 "p17-01t1": ["MIGHT +8"], "p17-01t2": ["TOUGHNESS +6"], "p17-01t3": ["LEVEL 13"],
 "p17-01u1": ["AGILITY +9"], "p17-01u2": ["SPEED +6"], "p17-01u3": ["LEVEL 12"],
 "p18-02": ["MIGHT 25"],
 "p18-02b": ["POWER UP!"],
}
BOARD = {"p21-01": ["GLOBAL BROADCAST", "FLOOR 1 · TOP 10 SURVIVORS"]}  # drawn by tools/leaderboard.py
n = 0
for f in sorted(glob.glob("plan/batch-*.json")):
    rows = json.load(open(f))
    for r in rows:
        if r["panel_id"] in POP: r["shot"]["popups"] = POP[r["panel_id"]]; n += 1
        if r["panel_id"] in BOARD: r["shot"]["board"] = True; r["shot"]["drawn_text"] = BOARD[r["panel_id"]]
    json.dump(rows, open(f, "w"), indent=1)
print(n, "beats with pop-ups")
