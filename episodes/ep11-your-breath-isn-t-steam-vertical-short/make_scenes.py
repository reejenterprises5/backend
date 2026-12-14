"""Ep 11 scene generator: writes scenes.json + the reusable breath-droplets template (+ breath-puff.png drawing).

Run from the repo root:  python3 episodes/ep11-*/make_scenes.py
Kept in the episode root (not work/) so it is committed and survives cleanup.

Times (`at`) are seconds after each paragraph's speech starts, from faster-whisper word timings of the FINAL
voice (words.json in this folder, approved preview 43.9 s, pauses 0.7 s / final 1.5 s). The ONE orange thing we
follow = the droplets in the puff (and "CLOUD" in the p006 payoff caption); the end card SUBSCRIBE button is the
channel's standard orange button. Layout: vertical 1080x1920; feet at y 1370, every caption / puff / label above
~y 1340 (bottom 350 px = Shorts UI + subtitle band).
"""
from __future__ import annotations

import json
import math
import os
import random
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
EARTH = str(LIB / "photos/blue_marble_apollo17.jpg")
PUFF_PNG = LIB / "drawings/breath-puff.png"

INK, WHITE, ORANGE, NAVY = "ink", "#FFFFFF", "accent", "#0B1426"
HAT = "#C0392B"
YOU = dict(shirt="#2E86DE", pants="#3D405B", scarf="#E74C3C", hat="beanie", hat_color=HAT)  # winter "you"
GREY = "#B9C3CD"
FEET = 1370
CREDIT = "Image: NASA"


def R(v):
    return round(v, 1)


def ell(cx, cy, rx, ry, rot=0.0, n=40):
    return [[R(a), R(b)] for a, b in sm.ellipse_pts(cx, cy, rx, ry, n, rot=rot)[:-1]]


def full(fill, opacity, at=-0.05, dur=0.01, **kw):
    return dict(type="poly", points=[[0, 0], [1080, 0], [1080, 1920], [0, 1920]], fill=fill, fill_opacity=opacity,
                at=at, dur=dur, **kw)


def bg(path, at=-0.05, tint=0.3, kb=None, **kw):
    d = dict(type="image", path=path, fit="cover", tint={"color": NAVY, "amount": tint}, credit=CREDIT,
             credit_pos="tr", at=at, dur=0.01)
    d["kenburns"] = kb or {"zoom": [1.05, 1.12], "focus": [[0.55, 0.45], [0.55, 0.42]]}
    d.update(kw)
    return d


def caption(text, y, at, size=100, color=WHITE, **kw):
    return dict(type="text", text=text, x=kw.pop("x", 540), y=y, size=size, color=color, font="sans", stroke=INK,
                stroke_width=kw.pop("stroke_width", max(5, round(size * 0.08))), at=at, dur=kw.pop("dur", 0.35), **kw)


# ---------- the "you" character, blowing out (O mouth) with a cold red nose
PX, PH = 300, 760


def head_geo(x=PX, h=PH, y=FEET):
    sh_y = y - h * 0.58
    r = h * 0.19
    return x, sh_y - r * 0.92, r


def person(at, x=PX, h=PH, mood="surprised", dur=0.01, **kw):
    """cartoon_person + cold cheeks/red nose on top (mood surprised = round 'blowing' mouth)."""
    d = dict(type="cartoon_person", x=x, y=FEET, h=h, at=at, dur=dur, mood=mood, **YOU)
    d.update(kw)
    els = [d]
    if mood == "surprised":
        hx, hy, r = head_geo(x, h)
        ey = hy + r * 0.02
        extra = {k: kw[k] for k in ("until", "fade_out") if k in kw}
        for dx in (-r * 0.58, r * 0.58):
            els.append(dict(type="poly", points=ell(hx + dx, ey + r * 0.3, r * 0.14, r * 0.09, n=20), fill="#F29C8F",
                            at=at, dur=dur, **extra))
        els.append(dict(type="poly", points=ell(hx, ey + r * 0.22, r * 0.13, r * 0.11, n=20), fill="#E8695A",
                        color=INK, width=2, at=at, dur=dur, **extra))
    return els


# ---------- the breath puff: union of circles (lobes), outline found by ray casting from its centre
PC = (730, 700)                                       # main puff centre
LOBES = [(-170, 30, 105), (-60, -60, 135), (85, -50, 125), (165, 40, 100), (40, 75, 115), (-90, 85, 95),
         (0, 0, 150)]
hx0, hy0, hr0 = head_geo()
MOUTH = (hx0, hy0 + hr0 * 0.52)
TRAIL = [(MOUTH[0] + 48, MOUTH[1] - 6, 17), (MOUTH[0] + 98, MOUTH[1] - 22, 27), (MOUTH[0] + 162, MOUTH[1] - 46, 38)]


def puff_pts(scale=1.0, c=PC, n=120, grow=0.0):
    """Outline of the main cloud (union of LOBES, ray-cast from its centre)."""
    cx, cy = c
    circles = [(cx + dx * scale, cy + dy * scale, r * scale + grow) for dx, dy, r in LOBES]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ux, uy = math.cos(a), math.sin(a)
        best = 0.0
        for x, y, r in circles:
            dx, dy = x - cx, y - cy
            b = dx * ux + dy * uy
            disc = b * b - (dx * dx + dy * dy) + r * r
            if disc >= 0:
                best = max(best, b + math.sqrt(disc))
        pts.append([R(cx + ux * best), R(cy + uy * best)])
    return pts


def puff(at, dur=0.01, scale=1.0, opacity=0.9, trail=True, **kw):
    """White breath puff: little trail puffs from the mouth + the main cloud (soft halo + body with a light grey rim
    so it reads on the snowy photo)."""
    els = []
    if trail:
        for i, (x, y, r) in enumerate(TRAIL):
            els.append(dict(type="poly", points=ell(x, y, r, r * 0.9, n=28), fill=WHITE, fill_opacity=opacity,
                            color="#9FB3C8", width=3, at=at, dur=dur, **kw))
    els += [dict(type="poly", points=puff_pts(scale, grow=22), fill=WHITE, fill_opacity=0.35, at=at, dur=dur, **kw),
            dict(type="poly", points=puff_pts(scale), fill=WHITE, fill_opacity=opacity, color="#9FB3C8", width=4,
                 at=at, dur=dur, **kw)]
    return els


def puff_outline(at, dur=0.6, color="#DDE6EE", **kw):
    """The invisible gas: dashed outline only, a whisper of fill."""
    pts = puff_pts()
    els = [dict(type="poly", points=pts, fill=WHITE, fill_opacity=0.07, at=at, dur=dur, **kw),
           dict(type="path", points=pts + [pts[0]], color=color, width=6, dash=[18, 14], march=25, at=at, dur=dur,
                **kw)]
    for x, y, r in TRAIL[1:]:
        c = ell(x, y, r, r * 0.9, n=28)
        els.append(dict(type="path", points=c + [c[0]], color=color, width=4, dash=[10, 9], at=at, dur=dur, **kw))
    return els


rnd = random.Random(11)


def inside_pts(k, margin=40, scale=1.0, seed=3):
    """k points well inside the puff."""
    rr = random.Random(seed)
    out = []
    cx, cy = PC
    circles = [(cx + dx * scale, cy + dy * scale, r * scale) for dx, dy, r in LOBES]
    while len(out) < k:
        x, y, r = rr.choice(circles)
        a, d = rr.uniform(0, 2 * math.pi), rr.uniform(0, max(1, r - margin))
        p = (x + math.cos(a) * d, y + math.sin(a) * d)
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 58 for q in out):
            out.append(p)
    return [(R(x), R(y)) for x, y in out]


DROPS = inside_pts(14)


def gas_dots(at, pts=DROPS, until=None, wander=18, **kw):
    """Grey water-gas molecules drifting about."""
    els = []
    for i, (x, y) in enumerate(pts):
        e = dict(type="poly", points=ell(x, y, 9, 9, n=16), fill=GREY, color="#7D8A96", width=2, at=at + 0.04 * i,
                 dur=0.3, **kw)
        e["move"] = [{"by": [R(math.cos(i * 2.1) * wander), R(math.sin(i * 1.7) * wander)], "at": at + 0.3, "dur": 2.4},
                     {"by": [R(-math.cos(i * 2.1) * wander), R(-math.sin(i * 1.7) * wander)], "at": at + 2.7, "dur": 2.4}]
        if until is not None:
            e["until"] = until
        els.append(e)
    return els


def droplets(pts, at, step=0.05, r=10, **kw):
    return [dict(type="heat", x=x, y=y, r=r, halo=False, at=R(at + step * i), dur=0.3, **kw) for i, (x, y) in enumerate(pts)]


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


def with_move(els, move):
    return [dict(e, move=move) if "move" not in e else e for e in els]


snow_fall = dict(type="snow", xy=[40, 40, 1040, 1340], n=34, size=7, speed=60, seed=11)
DRIFT = {"by": [18, -22], "at": 0, "dur": 6.0, "ease": "linear"}
S = {}

# p001 Hook - first frame: the "you" blowing a BIG white puff, "your breath" + "WATER VAPOUR?"
#   that's@1.66 water vapour@1.86 right?@2.64 Wrong@3.26 tiny cloud@4.0-4.26
S["p001"] = {"elements": [
    bg(SNOW_UK, at=-0.6, tint=0.38),
    dict(snow_fall, at=-0.6, dur=0.01),
    *person(-0.6),
    *with_move(puff(-0.6), dict(DRIFT, at=-0.6)),
    caption("WATER\nVAPOUR?", 300, -0.6, size=130, dur=0.01, until=3.75, fade_out=0.2),
    dict(type="label", text="your breath", x=760, y=1050, size=60, color=WHITE, font="sans", stroke=INK,
         stroke_width=6, to=[740, 900], at=-0.6, dur=0.01, until=3.75, fade_out=0.2),
    *x_stamp(540, 300, 260, 3.26, until=3.75, fade_out=0.2),
    caption("A TINY\nCLOUD", 300, 3.8, size=140, dur=0.3),
    *with_move(droplets(inside_pts(7, seed=5), 3.95, step=0.06, r=14), dict(DRIFT, at=-0.6)),
]}

# p002 Invisible gas - dimmed, puff is only a dashed outline with grey gas dots; no orange
#   warm@0.16 breath@0.48 water vapour@1.34-1.56 but vapour is a gas@2.42-3.24 invisible@4.24 air@5.06
H2O = [(660, 610), (860, 820)]
S["p002"] = {"elements": [
    bg(SNOW_UK, tint=0.38),
    full(NAVY, 0.5, at=-0.05, dur=0.7),
    *person(-0.05),
    dict(type="poly", points=ell(PX, 1080, 95, 75), fill=WHITE, fill_opacity=0.08, at=0.15, dur=0.4),   # warm chest
    dict(type="path", points=ell(PX, 1080, 95, 75) + [ell(PX, 1080, 95, 75)[0]], color="#DDE6EE", width=5,
         dash=[14, 12], march=20, at=0.15, dur=0.5),
    *gas_dots(0.2, [(PX - 40, 1060), (PX + 35, 1050), (PX, 1105)], wander=10),
    *puff_outline(0.45),
    *gas_dots(1.3, DROPS),
    *[dict(type="text", text="H₂O", x=x, y=y - 34, size=36, color="#DDE6EE", font="sans", stroke=INK,
           stroke_width=3, at=1.5 + 0.1 * i, dur=0.3) for i, (x, y) in enumerate(H2O)],
    caption("Warm breath", 270, 0.1, size=96, until=3.15, fade_out=0.25),
    caption("Water gas =", 250, 3.2, size=96),
    caption("INVISIBLE", 390, 4.2, size=136, dur=0.3),
]}

# p003 Into the cold - outline leaves the mouth, blue cold tint, white chill lines, thermometer drops
#   hits@0.52 cold air@0.98-1.22 cools@2.2 fast@2.86 water can't stay a gas@3.7-4.7
OUT = {"by": [40, -50], "at": 0.3, "dur": 2.2, "ease": "inout"}


def chill_lines(at):
    els = []
    pts = puff_pts(grow=42, n=120)
    for j, (i0, i1) in enumerate(((100, 118), (8, 26), (40, 58), (70, 88))):
        seg = pts[i0:i1]
        els.append(dict(type="path", points=seg, color=WHITE, width=7, at=at + 0.12 * j, dur=0.5, move=OUT))
    return els


therm = []
levels = [0.7, 0.58, 0.46, 0.34, 0.24, 0.16]
for i, lv in enumerate(levels):
    t0 = 2.2 + i * 0.16 if i else -0.05
    e = dict(type="thermometer", x=930, y=1150, h=300, level=lv, post=170, roof=False, at=t0, dur=0.01 if i else 0.35)
    if i < len(levels) - 1:
        e["until"] = 2.2 + (i + 1) * 0.16 + 0.02
    therm.append(e)
S["p003"] = {"elements": [
    bg(SNOW_UK, tint=0.38),
    full(NAVY, 0.5, at=-0.05, dur=0.01, until=1.3, fade_out=0.3),
    full("#2F6FB5", 0.42, at=0.9, dur=0.8),
    dict(snow_fall, at=0.9, dur=0.4),
    *person(-0.05),
    *with_move(puff_outline(-0.05, dur=0.01), OUT),
    *with_move(gas_dots(-0.05, DROPS), OUT),
    *chill_lines(1.0),
    *therm,
    dict(type="arrow", **{"from": [835, 880]}, to=[835, 1080], color=WHITE, width=12, at=2.3, dur=0.4),
    caption("Cools FAST", 300, 2.2, size=124),
]}

# p004 Droplets - signature frame (template breath-droplets.json): zoom into the puff, grey gas dots snap into
# orange droplets, zoom back out, the white puff forms; "Damp air" -> puff swells + water-drop icon
#   turns@0.12 countless@0.64 droplets@1.86 white puff@3.46-3.76 Damp@4.56 bigger@5.64
Z, CC = 1.8, (760, 740)
_, CCX, CCY = sm.cam_clamp((Z, *CC))


def world(sx, sy):
    return R(CCX + (sx - 540) / Z), R(CCY + (sy - 960) / Z)


snap = [R(0.5 + 0.09 * i) for i in range(len(DROPS))]
els4 = [bg(SNOW_UK, tint=0.38), full("#2F6FB5", 0.3, at=-0.05, dur=0.01), dict(snow_fall, at=-0.05, dur=0.01)]
els4 += person(-0.05)
els4 += puff(4.56, dur=0.6, scale=1.08, opacity=0.6, trail=False)                      # the puff swells in damp air
els4 += [dict(type="poly", points=puff_pts(), fill=WHITE, fill_opacity=0.07, at=-0.05, dur=0.01, until=3.0)]
els4 += puff(2.95, dur=0.7, opacity=0.82)                                    # droplets together = the white puff
for i, (x, y) in enumerate(DROPS):
    els4.append(dict(type="poly", points=ell(x, y, 9, 9, n=16), fill=GREY, color="#7D8A96", width=2, at=-0.05,
                     dur=0.01, until=snap[i]))
els4 += [dict(type="heat", x=x, y=y, r=10, halo=False, at=snap[i], dur=0.25) for i, (x, y) in enumerate(DROPS)]
els4 += droplets([(x, y) for x, y in inside_pts(30, margin=20, seed=9)
                  if all(math.hypot(x - a, y - b) > 30 for a, b in DROPS)], 3.1, step=0.02, r=7)
rim = [p for k, p in enumerate(puff_pts(scale=1.08, n=60)) if k % 5 == 0]
rim = [(R(PC[0] + (x - PC[0]) * 0.93), R(PC[1] + (y - PC[1]) * 0.93)) for x, y in rim]
els4 += droplets(rim, 4.7, step=0.03, r=7)
wx, wy = world(540, 330)
els4 += [
    dict(type="text", text="Gas → DROPLETS", x=wx, y=wy, size=round(100 / Z), color=WHITE, font="sans",
         stroke=INK, stroke_width=4, at=1.0, dur=0.3, until=2.95, fade_out=0.25),
    caption("Gas → DROPLETS", 300, 3.5, size=104),
    # damp-air icon: a light blue water drop + label (kept below y 1273 world so the zoom never pushes it into the subtitles)
    dict(type="poly", points=[[930, 1110]] + [[R(930 + 52 * math.cos(math.radians(a))), R(1200 + 52 * math.sin(math.radians(a)))]
                                               for a in range(-30, 211, 10)], fill="#7FC4F0", color=INK, width=5,
         at=4.56, dur=0.3),
    dict(type="text", text="damp air", x=850, y=1310, size=58, color=WHITE, font="sans", stroke=INK, stroke_width=6,
         at=4.6, dur=0.3),
]
S["p004"] = {"camera": [{"t": 0, "zoom": 1}, {"t": 0.1, "zoom": 1}, {"t": 0.8, "zoom": Z, "x": CC[0], "y": CC[1]},
                        {"t": 2.9, "zoom": Z, "x": CC[0], "y": CC[1]}, {"t": 3.6, "zoom": 1}],
             "elements": els4}

# p005 Twist - real clouds from space; a white magnifier circle on one cloud shows the same orange droplets;
# dashed white arrow warm damp air -> cools -> droplets
#   twist@0.42 real clouds@1.26-1.56 form@2.14 Warm@3.66 damp air@4.36 cools@4.86 droplets@6.54
MC, MR = (640, 760), 200
mag_drops = []
rr = random.Random(21)
while len(mag_drops) < 16:
    a, d = rr.uniform(0, 2 * math.pi), rr.uniform(0, MR - 30)
    p = (MC[0] + math.cos(a) * d, MC[1] + math.sin(a) * d)
    if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 62 for q in mag_drops):
        mag_drops.append((R(p[0]), R(p[1])))
arrow_pts = [[300, 1240], [255, 1150], [270, 1050], [330, 970], [420, 900], [480, 870]]
S["p005"] = {"elements": [
    dict(type="image", path=EARTH, fit="cover", credit=CREDIT, credit_pos="tr", at=-0.05, dur=0.01,
         kenburns={"zoom": [1.05, 1.3], "focus": [[0.5, 0.5], [0.52, 0.42]], "ease": "inout"}),
    full(NAVY, 0.15, at=-0.05, dur=0.01),
    caption("HOW CLOUDS\nFORM", 270, 1.26, size=118),
    dict(type="poly", points=ell(*MC, MR, MR, n=60), fill=WHITE, fill_opacity=0.88, at=2.0, dur=0.4),
    *droplets(mag_drops, 2.3, step=0.05, r=11),
    dict(type="circle", x=MC[0], y=MC[1], r=MR, color=WHITE, width=12, at=2.0, dur=0.5),
    dict(type="circle", x=MC[0], y=MC[1], r=MR + 8, color=INK, width=4, at=2.0, dur=0.5),
    dict(type="path", points=arrow_pts, color=WHITE, width=10, dash=[26, 16], march=40, at=3.6, dur=2.4),
    dict(type="arrow", **{"from": arrow_pts[-2]}, to=arrow_pts[-1], color=WHITE, width=10, at=5.9, dur=0.2),
    dict(type="text", text="warm damp air", x=330, y=1300, size=58, color=WHITE, font="sans", stroke=INK,
         stroke_width=6, at=3.66, dur=0.3),
    dict(type="text", text="cools", x=145, y=1060, size=58, color=WHITE, font="sans", stroke=INK, stroke_width=6,
         at=4.86, dur=0.3),
    dict(type="text", text="droplets", x=800, y=1015, size=58, color=WHITE, font="sans", stroke=INK, stroke_width=6,
         at=6.3, dur=0.3),
]}

# p006 Payoff - back to the hook frame; a white cloud outline drawn round the puff, droplets glint;
# "Not vapour." + "A CLOUD." with CLOUD in orange; the "you" smiles on "you just made it"
#   vapour@1.06 little cloud@2.5-2.62 you just made it@3.44-4.1
cap2 = 140
wA = sm.text_bbox("A ", 0, 0, cap2, "sans")
wC = sm.text_bbox("CLOUD.", 0, 0, cap2, "sans")
wa, wc = wA[2] - wA[0], wC[2] - wC[0]
x0 = 540 - (wa + wc) / 2
S["p006"] = {"elements": [
    bg(SNOW_UK, tint=0.38),
    dict(snow_fall, at=-0.05, dur=0.01),
    *person(-0.05, until=3.44),
    dict(type="cartoon_person", x=PX, y=FEET, h=PH, at=3.44, dur=0.01, mood="happy", **YOU),
    *with_move(puff(-0.05), DRIFT),
    *with_move([dict(type="path", points=puff_pts(grow=30) + [puff_pts(grow=30)[0]], color=WHITE, width=10,
                     at=2.4, dur=0.8)], DRIFT),
    *with_move(droplets(inside_pts(8, seed=5), 2.6, step=0.06, r=14), DRIFT),
    caption("Not vapour.", 220, 1.0, size=110),
    caption("A", 370, 2.45, size=cap2, x=R(x0 + wa / 2 - 18)),
    caption("CLOUD.", 370, 2.55, size=cap2, color=ORANGE, x=R(x0 + wa + wc / 2)),
]}

# p007 End card (channel/library/scene-templates/end-cta.json) on the snowy map, retimed to this voice
tpl = json.loads((ROOT / LIB / "scene-templates/end-cta.json").read_text())["end_cta"]["elements"]
W7 = {"like": 1.16, "comment": 1.76, "subscribe": 2.38}
end = []
for e in tpl:
    e = dict(e)
    if e["type"] == "image":
        e.update(path=SNOW_UK, at=-0.05, tint={"color": NAVY, "amount": 0.5})
    elif e["type"] == "cartoon_person":
        e = dict(type="cartoon_person", x=440, y=FEET, h=330, at=-0.05, dur=0.3, pose="wave", mood="happy", **YOU)
    elif e["type"] == "button":
        e["at"] = round(W7[e["text"].lower()] - 0.06, 2)
        e["y"] = e["y"] - 100
        if "press_at" in e:
            e["press_at"] = round(W7["subscribe"] + 0.6, 2)
    elif e["type"] == "icon":
        e.update(at=round(W7["subscribe"] + 0.6, 2), y=e["y"] - 100)
    end.append(e)
# small breath puff by the mouth (on the side away from the waving hand) (white, no orange: the orange here is the SUBSCRIBE button)
ex, ey_, er = head_geo(440, 330)
sp = [(ex - 70, ey_ + 30, 18), (ex - 110, ey_ + 10, 28), (ex - 160, ey_ - 15, 38), (ex - 205, ey_ - 30, 30)]
for i, (x, y, r) in enumerate(sp):
    end.append(dict(type="poly", points=ell(x, y, r, r * 0.9, n=24), fill=WHITE, fill_opacity=0.85, color="#9FB3C8",
                    width=3, at=0.2 + 0.08 * i, dur=0.4, move={"by": [-12, -14], "at": 0.6, "dur": 3.5}))
S["p007"] = {"elements": end}


def make_puff_png():
    """channel/library/drawings/breath-puff.png - the white breath puff with its orange droplets (transparent)."""
    ss = 2
    cv = sm.Canvas(ss=ss)
    cv.img = Image.new("RGBA", (sm.W * ss, sm.H * ss), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    for el in puff(0) + droplets(DROPS, 0, step=0, r=10):
        el = {k: v for k, v in el.items() if k != "move"}
        sm.draw_element(cv, el, 1.0, 0.0)
    im = cv.img.crop(cv.img.getbbox())
    im.resize((im.width // ss, im.height // ss), Image.LANCZOS).save(ROOT / PUFF_PNG)


def template():
    return {"_note": ("Ep 11 'breath -> droplets' signature frame (vertical 1080x1920): the winter 'you' (red beanie, "
                      "scarf, round blowing mouth + red nose) on the blue-tinted snowy NASA map; camera zooms into the "
                      "breath (zoom 1.8), grey gas dots snap one by one into orange droplets (`heat`, halo false), zoom "
                      "back out while the white puff fades in, then the puff swells (damp air) with a water-drop icon. "
                      "Times are seconds after the line's speech starts. Generator: "
                      f"{REL}/make_scenes.py (puff_pts() = union-of-circles outline, puff(), droplets()). "
                      "Preview: breath-droplets-preview.png. Drawing: drawings/breath-puff.png."),
            "camera": S["p004"]["camera"], "elements": S["p004"]["elements"]}


if __name__ == "__main__":
    make_puff_png()
    (EP / "scenes.json").write_text(json.dumps(S, indent=1))
    (ROOT / LIB / "scene-templates/breath-droplets.json").write_text(json.dumps({"breath_droplets": template()}, indent=1))
    print("wrote", EP / "scenes.json", "+ breath-puff.png, breath-droplets.json")
