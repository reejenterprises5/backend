#!/usr/bin/env python3
"""Episode 2 scene builder: writes scenes.json (next to this file) from the Visual notes in
script.json, timed to the FINAL voice (work/timing.json). Based on the Episode 3 generator
template. Times are seconds after each paragraph's speech starts; A("phrase") = when that
phrase is spoken (word-proportional, the same maths as render_scenes).

    python3 episodes/ep02-how-batteries-work/build_scenes.py
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parents[1] / "pipeline"))
from stickman import POSES, _pt, shift_element, text_bbox  # noqa: E402

SCRIPT = json.loads((EP / "script.json").read_text())
TIMING = json.loads((EP / "work" / "timing.json").read_text())
SEG = {s["id"]: s for s in TIMING["segments"]}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


WORDS = {p["id"]: [norm(w) for w in p["tts_text"].split()] for p in SCRIPT["paragraphs"]}
S: dict = {}
MISSING: list = []
CUR = None

SHADE, GREY, WASH, LIT = "#ECE8DE", "#BDB8AC", "#E2DED3", "#FFD9B8"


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
def P(points, width=8, **kw): return el("path", points=[[round(a, 1), round(b, 1)] for a, b in points], width=width, **kw)
def B(xy, **kw): return el("box", xy=[round(v, 1) for v in xy], **kw)
def C(x, y, r, **kw): return el("circle", x=x, y=y, r=r, **kw)
def AR(a, b, **kw): return el("arrow", **{"from": list(a)}, to=list(b), **kw)
def X(x, y, r=80, **kw): return el("cross", x=x, y=y, r=r, allow_overlap=True, **kw)
def SM(x, y, h, pose="stand", **kw): return el("stickman", x=x, y=y, h=h, pose=pose, **kw)
def SP(x, y, r=40, **kw): return el("spark", x=x, y=y, r=r, **kw)
def WH(x, y, r, **kw): return el("wheel", x=x, y=y, r=r, **kw)


def G(children, at=None, until=None, **kw):
    return el("group", children=children, at=at, until=until, **kw)


def slide_in(children, at, dx=0, dy=0, secs=1.0, until=None, **kw):
    """children are drawn at their final place; they slide in from (dx, dy) away."""
    start = [shift_element(c, dx, dy) for c in children]
    return G(start, at=at, until=until, move=[-dx, -dy], dur=secs, instant=True, **kw)


def mover(children, at, dx, dy, secs, until=None, motion="out", move_at=0, **kw):
    """children drawn where they are and moved by (dx, dy) over secs (after move_at)."""
    return G(children, at=at, until=until, move=[dx, dy], dur=secs + move_at, move_at=move_at,
             motion=motion, instant=True, **kw)


def hold(g):
    """Split a sliding group into the slide itself and a still copy at the end position. The layout check
    treats a sliding group's start copy as on screen for the group's whole life; this keeps it honest."""
    t_end = round(g["at"] + g["dur"], 2)
    dx, dy = g["move"]
    still = G([shift_element(c, dx, dy) for c in g["children"]], at=t_end, until=g.get("until"), instant=True, dur=0.01)
    for k in ("clip", "allow_overlap"):
        if k in g:
            still[k] = g[k]
    g = dict(g, until=t_end)
    return [g, still]


def travel(children, pts, at, speed=500, until=None, hold=True, **kw):
    """Move children (drawn around pts[0]) along the polyline pts. Returns (elements, arrival time)."""
    els, t = [], at
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        secs = max(0.15, math.dist((x0, y0), (x1, y1)) / speed)
        ch = [shift_element(c, x0 - pts[0][0], y0 - pts[0][1]) for c in children]
        els.append(G(ch, at=round(t, 2), until=round(t + secs, 2), move=[x1 - x0, y1 - y0], dur=secs,
                     motion="linear", instant=True, **kw))
        t += secs
    if hold:
        ch = [shift_element(c, pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) for c in children]
        els.append(G(ch, at=round(t, 2), until=until, instant=True, dur=0.01, **kw))
    return els, round(t, 2)


def hand(x, y, h, pose="stand", side="r", flip=False):
    """Screen position of a stickman's hand (after draw-in)."""
    po = dict(POSES[pose])
    if flip:
        po = {k: -v for k, v in po.items()}
    sh = (x, y - h * 0.75)
    up, low = ("ru", "rl") if side == "r" else ("lu", "ll")
    return _pt(_pt(sh, po[up], h * 0.2), po[low], h * 0.2)


def dot(x, y, r=13, color="accent", **kw):
    """Filled dot (an electron)."""
    pts = [(x + r * math.cos(a * math.pi / 6), y + r * math.sin(a * math.pi / 6)) for a in range(13)]
    return P(pts, width=2, color=color, fill=color, **kw)


def lee(x, y, h=220, pose="stand", mood="smile", label=True, plus=False, electron=False, flip=False, **kw):
    """Lee: the orange lithium stickman, labelled "Li"; optional + badge and its orange electron.
    label: True / "top" = above the head, "side" = beside the head (for tight spaces), False = none."""
    els = [SM(x, y, h, pose, color="accent", mood=mood, flip=flip or None, **kw)]
    if label:
        s = max(30, round(h * 0.17))
        if label == "side":
            els.append(T("Li", x - (h * 0.3 + s * 0.6 + 14), y - h * 0.9, s, color="accent"))
        else:
            els.append(T("Li", x, y - h - s * 0.5 - 20, s, color="accent"))
    if plus:
        r = max(14, h * 0.075)
        bx, by = x + h * 0.13 * (-1 if flip else 1), y - h * 0.62
        els += [C(bx, by, r, width=4, color="accent", allow_overlap=True),
                T("+", bx, by - 2, round(r * 1.7), color="accent", allow_overlap=True)]
    if electron:
        hx, hy = hand(x, y, h, pose, "r", flip)
        els.append(dot(hx + (-1 if flip else 1) * 4, hy - 16, max(10, h * 0.05)))
    return els


def lee_walk(x0, x1, y, h, at, secs, until=None, end_pose="stand", plus=False, mood="smile", flip=False, label=True):
    ch = lee(x0, y, h, "walk", plus=plus, flip=flip, label=label)
    return [G(ch, at=at, until=at + secs, move=[x1 - x0, 0], dur=secs, motion="linear", instant=True),
            G(lee(x1, y, h, end_pose, mood=mood, plus=plus, flip=flip, label=label), at=at + secs, until=until,
              dur=0.01, instant=True)]


def walk(x0, x1, y, h, at, secs, until=None, color="ink", end_pose="stand", flip=None, mood="smile"):
    return [G([SM(x0, y, h, "walk", color=color, flip=flip)], at=at, until=at + secs,
              move=[x1 - x0, 0], dur=secs, motion="linear", instant=True),
            SM(x1, y, h, end_pose, color=color, flip=flip, mood=mood, at=at + secs, dur=0.01, until=until)]


def tick(x, y, s=1.0, color="accent", width=9, **kw):
    return P([(x, y), (x + 14 * s, y + 16 * s), (x + 44 * s, y - 24 * s)], width=width, color=color, **kw)


def stamp(text, x, y, size=60, color="ink"):
    l, t, r, b = text_bbox(text, x, y, size)
    return [B([l - 34, t - 28, r + 34, b + 28], width=8, color=color),
            B([l - 20, t - 14, r + 20, b + 14], width=3, color=color),
            T(text, x, y, size, color=color)]


def text_left(text, x, y, size=48, **kw):
    l, t, r, b = text_bbox(text, 0, 0, size)
    return T(text, x + (r - l) / 2, y, size, **kw)


def batt(cx, cy, w=200, h=90, level=1.0, fillc="ink", text=None, size=40, **kw):
    """Horizontal battery icon; level 0..1 drawn as a filled bar."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    els = [B([x0, y0, x1, y1], width=7, **kw), B([x1, cy - h * 0.2, x1 + 14, cy + h * 0.2], width=5, fill="ink", **kw)]
    if level > 0:
        els.append(B([x0 + 10, y0 + 10, x0 + 10 + (w - 20) * level, y1 - 10], width=1, color=fillc, fill=fillc, **kw))
    if text:
        els.append(T(text, cx, cy - h / 2 - size * 0.7 - 6, size, **kw))
    return els


def batt_fill(cx, cy, w, h, at, secs, level=1.0, fillc="ink"):
    """The bar of a battery icon filling up from the left (clip-window slide)."""
    x0, y0, y1 = cx - w / 2 + 10, cy - h / 2 + 10, cy + h / 2 - 10
    x1 = x0 + (w - 20) * level
    bar = [B([x0, y0, x1, y1], width=1, color=fillc, fill=fillc)]
    return slide_in(bar, at, dx=-(x1 - x0), secs=secs, clip=[x0, y0 - 1, x1, y1 + 1])


def phone(x0, y0, x1, y1, lit=False, **kw):
    pad = (x1 - x0) * 0.09
    scr = [x0 + pad, y0 + pad * 2, x1 - pad, y1 - pad * 2]
    els = [B([x0, y0, x1, y1], width=8, **kw),
           B(scr, width=4, fill=LIT if lit else None, **kw),
           P([((x0 + x1) / 2 - 20, y0 + pad), ((x0 + x1) / 2 + 20, y0 + pad)], width=4, **kw)]
    return els, scr


def screen_fill(scr, fill=LIT, **kw):
    return B(scr, width=4, fill=fill, **kw)


def sheets(x0, x1, ys, width=6, color="ink", **kw):
    return [P([(x0, y), (x1, y)], width=width, color=color, **kw) for y in ys]


def heat(x, y, n=3, gap=40, hgt=110, color="muted", width=5, **kw):
    els = []
    for i in range(n):
        xx = x + (i - (n - 1) / 2) * gap
        pts = [(xx + 10 * math.sin(k * math.pi / 2), y - hgt * k / 8) for k in range(9)]
        els.append(P(pts, width=width, color=color, **kw))
    return els


def flame(x, y, w=40, h=110, inner=True, **kw):
    pts = [(x, y - h), (x + 0.45 * w, y - 0.5 * h), (x + 0.6 * w, y - 0.18 * h), (x + 0.35 * w, y), (x - 0.35 * w, y),
           (x - 0.6 * w, y - 0.18 * h), (x - 0.45 * w, y - 0.5 * h), (x, y - h)]
    els = [P(pts, width=3, color="accent", fill="accent", **kw)]
    if inner:
        q = [(x + (px - x) * 0.45, y - (y - py) * 0.5) for px, py in pts]
        els.append(P(q, width=1, color=LIT, fill=LIT, **kw))
    return els


def burst(x, y, r=60, n=10, color="accent", width=7, **kw):
    """Still star burst (an impact / a release of energy) - cheaper than an animated spark."""
    els = []
    for i in range(n):
        a = i * 2 * math.pi / n
        r1 = r * (1.0 if i % 2 == 0 else 0.7)
        els.append(P([(x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.35), (x + math.cos(a) * r1, y + math.sin(a) * r1)],
                     width=width, color=color, **kw))
    return els


def zig(x0, y0, x1, y1, n=6, amp=18):
    L_ = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / L_, (y1 - y0) / L_
    px, py = -uy, ux
    pts = [(x0, y0)]
    for i in range(1, 2 * n):
        f = i / (2 * n)
        s = amp if i % 2 else -amp
        pts.append((x0 + ux * L_ * f + px * s, y0 + uy * L_ * f + py * s))
    pts.append((x1, y1))
    return pts


def cliff(x0, x1, top, ground=800, xr=1800, fill=SHADE, **kw):
    return [P([(x0, ground), (x0, top), (x1, top), (x1, ground)], width=8, fill=fill, **kw),
            P([(x0 - 60, ground), (xr, ground)], width=8, **kw)]


def drop(x, y, r=40, face=True, **kw):
    """Water drop (round bottom centred at x, y), optional little face."""
    pts = [(x, y - r * 2.3)]
    for k in range(13):
        a = math.radians(-30 + k * 20)
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    pts.append((x, y - r * 2.3))
    els = [P(pts, width=6, fill="bg", **kw)]
    if face:
        els += [dot(x - r * 0.35, y - r * 0.15, 5, color="ink", **kw), dot(x + r * 0.35, y - r * 0.15, 5, color="ink", **kw),
                P([(x - r * 0.3, y + r * 0.3), (x, y + r * 0.45), (x + r * 0.3, y + r * 0.3)], width=4, **kw)]
    return els


def bubbles(x, y, n=4, r=18, **kw):
    return [C(x + (i % 2) * 40 - 20 + i * 6, y - i * 45, r - i * 2, width=4, allow_overlap=True, **kw) for i in range(n)]


def flask(cx, base, w=170, h=230, **kw):
    """Lab flask with a light liquid."""
    nw = w * 0.28
    body = [(cx - nw / 2, base - h), (cx - nw / 2, base - h * 0.6), (cx - w / 2, base), (cx + w / 2, base),
            (cx + nw / 2, base - h * 0.6), (cx + nw / 2, base - h)]
    liq = [(cx - w * 0.42, base - h * 0.08), (cx - w / 2, base), (cx + w / 2, base), (cx + w * 0.42, base - h * 0.08)]
    lv = base - h * 0.3
    k = (base - lv) / (h * 0.4)
    liquid = [(cx - nw / 2 - (w / 2 - nw / 2) * (1 - k), lv), (cx - w / 2, base), (cx + w / 2, base),
              (cx + nw / 2 + (w / 2 - nw / 2) * (1 - k), lv)]
    return [P(liquid, width=1, color=WASH, fill=WASH, **kw), P(body, width=7, **kw),
            P([(cx - nw / 2 - 10, base - h), (cx + nw / 2 + 10, base - h)], width=7, **kw)]


def carpark(x0, y0, x1, y1, floors=4, **kw):
    """Multi-storey car park: outline, floors, little pillars. Returns (elements, floor y's (bottom of each level))."""
    els = [B([x0, y0, x1, y1], width=8, **kw)]
    fh = (y1 - y0) / floors
    ys = [y0 + fh * (i + 1) for i in range(floors)]
    for y in ys[:-1]:
        els.append(P([(x0, y), (x1, y)], width=6, **kw))
    for i in range(floors):
        yt = y0 + fh * i
        for xx in (x0 + (x1 - x0) * 0.33, x0 + (x1 - x0) * 0.66):
            els.append(P([(xx, yt + 6), (xx, yt + fh * 0.22)], width=4, color="muted", **kw))
    return els, ys


def crowd(xs, y, h, color="ink", **kw):
    return [SM(x, y, h, "stand", color=color, mood="none", **kw) for x in xs]


def drawer(cx=760, base=800, open_=True, tray_at=None):
    """Side view of a chest of drawers with its top drawer pulled out to the right.
    Returns (cabinet elements, tray elements, tray floor y, tray x-range)."""
    cab = [B([cx - 260, base - 340, cx + 160, base], width=8),
           P([(cx - 260, base - 170), (cx + 160, base - 170)], width=5),
           P([(cx - 230, base), (cx - 230, base + 0)], width=5)]
    ty0, ty1 = base - 300, base - 200
    tx0, tx1 = cx + 160, cx + 460
    tray = [P([(tx0, ty0), (tx0, ty1), (tx1, ty1), (tx1, ty0)], width=8),
            P([(tx1, ty0 + 30), (tx1 + 30, ty0 + 30), (tx1 + 30, ty0 + 60), (tx1, ty0 + 60)], width=6)]
    return cab, tray, ty1, (tx0, tx1)


def clock(x, y, r=50, **kw):
    return [C(x, y, r, width=6, **kw), WH(x, y, r * 0.85, spin=0.5, spokes=1, groove=False, width=6, color="ink", **kw),
            P([(x, y), (x, y - r * 0.5)], width=6, **kw)]


def scale(cx, base, tilt=0.0, arm=300):
    """Balance scale; tilt in degrees (+ = right pan lower). Returns (elements, left pan top, right pan top)."""
    py = base - 430
    a = math.radians(tilt)
    lx, ly = cx - arm * math.cos(a), py - arm * math.sin(a)
    rx, ry = cx + arm * math.cos(a), py + arm * math.sin(a)
    els = [P([(cx - 120, base), (cx + 120, base)], width=10), P([(cx, base), (cx, py)], width=10),
           P([(cx - 26, py - 30), (cx, py - 4), (cx + 26, py - 30)], width=6),
           P([(lx, ly), (rx, ry)], width=10)]
    pans = []
    for ex, ey in ((lx, ly), (rx, ry)):
        pyy = ey + 170
        els += [P([(ex, ey), (ex - 125, pyy)], width=4), P([(ex, ey), (ex + 125, pyy)], width=4),
                P([(ex - 135, pyy), (ex - 105, pyy + 26), (ex + 105, pyy + 26), (ex + 135, pyy)], width=8)]
        pans.append((ex, pyy))
    return els, pans[0], pans[1]


def chip(x, y, s=1.0, binoculars=False, straw=None, **kw):
    """Tiny chip stickman: a black chip body with pins, eyes, stick legs and arms."""
    w = 70 * s
    els = [B([x - w / 2, y - w / 2, x + w / 2, y + w / 2], width=4, fill="ink", **kw)]
    for i in range(3):
        yy = y - w / 3 + i * w / 3
        els += [P([(x - w / 2 - 12 * s, yy), (x - w / 2, yy)], width=4, **kw), P([(x + w / 2, yy), (x + w / 2 + 12 * s, yy)], width=4, **kw)]
    els += [dot(x - w * 0.18, y - w * 0.12, 5 * s, color="bg", **kw), dot(x + w * 0.18, y - w * 0.12, 5 * s, color="bg", **kw),
            P([(x - w * 0.2, y + w / 2), (x - w * 0.3, y + w / 2 + 40 * s)], width=5, **kw),
            P([(x + w * 0.2, y + w / 2), (x + w * 0.3, y + w / 2 + 40 * s)], width=5, **kw)]
    if binoculars:
        els += [C(x - w * 0.18, y - w * 0.12, 13 * s, width=5, allow_overlap=True, **kw),
                C(x + w * 0.18, y - w * 0.12, 13 * s, width=5, allow_overlap=True, **kw),
                P([(x - w * 0.5 - 12 * s, y + w * 0.1), (x - w * 0.2, y - w * 0.05)], width=5, **kw),
                P([(x + w * 0.5 + 12 * s, y + w * 0.1), (x + w * 0.2, y - w * 0.05)], width=5, **kw)]
    if straw:
        els.append(P([(x + w * 0.05, y + w * 0.1), (x + w * 0.05, y + w * 0.1), straw[0], straw[1]], width=6, **kw))
    return els


def calendar(x, y, text, w=200, h=170, size=56, **kw):
    x0, y0 = x - w / 2, y - h / 2
    return [B([x0, y0, x0 + w, y0 + h], width=7, **kw), P([(x0, y0 + 44), (x0 + w, y0 + 44)], width=6, **kw),
            P([(x0 + 50, y0 - 16), (x0 + 50, y0 + 14)], width=7, **kw), P([(x0 + w - 50, y0 - 16), (x0 + w - 50, y0 + 14)], width=7, **kw),
            T(text, x, y0 + 44 + (h - 44) / 2, size, **kw)]


def bubble_box(xy, tail, **kw):
    x0, y0, x1, y1 = xy
    mx = (x0 + x1) / 2
    return [B(xy, width=6, dash=20, **kw), P([(mx - 30, y1), tail, (mx + 10, y1)], width=6, dash=14, **kw)]


def qmark(x, y, size=150, **kw):
    return T("?", x, y, size, color="accent", **kw)


# ---------------------------------------------------------------- the battery cell diagram (p010-p017, p047)
LB = [300, 330, 640, 770]     # giver / graphite side (negative)
RB = [1280, 330, 1620, 770]   # grabber / cobalt oxide side (positive)
GAP = [640, 330, 1280, 770]   # electrolyte
PH = [880, 60, 1040, 290]     # the phone on the long road
WIRE_L = [(470, 330), (470, 175), (880, 175)]
WIRE_R = [(1040, 175), (1450, 175), (1450, 330)]
ROAD = WIRE_L + WIRE_R        # the electron's long road (left block -> phone -> right block)
LAYERS = (450, 600)


def cell(labels=("giver", "grabber"), electrolyte=True, el_label=True, wire=False, phone_on=None, layers=True):
    els = [B(LB, width=8), B(RB, width=8)]
    if layers:
        els += sheets(LB[0] + 20, LB[2] - 20, LAYERS, width=3, color="muted")
        els += sheets(RB[0] + 20, RB[2] - 20, LAYERS, width=3, color="muted")
    if labels:
        els += [T(labels[0], (LB[0] + LB[2]) / 2, 385, 44), T(labels[1], (RB[0] + RB[2]) / 2, 385, 44)]
    if electrolyte:
        els.append(B([GAP[0] + 4, GAP[1] + 4, GAP[2] - 4, GAP[3] - 4], width=1, color=WASH, fill=WASH))
        if el_label:
            els.append(T("electrolyte", 960, 385, 44, color="muted"))
    if wire:
        ph, scr = phone(*PH, lit=bool(phone_on))
        els += [P(WIRE_L, width=6), P(WIRE_R, width=6)] + ph
    return els


SCR = phone(*PH)[1]


def bouncer(x=960, y=760, h=250, pose="stand", mood="none", rope=True, **kw):
    els = [SM(x, y, h, pose, mood=mood, **kw)]
    if rope:
        for px in (x - 150, x + 150):
            els.append(P([(px, y), (px, y - 110)], width=8, **kw))
        els.append(P([(x - 150, y - 100), (x - 75, y - 70), (x, y - 62), (x + 75, y - 70), (x + 150, y - 100)], width=6,
                     color="muted", **kw))
    return els


# ================================================================== SCENES
# ---------------- Chapter 1: Intro
e = scene("p001")
t_most, t_real = A("most people think"), A("but the reality")
t_spin, t_burn, t_where = A("nothing inside it spins"), A("nothing burns"), A("so where does")
t_where = round(t_where + 1.3, 2)   # let the crossed-out flame stay readable before the drawer comes in
ph, scr = phone(880, 400, 1040, 700)
e += [SM(520, 800, 360, "point_right", at=0, until=t_most)]
e += [G(ph, at=0.2, until=t_most)]
e += [G([P([(960, 700), (960, 760), (1520, 760), (1520, 680)], width=6), B([1480, 560, 1560, 680], width=6),
         P([(1505, 600), (1505, 630)], width=5), P([(1535, 600), (1535, 630)], width=5)], at=0.5, until=t_most)]
e += [G(batt(960, 300, 200, 90, level=0), at=0.8, until=t_most), batt_fill(960, 300, 200, 90, at=1.3, secs=3.0)]
e[-1]["until"] = t_most
e += [qmark(1240, 330, 150, at=A("ever wondered"), until=t_most)]
tank = [B([560, 250, 1260, 650], width=10), B([1260, 380, 1300, 520], width=8, fill="ink")]
e += [G(tank, at=t_most, until=t_spin, dur=0.6)]
e += [G([P(zig(620, 340, 1200, 380, n=7, amp=40), width=6), P(zig(620, 450, 1200, 470, n=8, amp=40), width=6),
         P(zig(620, 560, 1200, 540, n=7, amp=40), width=6)], at=A("little tank full"), until=t_spin, dur=0.8)]
e += [G(stamp("MYTH", 1600, 260, 80), at=t_real, until=t_spin)]
e += [X(910, 450, 240, width=22, at=t_real + 0.5, until=t_spin, dur=0.7)]
e += [G([WH(600, 420, 150, spin=1.2, spokes=3, width=10), P([(600, 570), (600, 800)], width=10),
         P([(480, 800), (720, 800)], width=10)], at=t_spin, until=t_where)]
e += [X(600, 450, 220, width=22, at=t_spin + 0.8, until=t_where, dur=0.6)]
e += [G(flame(1300, 650, 170, 360), at=t_burn, until=t_where), X(1300, 470, 220, width=22, at=t_burn + 0.6, until=t_where, dur=0.6)]
cab, tray, tfloor, (tx0, tx1) = drawer(760, 800)
e += [G(cab + tray, at=t_where, dur=0.6)]
e += [slide_in(batt(1070, tfloor - 40, 170, 70, level=0.15), at=A("and why does it"), dy=-420, secs=0.9)]
e += [qmark(1070, 280, 220, at=A("even in a drawer"))]

e = scene("p002")
t_today, t_pocket, t_und = A("today the power plant"), A("fits in your pocket"), A("to understand it")
t_atom, t_call = A("one single atom"), A("let's call it lee")
plant_big = [B([1460, 200, 1620, 300], width=7), B([1580, 130, 1610, 200], width=6),
             P([(1475, 300), (1475, 250), (1515, 225), (1515, 250), (1555, 225), (1555, 250)], width=5)]
hill = [P([(1150, 420), (1350, 330), (1540, 300), (1720, 320), (1880, 400)], width=8)]
e += [G(hill + plant_big, at=0, until=t_today)]
e += [G([P([(1460, 260), (1300, 260), (1250, 300)], width=4, color="muted", dash=16)], at=0.6, until=t_today)]
e += [SM(500, 800, 380, "stand", at=0.3, until=t_und)]
e += [P([(520, 600), (575, 600), (575, 650), (520, 650)], width=5, at=0.6, until=t_und)]
plant_small = [B([1500, 240, 1560, 280], width=5), B([1545, 215, 1557, 240], width=4)]
e += [G(hill, at=t_today, until=t_und, instant=True, dur=0.01)]
e += [G(plant_small, at=t_today, until=t_pocket, dur=0.3)]
e += [mover(plant_small, t_pocket, 548 - 1530, 625 - 260, 1.2, until=t_pocket + 1.2, motion="in", allow_overlap=True)]
e += [G(burst(548, 625, 50), at=t_pocket + 1.2, until=t_und, dur=0.3)]
ph, scr = phone(860, 250, 1060, 650)
e += [G(ph + [B([905, 380, 1015, 520], width=5), B([940, 368, 980, 380], width=4, fill="ink")], at=t_und, until=t_atom)]
big = [B([560, 120, 1360, 780], width=10), B([1360, 350, 1400, 550], width=8, fill="ink")]
e += [G(big + sheets(600, 1320, (220, 420, 690), width=6), at=t_atom, dur=0.8)]
e += [SP(960, 600, 28, at=A("atom of lithium"), until=t_call)]
e += [G(lee(960, 685, 200, "wave"), at=t_call, dur=0.6)]

e = scene("p003")
t_hold, t_not, t_end = A("holding its one"), A("and it is not"), A("by the end")
t_37, t_15, t_dies = A("three point seven"), A("one point five"), A("slowly dies")
e += [G(sheets(140, 1080, (240, 420, 700, 820), width=8), at=0, dur=0.8)]
e += [G(lee(600, 694, 250, "offer", label="side"), at=0.4, until=t_not)]
e += [dot(*hand(600, 694, 250, "offer"), r=14, at=t_hold, until=t_not)]
e += [G(lee(600, 694, 250, "offer", mood="worried", label="side", electron=True) +
        [P([(680, 470), (700, 455)], width=4, color="muted"), P([(690, 500), (716, 494)], width=4, color="muted")],
        at=t_not, instant=True, dur=0.01)]
CLIP3 = [1240, 100, 1880, 800]
card = lambda y0, ch, at: slide_in([B([1300, y0, 1780, y0 + 170], width=7)] + ch, at=at, dx=420, secs=0.8, clip=CLIP3)
e += [B([1300, y0, 1780, y0 + 170], width=4, color="muted", dash=16, at=round(t_end + i * 0.3, 2), until=t_37 + 1.0)
      for i, y0 in enumerate((140, 360, 580))]
e += [card(140, [T("3.7 V", 1540, 225, 80)], t_37), card(360, [T("1.5 V", 1540, 445, 80)], t_15)]
mini = [B([1430, 620, 1590, 740], width=6), P([(1590, 640), (1690, 640), (1690, 680), (1590, 680)], width=5),
        P([(1430, 680), (1590, 680)], width=4)]
e += [card(580, mini, t_dies)]

# ---------------- Chapter 2: Atoms that want to trade
e = scene("p004")
t_out, t_some, t_others = A("and the ones on"), A("some atoms hold"), A("others grab")
t_put, t_jump = A("put a loose holder"), A("jumps across")
atom = [dot(960, 450, 22, color="ink"), C(960, 450, 110, width=5), C(960, 450, 220, width=5)]
atom += [dot(960 + 110 * math.cos(a), 450 + 110 * math.sin(a), 13, color="ink") for a in (0.6, 0.6 + math.pi)]
outer = [dot(960 + 220 * math.cos(a), 450 + 220 * math.sin(a), 15) for a in (-1.2, 0.9, 2.6)]
e += [G(atom, at=0, dur=0.8, until=t_some)]
e += [G([dot(960 + 220 * math.cos(a), 450 + 220 * math.sin(a), 15, color="ink") for a in (-1.2, 0.9, 2.6)],
        at=0.8, until=t_out, dur=0.3)]
e += [G(outer, at=t_out, until=t_some, dur=0.3)]
e += [L("the deal-makers", 1520, 210, to=[1130, 330], at=t_out + 0.6, until=t_some)]
gx, ax = 600, 1320
hg = hand(gx, 800, 360, "offer")
ha = hand(ax, 800, 360, "offer", flip=True)
giver = [SM(gx, 800, 360, "offer")]
grab = [SM(ax, 800, 360, "offer", flip=True), C(ha[0] - 4, ha[1], 22, width=9)]
e += [G(giver, at=t_some, until=t_put), dot(hg[0] + 6, hg[1] - 18, 15, at=t_some + 0.5, until=t_put)]
e += [P([(hg[0] - 30, hg[1] - 60), (hg[0] - 40, hg[1] - 80)], width=4, color="muted", at=A("like loose change"), until=t_put),
      P([(hg[0] + 40, hg[1] - 60), (hg[0] + 50, hg[1] - 80)], width=4, color="muted", at=A("like loose change"), until=t_put)]
e += [G(grab, at=t_others, until=t_put)]
e += [P([(ha[0] - 40, ha[1] - 40), (ha[0] - 55, ha[1] - 55)], width=5, at=A("won't let go"), until=t_put),
      P([(ha[0] + 40, ha[1] - 40), (ha[0] + 55, ha[1] - 55)], width=5, at=A("won't let go"), until=t_put)]
e += [mover(giver + [dot(hg[0] + 6, hg[1] - 18, 15)], t_put, 150, 0, 1.2, until=t_jump)]
e += [mover(grab, t_put, -150, 0, 1.2)]
g2 = (hg[0] + 150 + 6, hg[1] - 18)
a2 = (ha[0] - 150 - 4, ha[1])
e += [SM(gx + 150, 800, 360, "offer", at=t_jump, dur=0.01)]
arc = [(g2[0] + (a2[0] - g2[0]) * f, g2[1] - 140 * math.sin(math.pi * f) + (a2[1] - g2[1]) * f) for f in [i / 8 for i in range(9)]]
e += [P(arc, width=5, color="accent", dash=14, at=t_jump, dur=0.6)]
els, arr = travel([dot(*arc[0], 15)], arc, t_jump, speed=500)
e += els

e = scene("p005")
t_give, t_take, t_redox = A("giving an electron"), A("taking one in"), A("so together they're")
t_huge = A("a huge part")
gx, ax = 640, 1280
ha = hand(ax, 800, 360, "offer", flip=True)
e += [SM(gx, 800, 360, "offer", at=0), SM(ax, 800, 360, "offer", flip=True, at=0),
      C(ha[0] - 4, ha[1], 22, width=9, at=0), dot(ha[0] - 4, ha[1] - 30, 15, at=0.2)]
e += [T("oxidation = give", 560, 345, 50, at=t_give)]
e += [T("reduction = take", 1360, 345, 50, at=t_take)]
e += [P([(330, 290), (330, 250), (1590, 250), (1590, 290)], width=6, at=t_redox, dur=0.8)]
e += [T("redox", 960, 150, 96, underline=True, at=t_redox + 0.4, dur=0.8)]
e += [G([P([(900, 470), (1020, 470)], width=10), P([(900, 450), (900, 490)], width=10),
         dot(940, 455, 7, color="muted"), dot(985, 488, 6, color="muted"), dot(1010, 452, 5, color="muted")],
        at=A("from rust"), dur=0.4)]
e += [G(flame(960, 680, 70, 140), at=A("to fire"), dur=0.4)]
e += [G([C(925, 775, 28, width=6), P(zig(965, 770, 1040, 770, n=3, amp=8), width=4, color="muted"),
         P(zig(965, 790, 1030, 800, n=3, amp=8), width=4, color="muted")], at=A("the way you breathe"), dur=0.4)]
e += [P([(gx + 30, 480), (gx + 60, 470)], width=4, color="muted", at=A("one can't happen"))]

e = scene("p006")
t_ball, t_big, t_higher, t_more = A("it's like a ball"), A("the bigger the difference"), A("the higher the shelf"), A("and the more energy")
hg, ha = hand(560, 800, 260, "offer"), hand(1060, 800, 260, "offer", flip=True)
pair = [SM(560, 800, 260, "offer"), SM(1060, 800, 260, "offer", flip=True), C(ha[0] - 4, ha[1], 18, width=8)]
e += [G(pair, at=0, until=t_ball)]
arc = [(hg[0] + (ha[0] - 4 - hg[0]) * f, hg[1] - 20 - 110 * math.sin(math.pi * f) + (ha[1] - hg[1] + 20) * f) for f in [i / 8 for i in range(9)]]
els, arr = travel([dot(*arc[0], 14)], arc, 0.8, speed=300, until=t_ball)
e += els
e += [G(burst(ha[0] - 4, ha[1] - 10, 70), at=A("energy is released"), until=t_ball, dur=0.3)]
floor = P([(160, 800), (1800, 800)], width=8)
e += [G([floor, P([(300, 640), (620, 640)], width=10), P([(330, 640), (360, 690)], width=5)], at=t_ball, dur=0.6)]
e += [C(580, 604, 34, width=7, at=t_ball, until=t_ball + 1.2)]
els, arr = travel([C(580, 604, 34, width=7)], [(580, 604), (650, 604), (700, 766)], t_ball + 1.2, speed=350)
e += els
e += [G([P([(640, 790), (620, 770)], width=4, color="muted"), P([(760, 790), (780, 770)], width=4, color="muted")],
        at=arr, dur=0.2)]
e += [T("weak difference", 460, 560, 48, at=t_big)]
e += [G([P([(1150, 260), (1470, 260)], width=10), P([(1180, 260), (1210, 310)], width=5)], at=t_higher, dur=0.5)]
e += [C(1430, 224, 34, width=7, at=t_higher, until=t_higher + 0.8)]
e += [mover([C(1430, 224, 34, width=7)], t_higher + 0.8, 100, 0, 0.3, until=t_higher + 1.1, motion="linear")]
e += [mover([C(1530, 224, 34, width=7)], t_higher + 1.1, 0, 542, 0.8, until=t_higher + 1.9, motion="in")]
e += [C(1530, 766, 34, width=7, at=t_higher + 1.9, dur=0.01)]
e += [G(burst(1530, 770, 80, width=9), at=t_more, dur=0.3), T("THUD!", 1700, 560, 76, color="accent", at=t_more)]
e += [T("big difference", 1310, 190, 48, at=t_more + 1.2)]

e = scene("p007")
t_1780, t_frog, t_twitch = A("in the seventeen"), A("dead frog legs"), A("twitch when")
t_1800, t_stack, t_current, t_first = A("around eighteen hundred"), A("stacked discs"), A("and got the first"), A("that was the first")
e += [dot(960, 430, 22, at=0), qmark(1060, 380, 140, at=0.5, until=t_1780)]
e[-2]["until"] = t_1780
gal = [SM(300, 800, 340, "point_right")]
hx, hy = 300, 800 - 340 * 0.9
gal += [C(hx + dx, hy + dy, 14, width=5) for dx, dy in ((-42, -10), (42, -10), (-46, 22), (46, 22), (-40, 52), (40, 52))]
e += [G(gal, at=t_1780), T("1780s", 300, 380, 56, at=t_1780 + 0.4)]
e += [G([P([(480, 640), (880, 640)], width=8), P([(510, 640), (510, 800)], width=6), P([(850, 640), (850, 800)], width=6)],
        at=t_1780 + 0.5)]
leg_rest = [P([(560, 628), (680, 590), (800, 628), (840, 628)], width=8)]
leg_kick = [P([(560, 628), (680, 590), (760, 520), (790, 500)], width=8),
            P([(800, 470), (815, 450)], width=4, color="muted"), P([(830, 500), (855, 495)], width=4, color="muted")]
e += [G(leg_rest, at=t_frog, until=t_twitch + 0.3)]
hp = hand(300, 800, 340, "point_right")
e += [G([P([hp, (690, 600)], width=5), P([(hp[0], hp[1] + 10), (720, 612)], width=5, color="muted")], at=t_frog + 0.6, dur=0.5)]
for k in range(4):
    t0 = t_twitch + 0.3 + k * 0.5
    e += [G(leg_kick if k % 2 == 0 else leg_rest, at=t0, until=t0 + 0.5 if k < 3 else None, instant=True, dur=0.01)]
e += [SM(1640, 800, 340, "point_left", at=t_1800), T("around 1800", 1300, 330, 56, at=t_1800 + 0.4)]
pile = []
y = 800
for i in range(9):
    kind = i % 3
    hgt = 26 if kind != 2 else 12
    pile.append(B([1200, y - hgt, 1400, y], width=4 if kind != 2 else 3,
                  fill={0: "ink", 1: "bg", 2: GREY}[kind]))
    y -= hgt
top = y
step = (t_current - t_stack - 0.5) / 9
for i, b in enumerate(pile):
    e += [G([b], at=round(t_stack + i * step, 2), dur=0.3)]
e += [P([(1300, top), (1300, 450), (1050, 450)], width=6, at=t_current, dur=0.6),
      P([(950, 450), (950, 780), (1200, 780)], width=6, at=t_current + 0.3, dur=0.6)]
e += [SP(1000, 450, 46, at=t_current + 0.8)]
e += [T("the first battery", 1300, 160, 64, color="accent", underline=True, at=t_first)]

e = scene("p008")
t_press, t_touch, t_heat = A("if you simply press"), A("right where they touch"), A("burst of heat")
t_gone, t_cant = A("and it's gone"), A("you can't charge")
lb = [B([420, 400, 760, 800], width=8), T("giver", 590, 600, 52)]
rb = [B([1160, 400, 1500, 800], width=8), T("grabber", 1330, 600, 52)]
lp, rp = SM(290, 800, 320, "push"), SM(1630, 800, 320, "push", flip=True)
e += [G(lb + [lp], at=0, until=t_press), G(rb + [rp], at=0.3, until=t_press)]
e += [mover(lb + [lp], t_press, 200, 0, 1.2), mover(rb + [rp], t_press, -200, 0, 1.2)]
e += [G([AR((150, 560), (240, 560), width=6, head=22)], at=t_press + 0.2, until=t_press + 1.6),
      G([AR((1770, 560), (1680, 560), width=6, head=22)], at=t_press + 0.2, until=t_press + 1.6)]
for k, yy in enumerate((470, 560, 650, 740)):
    els, _ = travel([dot(935, yy, 10, color="ink")], [(935, yy), (990, yy)], t_touch + k * 0.3, speed=120, until=t_gone + 0.5)
    e += els
hl = heat(960, 380, n=4, gap=40, hgt=150, width=6)
e += [G(hl, at=t_heat, until=t_gone + 0.6, dur=0.6), G(burst(960, 400, 50, width=6), at=t_heat, until=t_gone + 0.6, dur=0.3)]
ph, scr = phone(1600, 70, 1760, 360)
sad = [P([(1650, 290), (1680, 272), (1710, 290)], width=5)]
e += [G(ph + batt(1680, 200, 84, 40, level=0) + sad, at=t_cant)]

e = scene("p009")
t_lith, t_why, t_pow, t_ifonly = A("lithium is the most"), A("that's why lee"), A("and why lithium makes"), A("if only we can")
xs = [260, 500, 740, 980, 1220]
poses = ["stand", "stand", "offer", "offer", "offer"]
for i, x in enumerate(xs):
    ch = [SM(x, 800, 280, poses[i], mood="none")]
    hx, hy = hand(x, 800, 280, poses[i])
    ch.append(dot(hx + 4, hy - 14 if poses[i] == "offer" else hy, 11, color="ink"))
    e += [G(ch, at=round(0.2 + i * 0.6, 2), until=t_why)]
e += [AR((220, 330), (1720, 330), width=6, at=0.2, until=t_why, dur=1.0), T("more eager to give", 960, 270, 52, at=0.6, until=t_why)]
e += [G(lee(1520, 800, 300, "offer", electron=True), at=t_lith, until=t_why)]
e += [G(sheets(300, 1450, (240, 590, 820), width=8), at=t_why, dur=0.6)]
n_f = int((END() - t_why - 0.5) / 0.5)
for k in range(n_f):
    t0 = round(t_why + 0.3 + k * 0.5, 2)
    dx = -8 if k % 2 else 8
    e += [G(lee(880 + dx, 584, 270, "offer" if k % 2 else "stand", mood="worried", label="side", electron=True), at=t0,
            until=round(t0 + 0.5, 2) if k < n_f - 1 else None, instant=True, dur=0.01)]
bolt = [(1700, 412), (1660, 455), (1690, 455), (1665, 492), (1712, 444), (1682, 444), (1700, 412)]
e += [G(batt(1680, 450, 230, 100, level=0.9, fillc="accent") + [P(bolt, width=2, color="bg", fill="bg")],
        at=t_pow)]
e += [P([(1010, 440), (1100, 400), (1180, 420), (1240, 460)], width=5, color="accent", dash=14, at=t_ifonly, dur=0.8)]
e += [qmark(1320, 430, 150, at=t_ifonly + 0.6)]

# ---------------- Chapter 3: The trick - split the pair
LEE_H = 140
LEE_Y = 755


def ion(x, y=LEE_Y, h=120, walk_=False):
    els = [SM(x, y, h, "walk" if walk_ else "stand", mood="none")]
    r = 13
    bx, by = x + h * 0.13, y - h * 0.62
    els += [C(bx, by, r, width=4, allow_overlap=True), T("+", bx, by - 2, 22, allow_overlap=True)]
    return els


def ion_walk(x0, x1, at, secs, until=None, y=LEE_Y, h=120):
    return [G(ion(x0, y, h, True), at=at, until=at + secs, move=[x1 - x0, 0], dur=secs, motion="linear", instant=True),
            G(ion(x1, y, h), at=at + secs, until=until, instant=True, dur=0.01)]


def road_dot(at, speed=700, until=None, color="accent", start=(470, 520), end=(1450, 520), hold=True):
    pts = [start] + ROAD + [end]
    return travel([dot(*start, 13, color=color)], pts, at, speed=speed, until=until, hold=hold)


e = scene("p010")
t_apart, t_put, t_other = A("keep the giver"), A("put the giver"), A("the grabber on the other")
t_fill, t_called = A("and fill the space"), A("called the electrolyte")
left = [B(LB, width=8)] + sheets(LB[0] + 20, LB[2] - 20, LAYERS, width=3, color="muted") + [SM(175, 770, 300, "push", flip=True)]
right = [B(RB, width=8)] + sheets(RB[0] + 20, RB[2] - 20, LAYERS, width=3, color="muted") + [SM(1745, 770, 300, "push")]
e += [G([shift_element(c, 320, 0) for c in left], at=0, until=t_apart),
      G([shift_element(c, -320, 0) for c in right], at=0.2, until=t_apart)]
e += [T("one idea", 960, 170, 72, color="accent", underline=True, at=0.5, until=t_fill)]
e += hold(mover([shift_element(c, 320, 0) for c in left], t_apart, -320, 0, 1.6))
e += hold(mover([shift_element(c, -320, 0) for c in right], t_apart, 320, 0, 1.6))
e += [T("giver", 470, 385, 48, at=t_put), T("grabber", 1450, 385, 48, at=t_other)]
e += [B([GAP[0] + 4, GAP[1] + 4, GAP[2] - 4, GAP[3] - 4], width=1, color=WASH, fill=WASH, at=t_fill, dur=1.2)]
e += [T("electrolyte", 960, 385, 52, at=t_called)]

e = scene("p011")
t_ions, t_missing, t_charge = A("it lets ions"), A("missing an electron"), A("so it carries")
t_blocks, t_bouncer, t_waved, t_turned = A("but it blocks"), A("think of it as"), A("ions get waved"), A("electrons get turned")
e += [G(cell(), at=0, dur=0.6)]
e += [SM(720, LEE_Y, 130, "stand", mood="none", at=t_ions, until=t_charge),
      T("ion", 720, 588, 40, at=t_ions + 0.3, until=t_waved)]
e += [mover([dot(770, 640, 10, color="ink")], t_missing, 80, -40, 1.0, until=t_charge)]
e += [G(ion(720, h=130), at=t_charge, until=t_waved, instant=True, dur=0.01),
      C(737, LEE_Y - 81, 16, width=5, color="accent", at=t_charge, until=t_charge + 1.5, allow_overlap=True)]
els, _ = travel([dot(560, 520, 12, color="ink")], [(560, 520), (630, 520), (560, 520), (630, 520), (560, 520)], t_blocks, speed=200,
                until=t_bouncer)
e += els
e += [P([(650, 490), (650, 550)], width=6, color="accent", at=t_blocks + 0.3, until=t_bouncer)]
e += [G(bouncer(1010, LEE_Y, 240), at=t_bouncer, until=t_waved)]
e += [G(bouncer(1010, LEE_Y, 240, pose="point_right"), at=t_waved, until=t_turned, instant=True, dur=0.01)]
e += ion_walk(720, 1200, t_waved, 1.8, h=130)
e += [G(bouncer(1010, LEE_Y, 240, pose="stop"), at=t_turned, instant=True, dur=0.01)]
e += [G([B([830, 430, 1190, 500], width=6), T("long way round", 1010, 465, 38)], at=t_turned, dur=0.5)]
els, _ = travel([dot(660, 700, 12, color="ink")], [(660, 700), (820, 700), (680, 700)], t_turned, speed=250)
e += els

e = scene("p012")
t_app, t_pulled, t_ion, t_plus = A("when you open"), A("its loose electron"), A("lee is now"), A("with a plus")
t_two = A("and the two halves")
ph, scr = phone(760, 80, 1160, 800)
icons = []
for r_ in range(3):
    for c_ in range(3):
        x0, y0 = 840 + c_ * 90, 230 + r_ * 110
        icons.append(B([x0, y0, x0 + 60, y0 + 60], width=4))
e += [G(ph + icons, at=0, until=t_pulled)]
finger = [P([(1100, 340), (1500, 340)], width=8), P([(1100, 400), (1500, 400)], width=8),
          P([(1100, 340), (1070, 352), (1062, 370), (1070, 388), (1100, 400)], width=8),
          P([(1170, 350), (1170, 390)], width=4), P([(1260, 345), (1260, 395)], width=4)]
e += [slide_in(finger, at=0.2, dx=420, secs=max(0.6, t_app - 0.2), until=t_pulled, clip=[1050, 300, 1880, 440])]
e += [B([1020, 340, 1080, 400], width=4, fill=LIT, at=t_app + 0.3, until=t_pulled, allow_overlap=True)]
e += [B(scr, width=4, fill=LIT, at=t_app + 0.6, until=t_pulled, dur=0.6)]
e += [G(sheets(260, 760, (360, 790), width=6, color="muted"), at=t_pulled, dur=0.5)]
e += [G(lee(560, 785, 300, "offer"), at=t_pulled, until=t_ion)]
hp = hand(560, 785, 300, "offer")
e += [dot(hp[0] + 4, hp[1] - 18, 15, at=t_pulled, until=t_pulled + 0.8)]
e += [mover([dot(hp[0] + 4, hp[1] - 18, 15)], t_pulled + 0.8, 1000 - hp[0], 500 - hp[1] + 18, 1.2, until=t_two)]
e += [P([(hp[0] + 20, hp[1] - 30), (1000, 500)], width=4, color="muted", dash=12, at=t_pulled + 0.8, until=t_two, dur=1.2)]
e += [G(lee(560, 785, 300, "offer", mood="surprised"), at=t_ion, until=t_plus, instant=True, dur=0.01)]
e += [G(lee(560, 785, 300, "offer", mood="surprised", plus=True), at=t_plus, until=t_two, instant=True, dur=0.01)]
e += [G(lee(560, 785, 300, "point_right", plus=True), at=t_two, instant=True, dur=0.01)]
e += [P([(760, 810), (1820, 810)], width=8, at=t_two, dur=0.8),
      P([(760, 810), (900, 600), (1050, 470), (1820, 470)], width=8, at=t_two + 0.2, dur=0.8)]
e += [dot(1000, 446, 16, at=t_two)]
e += [T("short cut", 1450, 760, 48, at=t_two + 0.8), T("long road", 1450, 420, 48, at=t_two + 1.2)]

e = scene("p013")
t_short, t_elec, t_out = A("takes the short cut"), A("the electron isn't"), A("out of the battery")
t_chips, t_back, t_lights = A("through the chips"), A("and back in"), A("it lights your")
e += [G(cell(labels=None, wire=True), at=0, dur=0.6), G(bouncer(960, LEE_Y, 230, pose="point_right"), at=0.3)]
e += [G(lee(470, LEE_Y, LEE_H, plus=True), at=0.3, until=t_short)]
e += [dot(470, 520, 13, at=0.3, until=t_out)]
e += lee_walk(470, 1450, LEE_Y, LEE_H, t_short, 3.2, plus=True)
p1 = [(470, 520)] + WIRE_L
sp1 = sum(math.dist(a, b) for a, b in zip(p1, p1[1:])) / max(0.8, t_chips - t_out)
els, arr = travel([dot(470, 520, 13)], p1, t_out, speed=sp1, hold=False)
e += els
p2 = [(880, 175), (1040, 175)] + WIRE_R[1:] + [(1450, 520)]
els, arr = travel([dot(880, 175, 13)], p2, arr, speed=sum(math.dist(a, b) for a, b in zip(p2, p2[1:])) / max(1.0, t_back + 1.0 - arr))
e += els
e += [AR((600, 175), (740, 175), width=6, head=24, at=A("through the wire")), T("electrons", 670, 125, 44, at=A("through the wire"))]
e += [screen_fill(SCR, at=t_lights), G(burst(960, 175, 150, n=12, width=6), at=t_lights + 0.2, dur=0.4)]

e = scene("p014")
t_if, t_heat, t_press, t_force, t_phone = A("if electrons could"), A("turn into heat"), A("just like pressing"), A("forcing them the long"), A("puts your phone")
e += [G(cell(labels=None, wire=True, el_label=False), at=0, dur=0.6), screen_fill(SCR, at=0.3, until=t_heat)]
e += [G(bouncer(960, LEE_Y, 230, pose="stop"), at=0.3, until=t_if + 0.6)]
e += [T("electrolyte", 960, 385, 44, color="muted", at=0.3, until=t_if)]
e += road_dot(0.8, speed=600, until=t_if, hold=False)[0]
e += [B([600, 310, 1320, 790], width=6, dash=20, at=t_if, until=t_force), T("what if?", 960, 385, 52, at=t_if, until=t_force)]
for k in range(6):
    yy = 470 + (k % 3) * 100
    els, _ = travel([dot(660, yy, 11, color="ink")], [(660, yy), (1260, yy)], t_if + 0.6 + k * 0.45, speed=500, hold=False)
    e += els
e += [G(heat(960, 640, n=5, gap=60, hgt=170, width=6), at=t_heat, until=t_force, dur=0.6)]
e += [G(heat(470, 700, n=3, gap=60, hgt=120, width=5) + heat(1450, 700, n=3, gap=60, hgt=120, width=5),
        at=t_press, until=t_force, dur=0.6)]
e += [G(bouncer(960, LEE_Y, 230, pose="stop"), at=t_force, instant=True, dur=0.01)]
els, arr = road_dot(t_force + 0.3, speed=650, until=None, hold=False)
e += els
e += [screen_fill(SCR, at=t_force + 1.2), G(burst(960, 175, 150, n=12, width=6), at=t_phone, dur=0.4)]

e = scene("p015")
t_charge, t_if, t_neg, t_push, t_stop = A("because charge can't"), A("if electrons arrived"), A("turn negative"), A("and push every"), A("the flow would")
e += [G(cell(labels=None, wire=True), at=0, dur=0.6), screen_fill(SCR, at=0.3, until=t_stop + 0.3)]
e += [G(ion(960, h=150), at=0.3, until=t_charge), qmark(1060, 520, 110, at=0.8, until=t_charge)]
mins = [(1350 + (i % 3) * 100, 480 + (i // 3) * 90 + (45 if i % 2 else 0)) for i in range(9)]
for k in range(4):
    els, _ = road_dot(t_if - 2.0 + k * 0.5, speed=900, color="ink", hold=False)
    e += els
for i, (mx, my) in enumerate(mins):
    tt = t_charge + 0.5 + i * (t_push - t_charge - 0.8) / 9
    e += [P([(mx - 16, my), (mx + 16, my)], width=7, at=round(tt, 2), dur=0.2)]
els, arr = travel([dot(1450, 175, 12, color="ink")], [(1450, 175), (1450, 310)], t_push, speed=400, hold=False)
e += els
els2, arr2 = travel([dot(1450, 310, 12, color="ink")], [(1450, 310), (1450, 200), (1350, 175)], arr, speed=500)
e += els2
e[-1]["until"] = t_stop
e += [G(burst(1450, 320, 40, width=5, color="ink"), at=arr, until=arr + 0.6, dur=0.2)]
oct_ = [(1250 + 50 * math.cos(math.radians(22.5 + 45 * i)), 175 + 50 * math.sin(math.radians(22.5 + 45 * i))) for i in range(9)]
e += [P(oct_, width=4, fill="ink", at=t_stop, dur=0.3), T("STOP", 1250, 175, 30, color="bg", at=t_stop + 0.1)]

e = scene("p016")
t_ions, t_keep, t_far, t_meet, t_settle, t_drop = (A("the ions crossing"), A("so the electrons can"), A("on the far side"),
                                                    A("meet again"), A("and settle into"), A("that drop in"))
e += [G(cell(labels=None, wire=True), at=0, dur=0.6), screen_fill(SCR, at=0.3)]
for i, (mx, my) in enumerate(mins):
    e += [P([(mx - 16, my), (mx + 16, my)], width=7, at=0.2, until=round(t_ions + 1.0 + i * 0.45, 2), dur=0.2)]
for k in range(3):
    e += ion_walk(700, 1230, round(t_ions + k * 1.2, 2), 1.6, until=round(t_ions + k * 1.2 + 2.4, 2), h=110)
for k in range(3):
    els, _ = road_dot(round(t_keep + k * 0.6, 2), speed=900, color="ink", hold=False)
    e += els
e += lee_walk(760, 1420, LEE_Y, LEE_H, t_far, 1.8, plus=True, until=t_meet + 0.6)
els, arr = travel([dot(1450, 175, 13)], [(1450, 175), (1450, 520)], t_meet - 0.4, speed=500, until=t_settle)
e += els
e += [G(lee(1420, LEE_Y, LEE_H, "cheer"), at=t_meet + 0.6, until=t_settle, instant=True, dur=0.01),
      G(burst(1450, 560, 70), at=t_meet + 0.6, until=t_settle, dur=0.3)]
chair = [P([(1390, 770 - 20), (1390, 620), (1420, 600)], width=8), P([(1390, 700), (1540, 700), (1540, 750)], width=8),
         P([(1540, 700), (1560, 660)], width=8)]
e += [G(chair, at=t_settle - 0.4, dur=0.4)]
e += [G(lee(1450, 712, 130, "sit"), at=t_settle, dur=0.4), dot(1500, 650, 12, at=t_settle)]
e += [T("positive side", 1450, 820, 44, at=t_settle + 0.8)]
e += [G(burst(960, 175, 150, n=12, width=6), at=t_drop, dur=0.4), P([(560, 290), (960, 330), (1360, 290)], width=5, color="accent",
                                                                    dash=14, at=t_drop + 0.3, dur=1.0)]

e = scene("p017")
t_open, t_road, t_waits = A("when the circuit is"), A("has no road"), A("simply waits")
base = [B(LB, width=8), B(RB, width=8), B([GAP[0] + 4, GAP[1] + 4, GAP[2] - 4, GAP[3] - 4], width=1, color=WASH, fill=WASH)]
base += sheets(LB[0] + 20, LB[2] - 20, LAYERS, width=3, color="muted") + sheets(RB[0] + 20, RB[2] - 20, LAYERS, width=3, color="muted")
base += [P([(470, 330), (470, 175), (640, 175)], width=6), P([(730, 175), (880, 175)], width=6), P(WIRE_R, width=6)]
base += phone(*PH)[0] + [dot(640, 175, 9, color="ink"), dot(730, 175, 9, color="ink")]
e += [G(base, at=0, dur=0.6), screen_fill(SCR, at=0.2, until=t_open + 0.6)]
e += [P([(640, 175), (730, 175)], width=7, at=0.2, until=t_open)]
e += [P([(640, 175), (715, 105)], width=7, at=t_open, dur=0.3)]
e += [G(lee(470, LEE_Y, LEE_H, "offer", electron=True), at=0.4, until=t_road)]
n_f = int((END() - t_road) / 0.4)
for k in range(n_f):
    t0 = round(t_road + k * 0.4, 2)
    e += [G(lee(470 + (4 if k % 2 else -4), LEE_Y - (6 if k % 2 else 0), LEE_H, "offer", electron=True, mood="none"),
            at=t0, until=round(t0 + 0.4, 2) if k < n_f - 1 else None, instant=True, dur=0.01)]
e += [P([(735, 120), (760, 90)], width=4, color="accent", at=t_road), P([(745, 150), (780, 140)], width=4, color="accent", at=t_road)]
e += [G(clock(360, 250, 48), at=t_waits)]

# ---------------- Chapter 4: Why 1.5 V? Why 3.7 V?
TALL, SHORT = 240, 573          # cliff tops: 3.7 V and 1.5 V drops from ground 800 (560 px vs 227 px)

e = scene("p018")
t_volt, t_trip, t_height, t_15, t_37 = A("voltage is the energy"), A("for making the trip"), A("think of it as"), A("one point five volts"), A("three point seven volts")
e += [T("volt?", 960, 200, 110, at=0, until=t_height)]
e += [dot(500, 520, 18, at=t_volt, until=t_trip)]
arc = [(500 + 900 * f, 520 - 220 * math.sin(math.pi * f)) for f in [i / 10 for i in range(11)]]
e += [P(arc, width=5, color="muted", dash=16, at=t_volt + 0.3, until=t_height, dur=0.8)]
els, _ = travel([dot(500, 520, 18)], arc, t_trip, speed=600, until=t_height)
e += els
e += [G(cliff(260, 700, SHORT, xr=1000, fill=SHADE), at=t_height, dur=0.6),
      G(cliff(1060, 1500, TALL, xr=1800, fill=SHADE), at=t_height + 0.4, dur=0.6)]
e += [T("1.5 V", 480, 510, 64, at=t_15)]
els, _ = travel([dot(680, SHORT - 16, 14, color="ink")], [(680, SHORT - 16), (740, SHORT - 16), (770, 784)], t_15 + 0.5, speed=350)
e += els
e += [T("3.7 V", 1280, 170, 64, color="accent", at=t_37)]
e += [P([(1500, TALL - 16), (1560, TALL), (1590, 784)], width=5, color="accent", dash=14, at=t_37 + 0.5, dur=1.4)]
els, _ = travel([dot(1480, TALL - 18, 18)], [(1480, TALL - 18), (1550, TALL - 18), (1590, 780)], t_37 + 0.5, speed=400)
e += els
e += [G(burst(1590, 780, 70), at=t_37 + 2.2, dur=0.3)]

e = scene("p019")
t_choose, t_set, t_chem, t_number, t_volt, t_gap = (A("simply choose"), A("it's set by"), A("chemists call it"), A("which is just"),
                                                   A("the voltage of a battery"), A("is the gap"))
e += [G(cliff(1060, 1500, TALL, xr=1800), at=0, until=t_set), SM(560, 800, 340, "shrug", at=0.4, until=t_set)]
e += [el("gauge", x=840, y=520, r=110, start=0.2, value=0.8, at=A("engineers"), dur=1.5, until=t_set)]
e += [X(840, 470, 120, width=18, at=t_choose, until=t_set, dur=0.6)]
ladder = [P([(900, 150), (900, 800)], width=8), P([(1020, 150), (1020, 800)], width=8)]
ladder += [P([(900, y), (1020, y)], width=5) for y in range(200, 800, 65)]
e += [G(ladder, at=t_set, dur=1.0)]
e += [T("how badly it wants electrons", 960, 90, 48, at=t_chem)]
e += [G([P([(640, 330), (880, 330)], width=6), SM(760, 330, 190, "offer")], at=t_number),
      dot(*hand(760, 330, 190, "offer"), r=11, color="ink", at=t_number)]
e += [P([(870, 230), (1120, 430), (1170, 640)], width=5, color="accent", dash=14, at=A("to give or grab"), dur=1.2)]
e += [G([P([(1040, 770), (1280, 770)], width=6), SM(1160, 770, 190, "stand")], at=t_number + 0.8),
      C(*hand(1160, 770, 190, "stand"), 12, width=7, at=t_number + 0.8)]
e += [AR((1400, 550), (1400, 330), width=8, color="accent", at=t_volt), AR((1400, 550), (1400, 770), width=8, color="accent", at=t_volt),
      P([(800, 330), (1400, 330)], width=3, color="muted", dash=12, at=t_volt), P([(1200, 770), (1400, 770)], width=3, color="muted", dash=12, at=t_volt)]
e += [T("voltage", 1580, 535, 64, color="accent", at=t_gap)]

e = scene("p020")
t_zinc, t_mn, t_pair, t_why, t_37 = A("the giver is zinc"), A("the grabber is manganese"), A("that pair gives"), A("so why can't"), A("three point seven volt")
e += [G([B([460, 340, 1260, 600], width=10), B([1260, 420, 1300, 520], width=8, fill="ink")], at=0)]
e += [G([B([480, 360, 1240, 580], width=3, fill=SHADE), B([560, 425, 1160, 515], width=4, fill=GREY)], at=1.0, dur=0.8)]
e += [L("zinc", 860, 220, to=[860, 440], at=t_zinc)]
e += [L("manganese dioxide", 860, 720, to=[700, 575], at=t_mn)]
e += [T("1.5 V", 1560, 470, 96, at=t_pair, until=t_why)]
e += [SM(1520, 800, 340, "think", at=t_why), G([B([1330, 200, 1730, 300], width=6), T("3.7 V AA?", 1530, 250, 56)], at=t_why + 0.5)]
e += [qmark(1700, 440, 110, at=t_37)]

e = scene("p021")
t_water, t_tear, t_h, t_theory, t_clever, t_car = (A("the electrolyte in"), A("can tear water"), A("into hydrogen"), A("in theory"),
                                                   A("with clever chemistry"), A("like each cell"))
MID = 470
e += [G(cliff(300, 800, 640, xr=1100), at=0, until=t_tear), G(drop(760, 610, 30), at=0.3, until=t_tear)]
e += [T("water-based electrolyte", 960, 150, 56, at=t_water, until=t_clever)]
e += [G(cliff(300, 800, MID, xr=1100), at=t_tear, dur=0.6)]
for k in range(4):
    t0 = round(t_tear + 0.6 + k * 0.3, 2)
    e += [G(drop(760 + (6 if k % 2 else -6), MID - 30, 30), at=t0, until=round(t0 + 0.3, 2), instant=True, dur=0.01)]
e += [G(drop(760, MID - 30, 30), at=round(t_tear + 1.8, 2), until=t_h, instant=True, dur=0.01)]
e += [G([C(720, 400, 22, width=5), C(790, 360, 18, width=5)], at=t_h, until=t_clever),
      G([C(860, 410, 26, width=5)], at=t_h + 0.3, until=t_clever)]
e += [mover([C(720, 400, 22, width=5), C(790, 360, 18, width=5), C(860, 410, 26, width=5)], t_h + 1.2, 0, -60, 2.0, until=t_clever)]
e[-3]["until"] = t_h + 1.2
e[-2]["until"] = t_h + 1.2
e += [T("H2", 620, 360, 48, at=t_h + 0.3, until=t_clever), T("O2", 960, 330, 48, at=t_h + 0.6, until=t_clever)]
e += [P([(300, 560), (1100, 560)], width=5, color="accent", dash=18, at=t_theory, dur=0.8), T("1.23 V", 1000, 520, 48, color="accent", at=t_theory + 0.4)]
e += [G(drop(760, MID - 30, 30) + [tick(560, MID - 60, 1.0)], at=t_clever, dur=0.6)]
car = [B([1250, 460, 1800, 780], width=8), B([1320, 420, 1400, 460], width=6, fill="ink"), B([1650, 420, 1730, 460], width=6, fill="ink")]
car += [P([(1250 + i * 550 / 6, 480), (1250 + i * 550 / 6, 760)], width=4) for i in range(1, 6)]
e += [G(car, at=t_car - 1.0, dur=0.8), B([1258, 470, 1250 + 550 / 6 - 4, 770], width=8, color="accent", at=t_car + 0.6),
      T("about 2 V", 1525, 370, 52, color="accent", at=t_car + 0.9)]

e = scene("p022")
t_split, t_lith, t_fizz, t_so, t_organic = A("splitting its own"), A("and lithium can't"), A("fizzing off"), A("so a lithium battery"), A("an organic liquid")
e += [G(cliff(300, 800, TALL, xr=1100), at=0, until=t_lith), G(drop(760, TALL - 30, 30), at=0.3, until=t_split + 0.5)]
for k in range(3):
    e += [mover(bubbles(740 + k * 30, TALL - 30, n=2, r=16), round(t_split + k * 0.6, 2), 0, -60, 1.5, until=t_lith)]
e += [mover(lee(860, 800, 320, "stop"), t_lith, -260, 0, 1.0, until=t_lith + 1.0)]
e += [G(lee(600, 800, 320, "stop", mood="surprised"), at=t_lith + 1.0, instant=True, dur=0.01)]
e += [G(drop(1060, 770, 45), at=t_lith, dur=0.4)]
e += [T("no!", 860, 380, 72, color="accent", at=t_lith + 1.0)]
for k in range(3):
    e += [mover(bubbles(1040 + k * 25, 640, n=3, r=14), round(t_fizz + k * 0.5, 2), 0, -140, 1.4)]
e += [slide_in(flask(1550, 800) + [T("water-free\nelectrolyte", 1550, 420, 52)], at=t_so, dx=360, secs=1.0, clip=[1260, 300, 1880, 820])]
e += [tick(1700, 650, 1.3, at=t_organic)]

e = scene("p023")
t_cob, t_drop, t_good, t_1980, t_doubled = A("with cobalt oxide"), A("and the drop becomes"), A("that cobalt oxide side"), A("around nineteen eighty"), A("roughly doubled")
e += [G(cliff(450, 800, TALL, xr=1800), at=0)]
e += [T("graphite", 625, 190, 52, at=0.5, until=t_1980)]
blk = [B([950, 690, 1250, 800], width=8), T("cobalt oxide", 1100, 745, 40)]
e += hold(slide_in(blk, at=t_cob, dy=-250, secs=0.8))
e += [AR((875, 520), (875, 250), width=7, color="accent", at=t_drop), AR((875, 520), (875, 790), width=7, color="accent", at=t_drop),
      P([(800, TALL), (875, TALL)], width=3, color="muted", dash=10, at=t_drop)]
e += [T("3.7 V", 1080, 470, 72, color="accent", at=t_drop + 0.4)]
gh = 340
gx = 1480
glasses = [C(gx - 12, 800 - gh * 0.9 - 4, 11, width=4, allow_overlap=True), C(gx + 12, 800 - gh * 0.9 - 4, 11, width=4, allow_overlap=True)]
e += [G([SM(gx, 800, gh, "point_left", mood="smile")] + glasses, at=t_good)]
e += [T("1980", gx, 400, 60, at=t_1980)]
e += [G(cliff(130, 400, 520, xr=420, fill=None, color="muted", dash=16), at=t_doubled, dur=1.0)]
e += [T("earlier", 265, 470, 44, color="muted", at=t_doubled + 0.6)]

e = scene("p024")
t_sale, t_1991, t_2019, t_nobel = A("went on sale"), A("nineteen ninety-one"), A("and in twenty"), A("shared the nobel")
cam = [B([560, 380, 1060, 620], width=8), B([1060, 430, 1180, 570], width=8), C(1220, 500, 50, width=8, allow_overlap=True),
       B([620, 320, 780, 380], width=6), B([460, 420, 560, 580], width=6, fill=GREY)]
e += [G(cam, at=0, until=t_2019, dur=0.8)]
e += [G([P([(1350, 250), (1450, 210), (1520, 280), (1420, 320), (1350, 250)], width=5), C(1385, 258, 9, width=4)], at=t_sale, until=t_2019)]
e += [L("1991", 450, 300, to=[510, 415], size=60, at=t_1991, until=t_2019)]
stage = [P([(420, 650), (1500, 650), (1500, 730), (420, 730), (420, 650)], width=8)]
e += [G(stage, at=t_2019, dur=0.6)]
names = [A("goodenough"), A("stanley"), A("akira")]
for i, x in enumerate((700, 960, 1220)):
    ch = [SM(x, 645, 300, "stand" if i != 1 else "wave")]
    if i == 0:
        ch += [C(x - 11, 645 - 270 - 3, 10, width=4, allow_overlap=True), C(x + 11, 645 - 270 - 3, 10, width=4, allow_overlap=True)]
    e += [G(ch, at=names[i])]
medal = [P([(915, 60), (960, 160), (1005, 60)], width=7, color="accent"), C(960, 200, 50, width=10, color="accent"),
         P([(945, 200), (975, 200)], width=6, color="accent")]
e += [G(medal, at=t_nobel, dur=0.6), T("Nobel 2019", 1300, 200, 64, color="accent", at=t_nobel + 0.4)]

e = scene("p025")
t_magic, t_six, t_stacked, t_rem, t_height, t_burn = (A("there's no magic"), A("it's six small"), A("stacked in a row"), A("and remember that"),
                                                     A("it gives lithium"), A("it can burn"))
nine = [B([400, 300, 700, 780], width=10), C(480, 270, 22, width=7, allow_overlap=True),
        P([(600, 248), (640, 248), (650, 270), (640, 292), (600, 292), (590, 270), (600, 248)], width=7)]
e += [G(nine, at=0)]
e += [T("9 V", 550, 540, 96, at=0.6, until=t_magic)]
cells = []
for i in range(6):
    y0 = 330 + i * 72
    cells.append(G([B([430, y0, 670, y0 + 60], width=5, fill=SHADE)], at=round(t_magic + 0.6 + i * (t_stacked - t_magic - 0.6) / 6, 2), dur=0.3))
e += cells
e += [T("6 × 1.5 V = 9 V", 1250, 300, 76, at=t_stacked)]
e += [slide_in(flask(1250, 790), at=t_rem, dx=600, secs=1.0, clip=[760, 420, 1880, 820]),
      T("water-free\nelectrolyte", 1620, 660, 48, at=t_rem + 0.6)]
e += [AR((1020, 780), (1020, 560), width=7, color="accent", at=t_height)]
for k in range(4):
    t0 = round(t_burn + k * 0.35, 2)
    e += [G(flame(1250, 545, 70 if k % 2 else 60, 130 if k % 2 else 110), at=t0, until=round(t0 + 0.35, 2) if k < 3 else None,
            instant=True, dur=0.01)]
e += [T("!", 1400, 560, 110, color="accent", at=A("but it has a catch"))]

# ---------------- Chapter 5: Inside your phone - the lithium shuttle
e = scene("p026")
t_tank, t_liquid, t_slides, t_inter, t_slot = A("not in a tank"), A("not floating"), A("it slides in"), A("chemists call this"), A("which just means")
e += [G(lee(300, 800, 280, "think"), at=0), qmark(470, 430, 130, at=0.5)]
e += [G([B([620, 320, 900, 520], width=8), B([900, 380, 930, 460], width=6, fill="ink")], at=t_tank), X(775, 420, 110, at=t_tank + 0.5, dur=0.5)]
beaker = [P([(1020, 300), (1020, 520), (1260, 520), (1260, 300)], width=8),
          P([(1020, 400), (1060, 385), (1100, 400), (1140, 415), (1180, 400), (1220, 385), (1260, 400)], width=5, color="muted")]
e += [G(beaker, at=t_liquid), X(1140, 420, 110, at=t_liquid + 0.6, dur=0.5)]
e += [G(sheets(700, 1720, (600, 720, 840), width=7), at=t_slides - 0.6, dur=0.6)]
e += [mover(lee(640, 714, 100, label="side"), t_slides, 560, 0, 1.6, clip=[560, 560, 1760, 720])]
e += [T("intercalation", 1180, 150, 80, at=t_inter)]
e += [T("= slotting in", 1180, 240, 56, color="accent", at=t_slot)]

e = scene("p027")
t_stacked, t_car, t_drive, t_one, t_cob, t_layers = (A("is stacked sheets"), A("like a"), A("lithium ions drive"), A("there's one lithium"),
                                                     A("the cobalt oxide on"), A("also built in"))
pencil = [P([(250, 440), (600, 440), (690, 475), (600, 510), (250, 510), (250, 440)], width=8), P([(600, 440), (600, 510)], width=5),
          P([(660, 464), (690, 475), (660, 486), (660, 464)], width=4, fill="ink")]
e += [G(pencil, at=0, until=t_car)]
e += [G(sheets(800, 1200, (380, 430, 480, 530, 580), width=5), at=t_stacked, until=t_car, dur=0.8),
      P([(700, 475), (790, 475)], width=4, color="muted", dash=10, at=t_stacked, until=t_car)]
cp, floors = carpark(200, 180, 800, 800, 4)
e += [G(cp, at=t_car, dur=0.8), T("graphite", 500, 120, 56, at=t_car + 0.3)]
spots = [(x, fy - 4) for fy in floors for x in (280, 380, 480, 580, 680, 760)]
spots = [s_ for i, s_ in enumerate(spots) if i % 2 == 0 or i % 5 == 0]
step = (t_one - t_drive) / len(spots)
LEE_SPOT = spots[5]
for i, (x, y) in enumerate(spots):
    tt = round(t_drive + i * step, 2)
    if (x, y) == LEE_SPOT:
        e += [G(lee(x, y, 110, label=False), at=tt, dur=0.3)]
    else:
        e += [SM(x, y, 110, mood="none", at=tt, dur=0.3)]
e += [T("1 Li : 6 C", 960, 470, 48, at=t_one + 1.0)]
cp2, _ = carpark(1120, 180, 1720, 800, 4)
e += [G(cp2, at=t_cob, dur=0.8), T("cobalt oxide", 1420, 120, 56, at=t_cob + 0.3)]
e += [G([P([(1160 + i * 140, f - 30), (1210 + i * 140, f - 30)], width=4, color="muted") for f in floors for i in range(4)],
        at=t_layers, dur=0.8)]


def car_at(x, y, ang=0.0, lee_in=True, flip=False, label=True):
    """Tiny car on a slope; (x, y) = middle of the wheel line, ang = slope in degrees (+ = going down to the right)."""
    a = math.radians(ang)
    sx = -1 if flip else 1
    rot = lambda px, py: (x + px * sx * math.cos(a) - py * math.sin(a), y + px * sx * math.sin(a) + py * math.cos(a))
    body = [rot(-70, -14), rot(70, -14), rot(70, -50), rot(30, -50), rot(15, -84), rot(-45, -84), rot(-60, -50), rot(-70, -50), rot(-70, -14)]
    els = [P(body, width=6, fill="bg")]
    for wx in (-40, 40):
        cx, cy = rot(wx, 0)
        els.append(C(cx, cy, 15, width=6))
    if lee_in:
        hx, hy = rot(-15, -62)
        els += [C(hx, hy, 14, width=5, color="accent"), P([rot(-15, -48), rot(-15, -30)], width=5, color="accent")]
        if label:
            lx, ly = rot(-15, -130)
            els.append(T("Li", lx, ly, 34, color="accent"))
    return els


e = scene("p028")
t_down, t_charge, t_tows, t_pull, t_same, t_hund = (A("lee drives downhill"), A("when you charge"), A("the charger tows"), A("pulling the electron"),
                                                   A("same atom"), A("hundreds of times"))
SL = math.degrees(math.atan2(350, 820))
road_y = lambda x: 420 + (x - 550) * 350 / 820
e += [G([B([150, 150, 550, 420], width=8), T("graphite", 350, 285, 52)], at=0),
      G([B([1370, 500, 1770, 770], width=8), T("cobalt oxide", 1570, 635, 48)], at=0.3),
      P([(550, 420), (1370, 770)], width=8, at=0.4, dur=0.8)]
X0, X1 = 640, 1260
e += [G(car_at(X0, road_y(X0), SL), at=0.8, until=t_down)]
e += [mover(car_at(X0, road_y(X0), SL), t_down, X1 - X0, road_y(X1) - road_y(X0), 2.2, motion="in", until=t_tows)]
truck = lambda x: car_at(x, road_y(x), SL, lee_in=False, flip=True, label=False) + [T("charger", x, road_y(x) - 140, 44)]
e += [slide_in(truck(1000), at=t_charge, dx=-120, dy=-120 * 350 / 820, secs=0.8, until=t_tows)]
rope = lambda xa, xb: P([(xa + 60, road_y(xa + 60) - 30), (xb - 60, road_y(xb - 60) - 30)], width=4)
e += [G([rope(1000, X1)], at=t_charge + 0.8, until=t_tows)]
TX = 700
dxm = TX - 1000
e += [mover(truck(1000) + [rope(1000, X1)] + car_at(X1, road_y(X1), SL), t_tows, dxm, dxm * 350 / 820, 3.0, motion="linear", until=t_same)]
e += [P([(1570, 490), (1570, 90), (350, 90), (350, 140)], width=5, color="accent", dash=16, at=t_pull, until=t_same, dur=1.2)]
els, _ = travel([dot(1570, 490, 13)], [(1570, 490), (1570, 90), (350, 90), (350, 140)], t_pull, speed=900, until=t_same)
e += els
n_loop = int((END() - t_same) / 0.9)
for k in range(n_loop):
    t0 = round(t_same + k * 0.9, 2)
    if k % 2 == 0:
        e += [mover(car_at(X0, road_y(X0), SL), t0, X1 - X0, road_y(X1) - road_y(X0), 0.9, until=round(t0 + 0.9, 2) if k < n_loop - 1 else None,
                    motion="linear")]
    else:
        e += [mover(car_at(X1, road_y(X1), SL), t0, X0 - X1, road_y(X0) - road_y(X1), 0.9, until=round(t0 + 0.9, 2) if k < n_loop - 1 else None,
                    motion="linear")]
cnt = ["100", "300", "500"]
for i, c_ in enumerate(cnt):
    t0 = round(t_hund + i * 1.0, 2) if i else t_same + 0.3
    t1 = round(t_hund + (i + 1) * 1.0, 2) if i < 2 else None
    e += [T(c_ + "...", 1050, 260, 80, color="accent", at=t0, until=t1)]

e = scene("p029")
t_door, t_crowd, t_called, t_rush, t_push = A("narrow doorways"), A("that crowding"), A("is called internal"), A("picture rush hour"), A("and the harder")
bld = [P([(1200, 640), (1200, 150), (1750, 150), (1750, 800), (1200, 800)], width=8)]
bld += [P([(1200, y), (1750, y)], width=5, color="muted") for y in (310, 470, 640)]
e += [G(bld + [P([(250, 800), (1200, 800)], width=8)], at=0, dur=0.8)]
front = [860, 960, 1060, 1140]
mid = [560, 660, 760]
for i, x in enumerate(front + mid):
    e += [SM(x, 796, 130, mood="none", at=round(0.3 + i * 0.25, 2), until=t_push, dur=0.3)]
e += [G(lee(820, 796, 130, label="top"), at=1.2, until=t_push)]
e += [G([P([(1200, 640), (1240, 640)], width=10, color="accent"), P([(1200, 640), (1200, 800)], width=4, color="accent")], at=t_door)]
e += [T("internal resistance", 900, 560, 56, at=t_called), P([(1110, 580), (1190, 630)], width=4, color="muted", at=t_called + 0.3)]
back = [300, 380, 460, 520]
for i, x in enumerate(back):
    e += [SM(x, 796, 130, mood="none", at=round(t_rush + i * 0.3, 2), until=t_push, dur=0.3)]
squeeze = [SM(x, 796, 130, mood="none") for x in front + mid + back] + lee(820, 796, 130)
e += [mover(squeeze, t_push, 30, 0, 0.6, motion="out")]
e += [G([AR((120, 700), (240, 700), width=8, head=26), AR((120, 600), (240, 600), width=8, head=26)], at=t_push + 0.3)]

e = scene("p030")
t_warm, t_lost, t_sags, t_game, t_cold, t_slow = (A("your phone gets warm"), A("some energy is lost"), A("the voltage sags"),
                                                  A("like during a game"), A("and in the cold"), A("the ions slow"))
panels = [[90, 140, 620, 800], [695, 140, 1225, 800], [1300, 140, 1830, 800]]
for i, pb in enumerate(panels):
    e += [B(pb, width=5, dash=18, color="muted", at=round(0.2 + i * 0.3, 2))]
hp = hand(300, 780, 330, "offer")
e += [G([SM(300, 780, 330, "offer"), B([hp[0] - 10, hp[1] - 90, hp[0] + 50, hp[1]], width=6, allow_overlap=True)], at=t_warm)]
e += [G(heat(hp[0] + 20, hp[1] - 110, n=3, gap=34, hgt=110, width=5, color="accent"), at=t_lost)]
e += [G(cliff(780, 1000, 300, ground=760, xr=1180), at=t_sags - 1.2, until=t_sags + 0.6), T("voltage", 960, 210, 52, at=t_sags - 0.8)]
e += [mover([P([(780, 300), (1000, 300)], width=8, color="accent")], t_sags, 0, 140, 1.2)]
e += [G(cliff(780, 1000, 440, ground=760, xr=1180), at=t_sags + 0.6, dur=0.3)]
gp = [B([1040, 560, 1180, 720], width=6), P([(1070, 640), (1100, 640)], width=4), P([(1085, 625), (1085, 655)], width=4),
      dot(1140, 630, 7, color="ink"), dot(1155, 655, 7, color="ink")]
e += [G(gp, at=t_game)]
flake = lambda x, y, r=26: [P([(x - r, y), (x + r, y)], width=4), P([(x - r * 0.5, y - r * 0.87), (x + r * 0.5, y + r * 0.87)], width=4),
                            P([(x - r * 0.5, y + r * 0.87), (x + r * 0.5, y - r * 0.87)], width=4)]
for i, (fx, fy) in enumerate(((1400, 230), (1560, 300), (1720, 220), (1480, 400), (1680, 420))):
    e += [G(flake(fx, fy), at=round(t_cold + i * 0.2, 2), dur=0.3)]
for k in range(int((END() - t_slow) / 0.5)):
    t0 = round(t_slow + k * 0.5, 2)
    d = 5 if k % 2 else -5
    e += [G([SM(x + d + k * 6, 760, 110, mood="none") for x in (1400, 1500, 1600)], at=t0, until=round(t0 + 0.5, 2), instant=True, dur=0.01)]
e += [G([SM(x, 760, 110, mood="none") for x in (1400, 1500, 1600)], at=t_cold + 0.8, until=t_slow, dur=0.3)]

e = scene("p031")
t_freez, t_hasnt, t_sags, t_warm, t_back = A("on a freezing"), A("the charge hasn't"), A("the voltage just"), A("warm it in"), A("comes back")
ph, scr = phone(800, 180, 1120, 760)
e += [G(ph + [P([(500, 780), (1400, 780)], width=6)], at=0, until=t_warm)]
e += [T("20%", 960, 470, 90, at=0.4, until=t_freez)]
e += [B(scr, width=4, fill="ink", at=t_freez, until=t_warm, dur=0.3)]
for i, (fx, fy) in enumerate(((560, 250), (640, 520), (1300, 300), (1380, 600), (560, 700), (1250, 160))):
    e += [G(flake(fx, fy, 22), at=round(0.3 + i * 0.25, 2), until=t_warm)]
e += [G(batt(1560, 420, 200, 90, level=0.2, text="still there", size=44), at=t_hasnt, until=t_warm)]
e += [AR((1560, 520), (1560, 680), width=8, at=t_sags, until=t_warm), T("voltage", 1560, 730, 44, at=t_sags + 0.3, until=t_warm)]
hp = (760 + 30, 800 - 380 * 0.42)
e += [G([SM(760, 800, 380, "stand"), P([(790, 610), (860, 610), (860, 690), (790, 690)], width=6)], at=t_warm)]
e += [mover(phone(1000, 150, 1100, 320)[0], t_warm, -180, 400, 1.0, motion="in", until=t_warm + 1.0, allow_overlap=True)]
e += [C(825, 650, 60, width=5, color="accent", at=t_warm + 1.2, allow_overlap=True),
      C(825, 650, 95, width=4, color="accent", at=t_warm + 1.6, allow_overlap=True)]
ph2, scr2 = phone(1300, 200, 1560, 700)
e += [G(ph2 + [screen_fill(scr2)] + batt(1430, 450, 150, 70, level=0.7) + [tick(1380, 580, 1.2)], at=t_back)]

# ---------------- Chapter 6: Twist - a dead battery isn't empty
def on_pan(pan, level, text=None, w=150, h=70):
    px, py = pan
    els = batt(px - 7, py - h / 2 + 8, w, h, level=level)
    if text:
        els.append(T(text, px, py + 78, 48))
    return els


e = scene("p032")
t_take, t_dead, t_same, t_atoms, t_nothing = A("take a fully"), A("and a completely dead"), A("they weigh the same"), A("same atoms"), A("nothing ran out")
s0, l0, r0 = scale(960, 800, 0)
s1, l1, r1 = scale(960, 800, -8)
e += [G(s0, at=0, until=t_take + 0.6, dur=0.8)]
e += [slide_in(on_pan(l0, 1.0, "100%"), at=t_take, dy=-200, secs=0.6, until=t_take + 0.6)]
e += [G(s1 + on_pan(l1, 1.0, "100%"), at=t_take + 0.6, until=t_dead + 0.8, instant=True, dur=0.01)]
e += [slide_in(on_pan(r1, 0.0, "0%"), at=t_dead, dy=-200, secs=0.6, until=t_dead + 0.8)]
e += [G(s0 + on_pan(l0, 1.0, "100%") + on_pan(r0, 0.0, "0%"), at=t_dead + 0.8, instant=True, dur=0.01)]
e += [T("=", 960, 215, 150, color="accent", at=t_same)]
e += [tick(600, 680, 1.1, at=t_atoms), tick(1200, 680, 1.1, at=t_atoms + 0.5)]
e += [T("nothing ran out", 960, 100, 60, at=t_nothing)]

e = scene("p033")
t_every, t_dead, t_charged, t_pos, t_never = A("every electron"), A("a dead battery"), A("charged isn't a"), A("it's a position"), A("a battery never")
cpl, fl = carpark(220, 340, 720, 800, 3)
cpr, fr = carpark(1200, 340, 1700, 800, 3)
e += [G(cpl, at=0, dur=0.6), G(cpr, at=0.2, dur=0.6),
      T("graphite", 470, 290, 48, at=0.4, until=t_pos), T("cobalt oxide", 1450, 290, 48, at=0.6, until=t_pos)]
loop = [(470, 330), (470, 140), (1450, 140), (1450, 330)]
e += [P(loop, width=5, color="accent", dash=16, at=t_every, until=t_charged, dur=1.0)]
els, _ = travel([dot(470, 330, 13)], loop, t_every, speed=900, until=t_charged)
e += els
# Same lithium in both states (QA): N_LI stickmen sit relaxed in cobalt oxide, then the same N_LI are crammed into graphite.
N_LI = 12                                 # 4 per floor in both car parks
LEE_DEAD, LEE_FULL = 5, 1                # Lee: middle floor when dead, top floor when charged (room for its tag)
relaxed = []
for fy in fr:
    for x in (1265, 1385, 1515, 1635):
        relaxed.append((x, fy - 6))
for i, (x, y) in enumerate(relaxed):
    if i == LEE_DEAD:
        e += [G(lee(x, y, 100, "sit", label=False), at=round(t_dead + i * 0.12, 2), until=t_charged, dur=0.3)]
    else:
        e += [SM(x, y, 100, "sit", mood="none", at=round(t_dead + i * 0.12, 2), until=t_charged, dur=0.3)]
e += [G(batt(960, 470, 170, 76, level=0.0, text="0%", size=48), at=t_dead, until=t_charged)]
cram = []
for fy in fl:
    for x in (288, 409, 530, 651):
        cram.append((x, fy - 4))
assert len(cram) == len(relaxed) == N_LI
for i, (x, y) in enumerate(cram):
    if i == LEE_FULL:
        e += [G(lee(x, y, 138, mood="worried", label=False), at=round(t_charged + i * 0.05, 2), dur=0.2)]
    else:
        e += [SM(x, y, 138, mood="none", at=round(t_charged + i * 0.05, 2), dur=0.2)]
# Lee's "Li" tag above the graphite roof, once the "graphite" heading has gone (keeps <= 3 labels on screen)
e += [T("Li", cram[LEE_FULL][0], 300, 36, color="accent", at=t_pos + 0.3)]
e += [G(batt(960, 470, 170, 76, level=1.0, text="100%", size=48), at=t_charged)]
e += [T("Charged = a position", 960, 160, 80, color="accent", at=t_pos)]
tank = [B([870, 620, 1030, 720], width=6), B([1030, 650, 1045, 690], width=4, fill="ink"), P(zig(885, 670, 1015, 670, n=4, amp=18), width=4)]
e += [G(tank, at=t_never), X(957, 670, 90, width=14, at=t_never + 0.6, dur=0.5)]

e = scene("p034")
t_energy, t_bond, t_waiting, t_road, t_give = A("the energy lives"), A("in how strongly"), A("a charged battery is"), A("have no road"), A("until you give")
e += [G(cliff(200, 900, 300, xr=1800), at=0, dur=0.6)]
e += [G(lee(640, 300, 200, "offer", electron=True), at=0.4, until=t_bond)]
e += [G(lee(640, 300, 200, "offer", electron=True, mood="worried"), at=t_bond, instant=True, dur=0.01)]
e += [AR((1000, 550), (1000, 310), width=6, color="muted", at=t_energy), AR((1000, 550), (1000, 790), width=6, color="muted", at=t_energy),
      T("energy", 1130, 550, 56, color="accent", at=t_energy + 0.4)]
chair = [P([(1480, 800), (1480, 650), (1510, 630)], width=8), P([(1480, 730), (1660, 730), (1660, 800)], width=8),
         P([(1660, 730), (1680, 690)], width=8)]
e += [G(chair, at=t_bond + 0.6)]
gate = [P([(860, 300), (860, 170)], width=8), P([(900, 300), (900, 170)], width=8), P([(860, 190), (900, 190)], width=6),
        P([(860, 240), (900, 240)], width=6), P([(880, 170), (880, 300)], width=4)]
e += [G(gate, at=t_waiting)]
e += [P([(905, 300), (1100, 330), (1350, 600), (1480, 700)], width=5, color="muted", dash=16, at=t_road, dur=1.0)]
hpl = hand(1460, 800, 380, "point_left", "l")
plug = [B([1080, 210, 1170, 270], width=6), P([(1080, 225), (1040, 225)], width=6), P([(1080, 255), (1040, 255)], width=6),
        P([(1170, 240), (1250, 260), (hpl[0] + 10, hpl[1] - 6)], width=6)]
e += [G([SM(1460, 800, 380, "point_left")] + plug, at=t_give - 0.6, dur=0.6)]
e += [mover([SM(1460, 800, 380, "point_left")] + plug, t_give + 0.2, -60, 0, 1.5)]
e[-2]["until"] = t_give + 0.2
e += [G(burst(1000, 240, 40, width=5), at=END(-1.0), dur=0.3)]

e = scene("p035")
t_ein, t_mass, t_heavier, t_nano, t_clip, t_far = (A("einstein's e"), A("energy has a tiny"), A("so a charged"), A("half a nanogram"),
                                                  A("that's less than"), A("far too little"))
e += [B([120, 140, 720, 520], width=8, fill="#3A3A3A", at=0, until=t_clip)]
e += [T("E = mc²", 420, 300, 100, color="bg", at=t_ein, until=t_clip)]
hair = []
for a in range(-150, -20, 18):
    r_ = 0.1 * 330
    cx, cy = 840, 800 - 330 * 0.9
    hair.append(P([(cx + r_ * math.cos(math.radians(a)), cy + r_ * math.sin(math.radians(a))),
                   (cx + r_ * 1.8 * math.cos(math.radians(a + 8)), cy + r_ * 1.8 * math.sin(math.radians(a + 8)))], width=4))
e += [G([SM(840, 800, 330, "point_left")] + hair, at=t_ein, until=t_clip)]
e += [T("energy has mass", 420, 430, 48, color="bg", at=t_mass, until=t_clip)]
sl, ll, rl = scale(1450, 800, 0, arm=260)
st, lt, rt = scale(1450, 800, -1.5, arm=260)      # the charged (left) side a hair heavier
e += [G(sl + on_pan(ll, 1.0, w=150, h=70) + on_pan(rl, 0.0, w=150, h=70), at=t_heavier, until=t_nano)]
e += [G(st + on_pan(lt, 1.0, w=150, h=70) + on_pan(rt, 0.0, w=150, h=70), at=t_nano, until=t_far, instant=True, dur=0.01)]
mag = [C(1190, 330, 70, width=8, allow_overlap=True), P([(1240, 380), (1300, 440)], width=12)]
e += [G(mag, at=t_nano + 0.4, until=t_far)]
e += [T("half a nanogram", 1450, 120, 52, at=t_nano + 0.4)]
clip_ = [P([(380, 520), (380, 300), (420, 260), (460, 300), (460, 560), (420, 600), (340, 600), (300, 560), (300, 260), (340, 220),
            (500, 220), (540, 260), (540, 520)], width=9)]
e += [G(clip_, at=t_clip, dur=1.0), T("over a billion\ntimes heavier", 420, 730, 48, at=t_clip + 0.8)]
e += [G(sl + on_pan(ll, 1.0, w=150, h=70) + on_pan(rl, 0.0, w=150, h=70), at=t_far, instant=True, dur=0.01)]
e += [T("=", 1450, 250, 90, color="muted", at=t_far + 0.3)]

# ---------------- Chapter 7: Why it dies in a drawer
DOOR = [1150, 250, 1450, 800]


def door(ajar=0):
    """Door in a frame; ajar = crack width in px (0 = shut)."""
    x0, y0, x1, y1 = DOOR
    els = [B(DOOR, width=8)]
    if ajar:
        els += [B([x1 - ajar - 4, y0 + 6, x1 - 6, y1 - 6], width=1, color="#3A3A3A", fill="#3A3A3A"),
                P([(x0 + 4, y0 + 4), (x1 - ajar, y0 + 24), (x1 - ajar, y1 - 24), (x0 + 4, y1 - 4), (x0 + 4, y0 + 4)], width=6, fill="bg"),
                C(x1 - ajar - 30, (y0 + y1) / 2, 10, width=5)]
    else:
        els += [C(x1 - 40, (y0 + y1) / 2, 10, width=5)]
    return els


e = scene("p036")
t_because, t_good, t_perfect, t_even, t_still = (A("because the door"), A("the electrolyte is"), A("isn't a perfect"), A("even switched off"),
                                                 A("never completely still"))
cab, tray, tfloor, _ = drawer(760, 800)
e += [G(cab + tray + batt(1070, tfloor - 40, 170, 70, level=0.15), at=0, until=t_because)]
e += [qmark(1070, 300, 200, at=1.2, until=t_because)]
e += [G(door(0), at=t_because, until=t_perfect, dur=0.6), G(bouncer(800, 800, 340, pose="stop"), at=t_because + 0.3, until=t_perfect)]
e += [tick(560, 330, 1.3, at=t_good + 0.6, until=t_perfect)]
e += [G(bouncer(800, 800, 340, mood="surprised"), at=t_perfect, instant=True, dur=0.01),
      T("z", 900, 390, 52, color="muted", at=t_perfect + 0.3), T("z", 950, 340, 40, color="muted", at=t_perfect + 0.6)]
e += [G(door(30), at=t_perfect + 0.5, instant=True, dur=0.01)]
e += [G([dot(1500, 520, 10, color="ink"), dot(1540, 580, 10, color="ink"), dot(1510, 640, 10, color="ink")], at=t_even)]
for k in range(3):
    els, _ = travel([dot(1500, 520 + k * 60, 10, color="ink")], [(1500, 520 + k * 60), (1430, 520 + k * 60)], round(t_still + k * 0.4, 2),
                    speed=150)
    e += els

e = scene("p037")
t_sneak, t_self, t_aa, t_li, t_chip, t_sip = (A("sneak across"), A("that's called selfdischarge"), A("a doublea loses"), A("a lithiumion battery"),
                                              A("its own safety"), A("quietly sipping"))
e += [G(door(30), at=0, until=t_aa), G(bouncer(800, 800, 340, mood="none"), at=0.2, until=t_aa),
      T("z", 900, 390, 52, color="muted", at=0.4, until=t_aa)]
for k in range(4):
    yy = 480 + k * 80
    els, _ = travel([dot(1600, yy, 11, color="ink")], [(1600, yy), (1430, yy), (1150, yy + 30), (420, yy + 40)], round(0.8 + k * 1.1, 2),
                    speed=260, until=t_aa, hold=False)
    e += els
for k in range(3):
    yy = 520 + k * 90
    els, _ = travel([dot(1600, yy, 11, color="accent")], [(1600, yy), (1430, yy), (1150, yy + 30), (300, yy + 30)], round(t_sneak + k * 0.8, 2),
                    speed=320, until=t_aa, hold=False)
    e += els
e += [T("self-discharge", 560, 250, 64, color="accent", at=t_self, until=t_aa)]
yrs = ["2026", "2027", "2028"]
for i, y_ in enumerate(yrs):
    t0 = round(t_aa + i * 1.1, 2)
    e += [G(calendar(260, 300, y_), at=t0, until=round(t0 + 1.1, 2) if i < 2 else None, instant=i > 0, dur=0.4 if i == 0 else 0.01)]
e += [G(batt(310, 560, 260, 110, level=0.95), at=t_aa + 0.3),
      el("gauge", x=650, y=600, r=95, start=0.92, value=0.88, mark=None, at=t_aa + 0.4, dur=3.0)]
e += [T("a few % a year", 470, 760, 48, at=A("a year") + 0.2)]
mos = ["Jan", "Feb", "Mar"]
for i, m in enumerate(mos):
    t0 = round(t_li + i * 0.8, 2)
    e += [G(calendar(1180, 300, m), at=t0, until=round(t0 + 0.8, 2) if i < 2 else None, instant=i > 0, dur=0.4 if i == 0 else 0.01)]
ph, scr = phone(1100, 470, 1260, 740)
e += [G(ph + batt(1180, 605, 90, 42, level=0.8), at=t_li + 0.3),
      el("gauge", x=1640, y=620, r=95, start=0.92, value=0.7, at=t_li + 0.4, dur=3.0)]
e += [T("a few % a month", 1400, 790, 48, at=A("a month") + 0.2)]
e += [G(chip(1430, 410, 0.9), at=t_chip)]
e += [P([(1440, 430), (1360, 470), (1270, 560)], width=6, color="accent", at=t_sip, dur=0.6)]
e += [G([dot(1290, 540, 6), dot(1330, 495, 6), dot(1380, 462, 6)], at=t_sip + 0.8)]

e = scene("p038")
t_lee, t_first, t_factory, t_elec, t_skin, t_sei, t_solid = (A("it's about lee"), A("on the very first"), A("back at the factory"),
                                                             A("the electrolyte touching"), A("forms a thin"), A("it's called the"),
                                                             A("the solid electrolyte"))
e += [G(lee(960, 780, 320, mood="worried"), at=0.2, until=t_first)]
e += [P([(1050, 440), (1060, 470)], width=4, color="muted", at=t_lee, until=t_first)]
fac = [B([200, 450, 700, 790], width=8), P([(200, 450), (280, 380), (280, 450), (360, 380), (360, 450), (440, 380), (440, 450)], width=7),
       B([560, 300, 620, 450], width=7), B([290, 620, 370, 790], width=6)]
e += [G(fac, at=t_first, until=t_elec, dur=0.6)]
conv = [P([(700, 720), (1500, 720)], width=7)] + [C(x, 745, 18, width=5) for x in (760, 940, 1120, 1300, 1460)]
e += [G(conv, at=t_factory - 0.4, until=t_elec)]
e += [mover(batt(760, 680, 130, 60, level=0.0), t_factory, 600, 0, 3.0, motion="linear", until=t_elec)]
e += [batt_fill(1360, 680, 130, 60, t_factory + 3.0, 1.0)]
e[-1]["until"] = t_elec
gr = sheets(250, 895, range(200, 801, 100), width=6)
e += [G(gr, at=t_elec, dur=0.6), B([915, 150, 1650, 800], width=1, color=WASH, fill=WASH, at=t_elec + 0.3, dur=0.6)]
e += [T("graphite", 570, 120, 52, at=t_elec + 0.2, until=t_sei), T("electrolyte", 1280, 200, 52, color="muted", at=t_elec + 0.5, until=t_sei)]
e += [P([(905, 150), (905, 800)], width=22, color="#3A3A3A", at=t_skin, dur=1.5)]
e += [T("SEI = protective skin", 1280, 470, 60, at=t_sei)]
e += [T("solid electrolyte interphase", 1280, 560, 40, color="muted", at=t_solid)]

e = scene("p039")
t_good, t_shields, t_costs, t_locked, t_box = (A("actually a good"), A("it shields"), A("but building it"), A("locked into the skin"),
                                               A("before you ever"))
e += [G(gr + [B([915, 150, 1650, 800], width=1, color=WASH, fill=WASH), P([(905, 150), (905, 800)], width=22, color="#3A3A3A")], at=0, dur=0.5)]
e += [T("SEI", 1000, 110, 52, at=0.3)]
e += [tick(1080, 120, 1.0, at=t_good)]
shield = [P([(905, 330), (995, 360), (985, 480), (905, 560), (825, 480), (815, 360), (905, 330)], width=8, fill="bg"),
          tick(870, 440, 1.0, color="accent")]
e += [G(shield, at=t_shields, until=t_costs + 0.6)]
lis = [(1250, 780), (1400, 780), (1550, 780)]
for i, (x, y) in enumerate(lis):
    e += [SM(x, y, 120, mood="none", at=round(t_costs + i * 0.3, 2), until=t_costs + 1.2)]
    e += [mover([SM(x, y, 120, "walk", mood="none")], t_costs + 1.2, 960 - x + i * 10, -60 * i, 1.6 + i * 0.4, motion="linear",
                until=round(t_costs + 2.8 + i * 0.4, 2))]
for i in range(3):
    by = 690 - i * 60
    e += [B([888, by, 930, by + 50], width=4, fill="ink", allow_overlap=True, at=round(t_costs + 2.8 + i * 0.4, 2), dur=0.3)]
e += [T("locked in", 1180, 620, 52, color="accent", at=t_locked)]
e += [G([B([1300, 230, 1600, 420], width=7), P([(1290, 270), (1610, 270)], width=7), T("−Li", 1450, 345, 60, color="accent")], at=t_box)]

e = scene("p040")
t_slow, t_thick, t_hot, t_one, t_dash, t_caught, t_never = (A("slowly every day"), A("it thickens"), A("it grows fastest"), A("then one day"),
                                                            A("sunny car dashboard"), A("lee gets caught"), A("and it never"))


def brick_row(r, x0=200, x1=800, h=60, base=800, fill="bg", cover=None, skip=None):
    y1 = base - r * h
    y0 = y1 - h
    off = 0 if r % 2 == 0 else 60
    els = []
    x = x0 - off
    while x < x1:
        a, b = max(x, x0), min(x + 120, x1)
        if b - a > 10 and (cover is None or (b > cover[0] and a < cover[1])) and (skip is None or b <= skip[0] or a >= skip[1]):
            els.append(B([a, y0, b, y1], width=5, fill=fill, allow_overlap=True))
        x += 120
    return els


rows_t = [0.2, t_slow, t_thick, t_hot]
for r, tt in enumerate(rows_t):
    e += [G(brick_row(r), at=tt, dur=0.6)]
e += [G(batt(1000, 330, 150, 64, level=1.0, text="100%", size=40) + heat(1000, 260, n=3, gap=40, hgt=60, color="accent", width=4),
        at=t_hot + 0.4, until=t_one)]
dash = [P([(1050, 700), (1250, 610), (1800, 610)], width=8), P([(1100, 610), (1300, 180)], width=6), P([(1300, 180), (1800, 180)], width=6)]
e += [G(dash, at=t_one, dur=0.6), WH(1180, 500, 70, spokes=3, width=8, at=t_one + 0.4)]
sun = [C(1640, 330, 55, width=7)] + [P([(1640 + 75 * math.cos(a * math.pi / 4), 330 + 75 * math.sin(a * math.pi / 4)),
                                         (1640 + 105 * math.cos(a * math.pi / 4), 330 + 105 * math.sin(a * math.pi / 4))], width=7, color="accent")
                                      for a in range(8)]
e += [G(sun, at=A("a hot afternoon"))]
ph, scr = phone(1380, 430, 1500, 610)
e += [G(ph + [T("100%", 1440, 520, 30)], at=t_dash - 1.0)]
e += [G(lee(500, 795, 300, "wave"), at=t_caught, until=t_never + 0.6)]
for r in range(4):
    e += [G(brick_row(r, cover=(380, 620)), at=round(t_caught + 0.6 + r * 0.2, 2), dur=0.3)]
e += [G(brick_row(4, skip=(400, 640)), at=t_never, dur=0.6)]
e += [G(lee(500, 795, 300, "wave", mood="worried"), at=t_never + 0.6, instant=True, dur=0.01)]
for r in range(4):
    e += [G(brick_row(r, cover=(380, 620)), at=t_never + 0.6, instant=True, dur=0.01)]
e += [G(brick_row(4, skip=(400, 640)), at=t_never + 0.6, instant=True, dur=0.01)]

e = scene("p041")
t_tired, t_lost, t_heat, t_100 = A("your battery isn't"), A("it has lost"), A("keep it out"), A("don't leave it")
ph, scr = phone(200, 120, 620, 800)
e += [G(ph, at=0), T("Battery health", 410, 330, 44, at=0.3), T("85%", 410, 470, 110, at=0.8)]
cp, fl = carpark(760, 200, 1260, 800, 3)
e += [G(cp, at=t_tired, dur=0.6)]
slots = [(x, fy - 4) for fy in fl for x in (820, 905, 990, 1075, 1160)]
empty = {1, 7, 13}
for i, (x, y) in enumerate(slots):
    tt = round(t_tired + 0.4 + i * 0.12, 2)
    if i in empty:
        e += [G([P([(x - 32, y - 70), (x + 32, y - 20)], width=4, color="muted"), P([(x - 32, y - 20), (x + 32, y - 70)], width=4, color="muted")],
                at=t_lost + 0.3 + (i % 3) * 0.3)]
    else:
        e += [SM(x, y, 120, mood="none", at=tt, dur=0.2)]
sun2 = [C(1560, 330, 50, width=7)] + [P([(1560 + 68 * math.cos(a * math.pi / 4), 330 + 68 * math.sin(a * math.pi / 4)),
                                          (1560 + 92 * math.cos(a * math.pi / 4), 330 + 92 * math.sin(a * math.pi / 4))], width=6)
                                       for a in range(8)]
e += [G(sun2, at=t_heat), X(1560, 330, 110, at=t_heat + 0.6, dur=0.5)]
e += [G([B([1420, 530, 1700, 690], width=7), T("100%", 1560, 610, 60)], at=t_100), X(1560, 610, 110, at=t_100 + 0.8, dur=0.5)]
e += [G(clock(1560, 770, 40), at=A("for days"))]

# ---------------- Chapter 8: The dark side - spikes and fire
def spike(x0, length, yc=500, half=70, teeth=5, fill="ink"):
    """Jagged dendrite growing to the right from a surface at x0."""
    pts = [(x0, yc - half)]
    for i in range(1, teeth + 1):
        f = i / (teeth + 1)
        pts.append((x0 + length * f, yc - half * (1 - f) - (22 if i % 2 else -6)))
    pts.append((x0 + length, yc))
    for i in range(teeth, 0, -1):
        f = i / (teeth + 1)
        pts.append((x0 + length * f, yc + half * (1 - f) + (22 if i % 2 == 0 else -6)))
    pts.append((x0, yc + half))
    return [P(pts, width=4, fill=fill)]


e = scene("p042")
t_neigh, t_fast, t_cold, t_arrive, t_faster, t_pile, t_spikes, t_dend = (
    A("some of its neighbours"), A("if you charge too"), A("or charge when"), A("the ions arrive"), A("faster than they"),
    A("so they pile up"), A("growing into tiny"), A("called dendrites"))
mini = []
for r in range(3):
    mini += brick_row(r, x0=1500, x1=1800, h=36, base=330)
e += [G(lee(1650, 320, 160, "wave", label="top"), at=0), G(mini, at=0.3)]
e += [tick(1560, 140, 1.2, at=0.8, until=t_neigh + 1.5)]
e[-3]["until"] = t_fast
e[-2]["until"] = t_fast
e[-1]["until"] = t_fast
cp, fl = carpark(150, 200, 650, 800, 4)
e += [G(cp, at=t_neigh, dur=0.6), T("graphite", 400, 140, 52, at=t_neigh + 0.4)]
rushers = [SM(x, 796, 120, "walk", mood="none", flip=True) for x in (1400, 1520, 1640, 1460, 1580, 1700)]
e += [mover(rushers, t_fast, -600, 0, 2.0, motion="out", until=t_pile)]
e += [G([P([(1820, 600), (1740, 600)], width=4, color="muted"), P([(1820, 650), (1760, 650)], width=4, color="muted"),
         P([(1820, 700), (1740, 700)], width=4, color="muted")], at=t_fast, until=t_arrive)]
for i, (fx, fy) in enumerate(((1450, 250), (1620, 320), (1780, 230))):
    e += [G(flake(fx, fy, 30), at=round(t_cold + i * 0.25, 2))]
e += [G([P([(650, 260 + i * 150), (690, 300 + i * 150)], width=5, color="accent") for i in range(4)] +
        [P([(690, 260 + i * 150), (650, 300 + i * 150)], width=5, color="accent") for i in range(4)], at=t_faster)]
pile = [SM(x, 796, 120, "stand", mood="none") for x in (800, 920, 1040, 860, 980)] + \
       [SM(x, 676, 120, "stand", mood="none") for x in (740, 860)] + [SM(780, 556, 120, "stand", mood="none")]
e += [G(pile[:5], at=t_pile, until=A("bare lithium metal"), instant=True, dur=0.01),
      G(pile[5:], at=t_pile + 0.6, until=A("bare lithium metal"), dur=0.3)]
e += [G(spike(650, 150, 520, 80), at=A("bare lithium metal"), until=t_spikes)]
e += [G(spike(650, 300, 520, 90), at=t_spikes, instant=True, dur=0.01)]
e += [L("dendrite", 1100, 330, to=[900, 480], size=56, at=t_dend)]

e = scene("p043")
t_sep, t_hair, t_if, t_poke, t_now, t_short = A("sits a separator"), A("thinner than"), A("if a dendrite"), A("poke right through"), A("now the electrons"), A("that's a short")
lb = [B([150, 200, 600, 800], width=8)] + sheets(170, 580, (350, 500, 650), width=3, color="muted")
rb = [B([1320, 200, 1770, 800], width=8)] + sheets(1340, 1750, (350, 500, 650), width=3, color="muted")
e += [G(lb + rb, at=0, dur=0.6), G(spike(600, 120, 500, 60), at=0.4, until=t_if)]
e += [P([(960, 220), (960, 780)], width=4, at=t_sep, dur=0.8), T("separator", 960, 160, 52, at=t_sep + 0.4)]
e += [G([P([(1120 + 12 * math.sin(k * 0.7), 260 + k * 25) for k in range(21)], width=30)], at=t_hair, until=t_now),
      T("a hair", 1120, 820, 48, at=t_hair + 0.4, until=t_now)]
e += [G(spike(600, 330, 500, 70), at=t_if, until=t_poke, instant=True, dur=0.01)]
e += [G(spike(600, 720, 500, 80), at=t_poke, instant=True, dur=0.01), G(burst(960, 500, 70), at=t_poke + 0.1, until=t_now + 1.0, dur=0.3)]
for k in range(6):
    els, _ = travel([dot(620, 500, 11, color="ink")], [(620, 500), (1310, 500)], round(t_now + k * 0.35, 2), speed=700, hold=False)
    e += els
e += [T("short circuit", 1140, 380, 56, color="accent", at=t_short)]
e += [P([(600, 190), (960, 80), (1320, 190)], width=4, color="muted", dash=14, at=t_short + 0.4, dur=0.8),
      X(960, 80, 30, width=8, at=t_short + 1.0, dur=0.4)]

e = scene("p044")
t_heat, t_more, t_elec, t_each, t_dom, t_chain, t_thermal = (A("the heat breaks"), A("which releases more"), A("then the flammable"),
                                                             A("each step heats"), A("burning dominoes"), A("this chain reaction"),
                                                             A("called thermal runaway"))
DW, DH, DB = 90, 330, 760
DX = [560, 900, 1240]


def domino(i, ang=0.0, fill="bg"):
    x0 = DX[i]
    cx, cy = x0 + DW, DB
    a = math.radians(ang)
    rot = lambda px, py: (cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a), cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a))
    pts = [rot(x0, DB), rot(x0, DB - DH), rot(x0 + DW, DB - DH), rot(x0 + DW, DB), rot(x0, DB)]
    els = [P(pts, width=8, fill=fill)]
    mx, my = rot(x0 + DW / 2, DB - DH / 2)
    els.append(dot(mx, my - 40 if not ang else my, 9, color="ink"))
    top = rot(x0 + DW / 2, DB - DH)
    return els, top


labels = ["short", "SEI breaks", "electrolyte"]
starts = [0.0, t_heat, t_elec]
fall = [t_each, t_dom, t_chain]
for i in range(3):
    up, top = domino(i)
    e += [G(up, at=starts[i], until=fall[i], dur=0.5), T(labels[i], DX[i] + DW / 2, 815, 44, at=starts[i] + 0.3, until=t_thermal)]
    for k, ang in enumerate((15, 30)):
        e += [G(domino(i, ang)[0], at=round(fall[i] + k * 0.15, 2), until=round(fall[i] + (k + 1) * 0.15, 2), instant=True, dur=0.01)]
    final = 42 if i < 2 else 80
    els_, ftop = domino(i, final)
    e += [G(els_ + flame(ftop[0], ftop[1] - 6, 46, 100), at=round(fall[i] + 0.3, 2), instant=True, dur=0.01)]
_, top0 = domino(0)
e += [G(flame(top0[0], top0[1] - 6, 40, 80), at=0.6, until=t_more)]
e += [G(flame(top0[0], top0[1] - 6, 56, 120), at=t_more, until=t_each, instant=True, dur=0.01)]
e += [T("thermal runaway", 960, 160, 84, color="accent", at=t_thermal)]
e += [G(heat(1500, 700, n=3, gap=50, hgt=140, color="accent", width=5), at=A("very hard"))]

e = scene("p045")
t_crush, t_over, t_defect, t_please, t_never, t_take = (A("a crushed or"), A("overcharging"), A("or a tiny factory"), A("so please"),
                                                        A("never puncture"), A("and take a swollen"))
e += [G(spike(220, 160, 250, 50), at=0)]
crushed = [P([(640, 210), (880, 230), (860, 260), (890, 290), (640, 300), (660, 270), (630, 240), (640, 210)], width=7),
           P([(740, 220), (760, 255), (745, 290)], width=4)]
e += [G(crushed, at=t_crush)]
e += [G(batt(1160, 255, 140, 64, level=1.0) + [AR((1290, 210), (1290, 150), width=5, head=16), AR((1320, 220), (1320, 160), width=5, head=16),
                                                 AR((1350, 210), (1350, 150), width=5, head=16)], at=t_over)]
e += [G([C(1600, 250, 70, width=8), P([(1650, 300), (1710, 360)], width=12), P(zig(1575, 250, 1625, 250, n=2, amp=8), width=4, color="accent")],
        at=t_defect)]
e += [SM(380, 800, 360, "stop", at=t_please)]
e += [G(batt(780, 640, 220, 100, level=0.8) + [P([(930, 560), (1050, 470)], width=6), P([(1050, 470), (1065, 460)], width=10)], at=t_never),
      X(790, 620, 140, width=18, at=t_never + 0.8, dur=0.6)]
hp = hand(1260, 800, 340, "offer")
puffy = [P([(hp[0] - 50, hp[1] - 60), (hp[0] + 50, hp[1] - 60), (hp[0] + 70, hp[1] - 40), (hp[0] + 50, hp[1] - 15), (hp[0] - 50, hp[1] - 15),
            (hp[0] - 70, hp[1] - 40), (hp[0] - 50, hp[1] - 60)], width=6, fill="bg")]
e += [SM(1260, 800, 340, "offer", at=t_take)]
binp = [P([(1500, 560), (1760, 560), (1730, 800), (1530, 800), (1500, 560)], width=8)]
tri = [(1630, 620), (1680, 710), (1580, 710)]
binp += [AR(tri[i], ((tri[i][0] + tri[(i + 1) % 3][0]) / 2, (tri[i][1] + tri[(i + 1) % 3][1]) / 2), width=5, head=16) for i in range(3)]
e += [G(binp, at=t_take + 0.2)]
e += [G(puffy, at=t_take + 0.4, until=A("a proper recycling"))]
e += [mover(puffy, A("a proper recycling"), 1630 - hp[0], 540 - hp[1], 0.9, motion="in",
            until=A("a proper recycling") + 0.9)]
e += [G([tick(1600, 470, 1.2)], at=A("a proper recycling") + 1.0)]

e = scene("p046")
t_water, t_burn, t_chargers, t_cold, t_full, t_chip, t_watch = (A("the waterfree electrolyte"), A("is the same one"), A("that's why chargers"),
                                                                A("when your battery is"), A("nearly full"), A("and why the battery"),
                                                                A("watching over it"))
e += [G(cliff(150, 550, 260, xr=1100), at=0), T("3.7 V", 350, 210, 64, color="accent", at=0.4)]
e += [G(flask(820, 800), at=t_water), T("water-free electrolyte", 820, 380, 40, at=t_water + 0.5)]
e += [G(flame(820, 560, 60, 110), at=t_burn)]
e += [G(batt(1500, 330, 260, 110, level=0.9) + [P([(1644, 330), (1760, 330), (1760, 480), (1840, 480)], width=6)], at=t_chargers)]
e += [G(flake(1700, 170, 30), at=t_cold)]
e += [el("gauge", x=1500, y=660, r=120, start=0.9, value=0.25, mark=0.25, at=t_full - 0.4, dur=3.0)]
e += [G(chip(1500, 190, 0.9), at=t_chip, until=t_watch)]
e += [G(chip(1500, 190, 0.9, binoculars=True), at=t_watch, instant=True, dur=0.01)]

# ---------------- Chapter 9: Payoff
e = scene("p047")
t_loaded, t_split, t_ion, t_elec, t_reunite, t_again, t_hot = (A("loaded and uncomfortable"), A("it split in two"), A("the ion through"),
                                                               A("the electron through"), A("and it reunited"), A("again and again"),
                                                               A("until one hot day"))
e += [G(cell(labels=None, wire=True, el_label=False), at=0, until=t_hot, dur=0.5)]
for k in range(int((t_split - 0.3) / 0.45)):
    t0 = round(0.3 + k * 0.45, 2)
    e += [G(lee(470 + (5 if k % 2 else -5), LEE_Y, LEE_H, "offer", electron=True, mood="worried"), at=t0, until=round(t0 + 0.45, 2),
            instant=True, dur=0.01)]
e += [G(lee(470, LEE_Y, LEE_H, plus=True), at=t_split, until=t_ion, instant=True, dur=0.01),
      dot(470, 520, 13, at=t_split, until=t_elec)]
e += lee_walk(470, 1420, LEE_Y, LEE_H, t_ion, 1.6, plus=True, until=t_reunite)
els, arr = road_dot(t_elec, speed=1100, until=t_reunite, end=(1450, 560))
e += els
e += [screen_fill(SCR, at=t_elec + 0.9, until=t_hot)]
e += [G(lee(1420, LEE_Y, LEE_H, "cheer"), at=t_reunite, until=t_again, instant=True, dur=0.01), G(burst(1420, 560, 70), at=t_reunite, until=t_again, dur=0.3)]
for k in range(int((t_hot - t_again) / 0.7)):
    t0 = round(t_again + k * 0.7, 2)
    a_, b_ = (1420, 470) if k % 2 == 0 else (470, 1420)
    e += [mover(lee(a_, LEE_Y, LEE_H, "walk", flip=a_ > b_), t0, b_ - a_, 0, 0.7, motion="linear", until=round(t0 + 0.7, 2))]
for r in range(4):
    e += [G(brick_row(r, x0=660, x1=1260), at=t_hot, dur=0.4)]
e += [G(lee(960, 795, 300, "wave"), at=t_hot + 0.4)]
for r in range(4):
    e += [G(brick_row(r, x0=660, x1=1260, cover=(840, 1080)), at=t_hot + 0.8, dur=0.3)]
e += [G(sun2, at=t_hot + 1.0)]

e = scene("p048")
t_hold, t_reaction, t_wire, t_noperf, t_drawer, t_leaks = (A("a battery doesn't"), A("it holds a reaction"), A("and your wire"),
                                                           A("no door is perfect"), A("so even in a"), A("it slowly leaks"))
cab, tray, tfloor, (tx0, tx1) = drawer(560, 800)
e += [G(cab, at=0, dur=0.5)]
inside = tray + batt(870, tfloor - 40, 170, 70, level=0.6)
e += [G(inside, at=0.2, until=t_drawer, clip=[tx0 + 4, 40, 1880, 860])]
e += [mover(inside, t_drawer, -330, 0, 3.0, motion="linear", clip=[tx0 + 4, 40, 1880, 860])]
e += [qmark(870, 330, 150, at=0.8, until=t_hold)]
tank = [B([1250, 300, 1550, 480], width=8), B([1550, 350, 1575, 430], width=6, fill="ink"), P(zig(1270, 390, 1530, 390, n=5, amp=30), width=5)]
e += [G(tank, at=t_hold, until=t_reaction), X(1400, 390, 140, width=18, at=t_hold + 0.6, until=t_reaction, dur=0.5)]
PAN = [1060, 60, 1820, 600]
e += [B(PAN, width=6, at=t_reaction, dur=0.5), P([(960, 500), (1060, 420)], width=4, color="muted", dash=12, at=t_reaction)]
e += [G(cliff(1110, 1420, 280, ground=560, xr=1780), at=t_reaction + 0.3, dur=0.6)]
e += [G(lee(1250, 280, 120, "offer", electron=True), at=t_reaction + 0.8)]
dr = [1395, 160, 1440, 280]
e += [B(dr, width=6, fill="bg", at=t_reaction + 1.0), C(1430, 225, 5, width=3, at=t_reaction + 1.0)]
e += [B([dr[0] - 8, dr[1] - 8, dr[2] + 8, dr[3]], width=5, color="accent", at=t_wire), P([(1445, 280), (1550, 290), (1700, 540)], width=5,
                                                                                      color="muted", dash=14, at=t_wire, dur=0.8)]
e += [P([(1442, 278), (1470, 300), (1500, 360), (1530, 440), (1560, 540)], width=5, color="accent", at=t_noperf, dur=3.0)]
e += [P([(tx0, 590), (tx0 + 60, 600)], width=4, color="accent", at=t_leaks, dur=0.8), P([(tx0, 610), (tx0 + 40, 640)], width=4, color="accent",
                                                                                      at=t_leaks + 0.4, dur=0.8)]

e = scene("p049")
t_sub, t_follow = A("subscribe"), A("and follow the")
cab, tray, tfloor, (tx0, tx1) = drawer(560, 800)
e += [G(cab + [P([(tx0, 500), (tx0 + 26, 500), (tx0 + 26, 530), (tx0, 530)], width=6)], at=0, dur=0.4)]
e += [slide_in(lee(560, 460, 220, "stand"), at=0.3, dy=240, secs=0.6, until=1.2, clip=[40, 40, 1880, 458], allow_overlap=True)]
e += [G(lee(560, 460, 220, "wave"), at=1.2, until=t_sub - 0.4, instant=True, dur=0.01, allow_overlap=True)]
els, arr = travel(lee(560, 460, 220, "stand"), [(560, 460), (700, 380), (840, 800)], t_sub - 0.4, speed=900, hold=False, allow_overlap=True)
e += els
e += [G([B([1300, 560, 1700, 680], width=8), T("subscribe", 1500, 620, 56)], at=0.5)]
e += lee_walk(840, 1150, 800, 220, arr, max(0.6, t_follow - arr), until=None, end_pose="point_right")
e += [SP(1500, 440, 60, at=t_follow)]

if MISSING:
    raise SystemExit("phrases not found:\n  " + "\n  ".join(MISSING))
out = EP / "scenes.json"
out.write_text(json.dumps(S, indent=1))
missing = [p["id"] for p in SCRIPT["paragraphs"] if p["id"] not in S]
print(f"wrote {out} with {len(S)} scenes; missing: {missing}")
