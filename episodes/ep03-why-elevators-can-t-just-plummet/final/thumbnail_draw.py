"""Episode 3 thumbnail: shaft X-ray, big surprised stickman in the car, the saboteur's
scissors through every rope, orange spark at the cut, 3 words. Free local render."""
import sys
sys.path.insert(0, "/home/user/backend/pipeline")
from PIL import Image
import stickman as S

out = sys.argv[1]
cv = S.Canvas(ss=2)
D = lambda el: S.DRAW[el["type"]](cv, el, 1.0, 0.0)

# shaft walls + guide rails
for x in (210, 950):
    D({"type": "path", "points": [[x, 0], [x, 1080]], "width": 12})
for x in (260, 900):
    D({"type": "path", "points": [[x, 0], [x, 1080]], "color": "muted", "width": 6, "dash": 30})

# car
D({"type": "box", "xy": [300, 400, 860, 1040], "width": 14})
# ropes: upper stubs flick up and out, lower stubs sag - a clear gap where they were cut
xs = (470, 530, 590, 650)
for i, x in enumerate(xs):
    o = (i - 1.5) * 14
    D({"type": "path", "points": [[x, 0], [x + o * 0.5, 90], [x + o * 1.6, 125]], "width": 10})
    D({"type": "path", "points": [[x + o * 1.4, 280], [x + o * 0.4, 330], [x, 400]], "width": 10})

# big stickman inside, arms up, surprised
D({"type": "stickman", "x": 580, "y": 1030, "h": 570, "pose": "cheer", "mood": "surprised"})
for (x0, y0, x1, y1) in ((385, 560, 340, 535), (380, 625, 330, 625), (775, 560, 820, 535), (780, 625, 830, 625)):
    D({"type": "path", "points": [[x0, y0], [x1, y1]], "width": 9})

# the saboteur: scissors that just went through every rope; sleeve runs off the top-right edge
D({"type": "scissors", "x": 905, "y": 205, "size": 250, "angle": 168, "open": 16, "arm": 3.2})
# orange spark in the gap
D({"type": "spark", "x": 560, "y": 202, "r": 88, "pulse": False, "spin": 0})

# text: 3 words, stacked, clear of the bottom-right timestamp
cv.text("CUT", 1450, 470, 230, "ink")
cv.text("THEM", 1450, 690, 230, "ink")
cv.text("ALL", 1450, 905, 230, "accent")

img = cv.finish().resize((1280, 720), Image.LANCZOS)
img.save(out)
img.resize((160, 90), Image.LANCZOS).resize((640, 360), Image.NEAREST).save(out.replace(".png", "-160x90-preview.png"))
print("saved", out)
