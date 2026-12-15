"""Ep 12 scene generator: writes scenes.json + the reusable big-counter template + poinsettia-pot.png drawing
(+ the two NASA map crops in work/assets/).

Run from the repo root:  python3 episodes/ep12-*/make_scenes.py
Kept in the episode root (not work/) so it is committed and survives cleanup (it re-creates work/assets/).

Times (`at`) are seconds after each paragraph's speech starts, from faster-whisper word timings of the FINAL
voice (words.json in this folder, approved preview 46.1 s, pauses 0.7 s / final 1.5 s). The ONE orange thing we
follow = the poinsettia leaf (bracts of the pot, the single leaf that travels, the tally leaves, the "0" of
"0 DEATHS" and "LEAVES" in the payoff caption); the end card SUBSCRIBE button is the channel's standard orange
button. Layout: vertical 1080x1920; feet at y 1370, every caption / plant / pin / label above ~y 1380 (bottom
350 px = Shorts UI + subtitle band). Map labels follow 02-factcheck.md: HAWAII pin (no island), NO Mexico pin.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ["YT_VIDEO_SIZE"] = "1080x1920"
EP = Path(__file__).resolve().parent
ROOT = EP.parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from PIL import Image, ImageDraw  # noqa: E402
import stickman as sm  # noqa: E402

REL = EP.relative_to(ROOT)
LIB = Path("channel/library")
SNOW_UK = str(LIB / "photos/britain_snow_modis.jpg")
WORLD = ROOT / LIB / "photos/nasa_blue_marble_world_day.jpg"     # 1920x960 equirectangular, lon -180..180
ASSETS = EP / "work/assets"
PACIFIC = str(REL / "work/assets/pacific_crop.jpg")
USA = str(REL / "work/assets/usa_crop.jpg")
POT_PNG = LIB / "drawings/poinsettia-pot.png"

INK, WHITE, ORANGE, NAVY = "ink", "#FFFFFF", "accent", "#0B1426"
GREEN, GREEN_D = "#2E7D4F", "#1F5C39"
POT, POT_RIM = "#E9E1CF", "#D3C6A8"
VEIN = "#C9580C"
RED = "#D63B2F"
PARENT = dict(shirt="#2E86DE", pants="#3D405B", scarf="#E74C3C", hat="beanie", hat_color="#C0392B")  # winter "you"
KID = dict(shirt="#8E44AD", pants="#3D405B", hat="beanie", hat_color="#F4D03F")
FEET = 1370
CREDIT = "Image: NASA"


def R(v):
    return round(v, 1)


def ell(cx, cy, rx, ry, rot=0.0, n=40):
    return [[R(a), R(b)] for a, b in sm.ellipse_pts(cx, cy, rx, ry, n, rot=rot)[:-1]]


def full(fill, opacity, at=-0.05, dur=0.01, **kw):
    return dict(type="poly", points=[[0, 0], [1080, 0], [1080, 1920], [0, 1920]], fill=fill, fill_opacity=opacity,
                at=at, dur=dur, **kw)


def bg(path, at=-0.05, tint=0.3, kb=None, color=NAVY, **kw):
    d = dict(type="image", path=path, fit="cover", tint={"color": color, "amount": tint}, credit=CREDIT,
             credit_pos="tr", at=at, dur=0.01)
    d["kenburns"] = kb or {"zoom": [1.05, 1.12], "focus": [[0.55, 0.45], [0.55, 0.42]]}
    d.update(kw)
    return d


def caption(text, y, at, size=110, color=WHITE, **kw):
    return dict(type="text", text=text, x=kw.pop("x", 540), y=y, size=size, color=color, font="sans", stroke=INK,
                stroke_width=kw.pop("stroke_width", max(5, round(size * 0.08))), at=at, dur=kw.pop("dur", 0.35), **kw)


def two_tone(words, y, at, size=140, gap=0):
    """One caption line made of (text, colour, at) pieces, centred as a whole."""
    ws = []
    for txt, _, _ in words:
        b = sm.text_bbox(txt, 0, 0, size, "sans")
        ws.append(b[2] - b[0])
    sp = sm.text_bbox("A A", 0, 0, size, "sans")
    space = (sp[2] - sp[0]) - 2 * (sm.text_bbox("A", 0, 0, size, "sans")[2] - sm.text_bbox("A", 0, 0, size, "sans")[0])
    space += size * 0.12 + gap
    total = sum(ws) + space * (len(ws) - 1)
    x = 540 - total / 2
    els = []
    for (txt, col, t), w in zip(words, ws):
        els.append(caption(txt, y, t, size=size, color=col, x=R(x + w / 2)))
        x += w + space
    return els


def with_move(els, move):
    return [dict(e, move=move) if "move" not in e else e for e in els]


def x_stamp(cx, cy, s, at, **kw):
    w = s * 0.07
    els = []
    for sgn in (1, -1):
        a = (cx - s / 2, cy - sgn * s / 2)
        b = (cx + s / 2, cy + sgn * s / 2)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / L * w, (b[0] - a[0]) / L * w
        els.append(dict(type="poly", points=[[R(a[0] + nx), R(a[1] + ny)], [R(b[0] + nx), R(b[1] + ny)],
                                             [R(b[0] - nx), R(b[1] - ny)], [R(a[0] - nx), R(a[1] - ny)]],
                        fill=WHITE, color=INK, width=7, at=at, dur=0.12, **kw))
    return els


# ---------- the poinsettia: pointed leaves round a centre, in a cream pot. x, y = bottom centre of the pot
def leaf_pts(bx, by, ang, L, W, n=12):
    """Pointed leaf from its base (bx, by) towards angle `ang` (deg, 0 = right, 90 = up). First point = the base
    (so `move`/`rotate` act on the stem end)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), -math.sin(a)
    nx, ny = -dy, dx
    side1, side2 = [], []
    for i in range(1, n):
        u = i / n
        w = W / 2 * math.sin(math.pi * u) ** 0.85 * (1.15 - 0.35 * u)
        px, py = bx + dx * L * u, by + dy * L * u
        side1.append([R(px + nx * w), R(py + ny * w)])
        side2.append([R(px - nx * w), R(py - ny * w)])
    tip = [R(bx + dx * L), R(by + dy * L)]
    return [[R(bx), R(by)]] + side1 + [tip] + side2[::-1]


def leaf(bx, by, ang, L, at, dur=0.01, W=None, fill=ORANGE, vein=True, **kw):
    """One orange bract (the leaf we follow) + its vein. Same `move`/`rotate` should go on both (use with_move)."""
    W = W or L * 0.46
    els = [dict(type="poly", points=leaf_pts(bx, by, ang, L, W), fill=fill, color=INK, width=max(2.5, L * 0.03),
                at=at, dur=dur, **kw)]
    if vein:
        a = math.radians(ang)
        els.append(dict(type="poly", points=[[R(bx), R(by)], [R(bx + math.cos(a) * L * 0.78), R(by - math.sin(a) * L * 0.78)],
                                             [R(bx + math.cos(a) * L * 0.78 + 0.5), R(by - math.sin(a) * L * 0.78 + 0.5)]],
                        fill=VEIN, color=VEIN, width=max(1.5, L * 0.018), at=at, dur=dur, **kw))
    return els


def plant_size(s=1.0):
    """(top y offset above the pot bottom, half width) of the poinsettia at scale s."""
    return 345 * s, 175 * s


def poinsettia(x, y, s, at, dur=0.01, **kw):
    out = []
    cx, cy = x, y - 175 * s
    ow = max(2.5, 4 * s)
    for ang in (212, 170, 128, 52, 10, -32):                               # dark green leaves (behind)
        out.append(dict(type="poly", points=leaf_pts(cx, cy, ang, 178 * s, 80 * s), fill=GREEN, color=INK, width=ow,
                        at=at, dur=dur, **kw))
    # pot: tapered body + rim band
    bw, tw, ph = 52 * s, 74 * s, 112 * s
    out.append(dict(type="poly", points=[[R(x - bw), R(y)], [R(x + bw), R(y)], [R(x + tw), R(y - ph)], [R(x - tw), R(y - ph)]],
                    fill=POT, color=INK, width=ow, at=at, dur=dur, **kw))
    out.append(dict(type="poly", points=[[R(x - tw - 10 * s), R(y - ph)], [R(x + tw + 10 * s), R(y - ph)],
                                         [R(x + tw + 10 * s), R(y - ph - 32 * s)], [R(x - tw - 10 * s), R(y - ph - 32 * s)]],
                    fill=POT_RIM, color=INK, width=ow, at=at, dur=dur, **kw))
    for ang in (198, 152, 106, 60, 14, -22):                            # outer orange bracts
        out += leaf(cx, cy, ang, 158 * s, at, dur, W=72 * s, **kw)
    for ang in (205, 122, 76, 30, -25):                                    # inner bracts
        out += leaf(cx, cy, ang, 100 * s, at, dur, W=52 * s, **kw)
    for dx, dy in ((0, 0), (-14, -8), (13, -9), (-8, 12), (10, 11)):        # yellow flower buds in the middle
        out.append(dict(type="poly", points=ell(cx + dx * s, cy + dy * s, 8 * s, 8 * s, n=14), fill="#F4D03F",
                        color=INK, width=max(1.5, 2.5 * s), at=at, dur=dur, **kw))
    return out


# ---------- characters
def hand_at(x, h, side, up, low, y=FEET):
    s0 = (x + side * h * 0.13, y - h * 0.58 + h * 0.03)
    return sm._pt(sm._pt(s0, up, h * 0.16), low, h * 0.14)


def person(look, x, h, at, mood="happy", **kw):
    return dict(type="cartoon_person", x=x, y=FEET, h=h, at=at, dur=kw.pop("dur", 0.01), mood=mood, **look, **kw)


# ---------- NASA map crops (portrait 9:16 windows of the 1920x960 Blue Marble, upscaled to 1080x1920)
PPD = 1920 / 360          # source px per degree


def make_crop(out, lon0, lat_top, w_src):
    h_src = round(w_src * 16 / 9)
    src = Image.open(WORLD).convert("RGB")
    x0 = round((lon0 + 180) * PPD) % 1920
    y0 = round((90 - lat_top) * PPD)
    strip = Image.new("RGB", (w_src, h_src))
    if x0 + w_src <= 1920:
        strip.paste(src.crop((x0, y0, x0 + w_src, y0 + h_src)), (0, 0))
    else:                                                                  # wraps across the date line
        a = 1920 - x0
        strip.paste(src.crop((x0, y0, 1920, y0 + h_src)), (0, 0))
        strip.paste(src.crop((0, y0, w_src - a, y0 + h_src)), (a, 0))
        px = strip.load()                                                  # hide the date-line seam
        for yy in range(h_src):
            c0, c1 = px[a - 4, yy], px[a + 3, yy]
            for j in range(-3, 3):
                u = (j + 4) / 7
                px[a + j, yy] = tuple(round(c0[q] * (1 - u) + c1[q] * u) for q in range(3))
    ASSETS.mkdir(parents=True, exist_ok=True)
    strip.resize((1080, 1920), Image.LANCZOS).save(ROOT / out, quality=92)
    k = 1080 / w_src
    lon_left, lat_t = x0 / PPD - 180, 90 - y0 / PPD

    def geo(lon, lat):
        return R(((lon - lon_left) % 360) * PPD * k), R((lat_t - lat) * PPD * k)
    return geo


pac = make_crop(PACIFIC, -200, 90, 540)        # 160E .. 99W, full height: Hawaii left of centre
usa = make_crop(USA, -134.5, 80, 405)          # zoomed on the lower 48 (pale)
HI = pac(-157.0, 20.7)                         # Hawaiian chain (no island named)

snow_fall = dict(type="snow", xy=[40, 40, 1040, 1340], n=30, size=7, speed=60, seed=12)
S = {}

# p001 Hook - first frame: snowy NASA backdrop, parent lifts the BIG poinsettia away from the toddler,
# "DEADLY POISON?" + "poinsettia" label; X on "Wrong", "A TUMMY ACHE" on "tummy ache"
#   poinsettia@0.4 kids@1.66 deadly poison@2.5-2.76 right?@3.62 Wrong@4.36 tummy ache@5.54-5.78
PX, PH, KX, KH = 500, 690, 215, 430
HOLD = {"ru": 120, "rl": 160}
hx, hy = hand_at(PX, PH, 1, HOLD["ru"], HOLD["rl"])
POT1 = (R(hx), R(hy - 6))
S1 = 1.15
S["p001"] = {"elements": [
    bg(SNOW_UK, at=-0.6, tint=0.38),
    dict(snow_fall, at=-0.6, dur=0.01),
    person(KID, KX, KH, -0.6, arms={"ru": 140, "rl": 165}),
    person(PARENT, PX, PH, -0.6, mood="surprised", arms=HOLD, until=4.36),
    person(PARENT, PX, PH, 4.36, mood="happy", arms=HOLD),
    *poinsettia(*POT1, S1, -0.6),
    caption("DEADLY\nPOISON?", 250, -0.6, size=118, dur=0.01, until=5.0, fade_out=0.2),
    dict(type="label", text="poinsettia", x=290, y=505, size=62, color=WHITE, font="sans", stroke=INK,
         stroke_width=6, to=[POT1[0] - 120, 560], at=-0.6, dur=0.01, until=5.0, fade_out=0.2),
    *x_stamp(540, 250, 290, 4.36, until=5.0, fade_out=0.2),
    caption("A TUMMY\nACHE", 250, 5.5, size=130, dur=0.3),
]}

# p002 The 1919 story - zoom out to the Pacific; HAWAII pin, dashed line in from the winter side (top right),
# the orange leaf floats along it; paper story card "1919: child dies?" with a big ?, caption "HAWAII, 1919"
#   Hawaii@1.86 1919@2.54 A child died@4.04-4.56 poinsettia leaf@5.4-6.06
P0, PC_, P1 = (1000, 330), (760, 360), (HI[0] - 40, HI[1] - 120)
line = [[R((1 - u) ** 2 * P0[0] + 2 * (1 - u) * u * PC_[0] + u * u * P1[0]),
         R((1 - u) ** 2 * P0[1] + 2 * (1 - u) * u * PC_[1] + u * u * P1[1])] for u in [i / 12 for i in range(13)]]
T0, T1 = 0.15, 1.85
seg = (T1 - T0) / (len(line) - 1)
LEAF_L = 120
fly = [{"to": line[i], "at": R(T0 + seg * (i - 1)), "dur": R(seg), "ease": "linear"} for i in range(1, len(line))]
CARD = [140, 900, 940, 1340]
LEAF_ON_CARD = (330, 1250)
fly.append({"to": list(LEAF_ON_CARD), "at": 5.35, "dur": 0.8, "ease": "inout"})
flutter = [{"from": 0, "to": 14, "at": T0, "dur": 0.4}, {"from": 14, "to": -12, "at": T0 + 0.4, "dur": 0.5},
           {"from": -12, "to": 10, "at": T0 + 0.9, "dur": 0.5}, {"from": 10, "to": 0, "at": T0 + 1.4, "dur": 0.4},
           {"from": 0, "to": -40, "at": 5.35, "dur": 0.8}]


def card(at, dur=0.3):
    x0, y0, x1, y1 = CARD
    return [dict(type="box", xy=CARD, fill="#F7F4EC", fill_opacity=1, radius=26, color=INK, width=6, at=at, dur=dur),
            dict(type="text", text="1919:", x=400, y=985, size=80, color=INK, font="sans", at=at + 0.1, dur=0.3),
            dict(type="text", text="child dies?", x=400, y=1090, size=88, color=INK, font="sans", at=at + 0.15, dur=0.3),
            dict(type="text", text="?", x=820, y=1035, size=200, color=INK, font="sans", at=at + 0.25, dur=0.3)]


S["p002"] = {"elements": [
    bg(PACIFIC, tint=0.25, kb={"zoom": [1.45, 1.0], "focus": [[HI[0] / 1080, HI[1] / 1920]] * 2, "dur": 1.4,
                              "ease": "out"}),
    dict(type="path", points=line, color=WHITE, width=8, dash=[24, 16], march=30, at=T0, dur=T1 - T0),
    dict(type="pin", x=HI[0], y=HI[1], size=70, label="HAWAII", label_pos="right", label_size=56, at=1.8, dur=0.45),
    caption("HAWAII, 1919", 300, 2.5, size=110),
    *card(4.0),
    *with_move(leaf(*line[0], 60, LEAF_L, T0, dur=0.2), fly),
]}
for e in S["p002"]["elements"][-2:]:
    e["rotate"] = flutter

# p003 The records - pale USA, no pins; the leaf lands on a navy score panel; counter 0 -> 22,793 + "cases";
# "0 DEATHS" (0 in orange); tally board of tiny leaves, ticked one by one; grey footnote (sourced: 02-factcheck #11)
#   checked@1.46 23,000@2.18-2.74 cases@3.22 Not one death@4.3-4.9 most had no symptoms@5.76-6.5
PANEL = [140, 110, 940, 390]
TALLY = [170, 1010, 910, 1300]
cols, rows = 8, 3
cells = [(R(TALLY[0] + 60 + c * (TALLY[2] - TALLY[0] - 120) / (cols - 1)),
          R(TALLY[1] + 55 + r * (TALLY[3] - TALLY[1] - 110) / (rows - 1))) for r in range(rows) for c in range(cols)]
tally = [dict(type="box", xy=TALLY, fill="#F7F4EC", fill_opacity=0.95, radius=24, color=INK, width=5, at=1.4, dur=0.3)]
for i, (cx, cy) in enumerate(cells):
    tally += leaf(cx - 26, cy + 20, 50, 62, R(1.5 + 0.025 * i), dur=0.2, vein=False)
for i, (cx, cy) in enumerate(cells):
    tally.append(dict(type="path", points=[[R(cx + 4), R(cy + 2)], [R(cx + 18), R(cy + 18)], [R(cx + 46), R(cy - 22)]],
                      color="#1E8449", width=9, at=R(4.3 + 0.09 * i), dur=0.2))
land = [{"to": [PANEL[0] + 42, PANEL[1] + 225], "at": 0.0, "dur": 1.1, "ease": "out"}]
S["p003"] = {"elements": [
    bg(USA, tint=0.55, color="#F7F4EC", kb={"zoom": [1.0, 1.06], "focus": [[0.5, 0.33], [0.5, 0.33]]}),
    dict(type="box", xy=PANEL, fill=NAVY, fill_opacity=0.9, radius=30, width=0, at=0.7, dur=0.3),
    dict(type="counter", x=540, y=215, **{"from": 0}, to=22793, size=150, color=WHITE, at=1.84, dur=1.3),
    dict(type="text", text="cases", x=540, y=325, size=70, color=WHITE, font="sans", at=3.15, dur=0.3),
    *tally,
    *two_tone([("0", ORANGE, 4.3), ("DEATHS", WHITE, 4.85)], 860, 4.3, size=150),
    dict(type="text", text="US poison centers, 1985-1992", x=540, y=1352, size=38, color="#4E5A65", font="sans",
         at=3.3, dur=0.3),
    *[dict(e, rotate={"from": 30, "to": 0, "at": 0, "dur": 1.1}) for e in
      with_move(leaf(120, 120, 60, 110, -0.05, dur=0.01), land)],
]}

# p004 A nibble - close-up kid nibbles the orange leaf: sore mouth mark, "bleh" tongue, wobbly tummy; then a
# drop of milky sap on the hand + an itch zigzag. Light, no hospital imagery.
#   Nibble a leaf@0.0-0.44 sore mouth@1.48-1.76 upset tummy@2.5-2.76 The sap@3.76-3.88 irritate skin@4.4-4.98
K4X, K4H = 470, 820
sh_y = FEET - K4H * 0.58
kr = K4H * 0.19
khead = (K4X, sh_y - kr * 0.92)
mouth = (khead[0], khead[1] + kr * 0.52)


def ik(sx, sy, tx, ty, l1, l2):
    """Arm angles (stickman convention: 0 = down, 90 = right) putting the hand at (tx, ty), elbow bent down/out."""
    d = min(math.hypot(tx - sx, ty - sy), l1 + l2 - 1)
    base = math.degrees(math.atan2(tx - sx, ty - sy))
    a1 = math.degrees(math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    up = base - a1
    ex, ey = sm._pt((sx, sy), up, l1)
    return {"ru": R(up), "rl": R(math.degrees(math.atan2(tx - ex, ty - ey)))}


K4ARMS = ik(K4X + K4H * 0.13, sh_y + K4H * 0.03, K4X + kr * 1.55, mouth[1] + 18, K4H * 0.16, K4H * 0.14)
khx, khy = hand_at(K4X, K4H, 1, K4ARMS["ru"], K4ARMS["rl"])
nib = [{"by": [-14, 4], "at": 0.1, "dur": 0.15}, {"by": [14, -4], "at": 0.3, "dur": 0.15},
       {"by": [-14, 4], "at": 0.5, "dur": 0.15}, {"by": [14, -4], "at": 0.7, "dur": 0.15}]
tum = (K4X, FEET - K4H * 0.38)


def wobble(cx, cy, w, at):
    pts = [[R(cx - w / 2 + i * w / 12), R(cy + (9 if i % 2 else -9))] for i in range(13)]
    return [dict(type="path", points=pts, color=INK, width=13, at=at, dur=0.4),
            dict(type="path", points=pts, color=WHITE, width=6, at=at, dur=0.4)]


drop = [[R(khx), R(khy - 56)]] + [[R(khx + 24 * math.cos(math.radians(a))), R(khy - 16 + 24 * math.sin(math.radians(a)))]
                                  for a in range(-30, 211, 15)]
itch = [[R(khx + 60 + i * 22), R(khy - 30 + (18 if i % 2 else -18))] for i in range(7)]
S["p004"] = {"elements": [
    bg(SNOW_UK, tint=0.5, kb={"zoom": [1.15, 1.22], "focus": [[0.5, 0.5], [0.5, 0.48]]}),
    person(KID, K4X, K4H, -0.05, mood="neutral", arms=K4ARMS),
    *with_move(leaf(R(khx - 10), R(khy - 6), R(math.degrees(math.atan2(khy - 6 - mouth[1], mouth[0] + kr * 0.28 - khx + 10))) % 360,
                   R(math.hypot(khx - 10 - mouth[0] - kr * 0.28, khy - 6 - mouth[1])), -0.05, W=70), nib),
    # sore mouth: red mark + "bleh" tongue
    dict(type="poly", points=ell(mouth[0] - kr * 0.05, mouth[1] + kr * 0.12, kr * 0.13, kr * 0.13, n=20),
         fill="#E8695A", color=INK, width=3, at=1.45, dur=0.25),
    dict(type="poly", points=ell(mouth[0] + kr * 0.42, mouth[1] - kr * 0.02, kr * 0.12, kr * 0.08, n=20),
         fill="#E74C3C", fill_opacity=0.7, at=1.5, dur=0.25),
    caption("Sore mouth", 190, 1.45, size=100, until=3.75, fade_out=0.2),
    caption("upset tummy", 300, 2.45, size=100, until=3.75, fade_out=0.2),
    *wobble(tum[0], tum[1] - 40, 150, 2.5),
    *wobble(tum[0], tum[1], 190, 2.6),
    *wobble(tum[0], tum[1] + 40, 150, 2.7),
    # milky sap drop on the hand + itch zigzag
    dict(type="poly", points=drop, fill=WHITE, color=INK, width=4, at=3.8, dur=0.3,
         move={"by": [0, 22], "at": 3.9, "dur": 0.6, "ease": "in"}),
    dict(type="path", points=itch, color=INK, width=12, at=4.4, dur=0.4),
    dict(type="path", points=itch, color=WHITE, width=5, at=4.4, dur=0.4),
    caption("Sap = itchy skin", 245, 3.85, size=100),
]}

# p005 Twist - back to the Hawaii pin + the 1919 card; "NEVER CONFIRMED", then a red HEARSAY stamp slams on the
# card and the orange leaf flutters free (no doctor: removed by the fact-check)
#   twist@0.42 never confirmed@1.68-1.9 only ever hearsay@3.26-3.76
st_c, st_w, st_h, st_a = (540, 1248), 560, 140, 5


def rrect(c, w, h, ang):
    a = math.radians(ang)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append([R(c[0] + dx * math.cos(a) + dy * math.sin(a)), R(c[1] - dx * math.sin(a) + dy * math.cos(a))])
    return pts


free = [{"to": [700, 820], "at": 4.0, "dur": 0.6, "ease": "out"}, {"to": [560, 560], "at": 4.6, "dur": 0.6},
        {"to": [760, 420], "at": 5.2, "dur": 0.6}]
spin = [{"from": -40, "to": 20, "at": 4.0, "dur": 0.6}, {"from": 20, "to": -25, "at": 4.6, "dur": 0.6},
        {"from": -25, "to": 15, "at": 5.2, "dur": 0.6}]
S["p005"] = {"elements": [
    bg(PACIFIC, tint=0.25, kb={"zoom": [1.0, 1.05], "focus": [[HI[0] / 1080, HI[1] / 1920]] * 2}),
    dict(type="pin", x=HI[0], y=HI[1], size=70, at=-0.05, dur=0.01),
    *card(-0.05, dur=0.01),
    caption("THE TWIST", 290, 0.35, size=110, until=1.62, fade_out=0.15),
    caption("NEVER\nCONFIRMED", 330, 1.65, size=110),
    dict(type="poly", points=rrect(st_c, st_w, st_h, st_a), fill=WHITE, fill_opacity=0.85, color=RED, width=12,
         at=3.72, dur=0.12),
    dict(type="text", text="HEARSAY", x=st_c[0], y=st_c[1], size=104, color=RED, font="sans", rotate=st_a,
         at=3.72, dur=0.12),
    *[dict(e, rotate=spin) for e in with_move(leaf(*LEAF_ON_CARD, 20, LEAF_L, -0.05, dur=0.01), free)],
]}
# the card's leaf rests at -40 deg from its 60-deg flight angle = 20 deg

# p006 Payoff - back to the hook scene: parent lifts the pot onto a high shelf, toddler below, both relaxed;
# "Not deadly." then "A RUMOUR WITH LEAVES." (LEAVES orange)
#   aren't deadly@0.98-1.28 keep them out of reach@2.08-2.7 relax@3.18 rumour@4.46 with@4.8 leaves@5.1
P6X, K6X = 400, 860
hx6, hy6 = hand_at(P6X, PH, 1, HOLD["ru"], HOLD["rl"])
SHELF_Y, SHELF_X = 720, 820
S6 = 0.8
shelf = [dict(type="poly", points=[[640, SHELF_Y], [1010, SHELF_Y], [1010, SHELF_Y + 30], [640, SHELF_Y + 30]],
              fill="#8D5B3A", color=INK, width=5, at=1.9, dur=0.3)]
for bx in (700, 950):
    shelf.append(dict(type="poly", points=[[bx - 14, SHELF_Y + 30], [bx + 14, SHELF_Y + 30], [bx + 14, SHELF_Y + 90]],
                      fill="#6E4529", color=INK, width=4, at=1.9, dur=0.3))
pot6 = poinsettia(R(hx6), R(hy6 - 6), S6, -0.05)
dx6, dy6 = SHELF_X - R(hx6), SHELF_Y - R(hy6 - 6)
S["p006"] = {"elements": [
    bg(SNOW_UK, tint=0.38),
    dict(snow_fall, at=-0.05, dur=0.01),
    *shelf,
    person(KID, K6X, KH, -0.05, mood="happy"),
    person(PARENT, P6X, PH, -0.05, mood="happy", arms=HOLD, until=3.0),
    person(PARENT, P6X, PH, 3.0, mood="happy", pose="wave"),
    *with_move(pot6, {"by": [R(dx6), R(dy6)], "at": 2.1, "dur": 0.9, "ease": "inout"}),
    caption("Not deadly.", 250, 0.95, size=110, until=4.12, fade_out=0.15),
    caption("A RUMOUR", 200, 4.2, size=118),
    *two_tone([("WITH", WHITE, 4.75), ("LEAVES.", ORANGE, 5.05)], 330, 4.75, size=118),
]}

# p007 End card (channel/library/scene-templates/end-cta.json) on the snowy map, retimed to this voice; the
# poinsettia pot beside the buttons; credit moved top-right (above y 1570, out of the Shorts UI)
tpl = json.loads((ROOT / LIB / "scene-templates/end-cta.json").read_text())["end_cta"]["elements"]
W7 = {"like": 1.16, "comment": 1.76, "subscribe": 2.38}
end = []
for e in tpl:
    e = dict(e)
    if e["type"] == "image":
        e.update(path=SNOW_UK, at=-0.05, tint={"color": NAVY, "amount": 0.5}, credit=CREDIT, credit_pos="tr")
    elif e["type"] == "cartoon_person":
        e = dict(type="cartoon_person", x=300, y=FEET, h=330, at=-0.05, dur=0.3, pose="wave", mood="happy", **PARENT)
    elif e["type"] == "button":
        e["at"] = round(W7[e["text"].lower()] - 0.06, 2)
        e["y"] = e["y"] - 100
        if "press_at" in e:
            e["press_at"] = round(W7["subscribe"] + 0.6, 2)
    elif e["type"] == "icon":
        e.update(at=round(W7["subscribe"] + 0.6, 2), y=e["y"] - 100)
    end.append(e)
end += poinsettia(760, FEET, 0.72, -0.05)
S["p007"] = {"elements": end}


def make_pot_png():
    """channel/library/drawings/poinsettia-pot.png - the cartoon poinsettia in its pot (transparent)."""
    ss = 2
    cv = sm.Canvas(ss=ss)
    cv.img = Image.new("RGBA", (sm.W * ss, sm.H * ss), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    for el in poinsettia(540, 900, 1.6, 0):
        sm.draw_element(cv, el, 1.0, 0.0)
    im = cv.img.crop(cv.img.getbbox())
    im.resize((im.width // ss, im.height // ss), Image.LANCZOS).save(ROOT / POT_PNG)


def template():
    return {"big_counter": {
        "_note": ("Ep 12 'big counter' frame (vertical 1080x1920): pale NASA map (tint bg 0.55), a navy score panel "
                  "with a white counter rolling up (commas; no stroke so `thousands` works) + a unit word, a "
                  "two-tone caption ('0' in orange + 'DEATHS'), a paper tally board of tiny orange leaves that get "
                  "green ticks one by one, and a small grey source footnote above y 1570. The orange 'thing we "
                  "follow' (a leaf) flies in and lands on the panel. Times are seconds after the line's speech "
                  "starts. Swap the map path (here an Ep 12 work crop; any portrait map works), numbers, unit, "
                  "icons and footnote. Generator: " f"{REL}/make_scenes.py (leaf(), two_tone()). "
                  "Preview: big-counter-preview.png."),
        "elements": [dict(e, path=str(LIB / "photos/nasa_blue_marble_world_day.jpg")) if e["type"] == "image" else e
                     for e in S["p003"]["elements"]]}}


if __name__ == "__main__":
    make_pot_png()
    (EP / "scenes.json").write_text(json.dumps(S, indent=1))
    (ROOT / LIB / "scene-templates/big-counter.json").write_text(json.dumps(template(), indent=1))
    print("wrote", EP / "scenes.json", "+ poinsettia-pot.png, big-counter.json; Hawaii at", HI)
