#!/usr/bin/env python3
"""Ep8 drawing additions: new poses/props/elements draw without error, old scenes render byte-identical to a hash
taken BEFORE the change, and the layout check knows the new boxes.   python3 pipeline/tests/test_ep8_elements.py"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stickman  # noqa: E402,F401  (import before stickman_rich)
import stickman_rich as R  # noqa: E402
import render_scenes as RS  # noqa: E402
from _baseline_els import OLD_ELS  # noqa: E402

# 1. backward compatibility: old element types render exactly as before the Ep8 changes
st = [(e, 0.6 if i % 3 else 1.0) for i, e in enumerate(OLD_ELS)]
h = hashlib.sha256(RS.draw_frame(st, 1.3, 1).tobytes()).hexdigest()
assert h == "64432f5f696ed9cf216dbd5160100425c4b6f81da7c252effd20c000e0a36ad7", f"old render changed: {h}"

# 2. every new pose / prop kind / element draws, at several draw-in progress values
els = [{"type": "stickman", "x": 300, "y": 800, "h": 380, "pose": p, "props": ["cap", "hoodie", "mask", "apron", "hair"],
        "big_eyes": True, "mood": m, "shadow": True, "head_fill": "#F1E6CF", "shiver": True}
       for p, m in (("reach", "smile"), ("tap", "smile"), ("surprised", None), ("smug", None), ("shrug", "meh"))]
for kind in R.PROPS:
    extra = {"text": "x", "xy": [100, 100, 300, 160]} if kind in ("bubble", "tag", "stamp") else {}
    els.append({"type": "prop", "kind": kind, "x": 900, "y": 500, **extra})
els += [{"type": "scene_bg", "preset": p} for p in R.SCENES]
els += [{"type": "title_card", "text": "A B\nC", "highlight": "C", "x": 900, "y": 300},
        {"type": "caption_word", "text": "Zap.", "x": 900, "y": 300}, {"type": "smoke", "x": 900, "y": 500},
        {"type": "orbit", "points": [[100, 100], [300, 100], [300, 300]], "fig": True},
        {"type": "bar", "xy": [10, 10, 60, 200], "f0": 0, "f1": 1}]
for p in (0.05, 0.5, 1.0):
    for e in els:
        RS.draw_frame([(e, p)], 1.0, 1)

# 3. layout check: boxes exist, title card in the subtitle zone and overlaps are flagged
seg = {"id": "t", "start": 0, "speech_start": 0, "speech": 3, "end": 4, "duration": 4}
for e in els:
    if e["type"] in ("title_card", "caption_word", "smoke", "prop", "bar", "orbit"):
        assert RS._bbox(e) is not None, e
assert RS._bbox({"type": "scene_bg", "preset": "shop"}) is None
tc = {"type": "title_card", "text": "HELLO WORLD", "highlight": "WORLD", "x": 960, "y": 930}
assert any("subtitle" in i for i in RS.check_scene("t", [tc], seg, 1))
cap = {"type": "caption_word", "text": "Beep.", "x": 400, "y": 300}
lab = {"type": "label", "text": "hello", "x": 400, "y": 300, "size": 44}
assert any("overlap" in i for i in RS.check_scene("t", [cap, lab], seg, 1))
tag = {"type": "prop", "kind": "tag", "xy": [200, 300, 400, 360], "text": "a"}
assert any("overlap" in i for i in RS.check_scene("t", [tag, lab], seg, 1))
assert not RS.check_scene("t", [dict(tag, xy=[1200, 300, 1400, 360]), lab], seg, 1)
# the hand helper agrees with the drawn arm (reach: right hand out, in front of the body)
hx, hy = R.hand_xy({"x": 500, "y": 800, "h": 360, "pose": "reach"})
assert hx > 600 and 500 < hy < 620, (hx, hy)
print("OK")
