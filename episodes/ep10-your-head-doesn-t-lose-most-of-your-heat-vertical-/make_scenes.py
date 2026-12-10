"""Ep 10 scene generator: writes scenes.json + the reusable library drawings (beanie.png, arctic-suit-person.png).

Run from the repo root:  python3 episodes/ep10-*/make_scenes.py
Kept in the episode root (not work/) so it is committed and survives cleanup (Ep 8 lost its generator).

Times (`at`) are seconds after each paragraph's speech starts, from faster-whisper word timings of the FINAL
voice (words.json, voice preview v2: pauses 0.7 s, final 1.5 s, total 42.3 s). The ONE orange thing we follow is
the heat glow; the only other orange is the word "bare" (owner's Visual note) and the end card SUBSCRIBE button.
Layout: vertical 1080x1920; people's feet at y 1380, all captions / glows above it (bottom 350 px = Shorts UI).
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
SNOW_EU = str(LIB / "photos/snow_central_europe_modis.jpg")
BEANIE_PNG = LIB / "drawings/beanie.png"
ARCTIC_PNG = LIB / "drawings/arctic-suit-person.png"

INK, WHITE, ORANGE, NAVY = "ink", "#FFFFFF", "accent", "#0B1426"
HAT = "#C0392B"
YOU = dict(shirt="#2E86DE", pants="#3D405B", scarf="#E74C3C")      # Ep 6 winter "you" (red beanie when worn)
SUIT, SUIT_DARK, FUR = "#8E44AD", "#5B2C6F", "#EFE6D2"             # Ep 10 Arctic-suit test person
FEET = 1380
CREDIT = "Image: NASA"


# ---------- geometry mirrors of stickman.draw_cartoon_person (to place hats, mittens and glows)
def geo(x, y, h, arms=None, pose="stand"):
    p = dict(sm.POSES[pose])
    p.update(arms or {})
    sh_y = y - h * 0.58
    hands, elbows, shoulders = [], [], []
    for side, up, low in ((-1, "lu", "ll"), (1, "ru", "rl")):
        s0 = (x + side * h * 0.13, sh_y + h * 0.03)
        e = sm._pt(s0, p[up], h * 0.16)
        shoulders.append(s0)
        elbows.append(e)
        hands.append(sm._pt(e, p[low], h * 0.14))
    legs = []
    for side, leg in ((-1, "lleg"), (1, "rleg")):
        top = (x + side * h * 0.07, y - h * 0.25)
        legs.append((top, sm._pt(top, p[leg] * 0.5, h * 0.22)))
    r = h * 0.19
    return dict(sh_y=sh_y, hands=hands, elbows=elbows, shoulders=shoulders, legs=legs, r=r, head=(x, sh_y - r * 0.92),
                ow=max(2.5, h * 0.012))


def R(v):
    return round(v, 1)


def ell(cx, cy, rx, ry, rot=0.0, n=40):
    return [[R(a), R(b)] for a, b in sm.ellipse_pts(cx, cy, rx, ry, n, rot=rot)[:-1]]


def full(fill, opacity, at=-0.05, dur=0.01, **kw):
    return dict(type="poly", points=[[0, 0], [1080, 0], [1080, 1920], [0, 1920]], fill=fill, fill_opacity=opacity,
                at=at, dur=dur, **kw)


def bg(path, at=-0.05, tint=0.25, kb=None, **kw):
    d = dict(type="image", path=path, fit="cover", tint={"color": NAVY, "amount": tint}, credit=CREDIT,
             credit_pos="tr", at=at, dur=0.01)
    d["kenburns"] = kb or {"zoom": [1.05, 1.12], "focus": [[0.55, 0.45], [0.55, 0.42]]}
    d.update(kw)
    return d


def caption(text, y, at, size=100, color=WHITE, **kw):
    return dict(type="text", text=text, x=kw.pop("x", 540), y=y, size=size, color=color, font="sans", stroke=INK,
                stroke_width=kw.pop("stroke_width", max(5, round(size * 0.08))), at=at, dur=kw.pop("dur", 0.35), **kw)


def person(x, at, h=560, **kw):
    d = dict(type="cartoon_person", x=x, y=FEET, h=h, at=at, dur=kw.pop("dur", 0.4), **YOU)
    d.update(kw)
    return d


def x_stamp(cx, cy, s, at, **kw):
    """Big white X (two ink-outlined bars) that stamps in."""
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


def head_glow(g, at, scale=1.15, **kw):
    """The orange heat glow on a bare head: a `heat` dot hidden behind the head, only its halo shows (draw BEFORE the person)."""
    x, y = g["head"]
    r, dur = g["r"] * scale, kw.pop("dur", 0.4)
    return [dict(type="poly", points=ell(x, y, r * 2.05, r * 2.05), fill=ORANGE, fill_opacity=0.22, at=at, dur=dur, **kw),
            dict(type="poly", points=ell(x, y, r * 1.5, r * 1.5), fill=ORANGE, fill_opacity=0.35, at=at, dur=dur, **kw),
            dict(type="heat", x=R(x), y=R(y), r=R(r), at=at, dur=dur, **kw)]


def heat_waves(g, at, n=3, **kw):
    """Wavy orange lines rising off the head (dashes crawl upwards)."""
    x, y = g["head"]
    r = g["r"]
    els = []
    for i, dx in enumerate((-0.55, 0, 0.55)[:n]):
        x0, y0 = x + dx * r, y - r * 1.25 - (0 if dx else r * 0.15)
        pts = [[R(x0 + math.sin(k * 1.6) * r * 0.13), R(y0 - k * r * 0.17)] for k in range(8)]
        els.append(dict(type="path", points=pts, color=ORANGE, width=R(r * 0.09), dash=[22, 14], march=40,
                        at=at + i * 0.08, dur=0.5, **kw))
    return els


def mittens(g, at, color=HAT, scale=0.05, **kw):
    h = g["r"] / 0.19
    return [dict(type="poly", points=ell(hx, hy, h * scale, h * scale * 1.1), fill=color, color=INK,
                 width=R(g["ow"]), at=at, dur=kw.get("dur", 0.25), **{k: v for k, v in kw.items() if k != "dur"})
            for hx, hy in g["hands"]]


# ---------- library drawing 1: the woolly hat (same shapes as cartoon_person hat="beanie")
def beanie_geom(g):
    """(centre, width) of beanie.png so it sits exactly where cartoon_person draws hat="beanie"."""
    (hx, hy), r, ow = g["head"], g["r"], g["ow"]
    return (hx, hy - r * 0.73), 2.16 * r + 2 * ow


def make_beanie_png():
    r, ow = 200.0, 200.0 / 0.19 * 0.012
    hx, hy = 400.0, 500.0
    cv = sm.Canvas(ss=1)
    cv.img = Image.new("RGBA", (800, 700), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    sm._poly(cv, sm.ellipse_pts(hx, hy - r * 0.2, r * 1.02, r * 0.95, 40, 180, 360), HAT, "ink", ow)
    cv.d.rounded_rectangle([hx - r * 1.08, hy - r * 0.38, hx + r * 1.08, hy - r * 0.08], int(r * 0.12),
                           fill=sm.color(sm.blend(HAT, "#FFFFFF", 0.8)), outline=sm.color("ink"), width=int(ow))
    for k in range(-5, 6):  # knit ribs: on the cuff + curved down the dome
        cv.line([(hx + k * r * 0.18, hy - r * 0.33), (hx + k * r * 0.18, hy - r * 0.13)], "#C9A9A4", ow * 0.55)
    for k in (-0.62, -0.3, 0.0, 0.3, 0.62):
        pts = [(hx + k * r * math.cos(math.radians(a)) * 1.02, hy - r * 0.42 - r * 0.82 * math.sin(math.radians(a)))
               for a in range(0, 61, 5)]
        cv.line(pts, "#8E2A20", ow * 0.55)
    sm._oval(cv, hx, hy - r * 1.18, r * 0.2, r * 0.2, "#FFFFFF", "ink", ow)
    box = (round(hx - r * 1.08 - ow), round(hy - r * 1.38 - ow), round(hx + r * 1.08 + ow), round(hy - r * 0.08 + ow))
    cv.img.crop(box).save(ROOT / BEANIE_PNG)


# ---------- the Arctic-suit test person (vector, for the scene) + its library PNG
def arctic_person(x, h, at, dur=0.4):
    """Puffy purple Arctic suit, hood DOWN (fur ruff behind the neck), mittens, bare head. Returns (elements, geo)."""
    arms = {"lu": -38, "ll": -22, "ru": 38, "rl": 22, "lleg": -14, "rleg": 14}
    g = geo(x, FEET, h, arms)
    ow = R(g["ow"])
    (hx, hy), r = g["head"], g["r"]
    common = dict(at=at, dur=dur)
    els = [dict(type="poly", points=ell(x, g["sh_y"] - h * 0.045, h * 0.27, h * 0.1), fill=FUR, color=INK, width=ow, **common),
           dict(type="cartoon_person", x=x, y=FEET, h=h, shirt=SUIT, pants=SUIT, shoe="#3B2A20", arms=arms,
                mood="happy", **common)]
    for (top, foot) in g["legs"]:      # puffy legs
        a = math.degrees(math.atan2(foot[1] - top[1], foot[0] - top[0]))
        L = math.hypot(foot[0] - top[0], foot[1] - top[1])
        els.append(dict(type="poly", points=ell((top[0] + foot[0]) / 2, (top[1] + foot[1]) / 2 - h * 0.012,
                                                L / 2 + h * 0.01, h * 0.065, a), fill=SUIT, color=INK, width=ow, **common))
    for s0, e, hd in zip(g["shoulders"], g["elbows"], g["hands"]):      # puffy arms (upper + lower)
        for p0, p1 in ((s0, e), (e, hd)):
            a = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            els.append(dict(type="poly", points=ell((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, L / 2 + h * 0.02,
                                                    h * 0.058, a), fill=SUIT, color=INK, width=ow, **common))
    top = hy + r + 2
    bot = FEET - h * 0.175
    els.append(dict(type="poly", points=ell(x, (top + bot) / 2, h * 0.235, (bot - top) / 2), fill=SUIT, color=INK,
                    width=ow, **common))
    for k in (0.3, 0.55, 0.8):          # quilt seams
        yy = top + (bot - top) * k
        half = h * 0.235 * math.sqrt(max(0.0, 1 - ((yy - (top + bot) / 2) / ((bot - top) / 2)) ** 2)) - ow * 2
        els.append(dict(type="path", points=[[R(x - half), R(yy - 6)], [R(x), R(yy + 6)], [R(x + half), R(yy - 6)]],
                        color=SUIT_DARK, width=R(ow * 1.1), **common))
    els.append(dict(type="path", points=[[R(x), R(top + 4)], [R(x), R(bot - 8)]], color=SUIT_DARK, width=R(ow * 1.1), **common))
    els += mittens(g, at, SUIT_DARK, 0.055, dur=dur)
    return els, g


def make_arctic_png():
    h = 600
    els, g = arctic_person(540, h, 0)
    cv = sm.Canvas(ss=2)
    cv.img = Image.new("RGBA", (sm.W * 2, sm.H * 2), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    for el in els:
        sm.draw_element(cv, el, 1.0, 0.0)
    im = cv.img.crop(cv.img.getbbox())
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(ROOT / ARCTIC_PNG)


# ---------- scenes
S = {}
PX, PH = 420, 560                                   # the hook / payoff "you"
HOLD = {"ru": 95, "rl": 110}                        # arm out to the side, holding the hat
g_hold = geo(PX, FEET, PH, HOLD)
hat_c, hat_w = beanie_geom(geo(PX, FEET, PH))       # hat ON the head
hand = g_hold["hands"][1]
hat_held = (hand[0] + 30, hand[1] - 58)             # hat hangs just above the hand, brim in the fist
snow_fall = dict(type="snow", xy=[40, 40, 1040, 1380], n=38, size=8, speed=70, seed=10)

# p001 Hook - first frame shows the topic: bare glowing head + held hat + "HALF YOUR HEAT?"
S["p001"] = {"elements": [
    bg(SNOW_UK, at=-0.6, tint=0.22),
    dict(snow_fall, at=-0.6, dur=0.01),
    *head_glow(g_hold, -0.6, dur=0.01),
    *heat_waves(g_hold, -0.6),
    person(PX, -0.6, dur=0.01, arms=HOLD, mood="cold"),
    dict(type="image", path=str(BEANIE_PNG), x=R(hat_held[0]), y=R(hat_held[1]), w=R(hat_w), rotate=-12, at=-0.6, dur=0.01),
    caption("HALF", 300, -0.6, size=150, dur=0.01, until=4.25, fade_out=0.2),
    caption("YOUR HEAT?", 450, -0.6, size=110, dur=0.01, until=4.25, fade_out=0.2),
    dict(type="text", text="50%", x=190, y=700, size=84, color=WHITE, font="sans", stroke=INK, stroke_width=7,
         at=-0.6, dur=0.01, until=4.25),
    dict(type="arrow", **{"from": [235, 750]}, to=[330, 860], color=WHITE, width=9, at=-0.6, dur=0.01, until=4.25),
    *x_stamp(540, 300, 210, 3.45, until=4.25, fade_out=0.2),
    caption("ABOUT\n1/10", 380, 4.3, size=140, dur=0.3),
    dict(type="counter", x=190, y=700, **{"from": 50}, to=10, suffix="%", size=84, color=WHITE, font="sans",
         stroke=INK, at=4.25, dur=0.9),
    dict(type="arrow", **{"from": [235, 750]}, to=[330, 860], color=WHITE, width=9, at=4.25, dur=0.01),
]}

# p002 A tenth of your skin - signature "heat camera" frame (template body-heat-glow.json)
BX, BH = 540, 500
gb = geo(BX, FEET, BH)
sq, gap, sy = 80, 10, 535
x0 = 540 - (10 * sq + 9 * gap) / 2


def body_glow(g, x, h, at):
    """Heat leaving ALL the skin: soft orange halo round the whole body (fainter through the coat) + face/hands."""
    sh = g["sh_y"]
    return [
        dict(type="poly", points=ell(x, (sh + FEET) / 2 - h * 0.05, h * 0.3, (FEET - sh) / 2 + h * 0.06),
             fill=ORANGE, fill_opacity=0.28, at=at, dur=0.6),
        dict(type="poly", points=ell(x, (sh + FEET) / 2 - h * 0.05, h * 0.25, (FEET - sh) / 2 + h * 0.01),
             fill=ORANGE, fill_opacity=0.3, at=at + 0.1, dur=0.6),
        *[dict(type="heat", x=R(hx), y=R(hy), r=R(h * 0.055), opacity=0.85, at=at + 0.25, dur=0.4) for hx, hy in g["hands"]],
    ]


S["p002"] = {"elements": [
    bg(SNOW_UK, tint=0.22),
    full(NAVY, 0.6, at=-0.05, dur=0.7),
    *head_glow(gb, -0.05, dur=0.01),
    *body_glow(gb, BX, BH, 2.75),
    person(BX, -0.05, h=BH, dur=0.01, mood="neutral"),
    dict(type="poly", points=ell(*gb["head"], gb["r"] * 0.98, gb["r"] * 0.98), fill=ORANGE, fill_opacity=0.22,
         at=2.75, dur=0.6),   # face itself glows softly on the heat camera
    *[dict(type="box", xy=[R(x0 + i * (sq + gap)), sy, R(x0 + i * (sq + gap) + sq), sy + sq], fill=WHITE,
           fill_opacity=0.9, radius=10, width=5, at=0.05 + i * 0.07, dur=0.25) for i in range(10)],
    dict(type="box", xy=[R(x0), sy, R(x0 + sq), sy + sq], fill=ORANGE, radius=10, width=5, at=1.3, dur=0.3),
    dict(type="label", text="head = 1/10 of your skin", x=540, y=695, size=58, color=WHITE, font="sans", stroke=INK,
         stroke_width=6, to=[R(x0 + sq / 2), sy + sq + 8], at=1.4, dur=0.4),
    dict(type="text", text="(adults)", x=540, y=770, size=40, color=WHITE, font="sans", stroke=INK, stroke_width=4,
         at=1.6, dur=0.3),
    caption("Heat leaves\nALL your skin", 330, 2.75, size=96),
]}

# p003 Why it feels true - close-up (camera) on the cold face; the glow keeps the SAME size
CX, CH = 540, 560
gc = geo(CX, FEET, CH)
hx, hy = gc["head"]
r = gc["r"]
Z, CY = 1.9, 900
v0 = CY - 960 / Z                                  # world y at the top of the zoomed view


def wy(screen_y):
    return R(v0 + screen_y / Z)


brrr = []
for side in (-1, 1):
    for k in range(3):
        bx = hx + side * (r * 1.3 + k * r * 0.22)
        pts = [[R(bx + (6 if j % 2 else -6) * side), R(hy - r * 0.45 + j * r * 0.18)] for j in range(6)]
        brrr.append(dict(type="path", points=pts, color=WHITE, width=5, at=1.6 + k * 0.1, dur=0.3))
COLD_PNG = LIB / "drawings/cartoon-you-cold.png"


def person_png(el, out, ss=4):
    """Render one cartoon_person element (own renderer) to a transparent high-res PNG; returns (cx, cy, w) in frame px
    so an `image` with these values sits exactly where the live element would be. Used for the p003 close-up: the
    camera zoom runs the full-body person through the subtitle band (manager accepted: only the coat is behind the
    subtitles), and the layout gate blocks the render on a live cartoon_person there; images are not layout-checked."""
    cv = sm.Canvas(ss=ss)
    cv.img = Image.new("RGBA", (sm.W * ss, sm.H * ss), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    sm.draw_element(cv, el, 1.0, 0.0)
    l, t, rr, b = cv.img.getbbox()
    cv.img.crop((l, t, rr, b)).save(ROOT / out)
    return R((l + rr) / 2 / ss), R((t + b) / 2 / ss), R((rr - l) / ss)


ccx, ccy, cw = person_png(person(CX, 0, h=CH, mood="cold"), COLD_PNG)
shake = [{"to": [R(ccx + (4 if i % 2 else -4)), ccy], "at": R(1.6 + i * 0.07), "dur": 0.07, "ease": "linear"}
         for i in range(40)] + [{"to": [ccx, ccy], "at": R(1.6 + 40 * 0.07), "dur": 0.07}]
S["p003"] = {
    "camera": [{"t": 0, "zoom": 1}, {"t": 0.15, "zoom": 1}, {"t": 1.0, "zoom": Z, "x": CX, "y": CY}],
    "elements": [
        bg(SNOW_UK, tint=0.3),
        dict(type="snow", xy=[250, 380, 830, 1380], n=30, size=5, speed=40, seed=4, at=-0.05, dur=0.01),
        *head_glow(gc, -0.05, dur=0.01, pulse=False),
        dict(type="image", path=str(COLD_PNG), x=ccx, y=ccy, w=cw, at=-0.05, dur=0.01, move=shake),
        *brrr,
        caption("FEELS colder", wy(290), 0.35, size=54, stroke_width=5),
        caption("\u2260 loses more", wy(460), 1.6, size=54, stroke_width=5),
    ]}

# p004 Where half came from - snowy map as a plain backdrop (NO pin: the test site is not confirmed, manager
# 2026-12-10); a flat test hut with a "1950s COLD TESTS" plate and a cold thermometer.
def hut(cx, ground, s, at):
    a = dict(at=at, dur=0.35)

    def P(pts):
        return [[R(cx + px * s), R(ground + py * s)] for px, py in pts]
    return [
        dict(type="poly", points=P([[-120, -130], [120, -130], [120, 0], [-120, 0]]), fill="#9C6B4E", color=INK, width=6, **a),
        dict(type="poly", points=P([[-150, -125], [0, -230], [150, -125]]), fill=WHITE, color=INK, width=6, **a),
        dict(type="poly", points=P([[-30, -85], [30, -85], [30, 0], [-30, 0]]), fill="#5D4037", color=INK, width=5, **a),
        dict(type="poly", points=P([[55, -100], [100, -100], [100, -60], [55, -60]]), fill="#BFD7EA", color=INK, width=5, **a),
        dict(type="poly", points=P([[-100, -100], [-55, -100], [-55, -60], [-100, -60]]), fill="#BFD7EA", color=INK, width=5, **a),
    ]


S["p004"] = {"elements": [
    bg(SNOW_EU, tint=0.3, kb={"zoom": [1.3, 1.05], "focus": [[0.5, 0.4], [0.5, 0.4]], "dur": 3.5, "ease": "out"}),
    caption("Where did\n'half' come from?", 380, -0.05, size=92, dur=0.01),
    *hut(500, 1370, 1.5, 1.55),
    dict(type="thermometer", x=860, y=1290, h=300, level=0.12, at=1.8, dur=0.4),
    dict(type="text", text="1950s COLD TESTS", x=540, y=760, size=72, color=INK, font="sans", plate=True,
         at=2.25, dur=0.3),
]}

# p005 Twist - test person in a puffy Arctic suit, hood DOWN: the suit blocks the heat, ONLY the bare head glows
AX, AH = 540, 600
arc_els, ga = arctic_person(AX, AH, 2.55)
S["p005"] = {"elements": [
    bg(SNOW_UK, tint=0.28, kb={"zoom": [1.12, 1.2], "focus": [[0.5, 0.55], [0.5, 0.5]]}),
    dict(type="text", text="1950s", x=200, y=230, size=72, color=INK, plate=True, rotate=8, at=1.5, dur=0.3),
    dict(type="poly", points=ell(AX, (ga["sh_y"] + FEET) / 2, AH * 0.36, (FEET - ga["sh_y"]) / 2 + AH * 0.07),
         fill="#9AA3AD", fill_opacity=0.22, color="#C9CED4", width=3, at=3.3, dur=0.5),   # thin grey: blocked by the suit
    *head_glow(ga, 4.55, scale=1.2, dur=0.5),
    *arc_els,
    *heat_waves(ga, 7.0),
    caption("Suit ON.", 360, 3.3, size=110, until=6.05, fade_out=0.25),
    caption("Hat OFF.", 500, 4.55, size=110, until=6.05, fade_out=0.25),
    caption("Of course the\nhead 'won'", 420, 6.1, size=100),
]}

# p006 Payoff - the hat goes on (arm lifts it in 3 steps), then gloves; head + hand glows shrink, the face glows evenly
REACH = [HOLD, {"ru": 140, "rl": 175}, {"ru": 175, "rl": 205}]
steps = [0.15, 0.4, 0.65]
els6 = [bg(SNOW_UK, tint=0.22), dict(snow_fall, at=-0.05, dur=0.01)]
els6.extend(head_glow(g_hold, -0.05, dur=0.01, until=1.0, fade_out=0.35))
els6.extend(head_glow(geo(PX, FEET, PH), 0.85, scale=0.8, dur=0.4))
g_stand = geo(PX, FEET, PH)
for hx_, hy_ in g_stand["hands"]:
    els6.append(dict(type="heat", x=R(hx_), y=R(hy_), r=R(PH * 0.05), opacity=0.85, at=0.95, dur=0.25, until=1.6, fade_out=0.25))
for i, arms in enumerate(REACH):
    els6.append(person(PX, -0.05 if i == 0 else steps[i - 1] + 0.1, dur=0.01, arms=arms, mood="cold",
                       until=steps[i] + 0.1 if i < 2 else 0.95))
els6.append(person(PX, 0.95, dur=0.01, mood="happy"))
els6.append(dict(type="image", path=str(BEANIE_PNG), x=R(hat_c[0]), y=R(hat_c[1]), w=R(hat_w), at=0.95, dur=0.01))
els6 += mittens(g_stand, 1.4)
# hat path: held -> following the hand -> on the head
gh2 = geo(PX, FEET, PH, REACH[1])
mid = (gh2["hands"][1][0] - 10, gh2["hands"][1][1] - 60)
els6.append(dict(type="image", path=str(BEANIE_PNG), x=R(hat_held[0]), y=R(hat_held[1]), w=R(hat_w), at=-0.05, dur=0.01,
                 until=0.97, rotate={"from": -12, "to": 0, "at": 0.15, "dur": 0.75},
                 move=[{"to": [R(mid[0]), R(mid[1])], "at": 0.15, "dur": 0.35, "ease": "in"},
                       {"to": [R(hat_c[0]), R(hat_c[1])], "at": 0.5, "dur": 0.4, "ease": "out"}]))
els6.append(dict(type="poly", points=ell(*g_stand["head"], g_stand["r"] * 0.98, g_stand["r"] * 0.98), fill=ORANGE,
                 fill_opacity=0.2, at=2.0, dur=0.6))   # what's left: an even, soft glow over the face
els6 += [
    caption("A hat still helps", 330, 0.1, size=92, until=2.5, fade_out=0.25),
    caption("Your head\nisn't special", 270, 2.6, size=92),
    caption("It's just the part\nyou left", 520, 4.15, size=72),
    caption("BARE", 695, 5.25, size=120, color=ORANGE, dur=0.25),
]
S["p006"] = {"elements": els6}

# p007 End card (channel/library/scene-templates/end-cta.json) on the snowy map, retimed to this voice
tpl = json.loads((ROOT / LIB / "scene-templates/end-cta.json").read_text())["end_cta"]["elements"]
W7 = {"like": 1.16, "comment": 1.76, "subscribe": 2.38}
end = []
for e in tpl:
    e = dict(e)
    if e["type"] == "image":
        e.update(path=SNOW_UK, at=-0.05, tint={"color": NAVY, "amount": 0.5})
    elif e["type"] == "cartoon_person":
        e = person(540, -0.05, h=330, dur=0.3, pose="wave", mood="happy")
    elif e["type"] == "button":
        key = e["text"].lower()
        e["at"] = round(W7[key] - 0.06, 2)
        e["y"] = e["y"] - 100
        if "press_at" in e:
            e["press_at"] = round(W7["subscribe"] + 0.6, 2)
    elif e["type"] == "icon":
        e.update(at=round(W7["subscribe"] + 0.6, 2), y=e["y"] - 100)
    end.append(e)
end += mittens(geo(540, FEET, 330, pose="wave"), -0.05, dur=0.01)
c7, w7 = beanie_geom(geo(540, FEET, 330))
end.append(dict(type="image", path=str(BEANIE_PNG), x=R(c7[0]), y=R(c7[1]), w=R(w7), at=0.25, dur=0.01))
S["p007"] = {"elements": end}


def template():
    """channel/library/scene-templates/body-heat-glow.json = the p002 'heat camera' frame."""
    return {"_note": ("Ep 10 'heat camera' frame (vertical 1080x1920): navy-dimmed snowy NASA background, the head glow "
                      "(a `heat` dot hidden behind the head so only its halo shows), then a soft orange halo round the "
                      "whole body, hand glows and a faint orange wash over the face, a 10-square bar with 1 square orange "
                      "(head = 1/10 of the skin). Times are seconds after the line's speech starts. Generator: "
                      f"{REL}/make_scenes.py (geo(), body_glow(), head_glow()). Preview: body-heat-glow-preview.png."),
            "elements": S["p002"]["elements"]}


if __name__ == "__main__":
    make_beanie_png()
    make_arctic_png()
    (EP / "scenes.json").write_text(json.dumps(S, indent=1))
    (ROOT / LIB / "scene-templates/body-heat-glow.json").write_text(json.dumps({"body_heat_glow": template()}, indent=1))
    print("wrote", EP / "scenes.json", "+ beanie.png, arctic-suit-person.png, body-heat-glow.json")
