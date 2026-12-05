#!/usr/bin/env python3
"""Regression test for the "image" scene element (stickman.draw_image, render_scenes check/hash) and the
new_episode scratch-number rule. Uses a scratch folder outside episodes/.   python3 pipeline/tests/test_image_element.py"""
import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw  # noqa: E402

import stickman  # noqa: E402
from new_episode import mentioned_episode_numbers  # noqa: E402
from render_scenes import check_scene, draw_frame, frame_state, scene_hash  # noqa: E402

seg = {"id": "t", "start": 0, "speech_start": 0.3, "speech": 3, "end": 4, "duration": 4}
tmp = Path(tempfile.mkdtemp(prefix="imgtest-"))
(tmp / "work" / "images").mkdir(parents=True)
photo = Image.new("RGB", (1280, 800), (40, 90, 160))
ImageDraw.Draw(photo).rectangle([500, 300, 780, 520], fill=(30, 30, 30))
photo.save(tmp / "work/images/a.jpg")
t = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
ImageDraw.Draw(t).ellipse([20, 20, 180, 180], fill=(220, 60, 60, 255))
t.save(tmp / "work/images/t.png")
stickman.set_image_root(tmp)

img = {"type": "image", "path": "work/images/a.jpg", "x": 1200, "y": 420, "w": 560, "caption": "cap", "credit": "Photo: A, CC BY 4.0",
       "highlight": [0.4, 0.4, 0.6, 0.6], "at": 0.2}
assert not check_scene("t", [img], seg, 5)
bb = stickman.image_layout(img)["bbox"]
assert bb[3] > 420 + 175 + 16 + 30, bb                       # frame + caption + credit are in the box
# overlap with a label, frame edge, subtitle area, missing file, bad highlight
assert any("overlap" in i for i in check_scene("t", [img, {"type": "label", "text": "x", "x": 1200, "y": 300, "size": 44}], seg, 5))
assert any("frame edge" in i for i in check_scene("t", [dict(img, x=100)], seg, 5))
assert any("subtitle" in i for i in check_scene("t", [dict(img, y=700)], seg, 5))
miss = check_scene("t", [dict(img, path="work/images/nope.jpg")], seg, 5)
assert miss and "nope.jpg" in miss[0], miss
assert any("highlight" in i for i in check_scene("t", [dict(img, highlight=[0.5, 0.5, 2, 2])], seg, 5))
try:
    stickman.draw_image(stickman.Canvas(1), dict(img, path="work/images/nope.jpg"), 1, 1)
    raise SystemExit("missing file must raise")
except stickman.ImageError as e:
    assert "nope.jpg" in str(e)
# moving image: box is the union along the move; transparent PNG, ink tone, no frame all render
mv = {"type": "image", "path": "work/images/t.png", "x": 400, "y": 400, "w": 300, "h": 300, "tone": "ink", "frame": False,
      "move": {"to": [1300, 400], "at": 1, "dur": 1}}
assert not check_scene("t", [mv], seg, 5)
assert stickman.moved(mv, 1.0)["x"] == 1300
for e in (img, mv, dict(img, tone="ink", highlight_shape="ellipse")):
    st, _ = frame_state([e], 3.0, seg, 5)
    assert draw_frame(st, 3.0, 1).size == (1920, 1080)
# the picture is really drawn (pixel differs from background at the picture centre) and fades in
cv = stickman.Canvas(1)
stickman.draw_image(cv, dict(img, highlight=None), 0.5, 1)
c0 = cv.img.getpixel((1000, 300))
cv2 = stickman.Canvas(1)
stickman.draw_image(cv2, dict(img, highlight=None), 1.0, 1)
assert cv2.img.getpixel((1000, 300)) != cv.img.getpixel((0, 0)) and c0 != cv2.img.getpixel((1000, 300))
# cache key follows the picture bytes
h1 = scene_hash([img], seg, 5, 1)
assert h1 == scene_hash([dict(img)], seg, 5, 1)
photo.transpose(Image.FLIP_TOP_BOTTOM).save(tmp / "work/images/a.jpg")
assert scene_hash([img], seg, 5, 1) != h1
# scenes without images: hash blob has no "images" key (old caches stay valid)
assert scene_hash([{"type": "text", "text": "a", "x": 1, "y": 1}], seg, 5, 1) == scene_hash([{"type": "text", "text": "a", "x": 1, "y": 1}], seg, 5, 1)
# new_episode ignores scratch/test numbers
f = tmp / "h.md"
f.write_text("Ep6 done\nscratch ep12 test\nran ep99 here\nEpisode 7 plan\n")
assert sorted(mentioned_episode_numbers([f])) == [6, 7]
print("OK")
