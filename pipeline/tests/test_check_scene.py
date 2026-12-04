#!/usr/bin/env python3
"""Regression test for render_scenes.check_scene using Ep06 scenes p006 and p021.

    python3 pipeline/tests/test_check_scene.py
The "prefix" geometry is what was first rendered (label overlapped the moving finger / the grid) and must be
flagged; the "fixed" geometry shipped and must be clean.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from render_scenes import check_scene, scene_hash  # noqa: E402

fx = json.loads((Path(__file__).parent / "fixtures" / "ep06_p006_p021.json").read_text())
for pid in ("p006", "p021"):
    seg, words = fx["segments"][pid], fx["words"][pid]
    bad = check_scene(pid, fx["prefix"][pid]["elements"], seg, words)
    good = check_scene(pid, fx["fixed"][pid]["elements"], seg, words)
    assert any("path crosses" in i for i in bad), f"{pid}: pre-fix overlap NOT detected: {bad}"
    assert not good, f"{pid}: fixed scene wrongly flagged: {good}"
    print(f"{pid}: pre-fix flagged ({len(bad)}), fixed clean")

# a plain non-moving label next to a line is fine, on top of it is flagged
seg = {"id": "t", "start": 0, "speech_start": 0, "speech": 3, "end": 4, "duration": 4}
line = {"type": "path", "points": [[200, 500], [1000, 500]], "width": 8}
assert not check_scene("t", [line, {"type": "text", "text": "hi", "x": 600, "y": 300, "size": 60}], seg, 1)
assert check_scene("t", [line, {"type": "label", "text": "hi", "x": 600, "y": 500, "size": 44}], seg, 1)
assert not check_scene("t", [line, {"type": "label", "text": "hi", "x": 600, "y": 500, "size": 44, "allow_overlap": True}], seg, 1)
# cache key changes with the scene, not otherwise
a = scene_hash([line], seg, 1, 2)
assert a == scene_hash([dict(line)], seg, 1, 2) and a != scene_hash([dict(line, width=9)], seg, 1, 2)
print("OK")
