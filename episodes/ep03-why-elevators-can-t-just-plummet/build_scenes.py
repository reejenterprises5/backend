#!/usr/bin/env python3
"""Episode 3 scene builder: writes ../../scenes.json from the Visual notes, timed to the
FINAL voice (work/timing.json). Times are seconds after each paragraph's speech starts;
A("phrase") = when that phrase is spoken (word-proportional, same maths as render_scenes)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

EP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EP.parents[1] / "pipeline"))
from stickman import text_bbox  # noqa: E402

SCRIPT = json.loads((EP / "script.json").read_text())
TIMING = json.loads((EP / "work" / "timing.json").read_text())
SEG = {s["id"]: s for s in TIMING["segments"]}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


WORDS = {p["id"]: [norm(w) for w in p["tts_text"].split()] for p in SCRIPT["paragraphs"]}
S: dict = {}
MISSING: list = []
CUR = None

SHADE, DARK, GREY = "#ECE8DE", "#3A3A3A", "#BDB8AC"


def scene(pid):
    global CUR
    CUR = pid
    S[pid] = {"elements": []}
    return S[pid]["elements"]


def A(phrase, nth=1, off=0.0):
    toks = [norm(x) for x in phrase.split()]
    ws = WORDS[CUR]
    seen = 0
    for i in range(len(ws)):
        if ws[i:i + len(toks)] == toks:
            seen += 1
            if seen == nth:
                return round(SEG[CUR]["speech"] * i / len(ws) + off, 2)
    MISSING.append(f"{CUR}: {phrase!r}")
    return 0.0


def END(off=0.0):
    s = SEG[CUR]
    return round(s["duration"] - (s["speech_start"] - s["start"]) + off, 2)


def el(t, **kw):
    d = {"type": t}
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def T(text, x, y, size=64, **kw): return el("text", text=text, x=x, y=y, size=size, **kw)
def L(text, x, y, to=None, **kw): return el("label", text=text, x=x, y=y, to=to, **kw)
def P(points, width=8, **kw): return el("path", points=[list(q) for q in points], width=width, **kw)
def B(xy, **kw): return el("box", xy=list(xy), **kw)
def C(x, y, r, **kw): return el("circle", x=x, y=y, r=r, **kw)
def AR(a, b, **kw): return el("arrow", **{"from": list(a)}, to=list(b), **kw)
def X(x, y, r=80, **kw): return el("cross", x=x, y=y, r=r, allow_overlap=True, **kw)
def SM(x, y, h, pose="stand", **kw): return el("stickman", x=x, y=y, h=h, pose=pose, **kw)
def SP(x, y, r=40, **kw): return el("spark", x=x, y=y, r=r, **kw)
def WH(x, y, r, **kw): return el("wheel", x=x, y=y, r=r, **kw)


def G(children, at=None, until=None, **kw):
    return el("group", children=children, at=at, until=until, **kw)


def SC(x, y, angle=180, size=170, snip=True, arm=4, **kw):
    return el("scissors", x=x, y=y, angle=angle, size=size, snip=snip, arm=arm, open=kw.pop("open", 20), **kw)


def slide_in(children, at, dx=0, dy=0, secs=1.0, until=None, **kw):
    """children are drawn at their final place; they slide in from (dx, dy) away."""
    from stickman import shift_element
    start = [shift_element(c, dx, dy) for c in children]
    return G(start, at=at, until=until, move=[-dx, -dy], dur=secs, instant=True, **kw)


def walk(x0, x1, y, h, at, secs, until=None, color="accent", end_pose="stand", flip=None, mood="smile"):
    return [G([SM(x0, y, h, "walk", color=color, flip=flip)], at=at, until=at + secs,
              move=[x1 - x0, 0], dur=secs, motion="linear", instant=True),
            SM(x1, y, h, end_pose, color=color, flip=flip, mood=mood, at=at + secs, dur=0.01, until=until)]


def zigzag(x0, y0, x1, y1, n=8, amp=20):
    """Spring zigzag from (x0,y0) to (x1,y1)."""
    import math
    L = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    px, py = -uy, ux
    pts = [(x0, y0)]
    for i in range(1, 2 * n):
        f = i / (2 * n)
        s = amp if i % 2 else -amp
        pts.append((x0 + ux * L * f + px * s, y0 + uy * L * f + py * s))
    pts.append((x1, y1))
    return [[round(a, 1), round(b, 1)] for a, b in pts]


def tick(x, y, s=1.0, color="accent", width=9):
    return P([(x, y), (x + 14 * s, y + 16 * s), (x + 44 * s, y - 24 * s)], width=width, color=color)


def stamp(text, x, y, size=60, color="ink"):
    l, t, r, b = text_bbox(text, x, y, size)
    return [B([l - 34, t - 28, r + 34, b + 28], width=8, color=color),
            B([l - 20, t - 14, r + 20, b + 14], width=3, color=color),
            T(text, x, y, size, color=color)]


def bubble(text, x, y, tail, size=44):
    l, t, r, b = text_bbox(text, x, y, size)
    bx = [l - 30, t - 24, r + 30, b + 24]
    mx = (bx[0] + bx[2]) / 2
    return [B(bx, width=6), T(text, x, y, size),
            P([(mx - 30, bx[3]), tail, (mx + 10, bx[3])], width=6)]


def text_left(text, x, y, size=48, **kw):
    l, t, r, b = text_bbox(text, 0, 0, size)
    return T(text, x + (r - l) / 2, y, size, **kw)


# ---------------------------------------------------------------- recurring pieces
SX0, SX1, STOP, SBOT = 700, 1220, 60, 920
SHEAVE = (970, 150, 80)
CARX = 890
CLIP = [SX0 + 4, 150, SX1 - 4, SBOT - 4]


def shaft(gap_left=None, gap_right=None, shade=True, x0=SX0, x1=SX1, top=STOP, bot=SBOT, hatch=True):
    els = []
    if shade:
        els.append(P([(x0, top), (x1, top), (x1, bot), (x0, bot)], width=1, color=SHADE, fill=SHADE))
    for x, gap, side in ((x0, gap_left, -1), (x1, gap_right, 1)):
        segs = [(top, bot)] if not gap else [(top, gap[0]), (gap[1], bot)]
        for a, b in segs:
            els.append(P([(x, a), (x, b)], width=8))
            if hatch:
                y = a + 20
                while y + 30 < b:
                    els.append(P([(x, y + 30), (x + side * 26, y)], width=3, color="muted"))
                    y += 70
    els.append(P([(x0, bot), (x1, bot)], width=8))
    return els


def ropes(top, cx=CARX, ytop=150, n=6, gap=8, color="ink", width=3):
    xs = [cx - gap * (n - 1) / 2 + gap * i for i in range(n)]
    return [P([(x, ytop), (x, top)], width=width, color=color) for x in xs]


def car(top, cx=CARX, w=200, h=240, person="stand", mood="smile", fill=None, number=None,
        pcolor="accent", phone=False, flip=None, crowd=False, ph=None):
    x0, x1 = cx - w / 2, cx + w / 2
    els = [B([x0, top, x1, top + h], width=8, fill=fill)]
    ph = ph or h * 0.72
    if crowd:
        for dx in (-62, -32, 32, 62):
            els.append(SM(cx + dx, top + h - 14, ph * 0.92, "stand", mood="none", allow_overlap=True))
    if person:
        els.append(SM(cx, top + h - 12, ph, person, color=pcolor, mood=mood, flip=flip))
        if phone:
            hx, hy = cx + 0.21 * ph, top + h - 12 - 0.80 * ph
            els.append(B([hx - 6, hy - 22, hx + 16, hy + 12], width=3, fill="ink", allow_overlap=True))
    if number:
        els.append(T(number, x1 - 20, top + 26, 30))
    return els


def cw(top, cx=1050, n=5):
    els = []
    for i in range(n):
        y = top + i * 40
        els.append(B([cx - 30, y, cx + 30, y + 36], width=3, fill="ink"))
    return els


def cw_rope(top, cx=1050, ytop=150, color="ink"):
    return [P([(cx - 4, ytop), (cx - 4, top)], width=3, color=color), P([(cx + 4, ytop), (cx + 4, top)], width=3, color=color)]


def sheave(**kw):
    return WH(*SHEAVE, **kw)


def governor(spin=0, color="ink", loop=True, loop_color="accent", wheel_color=None):
    els = [WH(745, 130, 30, spin=spin, color=wheel_color or color, width=6, spokes=3)]
    if loop:
        els += [P([(715, 130), (715, 880)], width=4, color=loop_color),
                P([(775, 130), (775, 880)], width=4, color=loop_color),
                WH(745, 880, 30, spin=spin, color=wheel_color or color, width=6, spokes=3)]
    return els


def moving_car(top, dy, at, secs, until=None, move_at=0, motion="out", extra=(), rope=True, **carkw):
    ch = (ropes(top, ytop=-700) if rope else []) + car(top, **carkw) + list(extra)
    return G(ch, at=at, until=until, move=[0, dy], dur=secs + move_at, move_at=move_at, motion=motion,
             instant=True, clip=CLIP)


def checklist(x=1330, y=600, ticks=(), labels=("1 rope", "all ropes", "power + brake"), color="ink",
              tick_color="accent", instant=False, at=None, until=None):
    """ticks: list of (row, at) - label + orange tick appear at that time."""
    els = [G([B([x, y + 100 * i - 28, x + 56, y + 100 * i + 28], width=6, color=color) for i in range(3)],
             at=at, until=until, instant=instant)]
    for row, t in ticks:
        yy = y + 100 * row
        els.append(G([tick(x + 8, yy, 1.1, color=tick_color), text_left(labels[row], x + 90, yy, 48, color=color)],
                     at=t, until=until, instant=(t is None)))
    return els


ICON = lambda **kw: SP(1828, 94, 30, pulse=False, spin=0, **kw)  # "the failure fires the brake" key-idea icon


# ================================================================== SCENES
# ---------------- Chapter 1: Intro
e = scene("p001")
t2 = A("most people think")
e += [G([B([760, 260, 1160, 900], width=10), P([(760, 900), (1160, 900)], width=10),
         P([(932, 236), (960, 196), (988, 236), (932, 236)], width=4, color="accent", fill="accent"),
         B([1200, 520, 1250, 600], width=5), C(1225, 545, 10, width=4)], at=0, until=t2)]
e += walk(330, 960, 880, 360, 0.6, 2.6, until=t2)
e += [G(shaft(top=60, bot=900, hatch=False, gap_left=None) +
        [P([(960, 60), (960, 380)], width=16)] + car(380, cx=960, w=240, h=280),
        at=t2, dur=0.6)]
e += [G(stamp("MYTH", 1500, 420, 96), at=A("one steel cable", off=0.3))]
e += [X(1500, 420, 170, width=20, at=A("the reality"), dur=0.8)]

e = scene("p002")
b2, b3 = A("you step into"), A("and below your")
tower = [B([840, 70, 1080, 920], width=10)]
for i in range(1, 14):
    y = 70 + i * 60
    tower.append(P([(860, y), (1060, y)], width=2, color="muted"))
e += [G(tower + [AR((700, 910), (700, 90), width=5, head=24)], at=0.2, until=b2)]
e += [SP(960, 106, 26, at=A("fortieth floor"), until=b2)]
e += [L("floor 40", 1360, 106, to=[1000, 106], at=A("fortieth floor", off=0.3), until=b2)]
e += [L("120 m", 520, 500, at=A("a hundred and twenty"), until=b2)]
door = [660, 260, 1260, 880]
e += [G([T("3", 960, 200, 72), B([920, 160, 1000, 240], width=5)], at=b2, until=b3)]
e += walk(260, 960, 860, 400, b2, 2.0, until=b3)
e += [G([B(door, width=10), P([(500, 880), (1420, 880)], width=8)], at=b2, until=b3, allow_overlap=True)]
e += [el("doors", xy=door, mode="close", at=A("the doors slide"), dur=1.4, until=b3)]
e += [G(shaft(), at=b3, dur=0.6), G([sheave()] + ropes(270) + car(270, number=None), at=b3 + 0.3, dur=0.6)]
e += [L("long, dark shaft", 1560, 700, to=[1240, 700], at=A("long dark shaft"))]

e = scene("p003")
base = shaft() + [sheave()] + ropes(330)
e += [G(base, instant=True), G(car(330), instant=True, until=A("see what catches"))]
e += [slide_in([SC(1080, 270, size=170)], at=A("try to make"), dx=800, secs=1.2)]
e += [G(car(330, mood="surprised"), at=A("see what catches"), dur=0.01, instant=True),
      P([[985 - 60, 380], [975 - 60, 398], [985 - 60, 404], [992 - 60, 396], [985 - 60, 380]], width=4, color="muted",
        at=A("see what catches", off=0.2))]
e += checklist(1380, 600, at=A("by the end"))

# ---------------- Chapter 2: Before the brake
e = scene("p004")
street = []
for x0, w, h in ((980, 150, 300), (1150, 170, 380), (1340, 140, 330), (1500, 180, 400), (1700, 130, 280)):
    street += [B([x0, 880 - h, x0 + w, 880], width=6)]
    for wy in range(880 - h + 40, 860, 75):
        street += [B([x0 + 30, wy, x0 + 55, wy + 30], width=3), B([x0 + w - 55, wy, x0 + w - 30, wy + 30], width=3)]
e += [G(street + [P([(940, 880), (1860, 880)], width=8)], at=0.2)]
e += [G([B([110, 90, 560, 250], width=6), P([(110, 135), (560, 135)], width=4),
         C(200, 90, 10, width=4, allow_overlap=True), C(470, 90, 10, width=4, allow_overlap=True), T("before 1850", 335, 195, 56)],
        at=A("before the eighteen"))]
e += [P([(950, 470), (1860, 470)], width=4, color="accent", dash=18, at=A("five or six floors"), dur=0.8),
      L("5-6 floors", 1400, 420, at=A("five or six floors", off=0.3))]
stairs = [(140, 880)]
for i in range(8):
    x, y = stairs[-1]
    stairs += [(x, y - 55), (x + 80, y - 55)]
e += [P(stairs, width=6, at=A("about as high"), dur=1.0)]
e += [G([SM(260, 825, 240, "walk", mood="none"),
         P([(330, 610), (350, 590)], width=4, color="muted"), P([(345, 640), (372, 630)], width=4, color="muted")],
        at=A("willing to climb"), move=[320, -220], dur=4.5, motion="linear", instant=True)]

e = scene("p005")
rig = [WH(960, 110, 40, width=6), P([(940, 110), (940, 330)], width=10),
       P([(770, 330), (1150, 330)], width=8), P([(780, 330), (780, 560)], width=5), P([(1140, 330), (1140, 560)], width=5)]
load = [B([760, 560, 1160, 590], width=8), P([(860, 560), (860, 590)], width=4), P([(960, 560), (960, 590)], width=4),
        P([(1060, 560), (1060, 590)], width=4),
        B([810, 440, 900, 560], width=6), B([920, 440, 1010, 560], width=6), B([865, 320 + 20, 955, 440], width=6)]
for bx in (810, 920):
    load += [P([(bx, 480), (bx + 90, 480)], width=3), P([(bx, 520), (bx + 90, 520)], width=3)]
cut_t = A("when one snapped")
e += [G(rig, at=A("hoists"), until=cut_t), G(load, at=A("a platform"), until=cut_t)]
e += [L("hemp rope", 1300, 230, to=[960, 230], at=A("often hemp"), until=cut_t)]
fray = [P([(940, 210), (900, 190)], width=3), P([(940, 222), (985, 205)], width=3), P([(940, 235), (905, 250)], width=3),
        P([(940, 245), (980, 262)], width=3)]
e += [G(fray, at=A("wear out"), until=cut_t)]
e += [G([WH(960, 110, 40, width=6), P([(940, 110), (940, 200)], width=10), P([(940, 200), (915, 185)], width=3),
         P([(940, 200), (965, 182)], width=3),
         AR((940, 330), (940, 880), width=10, head=40)], at=cut_t, dur=0.8)]

e = scene("p006")
hall = [P([(160 + i * 16, 420 - 300 * (1 - ((160 + i * 16 - 960) / 800) ** 2) ** 0.5) for i in range(101)], width=8),
        P([(160, 420), (160, 900)], width=8), P([(1760, 420), (1760, 900)], width=8), P([(160, 900), (1760, 900)], width=6)]
for xr in (360, 560, 1360, 1560):
    yy = 420 - 300 * (1 - ((xr - 960) / 800) ** 2) ** 0.5
    hall.append(P([(xr, yy), (xr, 900)], width=3, color="muted"))
e += [G(hall, at=0.2), T("New York, 1854", 960 - 560, 340, 52, at=A("eighteen fifty-four"))]


def otis_rig(dy=0, teeth=True, catches=False):
    els = [P([(850, 180), (850, 900)], width=10), P([(1070, 180), (1070, 900)], width=10)]
    if teeth:
        for x, s in ((850, 1), (1070, -1)):
            pts = []
            for y in range(200, 880, 30):
                pts += [(x + s * 5, y), (x + s * 22, y + 15)]
            els.append(P(pts, width=3))
    return els


plat = [B([880, 520, 1040, 540], width=8, fill="ink", allow_overlap=True), P([(890, 520), (890, 240)], width=5), P([(1030, 520), (1030, 240)], width=5),
        P([(890, 240), (1030, 240)], width=6), SM(960, 518, 210, "cheer"),
        B([940, 268, 980, 306], width=3, fill="ink", allow_overlap=True), P([(928, 306), (992, 306)], width=5)]
crowd = [SM(x, 890, 120, "cheer" if i % 2 else "stand", mood="none") for i, x in
         enumerate((300, 380, 460, 560, 650, 1270, 1360, 1450, 1540, 1620))]
e += [G(otis_rig() + [P([(820, 180), (1100, 180)], width=10)], at=A("he rode"), dur=0.6)]
e += [G(plat + [P([(960, 180), (960, 240)], width=5)], at=A("he rode", off=0.4))]
e += [G(crowd, at=A("watching crowd"))]
e += [G([P([(1120, 330), (1260, 330)], width=8), SM(1190, 328, 160, "point_left"),
         P([(1126, 205), (1010, 196)], width=9), P([(1126, 205), (1150, 207)], width=14)], at=A("had the rope"))]

e = scene("p007")
e += [G(hall + otis_rig() + [P([(820, 180), (1100, 180)], width=10)] + crowd, instant=True),
      T("New York, 1854", 960 - 560, 340, 52, at=0, dur=0.01)]
e += [P([(960, 180), (960, 200), (975, 190)], width=5)]
e += [G(plat + [P([(960, 240), (960, 222), (946, 214)], width=5)], move=[0, 28], dur=0.5, instant=True)]
for x, s in ((880, -1), (1040, 1)):
    e += [P([(x, 548), (x + s * 24, 548), (x + s * 24, 560), (x, 568)], width=3, color="accent", fill="accent",
            at=A("stopped dead"))]
e += [G(bubble("All safe, gentlemen!", 1420, 330, (1000, 330)), at=A("all safe"))]

e = scene("p008")
rails = []
for x, s in ((420, 1), (1500, -1)):
    rails.append(P([(x, 80), (x, 900)], width=12))
    pts = []
    for y in range(90, 890, 40):
        pts += [(x + s * 6, y), (x + s * 36, y + 20)]
    rails.append(P(pts, width=4))
roof = [B([480, 700, 1440, 730], width=8)]
bent = [(x, 700 - 170 * (1 - ((x - 960) / 440) ** 2)) for x in range(520, 1401, 20)]
cut = A("cut the rope")
e += [G(rails + roof, at=0.2)]
e += [P(bent, width=16, at=A("a strong spring"), until=cut, dur=0.8),
      P([(960, 530), (960, 80)], width=10, at=A("held bent"), until=cut),
      L("spring", 700, 470, to=[700, 590], at=A("a strong spring", off=0.4), until=cut)]
e += [P([(456, 684), (1464, 684)], width=16, at=cut, dur=0.3),
      P([(960, 80), (960, 200), (930, 250), (980, 300)], width=6, at=cut),
      T("snap!", 960, 560, 72, at=A("snapped straight"), until=A("toothed rails"))]
e += [P([(440, 670), (468, 670), (468, 698), (440, 698)], width=4, color="accent", fill="accent", at=A("metal catches")),
      P([(1480, 670), (1452, 670), (1452, 698), (1480, 698)], width=4, color="accent", fill="accent", at=A("metal catches")),
      L("toothed rail", 720, 200, to=[460, 200], at=A("toothed rails", off=0.3))]

e = scene("p009")
b2 = A("the failure itself")
e += [G([SM(520, 820, 320, "shrug", mood="none"), P([(780, 820), (700, 560)], width=10), C(700, 545, 22, width=8),
         P([(740, 820), (820, 820)], width=10)], at=A("nobody had"), until=b2)]
e += [X(640, 660, 220, at=A("pull a lever", off=0.4), until=b2, dur=0.7)]
e += [B([300, 420, 820, 570], label="rope breaks", size=56, at=b2),
      AR((870, 495), (1150, 495), color="accent", width=12, head=40, at=b2 + 0.6, dur=0.6),
      B([1200, 420, 1640, 570], label="brake on", size=56, at=b2 + 1.0)]
e += [AR((870, 495), (1150, 495), color="accent", width=22, head=48, at=A("losing the rope"), dur=0.6),
      ICON(at=A("switched the safety"))]

e = scene("p010")
b2, b3 = A("the first passenger"), A("so back to")
short = []
for x0, w, h in ((260, 160, 260), (460, 150, 320), (660, 170, 240), (1100, 160, 300), (1300, 170, 260), (1500, 160, 330)):
    short += [B([x0, 880 - h, x0 + w, 880], width=6)]
e += [G(short + [P([(200, 880), (1720, 880)], width=8)], at=0, until=A("grow far", off=0.5))]
tall = []
for i, (x0, w, h) in enumerate(((240, 160, 560), (450, 140, 760), (640, 180, 480), (1080, 170, 820), (1300, 150, 620),
                                (1500, 180, 700))):
    g = [B([x0, 880 - h, x0 + w, 880], width=6)] + [P([(x0 + 20, y), (x0 + w - 20, y)], width=2, color="muted")
                                                  for y in range(880 - h + 40, 880, 50)]
    tall.append(G(g, at=A("grow far", off=0.5 + i * 0.35), until=b2, dur=0.8))
e += tall + [P([(200, 880), (1720, 880)], width=8, at=A("grow far", off=0.5), until=b2)]
shop = [B([620, 380, 1300, 880], width=8), B([700, 410, 1220, 500], width=6), T("1857", 960, 455, 64),
        P([(600, 380), (640, 340), (1280, 340), (1320, 380)], width=6),
        B([870, 600, 1050, 880], width=6), P([(960, 600), (960, 880)], width=4),
        P([(940, 580), (960, 556), (980, 580), (940, 580)], width=3, fill="ink"), P([(560, 880), (1360, 880)], width=8)]
e += [G(shop, at=b2, until=b3), L("New York store", 1600, 620, to=[1310, 620], at=A("a new york store"), until=b3)]
e += [G(shaft() + [sheave()] + ropes(330) + car(330, number="3"), at=b3, dur=0.6), ICON(at=b3, dur=0.01)]
e += [slide_in([SC(1080, 270, size=170, snip=False, open=4)], at=A("start breaking"), dx=800, secs=0.9),
      T("crack!", 1560, 420, 44, color="muted", at=A("start breaking", off=0.9))]

# ---------------- Chapter 3: cut one cable
e = scene("p011")
cutt = A("snip the cable", off=0.5)
e += [G(shaft() + [sheave()], instant=True), ICON(dur=0.01)]
rs = ropes(330)
e += [G(rs[:5], instant=True), G([rs[5]], instant=True, until=cutt),
      G([P([(910, 150), (910, 250)], width=3), P([(910, 250), (926, 266)], width=3),
         P([(910, 330), (930, 300), (952, 316), (962, 292)], width=3)], at=cutt, dur=0.01)]
e += [G(car(330, number="3"), instant=True, until=A("in car three")),
      G(car(330, number="3", person="think", phone=True), at=A("in car three"), dur=0.01, instant=True)]
e += [slide_in([SC(1060, 280, size=170)], at=A("the scissors reach"), dx=800, secs=1.2, until=A("in a movie"))]
e += [L("unbothered", 1500, 500, to=[1000, 450], at=A("wouldn't even notice"))]

e = scene("p012")
b2 = A("over a big")
roof = [B([460, 640, 1460, 900], width=10)]
xs = [585 + 150 * i for i in range(6)]
for i, x in enumerate(xs):
    roof.append(C(x, 640, 14, width=6, allow_overlap=True))
    if i == 4:
        roof += [P([(x, 626), (x, 520), (x + 26, 500), (x + 10, 470)], width=10)]
    else:
        roof.append(P([(x, 626), (x, 90)], width=10))
e += [G(roof, at=A("it hangs on"), until=b2)]
e += [L("often 4 to 8", 1700, 330, to=[1440, 330], at=A("often four"), until=b2)]
e += [G(shaft() + [sheave(spin=0.15)] + ropes(330) + car(330, number="3"), at=b2, dur=0.6)]
e += [L("grooved wheel", 1520, 120, to=[1060, 140], at=b2 + 0.4)]
e += [P([(1020, 160), (1216, 160), (1216, 916), (1020, 916)], width=1, color="#E2DDD1", fill="#E2DDD1",
        at=A("and down the other")),
      P([(1050, 150), (1050, 620)], width=6, color="accent", dash=16, at=A("and down the other"), dur=1.5)]
# keep the car/rope ink above the shadow
e += [G(ropes(330) + [sheave(spin=0.15)], at=A("and down the other"), dur=0.01, instant=True)]

e = scene("p013")
e += [WH(620, 470, 220, spin=0.2, width=12, at=0), P([(400, 470), (400, 900)], width=10, at=0.2),
      P([(840, 470), (840, 900)], width=10, at=0.2)]
e += [P([(620, 470), (950, 470)], width=10, at=A("the motor")), B([950, 380, 1190, 560], label="motor", size=48, at=A("the motor")),
      P([(500, 210), (620, 190), (740, 210)], width=6, color="muted", at=A("turns that wheel")),
      AR((700, 200), (744, 214), width=6, head=20, color="muted", at=A("turns that wheel"))]
ins = [C(1500, 640, 190, width=8), P([(1370, 560), (1370, 680), (1400, 740), (1500, 770), (1600, 740), (1630, 680), (1630, 560)],
                                     width=10),
       C(1500, 690, 62, width=8, color="accent"), C(1500, 690, 30, width=4, color="accent")]
e += [G(ins, at=A("ride in its grooves")), P([(840, 560), (1320, 600)], width=3, color="muted", dash=14,
                                               at=A("ride in its grooves"))]
e += [L("friction", 1500, 880, at=A("held by friction"))]
e += [T("traction elevator", 620, 150, 64, at=A("called a traction"))]

e = scene("p014")
sec = [C(560, 450, 270, width=8), C(560, 450, 62, width=6, color="muted")]
import math
for k in range(6):
    a = k * math.pi / 3
    cx, cy = 560 + math.cos(a) * 168, 450 + math.sin(a) * 168
    sec.append(C(cx, cy, 88, width=5))
    for j in range(7):
        if j == 0:
            sec.append(C(cx, cy, 22, width=3))
        else:
            b_ = j * math.pi / 3
            sec.append(C(cx + math.cos(b_) * 50, cy + math.sin(b_) * 50, 22, width=3))
e += [G(sec, at=A("it's more than"), dur=1.0), L("100+ thin wires", 560, 790, at=A("thin wires"))]
wires = [P([(1020, 170 + i * 22), (1820, 170 + i * 22)], width=4) for i in range(7) if i != 3]
wires += [P([(1020, 236), (1380, 236), (1400, 214)], width=4), P([(1820, 236), (1450, 236), (1430, 256)], width=4)]
e += [G(wires, at=A("twisted into strands"), until=A("as a set"))]
scale_ = [B([1080, 780, 1300, 800], width=6, allow_overlap=True), P([(1090, 800), (1090, 860)], width=6), P([(1290, 800), (1290, 860)], width=6),
          P([(1060, 860), (1320, 860)], width=8),
          B([1120, 660, 1260, 780], width=6)] + [SM(x, 774, 96, mood="none") for x in (1150, 1190, 1230)]
e += [G(scale_, at=A("as a set")), L("full car", 1190, 620, at=A("fully loaded"))]
e += [B([1500, 140, 1620, 860], width=6, color="accent", fill="accent", at=A("rated to hold"), dur=1.4),
      L("rope strength", 1560, 96, at=A("many times"))]

e = scene("p015")
e += [T("safety factor", 480, 240, 76, at=A("safety factor")), B([780, 330, 920, 410], label="x10", size=52,
                                                                  at=A("around ten"))]
rs = ropes(560, cx=1220, ytop=80, n=6, gap=30, width=8)
fade = A("even one of")
e += [G(rs[:2] + rs[3:], at=0.2, until=fade), G([rs[2]], at=0.2, until=fade)]
e += [P([(1190, 80), (1190, 560)], width=12, color="accent", at=fade, dur=0.01)]
e += [G(car(560, cx=1220, w=280, h=280), at=0.2)]
e += [G([B([1560, 300, 1840, 440], width=5), T("on paper", 1700, 370, 48),
         P([(1800, 440), (1840, 400)], width=4)], at=A("on paper"))]

e = scene("p016")
rope_y = 610
oldrope = [P([(140, rope_y - 10), (1320, rope_y - 10)], width=6), P([(140, rope_y + 10), (1320, rope_y + 10)], width=6)]
oldrope += [P([(160 + i * 40, rope_y - 10), (180 + i * 40, rope_y + 10)], width=3) for i in range(29)]
frays = [P([(900, rope_y - 10), (885, rope_y - 40)], width=3), P([(920, rope_y + 10), (940, rope_y + 38)], width=3),
         P([(1100, rope_y - 10), (1120, rope_y - 36)], width=3)]
swap = A("get replaced")
e += [G(oldrope, at=0.2, until=swap), G(frays, at=A("they wear slowly"), until=swap)]
e += [G([SM(460, 900, 380, "point_right"), C(660, 560, 46, width=7), P([(628, 592), (600, 626)], width=10)],
        at=A("inspectors"))]
clip_ = [B([1400, 160, 1850, 520], width=6), B([1575, 140, 1675, 180], width=5, fill="ink"),
         tick(1440, 260, 0.9, color="ink", width=6), text_left("broken wires", 1500, 260, 40),
         tick(1440, 380, 0.9, color="ink", width=6), text_left("wear", 1500, 380, 40)]
e += [G(clip_[:4], at=A("count broken")), G(clip_[4:], at=A("check for wear"))]
newrope = [P([(140, rope_y - 10), (1320, rope_y - 10)], width=6), P([(140, rope_y + 10), (1320, rope_y + 10)], width=6),
           P([(400, rope_y - 36), (400, rope_y - 60)], width=4, color="muted"), P([(380, rope_y - 30), (360, rope_y - 50)], width=4, color="muted"),
           P([(420, rope_y - 30), (440, rope_y - 50)], width=4, color="muted")]
e += [G(newrope, at=swap)]
coil = [(1600 + math.cos(a / 10) * (20 + a * 0.9), 780 + math.sin(a / 10) * (12 + a * 0.5)) for a in range(0, 120, 2)]
e += [P(coil, width=5, color="muted", at=swap + 0.4, dur=1.0)]

e = scene("p017")
e += [G(shaft() + [sheave(spin=0.2)], instant=True), ICON(dur=0.01)]
e += [G(ropes(330, ytop=150)[:5] + [P([(910, 150), (910, 250)], width=3), P([(910, 250), (926, 266)], width=3)],
        instant=True, until=A("the car hums")),
      moving_car(330, -60, A("the car hums"), 4.0, motion="linear", person="think", phone=True, number=None,
                 extra=[P([(910, 330), (930, 300), (952, 316), (962, 292)], width=3)]),
      G(car(330, person="think", phone=True), instant=True, until=A("the car hums"))]
e += [G([P([(760, 640 + i * 40), (760, 670 + i * 40)], width=4, color="muted") for i in range(4)] +
        [P([(1020, 640 + i * 40), (1020, 670 + i * 40)], width=4, color="muted") for i in range(4)],
        at=A("the car hums", off=0.5), until=A("myth number"))]
e += checklist(1380, 600, ticks=[(0, A("myth number one"))], at=A("so the first", off=0.3))
e += [slide_in([SC(1420, 300, size=190, open=32, snip=True)], at=A("just getting started"), dx=600, secs=1.0)]

# ---------------- Chapter 4: cut them all
e = scene("p018")
cut = A("every rope at once", off=0.6)
e += [G(shaft() + [sheave()], instant=True), ICON(dur=0.01)]
e += [G(ropes(330), at=0, until=cut)]
e += [G(ropes(240, ytop=150), at=cut, move=[0, -40], dur=0.5, instant=True)]
e += [slide_in([SC(1060, 285, size=190, open=30)], at=A("the scissors go"), dx=800, secs=0.9, until=A("let's say", off=0.4))]
e += [G(car(330), instant=True, until=A("you're falling"))]
hair = [P([(870, 375 + 10), (860, 350 + 10)], width=4, color="accent"), P([(890, 370 + 10), (890, 342 + 10)], width=4, color="accent"),
        P([(910, 375 + 10), (920, 350 + 10)], width=4, color="accent")]
e += [G([P([(870 + i * 8, 330), (860 + i * 12, 300)], width=3) for i in range(6)] + car(330, mood="surprised") + hair,
        at=A("you're falling"), move=[0, 130], dur=0.8, motion="in", instant=True)]
e += [T("almost never happens", 1500, 600, 44, color="muted", at=A("almost never"), until=A("so what"))]
e += [T("?", 1500, 520, 260, color="accent", at=A("so what catches"))]

e = scene("p019")
base19 = shaft() + [sheave()] + ropes(240, ytop=150) + [P([(870 + i * 8, 460), (860 + i * 12, 430)], width=3) for i in range(6)]
e += [G(base19 + car(460, mood="surprised"), instant=True), ICON(dur=0.01)]
e += [G(governor(loop=False), at=A("overspeed governor")),
      L("governor", 420, 130, to=[708, 130], at=A("overspeed governor", off=0.3))]
e += [G(governor(loop=True)[1:], at=A("its own rope"), dur=1.0)]
e += [el("gauge", x=480, y=300, r=70, start=0.1, value=0.35, at=A("too fast", off=-0.6), dur=0.8)]

e = scene("p020")
e += [G(shaft() + [sheave()] + [WH(745, 130, 30, width=6)], instant=True), ICON(dur=0.01),
      L("governor", 420, 130, to=[708, 130], dur=0.01), el("gauge", x=480, y=300, r=70, start=0.35, value=0.35, dur=0.01)]
loop = [(745, 100), (775, 130), (775, 880), (745, 910), (715, 880), (715, 130), (745, 100)]
e += [P(loop, width=5, color="accent", at=0.3, dur=3.0), WH(745, 880, 30, width=6, at=A("around a wheel"))]
mv = A("so when the car")
clipel = B([776, 450, 790, 474], width=3, fill="accent", color="accent")
e += [G(ropes(380) + car(380) + [clipel], at=0, until=mv, instant=True)]
e += [moving_car(380, 160, mv, 4.5, motion="linear", extra=[clipel])]
e += [WH(745, 130, 30, width=6, spin=1.2, at=mv), WH(745, 880, 30, width=6, spin=1.2, at=mv),
      el("gauge", x=480, y=300, r=70, start=0.35, value=0.75, at=A("the faster you go"), dur=2.5)]
e += [L("clip", 470, 470, to=[770, 462], at=A("attached to your car"), until=mv)]

e = scene("p021")
HUB = (520, 470)


def gov_close(r, spin=True, gauge=None, mark=None, extra_springs=True, color="ink"):
    els = [C(HUB[0], HUB[1], 300, width=10), C(HUB[0], HUB[1], 26, width=6, fill="ink")]
    for ang in (225, 45):
        a = math.radians(ang)
        hx, hy = HUB[0] + math.cos(a) * 40, HUB[1] + math.sin(a) * 40
        wx, wy = HUB[0] + math.cos(a) * r, HUB[1] + math.sin(a) * r
        els += [P([(hx, hy), (wx, wy)], width=8), C(hx, hy, 9, width=4, fill="bg"), C(wx, wy, 46, width=6, fill=color)]
        if extra_springs:
            b = math.radians(ang + 70)
            sx, sy = HUB[0] + math.cos(b) * 90, HUB[1] + math.sin(b) * 90
            mx, my = HUB[0] + math.cos(a) * r * 0.6, HUB[1] + math.sin(a) * r * 0.6
            els.append(P(zigzag(sx, sy, mx, my, n=5, amp=10), width=3, color="muted"))
    if spin:
        els += [P([(HUB[0] + math.cos(math.radians(a)) * 340, HUB[1] + math.sin(math.radians(a)) * 340) for a in range(-60, 1, 5)],
                  width=6, color="muted"),
                AR((HUB[0] + math.cos(math.radians(-5)) * 340, HUB[1] + math.sin(math.radians(-5)) * 340),
                   (HUB[0] + math.cos(math.radians(2)) * 340, HUB[1] + math.sin(math.radians(2)) * 340),
                   width=6, head=22, color="muted")]
    return els


out = A("but the faster")
e += [G(gov_close(130), at=0, dur=0.8, until=out), L("weights", 520, 870, to=[430, 600], at=A("weights on"), until=A("remember"))]
mgr = [B([1120, 700, 1720, 724], width=8, allow_overlap=True), P([(1420, 724), (1420, 880)], width=10), P([(1300, 880), (1540, 880)], width=8),
       P([(1120, 470), (1420, 360), (1720, 470), (1120, 470)], width=8), P([(1420, 360), (1420, 700)], width=6),
       P([(1180, 470), (1180, 700)], width=4), P([(1660, 470), (1660, 700)], width=4),
       P([(1180, 770), (1300, 790), (1420, 796), (1540, 790), (1660, 770)], width=5, color="muted"),
       AR((1600, 778), (1680, 764), width=5, head=20, color="muted"),
       SM(1620, 698, 200, "point_left", angle=18, mood="smile")]
e += [G(mgr, at=A("remember a merry-go-round"), until=out + 0.2)]
e += [L("springs", 900, 850, to=[620, 640], at=A("springs hold"), until=out)]
e += [G(gov_close(215), at=out, dur=0.01, instant=True),
      el("gauge", x=1000, y=160, r=80, start=0.2, value=0.65, at=out, dur=3.0)]
e += [L("faster = further out", 1360, 470, at=A("further out"))]

e = scene("p022")
e += [G(gov_close(215), instant=True)]
circ = [(HUB[0] + math.cos(math.radians(a)) * 250, HUB[1] + math.sin(math.radians(a)) * 250) for a in range(0, 361, 4)]
e += [P(circ, width=4, color="muted", dash=14, dur=1.0, at=0.2), L("trip point", 1000, 820, to=[700, 650], at=0.6)]
e += [el("gauge", x=1000, y=160, r=80, start=0.65, value=0.85, mark=0.75, at=A("noticeably faster"), dur=2.0)]
sw = A("hit a switch")
e += [G(gov_close(215), instant=True, until=sw),
      G(gov_close(262), at=sw, dur=0.01, instant=True),
      B([290, 210, 330, 260], width=5, fill="accent", color="accent", at=0.4, allow_overlap=True)]
e += [G([B([1300, 380, 1640, 560], width=8), T("motor", 1470, 470, 52)], at=0.3, until=A("cuts the motor")),
      G([B([1300, 380, 1640, 560], width=8, fill="ink"), T("off", 1470, 470, 52, color="bg")], at=A("cuts the motor"),
        dur=0.01),
      L("main brake on", 1470, 640, at=A("drops the main"))]

e = scene("p023")
base23 = shaft() + [sheave()] + ropes(240, ytop=150) + [WH(745, 130, 30, width=6), WH(745, 880, 30, width=6)]
e += [G(base23, instant=True), ICON(dur=0.01), P(loop, width=5, color="accent", dur=0.01)]
e += [T("about +20% speed", 400, 300, 40, color="muted", at=A("a fifth"))]
clipel = B([776, 450 + 60, 790, 474 + 60], width=3, fill="accent", color="accent")
stop = A("the rope stops")
e += [G(car(420) + [clipel], at=0, until=0.2, instant=True),
      moving_car(420, 60, 0.2, stop - 0.2, motion="linear", extra=[clipel], rope=False, until=stop),
      moving_car(480, 150, stop, 3.5, motion="linear", extra=[clipel], rope=False)]
jaws = [P([(670, 200), (700, 210), (700, 250), (670, 260)], width=4, fill="ink"),
        P([(820, 200), (790, 210), (790, 250), (820, 260)], width=4, fill="ink")]
e += [G(jaws, at=A("jaws clamp"), move=[0, 0], dur=0.3),
      G([P([(670, 230), (705, 230)], width=10), P([(820, 230), (785, 230)], width=10)], at=A("jaws clamp", off=0.3)),
      L("jaws", 420, 230, to=[660, 230], at=A("jaws clamp", off=0.3))]
e += [B([770, 506, 796, 538], width=4, color="accent", dash=6, at=stop),
      AR((820, 540), (820, 670), width=6, head=20, color="accent", at=A("that difference")),
      L("the difference", 420, 600, to=[812, 600], at=A("that difference", off=0.3))]

e = scene("p024")
rails24 = [P([(520, 60), (520, 920)], width=14), P([(1400, 60), (1400, 920)], width=14)]
body = [B([620, 260, 1300, 840], width=8)]
e += [G(rails24 + body, at=0)]
lever0 = [P([(660, 330), (570, 330)], width=8), C(660, 330, 9, width=4, fill="bg")]
lever1 = [P([(660, 330), (575, 290)], width=8), C(660, 330, 9, width=4, fill="bg")]
yank = A("yanks a lever")
e += [P([(570, 60), (570, 330)], width=5, color="accent", at=0), G(lever0, at=0, until=yank + 0.5)]
e += [G(lever1, at=yank + 0.5, dur=0.01), AR((600, 250), (600, 160), width=6, head=20, color="accent", at=yank + 0.5)]
e += [P([(600, 320), (600, 760)], width=4, color="muted", at=A("which pulls up"))]
wedgeL = [P([(540, 860), (600, 860), (600, 780), (540, 860)], width=4, color="accent", fill="accent")]
wedgeR = [P([(1380, 860), (1320, 860), (1320, 780), (1380, 860)], width=4, color="accent", fill="accent")]
e += [G(wedgeL + wedgeR, at=A("steel wedges"), move=[0, -40], dur=1.0, move_at=0.3)]
e += [L("guide rail", 260, 300, to=[506, 300], at=A("guide rails")), L("safety gear", 1640, 690, to=[1390, 800],
                                                                            at=A("the safety gear"))]

e = scene("p025")
b1 = A("like a doorstop")
e += [P([(300, 80), (300, 900)], width=14, at=0), B([420, 240, 760, 740], width=8, at=0),
      P([(318, 760), (400, 760), (400, 600), (318, 760)], width=4, color="accent", fill="accent", at=0.2)]
e += [AR((590, 330), (590, 470), width=8, head=26, at=A("the more the car"), until=A("the car grinds")),
      L("car pushes down", 590, 190, at=A("the more the car"), until=b1)]
door_ = [P([(1000, 820), (1840, 820)], width=8), B([1300, 260, 1350, 800], width=6),
         P([(1240, 820), (1420, 820), (1420, 790), (1240, 820)], width=4, fill="ink")]
e += [G(door_, at=b1, until=A("it's a jolt")), AR((1080, 520), (1270, 520), width=8, head=30, at=A("shoved door"),
                                                  until=A("it's a jolt")),
      L("doorstop", 1600, 700, to=[1420, 800], at=b1 + 0.4, until=A("it's a jolt"))]
e += [G([P([(330, 400 + i * 40), (380, 400 + i * 40)], width=4, color="muted") for i in range(5)], at=A("the car grinds")),
      L("stops within a few metres", 600, 860, size=40, at=A("within a few"))]
jolt = A("it's a jolt")
e += [G(car(380, cx=1450, w=320, h=380, person="stand", ph=280), at=jolt, until=jolt + 1.2),
      G([B([1290, 380, 1610, 760], width=8)], at=jolt + 1.2, dur=0.01)]
e += [SM(1450, 748, 280, "stand", color="accent", angle=-10, at=jolt, until=jolt + 0.6, dur=0.01),
      SM(1450, 748, 280, "stand", color="accent", angle=10, at=jolt + 0.6, until=jolt + 1.2, dur=0.01),
      SM(1450, 748, 280, "cheer", color="accent", at=jolt + 1.2, dur=0.01)]

e = scene("p026")
b3 = A("it's otis's")
plug = [B([300, 300, 420, 400], width=6), P([(330, 300), (330, 250)], width=8), P([(390, 300), (390, 250)], width=8),
        P([(360, 400), (360, 470), (300, 520), (240, 540)], width=6)]
laptop = [B([840, 260, 1080, 420], width=6), P([(800, 460), (1120, 460), (1080, 420), (840, 420), (800, 460)], width=6)]
watcher = [SM(1440, 560, 230, "point_right", allow_overlap=True), B([1520, 300, 1720, 440], width=6), P([(1620, 440), (1620, 500)], width=6),
           P([(1570, 500), (1670, 500)], width=6)]
e += [G(plug, at=0, until=b3), X(340, 380, 120, at=A("no electricity", off=0.3), until=b3)]
e += [G(laptop, at=A("no computer"), until=b3), X(960, 380, 120, at=A("no computer", off=0.3), until=b3)]
e += [G(watcher, at=A("nobody watching"), until=b3), X(1560, 420, 140, at=A("a screen"), until=b3)]
row = [WH(560, 760, 70, width=8, color="accent", spin=0.6), P([(630, 760), (1200, 760)], width=6, color="accent"),
       P([(1220, 820), (1290, 820), (1290, 700), (1220, 820)], width=4, color="accent", fill="accent"),
       P([(1320, 690), (1320, 840)], width=12)]
e += [G(row[:1], at=A("spinning weights")), G(row[1:2], at=A("a rope"), dur=0.8), G(row[2:], at=A("some wedges"))]
e += checklist(760, 220, ticks=[(0, b3 + 0.3), (1, A("fires the brake"))], at=b3, instant=False)
e += [ICON(at=0, dur=0.01, until=b3), SP(1828, 94, 46, at=b3)]

# ---------------- Chapter 5: power + brake
e = scene("p027")
dark = A("the lights go")
e += [G(shaft() + [sheave()] + ropes(330) + [P([(40 + 20, 900), (SX1, 900)], width=1, color="bg")], at=0, dur=0.6)]
e += [G(car(330, number="3"), at=0.2, until=dark)]
cable = [P([(SX1, 880), (1860, 880)], width=14)]
e += [G(cable, at=0.4, until=A("cuts the power", off=0.6)),
      G([P([(SX1, 880), (1500, 880)], width=14), P([(1560, 880), (1860, 880)], width=14),
         P([(1500, 880), (1490, 860)], width=4), P([(1560, 880), (1572, 900)], width=4)], at=A("cuts the power", off=0.6), dur=0.01),
      L("power", 1700, 820, at=0.5)]
e += [slide_in([SC(1530, 720, angle=90, size=150, arm=3)], at=A("cuts the power", off=-0.8), dy=-700, secs=0.8,
               until=A("the lights go"))]
e += [G(car(330, number="3", fill=DARK, mood="surprised") + [SP(890, 362, 14, pulse=False, spin=0)], at=dark, dur=0.01, instant=True)]
e += [P([(760, 330), (720, 330)], width=4, color="muted", dash=10, at=A("stops right")),
      P([(1020, 330), (1200, 330)], width=4, color="muted", dash=10, at=A("stops right")),
      L("doesn't drop an inch", 1500, 330, size=44, at=A("doesn't drop"))]

e = scene("p028")
DR = (1000, 500)
shoes_closed = [B([900, 310, 1100, 346], width=6, fill="ink", allow_overlap=True), B([900, 654, 1100, 690], width=6, fill="ink", allow_overlap=True)]
springs_closed = [P(zigzag(1000, 130, 1000, 310, n=6, amp=26), width=6), P(zigzag(1000, 690, 1000, 870, n=6, amp=26), width=6)]
frame = [P([(900, 128), (1100, 128)], width=10), P([(900, 872), (1100, 872)], width=10)]
e += [G([WH(1000, 500, 150, width=10, groove=False, spokes=0), C(1000, 500, 20, width=6, fill="ink")] + frame, at=0),
      G([B([260, 430, 520, 570], width=8), T("motor", 390, 500, 48), P([(520, 500), (850, 500)], width=10)],
        at=A("next to the motor"))]
op = A("holding it open")
e += [G(shoes_closed + springs_closed, at=A("main brake"), until=op),
      L("springs", 1370, 220, to=[1040, 220], at=A("strong springs"), until=A("engineers call"))]
shoes_open = [B([900, 270, 1100, 306], width=6, fill="ink", allow_overlap=True), B([900, 694, 1100, 730], width=6, fill="ink", allow_overlap=True)]
springs_open = [P(zigzag(1000, 130, 1000, 270, n=6, amp=26), width=6), P(zigzag(1000, 730, 1000, 870, n=6, amp=26), width=6)]
mag = [B([1260, 430, 1460, 570], width=8), T("magnet", 1360, 500, 40),
       P([(1100, 288), (1360, 288), (1360, 430)], width=4, color="muted"), P([(1100, 712), (1360, 712), (1360, 570)], width=4, color="muted")]
bolt = [P([(1550, 410), (1510, 500), (1560, 500), (1520, 590)], width=8)]
fail = A("if the power fails")
e += [G(shoes_open + springs_open, at=op, until=fail + 0.6, dur=0.01), G(mag, at=op, until=fail + 0.8), G(bolt, at=op, until=fail)]
e += [G([B([900, 310, 1100, 346], width=6, fill="accent", color="accent", allow_overlap=True), B([900, 654, 1100, 690], width=6, fill="accent",
                                                                            color="accent", allow_overlap=True)] + springs_closed,
        at=fail + 0.6, dur=0.01)]
e += [T("fail-safe", 1520, 220, 72, color="accent", at=A("fail-safe"))]

e = scene("p029")
e += [G(shaft() + [sheave()], instant=True, until=A("open the doors"))]
stuck = A("you're stuck")
e += [G(ropes(330) + car(330, number="3", fill=DARK, mood="surprised") + [SP(890, 362, 14, pulse=False, spin=0)], instant=True, until=stuck)]
creep = A("creep to")
e += [G(ropes(330) + car(330, number=None, fill=DARK, person="sit", mood="none", ph=200) + [SP(890, 362, 14, pulse=False, spin=0)],
        at=stuck, until=creep, dur=0.01, instant=True)]
batt = [B([850, 290, 930, 326], width=5, color="accent"), B([930, 300, 940, 316], width=3, fill="accent", color="accent"),
        B([856, 296, 900, 320], width=1, fill="accent", color="accent")]
e += [G(batt, at=A("backup battery"), until=creep), L("backup battery", 1500, 300, to=[960, 306], at=A("backup battery"),
                                                         until=A("open the doors"))]
e += [moving_car(330, 120, creep, 2.5, until=A("open the doors"), number=None, fill=DARK, person="sit", mood="none", ph=200,
                 extra=batt)]
e += [P([(SX1, 690), (1500, 690)], width=8, at=creep, until=A("open the doors")),
      T("floor 39", 1380, 650, 36, color="muted", at=creep, until=A("open the doors"))]
od = A("open the doors")
e += [G([B([660, 200, 1260, 880], width=10), P([(480, 880), (1440, 880)], width=8), SM(960, 870, 420, "wave", color="accent"),
         T("39", 960, 150, 48)], at=od, dur=0.4),
      el("doors", xy=[660, 200, 1260, 880], mode="open", at=od, dur=1.5)]

e = scene("p030")
e += [G(shaft() + [sheave()] + governor(loop_color="ink"), instant=True)]
brk = [C(1140, 210, 26, width=6), B([1100, 196, 1112, 226], width=3, fill="ink", allow_overlap=True), B([1168, 196, 1180, 226], width=3, fill="ink", allow_overlap=True),
       P(zigzag(1106, 230, 1106, 300, n=4, amp=10), width=3), P(zigzag(1174, 230, 1174, 300, n=4, amp=10), width=3)]
snipb = A("breaks that brake", off=0.6)
e += [G(brk, instant=True, until=snipb),
      G(brk[:3] + [P([(1106, 230), (1100, 250), (1112, 262)], width=3), P([(1174, 300), (1166, 280), (1182, 270)], width=3)],
        at=snipb, dur=0.01)]
e += [slide_in([SC(1260, 250, size=130, angle=180, arm=4)], at=A("now the saboteur"), dx=700, secs=0.9, until=A("your car is"))]
drift = A("drift down")
full = A("full of people")
e += [G(ropes(330) + car(330), instant=True, until=full),
      G(ropes(330) + car(330, crowd=True), at=full, until=drift, dur=0.01, instant=True)]
grab = A("grabs the rails")
e += [moving_car(330, 200, drift, grab - drift, motion="in", crowd=True, until=None)]
e += [G(cw_rope(700, ytop=-400) + [B([1020, 700 + i * 40, 1080, 736 + i * 40], width=3, fill=GREY, color=GREY) for i in range(5)],
        at=drift, move=[0, -200], dur=grab - drift, motion="in", instant=True, clip=CLIP)]
e += [WH(745, 130, 30, width=6, spin=1.5, at=A("the governor spins")), WH(745, 880, 30, width=6, spin=1.5, at=A("the governor spins"))]
for x, s in ((790, -1), (990, 1)):
    e += [P([(x, 770), (x + s * 26, 770), (x, 730), (x, 770)], width=3, color="accent", fill="accent", at=grab)]

e = scene("p031")
PX0, PX1, PB = 380, 1540, 880
pit = [P([(PX0, 60), (PX0, PB)], width=10), P([(PX1, 60), (PX1, PB)], width=10), P([(PX0, PB), (PX1, PB)], width=10),
       P([(PX0, PB), (PX1, PB), (PX1, PB + 40), (PX0, PB + 40)], width=1, color=GREY, fill=GREY)]
e += [G(pit, at=0.2, dur=0.6), L("pit", 1720, 760, to=[1550, 860], at=A("the pit"))]
spring_b = [P(zigzag(700, PB, 700, 620, n=7, amp=60), width=10), B([600, 596, 800, 620], width=6, fill="ink")]
piston = [B([1150, 640, 1290, PB], width=8), P([(1220, 640), (1220, 470)], width=14), B([1130, 446, 1310, 470], width=6, fill="ink"),
          P([(1220, 700), (1196, 750), (1220, 770), (1244, 750), (1220, 700)], width=4, fill="ink")]
e += [G(spring_b, at=A("big springs")), G(piston, at=A("oil-filled pistons")),
      L("buffers", 960, 300, at=A("cushion a car")),
      P([(960, 330), (720, 580)], width=4, color="muted", at=A("cushion a car")),
      P([(960, 330), (1200, 430)], width=4, color="muted", at=A("cushion a car"))]

e = scene("p032")
e += [G(pit + spring_b + piston, instant=True)]
e += [G([B([560, 200, 840, 440], width=8)], at=A("buffers are built"), move=[0, 150], dur=2.5, motion="out"),
      L("a bit too fast", 980, 160, at=A("a bit too"))]
e += [P([(1420, 860), (1420, 150)], width=5, color="muted", dash=16, at=A("not one that"), dur=1.0),
      T("floor 40", 1420, 100, 48, at=A("forty floors"))]
para = [P([(860 + i * 10, 520 - 60 * math.sin(math.pi * i / 20)) for i in range(21)], width=6),
        P([(860, 520), (960, 640)], width=3), P([(960, 460), (960, 640)], width=3), P([(1060, 520), (960, 640)], width=3)]
e += [G(para, at=A("not a parachute")), X(960, 550, 110, at=A("not a parachute", off=0.5))]

e = scene("p033")
calm = A("on the twenty-eighth")
e += checklist(760, 380, ticks=[(0, None), (1, None), (2, None)], color="muted", tick_color="muted", instant=True, until=A("but once"))
e += [T("a true story", 960, 480, 56, color="muted", at=A("but once", off=0.5), until=calm)]
cal = [B([180, 300, 580, 640], width=8), P([(180, 380), (580, 380)], width=6), C(280, 300, 14, width=5, allow_overlap=True), C(480, 300, 14, width=5, allow_overlap=True),
       T("28 July\n1945", 380, 510, 60)]
e += [G(cal, at=calm)]
esb = [B([1060, 720, 1560, 900], width=6), B([1120, 560, 1500, 720], width=6), B([1180, 250, 1440, 560], width=6),
       B([1230, 180, 1390, 250], width=6), B([1270, 130, 1350, 180], width=6), P([(1310, 130), (1310, 60)], width=6)]
esb += [P([(1210 + i * 40, 280), (1210 + i * 40, 540)], width=2, color="muted") for i in range(6)]
e += [G(esb, at=A("a b twenty-five"), dur=1.0), L("Empire State Building", 760, 820, to=[1055, 820], size=40, at=A("empire state"))]
fog = [P([(1000 + i * 30, 300 + 10 * math.sin(i)) for i in range(22)], width=18, color=GREY),
       P([(1060 + i * 30, 360 + 10 * math.cos(i)) for i in range(20)], width=18, color=GREY)]
e += [G(fog, at=A("lost in fog"))]
e += [C(1400, 330, 14, width=5, color="muted", fill="muted", at=A("flew into"))]

e = scene("p034")
card = A("fourteen people")
e += [G(esb + fog + [C(1400, 330, 14, width=5, color="muted", fill="muted")], instant=True, until=card),
      L("floor 79", 760, 330, to=[1170, 330], at=A("seventy-ninth"), until=card)]
e += [G([B([620, 300, 1300, 600], width=6), T("14 lives lost", 960, 450, 76)], at=card, until=A("among those"))]
port = A("betty lou oliver")
portrait = [B([760, 140, 1160, 720], width=6), SM(960, 690, 440, "stand", mood="smile"),
            B([914, 232, 1006, 256], width=3, fill="ink", allow_overlap=True), P([(1000, 256), (1046, 266)], width=8)]
e += [G(portrait, at=A("among those", off=0.4), dur=0.8), L("Betty Lou Oliver, 20", 960, 800, size=52, at=port)]

e = scene("p035")
b2 = A("no one realised")
e += [G([B([660, 200, 1260, 880], width=10), P([(480, 880), (1440, 880)], width=8)], at=0.2, until=b2)]
e += [el("doors", xy=[660, 200, 1260, 880], mode="close", at=A("put her in"), dur=2.0, until=b2)]
e += [G(shaft(x0=760, x1=1160), at=b2, dur=0.6),
      G([P([(946, 60), (946, 140)], width=4), P([(954, 60), (954, 120), (972, 140)], width=4), P([(946, 140), (930, 160)], width=4)],
        at=A("badly damaged"))]
e += [AR((960, 200), (960, 880), width=10, head=40, at=A("the car fell"), dur=2.0),
      L("about 75 floors", 1450, 820, to=[1170, 860], at=A("seventy-five floors"))]

e = scene("p036")
e += [C(960, 430, 300, width=6, color="accent", at=0.2, dur=1.0, allow_overlap=True), C(960, 430, 330, width=3, color="accent", at=0.6, dur=1.0, allow_overlap=True),
      G([SM(960, 690, 440, "stand"), B([914, 232, 1006, 256], width=3, fill="ink", allow_overlap=True), P([(1000, 256), (1046, 266)], width=8)], at=0)]
e += [L("survived", 960, 820, size=56, at=A("she survived", off=0.3))]
book = [B([1460, 300, 1700, 560], width=8), P([(1490, 300), (1490, 560)], width=4),
        P([(1640, 560), (1640, 640), (1660, 615), (1680, 640), (1680, 560)], width=5, fill="bg"),
        P([(1530, 380), (1660, 380)], width=3, color="muted"), P([(1530, 420), (1660, 420)], width=3, color="muted")]
e += [G(book, at=A("guinness"))]
e += [L("longest survived fall", 1580, 220, size=36, at=A("the longest fall"))]

e = scene("p037")
e += checklist(760, 360, ticks=[(0, None), (1, None), (2, None)], color="muted", tick_color="muted", instant=False, at=0)
e += [B([700, 280, 1300, 640], dash=22, width=6, at=A("several together"), dur=1.0),
      L("all at once", 1000, 720, at=A("several together", off=0.5))]
e += [T("?", 1480, 460, 160, color="muted", at=A("isn't fully"))]

e = scene("p038")
e += [G(shaft(x0=560, x1=1360, top=60, bot=880), at=0, dur=0.6)]
coilc = []
for k in range(7):
    cy = 860 - k * 14
    coilc.append(P([(760 + 200 * math.cos(a / 20 * math.pi * 2) * (1 - k * 0.06),
                     cy + 26 * math.sin(a / 20 * math.pi * 2)) for a in range(21)], width=5))
e += [G(coilc, at=A("the broken cable"), dur=1.4), L("coiled cable", 760, 690, at=A("coiled spring"))]
e += [G([AR((1160, 860), (1160, 640), width=6, color="muted", head=22), AR((1240, 860), (1240, 620), width=6, color="muted", head=22),
         AR((1080, 860), (1080, 660), width=6, color="muted", head=22)], at=A("air squeezed")),
      L("air?", 1160, 560, at=A("air squeezed", off=0.4))]
e += [T("probably a mix", 960, 200, 64, at=A("may have slowed"))]

e = scene("p039")
e += [G(stamp("MYTH: air cushion", 520, 380, 56), at=A("one is that"))]
e += [G(shaft(x0=1180, x1=1620, top=80, bot=900, hatch=False) + [P([(1400, 80), (1400, 420)], width=6)] +
        car(420, cx=1400, w=240, h=240, person=False), at=A("in most shafts"), dur=0.6)]
e += [G([AR((1205, 860), (1205, 300), width=6, color="muted", head=22), AR((1595, 860), (1595, 300), width=6, color="muted", head=22)],
        at=A("air escapes"), dur=1.0)]
e += [X(520, 380, 130, at=A("nothing you could"))]

e = scene("p040")
e += [G(stamp("MYTH: jump at the end", 960, 180, 52), at=0.2), X(960, 180, 120, at=A("busted it"))]
lie = A("lie flat")
e += [AR((800, 330), (800, 820), width=14, head=44, at=A("barely dents"), until=lie), L("fall speed", 540, 560, at=A("barely dents"), until=lie),
      AR((1140, 820), (1140, 770), width=14, head=30, at=A("the speed of"), until=lie), L("jump", 1300, 790, at=A("the speed of"),
                                                                                     until=lie)]
e += [G([B([520, 400, 1400, 860], width=8), SM(1150, 836, 360, "stand", angle=-90, mood="smile")], at=lie)]
e += [L("very unlikely", 1640, 460, size=40, at=A("almost certainly"))]

# ---------------- Chapter 7: twist
e = scene("p041")
e += [G(shaft() + [sheave()] + ropes(330) + car(330, number="3"), at=0, dur=0.6)]
up = A("rather go up")
e += [AR((1500, 300), (1500, 820), width=14, head=44, at=A("talk of falling"), until=up),
      X(1500, 560, 120, at=A("doesn't really want"), until=up)]
e += [AR((1500, 820), (1500, 260), width=22, head=56, color="accent", at=up), T("UP", 1650, 540, 96, color="accent", at=up + 0.3)]

e = scene("p042")
e += [G(shaft() + [sheave()], instant=True)]
trace = [(890, 330), (890, 150)] + [(970 - 80 * math.cos(a / 12 * math.pi), 150 - 80 * math.sin(a / 12 * math.pi)) for a in range(13)] + [(1050, 560)]
opp = A("always moving")
e += [G(ropes(330) + car(330, number="3"), instant=True, until=opp)]
e += [P(trace, width=8, color="accent", at=A("follow them"), dur=2.5, until=opp)]
e += [P([(1012, 156), (1214, 156), (1214, 914), (1012, 914)], width=1, color="#E2DDD1", fill="#E2DDD1", at=A("hidden side")),
      G(cw_rope(560) + cw(560), at=A("a counterweight"), until=opp), L("counterweight", 1560, 660, to=[1090, 660], at=A("a counterweight", off=0.3))]
e += [moving_car(330, -60, opp, 3.0, number="3"),
      G(cw_rope(560, ytop=-600) + cw(560), at=opp, move=[0, 60], dur=3.0, instant=True, clip=CLIP),
      AR((560, 640), (560, 380), width=10, head=32, at=opp), AR((1380, 380), (1380, 640), width=10, head=32, at=opp)]

e = scene("p043")
fulc = [P([(880, 860), (960, 712), (1040, 860), (880, 860)], width=8), P([(300, 860), (1620, 860)], width=8), C(960, 712, 12, width=4, fill="ink")]
lvl = P([(420, 700), (1500, 700)], width=12)
carS = [B([480, 500, 720, 694], width=8)]
iron = [B([1260, 660 - 40 * i, 1440, 694 - 40 * i], width=3, fill="ink") for i in range(4)]
e += [G(fulc + [lvl] + carS + iron, at=0, dur=0.8)]
e += [L("car + 40-50% load", 1350, 450, to=[1350, 535], at=A("plus about forty"))]
e += [G([B([140, 740, 340, 840], width=6), T("motor", 240, 790, 36), AR((340, 760), (410, 712), width=6, head=20, color="accent")],
        at=A("so the motor")), L("gentle nudge", 280, 640, size=40, at=A("tips the balance"))]

e = scene("p044")
e += [G(fulc, instant=True)]
tip = A("the counterweight is the heavier")
steps = 5
for i in range(steps + 1):
    f = i / steps
    a0 = (tip + 0.2 * (i - 1)) if i else None
    a1 = tip + 0.2 * i if i < steps else None
    dy = 80 * f
    e += [P([(420, 700 - dy), (1500, 700 + dy)], width=12, at=a0, until=a1, dur=0.01)]
e += [G(carS, instant=True, at=None, move=[0, -70], dur=tip + 1.0, move_at=tip, motion="linear")]
e += [G(iron, instant=True, move=[0, 70], dur=tip + 1.0, move_at=tip, motion="linear")]
big = [P([(330, 140), (250, 300), (330, 300), (260, 460)], width=12)]
small = [P([(330, 220), (300, 280), (330, 280), (304, 340)], width=8)]
e += [G(big, at=0, until=1.4), G(small, at=1.4), L("less energy", 320, 410, at=1.4)]
e += [SM(600, 624, 150, "stand", color="accent", mood="smile", at=A("like you alone"), allow_overlap=True),
      L("you, alone", 600, 380, to=[600, 450], at=A("like you alone", off=0.3))]

e = scene("p045")
e += [G(shaft(gap_left=(600, 800)) + [sheave()] + [P([(400, 800), (SX0, 800)], width=8)], instant=True)]
motor = [B([1090, 76, 1200, 140], width=5), T("M", 1145, 108, 36), P([(1050, 108), (1090, 108)], width=6),
         C(1140, 210, 22, width=5), B([1104, 198, 1114, 222], width=3, fill="ink", allow_overlap=True),
         B([1166, 198, 1176, 222], width=3, fill="ink", allow_overlap=True)]
e += [G(motor, at=0.2)]
e += [G(ropes(560) + car(560, person=False), at=0, until=A("doesn't fall")),
      SM(CARX, 788, 173, "stand", color="accent", at=0, until=A("you step out")),
      G(cw_rope(300) + cw(300), at=0, until=A("doesn't fall"))]
e += walk(890, 520, 790, 180, A("you step out"), 1.4, color="accent", flip=True)
e += [slide_in([SC(1260, 250, size=150, angle=180, arm=4)], at=A("goes to work"), dx=700, secs=0.9,
               until=A("doesn't fall"))]
e += [X(1145, 108, 44, color="ink", width=8, at=A("the motor and")), X(1140, 210, 30, color="ink", width=6, at=A("the brake"))]
go = A("the counterweight sinks")
e += [moving_car(560, -260, go, 3.5, motion="in", person=False, extra=[]),
      G(cw_rope(300, ytop=-500) + cw(300), at=go, move=[0, 260], dur=3.5, motion="in", instant=True, clip=CLIP)]
e += [G(ropes(560) + car(560, person=False), at=A("doesn't fall"), until=go, dur=0.01, instant=True),
      G(cw_rope(300) + cw(300), at=A("doesn't fall"), until=go, dur=0.01, instant=True)]
e += [AR((1440, 820), (1440, 240), width=22, head=56, color="accent", at=A("dragged up")),
      T("UP", 1600, 520, 96, color="accent", at=A("dragged up", off=0.3))]

e = scene("p046")
e += [P([(520, 60), (520, 920)], width=14, at=0)]
wedges46 = [P([(540, 860), (600, 860), (600, 760), (540, 860)], width=4, color="accent", fill="accent")]
e += [G(wedges46, at=A("safety wedges")), L("safety wedges", 300, 640, to=[540, 800], at=A("safety wedges", off=0.3))]
e += [AR((1300, 280), (1300, 520), width=12, head=36, at=A("going down")), G([tick(1380, 400, 1.6)], at=A("going down", off=0.4))]
e += [AR((1600, 520), (1600, 280), width=12, head=36, at=A("racing up", off=-1.0)), X(1690, 400, 50, at=A("racing up", off=-0.6))]
e += [G([B([640, 560, 1000, 880], width=8), T("empty car", 820, 720, 40, color="muted")], at=0.2, move=[0, -480],
        dur=END() - 0.4, move_at=A("for a long time") - 0.2, motion="in", instant=True)]

e = scene("p047")
book2 = [B([180, 200, 470, 520], width=6), B([490, 200, 780, 520], width=6)] + \
        [P([(220, 260 + 40 * i), (430, 260 + 40 * i)], width=3, color="muted") for i in range(6)] + \
        [P([(530, 260 + 40 * i), (740, 260 + 40 * i)], width=3, color="muted") for i in range(6)]
e += [G(book2, at=0.2), T("safety code, by about 2000", 480, 120, 52, at=0.4)]
ms = shaft(x0=1240, x1=1640, top=80, bot=620, hatch=False)
e += [G(ms + [P([(1440, 80), (1440, 140)], width=1, color=SHADE)], at=0.3)]
up_c = A("ascending overspeed")
stopt = A("going up too", off=0.8)
mini_clip = [1244, 84, 1636, 616]
e += [G([P([(1430, 380), (1430, -600)], width=4), P([(1450, 380), (1450, -600)], width=4), B([1340, 380, 1540, 560], width=8)],
        at=0.3, move=[0, -200], dur=stopt - 0.3, move_at=up_c - 0.3, motion="out", instant=True, clip=mini_clip)]
e += [B([1410, 140, 1470, 176], width=4, fill="accent", color="accent", at=stopt - 0.4)]
e += [AR((1720, 520), (1720, 260), width=8, head=26, color="muted", at=up_c, until=stopt)]
icons = []
e += [G([P([(330, 700), (330, 900)], width=5), P([(360, 700), (360, 900)], width=5), P([(390, 700), (390, 900)], width=5),
         B([300, 780, 420, 820], width=4, fill="accent", color="accent")], at=A("gripping the ropes"))]
e += [G([P([(960, 690), (960, 910)], width=12), P([(974, 780), (1010, 780), (974, 720), (974, 780)], width=3, fill="ink"),
         P([(974, 800), (1010, 800), (974, 860), (974, 800)], width=3, fill="ink")], at=A("the rails"))]
e += [G([WH(1560, 790, 90, width=8), B([1520, 680, 1600, 700], width=4, fill="ink", allow_overlap=True), B([1520, 880, 1600, 900], width=4, fill="ink", allow_overlap=True)],
        at=A("the drive wheel"))]

e = scene("p048")
fr48 = [B([560, 200, 1160, 880], width=10), P([(380, 880), (1340, 880)], width=8)]
e += [G(fr48 + [P([(600, 600), (1120, 600)], width=5, color="muted")], at=0.2),
      el("doors", xy=[560, 200, 1160, 880], mode="open", at=0.4, dur=1.6)]
lock = [B([1300, 440, 1440, 560], width=6, fill="ink"), P([(1320, 440), (1320, 400), (1340, 376), (1400, 376), (1420, 400), (1420, 440)], width=8)]
e += [G(lock, at=A("guard against")), L("stay put", 1370, 640, at=A("moving away"))]
b2 = A("falling had")
e += [G([tick(1260, 200, 1.4, color="muted"), text_left("falling", 1340, 200, 56, color="muted")], at=b2)]
e += [AR((1640, 840), (1640, 300), width=22, head=56, color="accent", at=A("the bigger worry")),
      T("UP", 1780, 560, 72, color="accent", at=A("the bigger worry", off=0.3))]

# ---------------- Chapter 8: what hurts people
e = scene("p049")
e += [T("?", 960, 460, 240, color="muted", at=0.3, until=A("in the united"))]
e += [G([B([460, 140, 1460, 820], width=6, fill="#FFFFFF"), T("US, per year", 960, 220, 56)], at=A("in the united"))]
e += [G([B([700, 300, 820, 460], width=5), P([(760, 300), (760, 460)], width=3)], at=A("elevators and")),
      T("+", 960, 380, 72, at=A("and escalators")),
      G([P([(1100, 460), (1140, 460), (1140, 430), (1170, 430), (1170, 400), (1200, 400), (1200, 370), (1230, 370), (1230, 340)], width=6),
         P([(1100, 470), (1250, 320)], width=3, color="muted")], at=A("and escalators"))]
e += [B([620, 520, 1300, 590], width=5, fill="ink", at=A("kill around"), dur=1.0), T("about 30 deaths", 960, 660, 60, at=A("thirty people")),
      T("older estimate", 960, 750, 36, color="muted", at=A("an older study"))]

e = scene("p050")
grid = []
for r_ in range(9):
    for c_ in range(24):
        x, y = 120 + c_ * 72, 110 + r_ * 80
        grid.append(P([(x, y), (x + 30, y), (x + 30, y + 42), (x, y + 42), (x, y)], width=3, color="muted"))
        grid.append(P([(x + 15, y), (x + 15, y + 42)], width=2, color="muted"))
e += [G(grid, at=0, until=A("but look"), dur=1.2)]
e += [G([B([560, 400, 1360, 520], width=6, fill="bg"), T("billions of rides", 960, 460, 64)], at=A("billions of"), until=A("but look"))]
e += [G(shaft(x0=820, x1=1100, top=140, bot=820, hatch=False) + [B([880, 220, 1040, 360], width=6),
                                                                  AR((960, 400), (960, 700), width=10, head=32)],
        at=A("it's almost never")), X(960, 480, 220, at=A("plunging down"))]

e = scene("p051")
e += [G([B([200, 240, 600, 880], width=8, fill=DARK), P([(120, 880), (680, 880)], width=8)], at=0.2)]
bar = [B([160, 540, 640, 590], width=5, fill="bg"), P([(200, 590), (200, 880)], width=6), P([(600, 590), (600, 880)], width=6)]
for i in range(8):
    bar.append(P([(176 + i * 60, 588), (206 + i * 60, 542)], width=12))
e += [G(bar, at=A("open shaft"))]
e += [G([B([820, 300, 900, 520], width=6), B([910, 300, 990, 520], width=6),
         WH(1040, 620, 60, width=6, spokes=6, groove=False)] +
        [P([(1040 + math.cos(a / 8 * 2 * math.pi) * 60, 620 + math.sin(a / 8 * 2 * math.pi) * 60),
            (1040 + math.cos(a / 8 * 2 * math.pi) * 80, 620 + math.sin(a / 8 * 2 * math.pi) * 80)], width=12) for a in range(8)],
        at=A("caught by doors"))]
e += [G([B([1440, 260, 1780, 740], width=8), P([(1200, 790), (1440, 790)], width=8), P([(1440, 740), (1440, 790)], width=4, color="accent")]
        + walk(1600, 1340, 784, 260, A("simple trips"), 1.6, color="ink", flip=True)[:0], at=A("simple trips"))]
e += [SM(1320, 784, 260, "walk", mood="surprised", at=A("simple trips", off=0.3)),
      G([B([1200, 380, 1390, 480], width=5), T("watch\nyour step", 1295, 430, 30)], at=A("above or below"))]

e = scene("p052")
e += [G([B([810, 280, 1110, 720], width=8), P([(960, 280), (960, 720)], width=5), P([(600, 760), (1320, 760)], width=8)], at=0),
      B([786, 256, 1134, 744], width=5, color="accent", at=0.6, dur=1.0)]
e += [G([B([810, 724, 1110, 756], width=1, fill=GREY, color=GREY)], at=A("it's the gap")), L("gap", 960, 840, at=A("it's the gap"))]
e += [G([B([1320, 200, 1640, 760], width=6, fill=GREY, color="muted")], at=A("the open shaft")),
      L("open shaft", 1480, 150, size=44, at=A("the open shaft"))]
e += [WH(450, 330, 90, width=8, color="muted", spin=0.3, at=A("moving machinery")),
      L("machinery", 450, 480, size=44, at=A("moving machinery"))]
bulb = [C(960, 130, 50, width=6), P([(940, 180), (980, 180)], width=6), P([(944, 196), (976, 196)], width=6),
        P([(940, 120), (960, 145), (980, 120)], width=3, color="accent")]
e += [G(bulb, at=A("one practical"))]

e = scene("p053")
e += [G([B([140, 160, 760, 880], width=8)], at=0)]
e += [SM(400, 860, 380, "stand", color="accent", at=0.2, until=A("press the"))]
e += [SM(400, 860, 380, "point_right", color="accent", at=A("press the"), dur=0.01)]
panel = [B([590, 480, 700, 680], width=6), P([(625, 590), (630, 545), (645, 535), (660, 545), (665, 590), (625, 590)], width=4, fill="accent",
                                             color="accent"), C(645, 598, 6, width=3, fill="accent", color="accent")]
e += [G(panel, at=A("the alarm"))]
e += [G([B([880, 320, 1020, 560], width=6), B([895, 345, 1005, 520], width=3), C(950, 540, 8, width=3)], at=A("use your phone"))]
e += [G(bubble("we're coming", 1260, 230, (1020, 340)), at=A("wait for help"))]
e += [G([B([1160, 600, 1260, 880], width=5), B([1340, 600, 1440, 880], width=5), SM(1300, 880, 230, "shrug", mood="none")], allow_overlap=True,
        at=A("never pry")), X(1300, 740, 120, at=A("never pry", off=0.6))]
e += [G([P([(1520, 620), (1600, 620)], width=6), P([(1700, 620), (1780, 620)], width=6), P([(1520, 620), (1520, 880)], width=6),
         P([(1780, 620), (1780, 880)], width=6), SM(1650, 760, 230, "cheer", mood="none")], at=A("climb out")),
      X(1650, 680, 120, at=A("climb out", off=0.6))]

e = scene("p054")
b3 = A("it's usually")
alarm = [B([160, 140, 300, 280], width=6), C(230, 210, 40, width=5), T("FIRE", 230, 320, 32)]
st = [(380, 420)]
for i in range(6):
    x, y = st[-1]
    st += [(x + 80, y), (x + 80, y + 70)]
e += [G(alarm, at=A("in a fire"), until=b3), G([P(st, width=6)], at=A("take the stairs"), until=b3)]
e += [G([SM(410, 418, 200, "walk", mood="none")], at=A("take the stairs", off=0.3), move=[400, 350], dur=5, motion="linear", instant=True,
        until=b3)]
e += [G([B([1260, 320, 1600, 880], width=8), el("doors", xy=[1260, 320, 1600, 880], mode="closed"), P([(1140, 880), (1720, 880)], width=8),
         B([1220, 180, 1640, 270], width=5), T("do not use in fire", 1430, 225, 36)], at=A("not the elevator"), until=b3)]
e += [G([B([780 - 90 + 30 * i, 340 - 90 + 30 * i, 1140 + 90 - 30 * i, 820 + 90 - 30 * i], width=4, color="accent")
         for i in range(3)], at=b3, dur=1.0),
      G([B([810, 360, 1110, 800], width=8), SM(960, 790, 280, "stand", color="accent")], at=b3)]

# ---------------- Chapter 9: payoff
e = scene("p055")
CT = 400


def full_shaft(cartop=CT, cwtop=520, layers=()):
    els = shaft() + [sheave()] + governor(loop_color="ink") + ropes(cartop) + car(cartop, number="3")
    els += cw_rope(cwtop) + cw(cwtop)
    els += [C(1150, 214, 24, width=5), B([1112, 200, 1122, 228], width=3, fill="ink", allow_overlap=True), B([1178, 200, 1188, 228], width=3, fill="ink", allow_overlap=True)]
    els += [P(zigzag(890, 916, 890, 840, n=4, amp=24), width=5), P(zigzag(1050, 916, 1050, 860, n=3, amp=18), width=5)]
    return els


lit = {
    "ropes": ropes(CT, color="accent", width=4),
    "gov": [WH(745, 130, 30, width=7, color="accent", spin=0.5), P([(715, 130), (715, 880)], width=4, color="accent"),
            P([(775, 130), (775, 880)], width=4, color="accent"), WH(745, 880, 30, width=7, color="accent", spin=0.5)],
    "wedges": [P([(790, CT + 240), (764, CT + 240), (790, CT + 200), (790, CT + 240)], width=3, color="accent", fill="accent"),
               P([(990, CT + 240), (1016, CT + 240), (990, CT + 200), (990, CT + 240)], width=3, color="accent", fill="accent")],
    "brake": [C(1150, 214, 24, width=6, color="accent"), B([1112, 200, 1122, 228], width=3, fill="accent", color="accent", allow_overlap=True),
              B([1178, 200, 1188, 228], width=3, fill="accent", color="accent", allow_overlap=True)],
    "buffers": [P(zigzag(890, 916, 890, 840, n=4, amp=24), width=6, color="accent"), P(zigzag(1050, 916, 1050, 860, n=3, amp=18), width=6, color="accent")],
    "cw": [B([1020 - 6, 520 - 6, 1080 + 6, 520 + 200 + 2], width=5, color="accent")],
}
order = [("ropes", "the steel ropes", "steel ropes"), ("gov", "the spinning governor", "governor"),
         ("wedges", "the wedges waiting", "safety wedges"), ("brake", "the brake that", "brake"),
         ("buffers", "the buffers", "buffers"), ("cw", "and the counterweight", "counterweight")]
e += [G(full_shaft(), at=0, dur=1.0)]
times = [A(ph) for _, ph, _ in order] + [END()]
for i, (k, ph, name) in enumerate(order):
    e += [G(lit[k], at=times[i], dur=0.6)]
    e += [T(name, 1560, 470, 60, color="accent", at=times[i], until=times[i + 1] if i < 5 else times[i] + 2.6)]
e += [C(890, 520, 230, width=4, color="accent", at=A("pulling the other", off=0.2), dur=1.0, allow_overlap=True),
      C(890, 520, 300, width=3, color="accent", at=A("pulling the other", off=0.6), dur=1.0, allow_overlap=True)]

e = scene("p056")
lit_all = ropes(CT + 180, color="accent", width=4) + [x for k in ("gov", "brake", "buffers") for x in lit[k]]
arrive = 2.2
e += [G(shaft(gap_left=(560, 820)) + [sheave()] + governor(loop_color="ink") + [P([(380, 820), (SX0, 820)], width=8)], instant=True)]
e += [moving_car(CT, 180, 0, arrive, motion="out", number="3", until=A("and you step", off=0.2))]
e += [G(ropes(CT + 180) + car(CT + 180, number=None, person=False), at=A("and you step", off=0.2), dur=0.01, instant=True)]
e += walk(890, 520, 810, 180, A("and you step", off=0.2), 1.5, until=A("so what actually"), flip=True)
e += [SM(520, 810, 180, "point_right", color="accent", at=A("so what actually"))]
e += [G(cw_rope(520 - 180) + cw(520 - 180), at=0, dur=0.01, instant=True)]
glow_t = A("a stack of")
e += [G([x for x in lit_all] + [B([1014, 334, 1086, 542], width=5, color="accent")] +
        [P([(790, CT + 420), (764, CT + 420), (790, CT + 380), (790, CT + 420)], width=3, color="accent", fill="accent"),
         P([(990, CT + 420), (1016, CT + 420), (990, CT + 380), (990, CT + 420)], width=3, color="accent", fill="accent")],
        at=glow_t, dur=1.0)]
e += [L("a stack of backups", 1560, 430, size=56, at=glow_t)]
e += [G([AR((890, 540), (890, 400), width=12, head=36, color="accent")],
        at=A("run away up"), move=[0, -620], dur=END() - A("run away up"), motion="in", instant=True)]

e = scene("p057")
e += [slide_in([SC(1760, 260, size=180, angle=180, arm=3, open=26)], at=0, dx=500, secs=0.8, until=A("subscribe"))]
e += [G([SC(1760, 260, size=180, angle=180, arm=0, snip=False, open=8)], at=A("subscribe"), move=[0, 600], dur=1.0,
        motion="in", instant=True)]
e += [G([B([1140, 620, 1520, 740], width=8), T("subscribe", 1330, 680, 56)], at=A("subscribe"))]
e += walk(300, 1000, 860, 300, A("subscribe", off=0.2), END() - A("subscribe") - 0.4, color="accent")

if MISSING:
    raise SystemExit("phrases not found:\n  " + "\n  ".join(MISSING))
out = EP / "scenes.json"
out.write_text(json.dumps(S, indent=1))
missing = [p["id"] for p in SCRIPT["paragraphs"] if p["id"] not in S]
print(f"wrote {out} with {len(S)} scenes; missing: {missing}")
