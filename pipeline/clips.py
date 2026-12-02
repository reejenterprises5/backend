#!/usr/bin/env python3
"""Drawn clips: short silent viewfinder-style clips (1920x1080, 30 fps, 4-6 s) drawn with PIL in the channel style.

A clip is a little animated drawing seen "through a viewfinder": off-white mat with a thin ink border, corner
brackets, a REC dot, a tag, a running timecode and the credit "Drawn clip" bottom-left. The picture inside is
drawn with the stickman.py Canvas (ink on off-white, or off-white on ink for the deep sea) with the orange
spark only on the thing we follow.

The script marks them in a paragraph's Visual line ("DRAWN CLIP, six seconds, silent: ...").

    python3 pipeline/clips.py EP plan      # write final/clips.json (id, at-seconds, duration, mode, position, credit)
    python3 pipeline/clips.py EP check     # print the plan + spacing check, write nothing
    python3 pipeline/clips.py EP frames    # sample PNGs + contact sheet in work/frames/clips/ (light, no video)
    python3 pipeline/clips.py EP render [--only c1] [--force] [--ss 2]   # work/renders/clips/<id>.mp4  (HEAVY: heavy.sh)

assemble.py overlays the clips listed in final/clips.json on the finished picture (mode "full" replaces the
whole frame for the clip's length, with a short cross-fade; mode "inset" shows it as a smaller picture-in-picture
at `position` (top-left, top-right, bottom-left, bottom-right or [x, y]) with `scale` of the frame width).
`plan` needs work/timing.json (build_timing.py); without it the timing is estimated from the voice files
exactly like build_timing.py does (flagged in clips.json) - re-run `plan` after build_timing.py.
Clips never start within 25 s of the end of the previous clip (checked, warned).
"""
from __future__ import annotations

import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from common import VIDEO, episode_dir, load_json, load_script, save_json
from sfx import load_timing, resolve_when
from stickman import STYLE, Canvas, H, W, blend, draw_spark

FPS = VIDEO["fps"]
MIN_GAP = 25.0                 # seconds between the end of one clip and the start of the next
MIN_DUR, MAX_DUR = 4.0, 6.0    # the owner's brief: 4-6 s clips (the script says 6-7 s; capped here, see clips.json)
CREDIT = "Drawn clip"
INK, BG, ACCENT, MUTED = STYLE["ink"], STYLE["bg"], STYLE["accent"], STYLE["muted"]
MAT = 54                       # width of the off-white viewfinder mat (px)

NUM_WORDS = {"three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}

# which drawing belongs to which note in the script (matched on keywords of the Visual line, then by order)
SCENES = [
    {"scene": "ocean-wire", "tag": "OPEN SEA", "keys": ["ocean waves", "wire sinking"], "when": "0.3"},
    {"scene": "coil-ship", "tag": "DOCKSIDE", "keys": ["coil", "ship's hold"], "when": "0.6"},
    {"scene": "descent", "tag": "DEPTH", "keys": ["drops down", "layers of sea"], "when": "0.2"},
    {"scene": "stumps", "tag": "HILLSIDE", "keys": ["hillside", "stumps"], "when": "0.3"},
    {"scene": "seabed", "tag": "SEABED", "keys": ["seabed", "dark seabed"], "when": "0.3"},
]


# ============================================================ small math / camera helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


class Cam:
    """World -> screen transform with per-layer horizontal parallax."""

    def __init__(self, cv: Canvas, cx, cy, z, par=1.0):
        self.cv, self.cx, self.cy, self.z, self.par = cv, cx, cy, z, par

    def layer(self, par):
        return Cam(self.cv, self.cx, self.cy, self.z, par)

    def p(self, x, y):
        return ((x - self.cx * self.par) * self.z + W / 2, (y - self.cy) * self.z + H / 2)

    def line(self, pts, col=INK, w=6):
        self.cv.line([self.p(*q) for q in pts], col, max(1.0, w * self.z))

    def poly(self, pts, fill):
        self.cv.d.polygon([(self.cv.s(x), self.cv.s(y)) for x, y in (self.p(*q) for q in pts)], fill=fill)

    def ell(self, x, y, rx, ry, col=INK, w=6, fill=None):
        sx, sy = self.p(x, y)
        rx, ry = rx * self.z, ry * self.z
        s = self.cv.s
        self.cv.d.ellipse([s(sx - rx), s(sy - ry), s(sx + rx), s(sy + ry)], outline=col if w else None,
                          width=int(s(max(1.0, w * self.z))) if w else 0, fill=fill)

    def dot(self, x, y, r, fill):
        self.ell(x, y, r, r, fill, 0, fill)


def lum(img: Image.Image, box) -> float:
    a = np.asarray(img.crop(box).resize((8, 8)), dtype=float)
    return float((0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]).mean())


def tc(t: float) -> str:
    f = int(round(t * FPS))
    return f"00:00:{f // FPS:02d}:{f % FPS:02d}"


# ============================================================ viewfinder HUD
def af_box(cv: Canvas, x, y, size, col, w=6, leg=0.28):
    """Auto-focus square made of four corner ticks."""
    h = size / 2
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cx, cy = x + sx * h, y + sy * h
        L = size * leg
        cv.line([(cx - sx * L, cy), (cx, cy), (cx, cy - sy * L)], col, w)


def hud(cv: Canvas, t: float, tag: str, credit: str, rec_blink=True):
    """Mat + border + corner brackets + REC dot + tag + timecode + credit."""
    m = MAT
    img = cv.img
    s = cv.ss
    # pick bracket colour per corner from what is underneath (light on dark, ink on light)
    inset = m + 38
    L = 92
    corners = {}
    for name, (cx, cy) in {"tl": (inset, inset), "tr": (W - inset, inset), "bl": (inset, H - inset), "br": (W - inset, H - inset)}.items():
        box = (int((cx - 60) * s), int((cy - 60) * s), int((cx + 60) * s), int((cy + 60) * s))
        corners[name] = BG if lum(img, box) < 110 else INK
    # mat (off-white frame around the picture)
    d = cv.d
    for rect in ((0, 0, W, m), (0, H - m, W, H), (0, 0, m, H), (W - m, 0, W, H)):
        d.rectangle([cv.s(rect[0]), cv.s(rect[1]), cv.s(rect[2]), cv.s(rect[3])], fill=BG)
    d.rectangle([cv.s(m), cv.s(m), cv.s(W - m), cv.s(H - m)], outline=INK, width=cv.s(5))
    # corner brackets
    for name, (sx, sy) in {"tl": (1, 1), "tr": (-1, 1), "bl": (1, -1), "br": (-1, -1)}.items():
        cx = inset if sx > 0 else W - inset
        cy = inset if sy > 0 else H - inset
        cv.line([(cx + sx * L, cy), (cx, cy), (cx, cy + sy * L)], corners[name], 9)
    # centre cross-hair
    cc = BG if lum(img, (int((W / 2 - 40) * s), int((H / 2 - 40) * s), int((W / 2 + 40) * s), int((H / 2 + 40) * s))) < 110 else INK
    for a, b in (((-30, 0), (-10, 0)), ((10, 0), (30, 0)), ((0, -30), (0, -10)), ((0, 10), (0, 30))):
        cv.line([(W / 2 + a[0], H / 2 + a[1]), (W / 2 + b[0], H / 2 + b[1])], cc, 4)
    # mat text (all tiny, inside the 54 px mat: never touches the picture or the subtitle area)
    ty, ts = m / 2, 26
    on = (not rec_blink) or int(t * 2) % 2 == 0
    if on:
        cv.circle(70, ty, 9, "ink", 0, fill="ink")
    cv.text("REC", 96, ty, ts, "ink", anchor="lm")
    cv.text("1080p  30", W / 2, ty, ts - 4, "muted", anchor="mm")
    cv.text(tag, W - 70, ty, ts, "ink", anchor="rm")
    cv.text(credit, 70, H - m / 2, ts, "ink", anchor="lm")
    cv.text(tc(t), W - 70, H - m / 2, ts - 2, "muted", anchor="rm")


# ============================================================ scenes (content only; HUD is added afterwards)
LIGHT = BG
DARK = INK
DEEP = "#16181c"


def scene_ocean_wire(cv: Canvas, t: float, u: float, spec: dict):
    pan, push = smooth(u / 0.62), smooth((u - 0.42) / 0.58)
    wx = 1560
    cam = Cam(cv, lerp(640, wx - 20, pan) , lerp(540, 800, push), lerp(1.0, 3.3, push))

    def surf(x):
        return 520 + 16 * math.sin(2 * math.pi * x / 380 - 1.7 * t) + 9 * math.sin(2 * math.pi * x / 170 - 3.1 * t + 1)

    xs = list(range(-900, 3500, 20))
    cam.poly([(x, surf(x)) for x in xs] + [(3500, 4200), (-900, 4200)], DARK)
    # light wave lines inside the dark water
    for k in range(1, 7):
        pts = [(x, surf(x) + 55 * k + 7 * k * math.sin(2 * math.pi * x / (300 + 40 * k) - (1.2 + 0.2 * k) * t + k)) for x in xs]
        cam.line(pts, blend(LIGHT, DARK, 0.55 if k < 4 else 0.3), 5)
    cam.line([(x, surf(x)) for x in xs], LIGHT, 6)                       # bright crest line
    for k in (-1, -2):                                                  # distant wave strokes above the horizon
        cam.line([(x, 470 + 22 * k + 6 * math.sin(2 * math.pi * x / 220 - 2 * t + k)) for x in xs], MUTED, 3)
    # the wire: ink above water, light below, with beads sinking along it
    ys = surf(wx)
    top = [(wx - 520 * (1 - s), 40 + (ys - 40) * s ** 1.8) for s in np.linspace(0, 1, 40)]
    low = [(wx + 26 * s + 12 * math.sin(2 * math.pi * (1.4 * s - 0.4 * t)), ys + 1500 * s) for s in np.linspace(0, 1, 60)]
    cam.line(top, INK, 3.2)
    cam.line(low, LIGHT, 3.2)
    for i in range(24):
        s = ((i / 24) + t * 0.09) % 1.0
        x = wx + 26 * s + 12 * math.sin(2 * math.pi * (1.4 * s - 0.4 * t))
        cam.dot(x, ys + 1500 * s, 5.5, LIGHT)
    if push > 0.3:                                                     # a few drifting specks near the wire
        for i in range(14):
            sx = wx + 220 * math.sin(i * 12.9898) + 30 * math.sin(t + i)
            sy = ys + 100 + ((i * 97 + t * 40) % 900)
            cam.dot(sx, sy, 3, blend(LIGHT, DARK, 0.5))


def _bez(p0, p1, p2, p3, n=70):
    out = []
    for s in np.linspace(0, 1, n):
        a, b, c, d = (1 - s) ** 3, 3 * s * (1 - s) ** 2, 3 * s * s * (1 - s), s ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def scene_coil_ship(cv: Canvas, t: float, u: float, spec: dict):
    follow, pull = smooth(u / 0.55), smooth((u - 0.45) / 0.55)
    cam = Cam(cv, lerp(520, 1000, follow) + 150 * pull, lerp(600, 560, follow), lerp(1.45, 1.15, follow) - 0.45 * pull)
    # water + ship
    waterline = 900
    for k in range(6):
        y = waterline + 30 + k * 40
        cam.line([(x, y + 8 * math.sin(2 * math.pi * x / 300 - 1.5 * t + k)) for x in range(-600, 2800, 30)], MUTED if k else INK, 4)
    cam.poly([(1180, 760), (1900, 760), (1790, 910), (1290, 910)], BG)
    cam.line([(1180, 760), (1900, 760), (1790, 910), (1290, 910), (1180, 760)], INK, 7)
    cam.poly([(1700, 640), (1830, 640), (1830, 760), (1700, 760)], BG)
    cam.line([(1700, 760), (1700, 640), (1830, 640), (1830, 760)], INK, 6)
    cam.line([(1740, 640), (1740, 540), (1790, 540), (1790, 640)], INK, 6)
    cam.poly([(1420, 704), (1580, 704), (1580, 764), (1420, 764)], DARK)           # open hold
    # the coil: orange wire rings seen at an angle (the outer ring shrinks as wire pays out)
    cx0, cy0 = 470, 650
    for layer in (2, 1, 0):
        for i in range(4):
            rx = (95 + 52 * i) * (1 - 0.10 * u * (i / 3))
            ry = rx * 0.42
            yy = cy0 + layer * 30
            cam.ell(cx0, yy, rx, ry, INK, 30)
            cam.ell(cx0, yy, rx, ry, ACCENT, 19)
    cam.ell(cx0, cy0 + 2 * 30, 70, 29, INK, 0, DARK)                                # hollow centre
    # the wire from the coil, over an arch, down into the hold, striped to look like it is sliding
    path = _bez((470, 535 - 30 * 0 + 0), (700, 90), (1320, 120), (1500, 740))
    wf = 1 - 0.5 * smooth((u - 0.5) / 0.5)
    cam.line(path, INK, 25 * wf)
    cam.line(path, ACCENT, 15 * wf)
    seglen = [math.dist(a, b) for a, b in zip(path, path[1:])]
    total = sum(seglen)
    off = (t * 190) % 46
    acc, nxt = 0.0, off
    for (a, b), sl in zip(zip(path, path[1:]), seglen):
        while nxt < acc + sl:
            f = (nxt - acc) / sl
            x, y = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
            nx, ny = -(b[1] - a[1]) / sl, (b[0] - a[0]) / sl
            cam.line([(x - nx * 8 * wf, y - ny * 8 * wf), (x + nx * 8 * wf, y + ny * 8 * wf)], INK, 3)
            nxt += 46
        acc += sl
    cam.line([(1420, 704), (1580, 704)], INK, 7)                                    # hatch lip in front of the wire end
    cam.poly([(1420, 696), (1580, 696), (1580, 708), (1420, 708)], BG)
    cam.line([(1420, 708), (1580, 708)], INK, 7)


def scene_descent(cv: Canvas, t: float, u: float, spec: dict):
    d = smooth(u / 0.92)
    cy = lerp(540, 3380, d)
    fin = smooth((u - 0.78) / 0.22)
    cam = Cam(cv, lerp(960, 1010, fin), lerp(cy, 3400, fin), lerp(1.0, 1.35, fin))
    floor_y, surface_y = 3520, 330
    # water column: bands from off-white to deep ink
    nb = 64
    for i in range(nb):
        y0 = surface_y + (floor_y + 400 - surface_y) * i / nb
        y1 = surface_y + (floor_y + 400 - surface_y) * (i + 1) / nb + 2
        k = (i / nb) ** 0.7
        col = blend(DEEP, BG, 1 - k) if k < 1 else DEEP
        cam.poly([(-400, y0), (2400, y0), (2400, y1), (-400, y1)], col)
    cam.poly([(-400, 0), (2400, 0), (2400, surface_y), (-400, surface_y)], BG)
    sw = [(x, surface_y + 10 * math.sin(2 * math.pi * x / 300 - 2 * t)) for x in range(-400, 2400, 20)]
    cam.line(sw, INK, 6)
    for ly in (900, 1700, 2600):                                      # faint dashed layer lines between water zones
        for x in range(-300, 2300, 120):
            cam.line([(x, ly), (x + 60, ly)], blend(LIGHT, DEEP, 0.22), 3)
    # marine snow
    rng = np.random.default_rng(7)
    for i in range(110):
        x = rng.uniform(-100, 2020)
        y0 = rng.uniform(surface_y + 100, floor_y)
        sp = rng.uniform(15, 40)
        y = surface_y + 100 + ((y0 - surface_y - 100 - t * sp) % (floor_y - surface_y - 100))
        dep = clamp((y - surface_y) / 1500)
        cam.dot(x, y, rng.uniform(2.5, 5), blend(LIGHT, blend(DEEP, BG, 0.3), 0.55 * dep + 0.15))
    # anglerfish with a glowing lure
    fx, fy = 1180 + 70 * math.sin(t * 0.8), 2480 + 18 * math.sin(t * 1.3)
    body = [(fx + 120 * math.cos(a), fy + 78 * math.sin(a) * (1 + 0.1 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 40)]
    cam.poly(body, DEEP)
    cam.line(body + [body[0]], LIGHT, 6)
    cam.line([(fx + 118, fy), (fx + 190, fy - 50 + 10 * math.sin(t * 2)), (fx + 180, fy + 52)], LIGHT, 6)   # tail
    cam.dot(fx - 70, fy - 15, 11, LIGHT)
    cam.dot(fx - 67, fy - 15, 5, DEEP)
    cam.line([(fx - 105, fy + 28), (fx - 80, fy + 36), (fx - 60, fy + 28)], LIGHT, 5)                          # grin
    stalk = _bez((fx - 60, fy - 70), (fx - 90, fy - 190), (fx - 230, fy - 190), (fx - 250, fy - 90))
    cam.line(stalk, LIGHT, 5)
    glow = 0.65 + 0.35 * math.sin(t * 4)
    for r, a in ((70, 0.10), (48, 0.18), (30, 0.35)):
        cam.dot(fx - 250, fy - 90, r * (0.9 + 0.1 * glow), blend(LIGHT, DEEP, a))
    cam.dot(fx - 250, fy - 90, 13, LIGHT)
    # sea floor + the orange glint
    fl = [(x, floor_y + 28 * math.sin(x / 210) + 14 * math.sin(x / 83 + 1)) for x in range(-400, 2400, 20)]
    cam.poly(fl + [(2400, 4400), (-400, 4400)], blend(DEEP, BG, 0.92))
    cam.line(fl, blend(LIGHT, DEEP, 0.55), 5)
    for i in range(7):
        x = 150 + i * 280 + (i % 2) * 60
        cam.line([(x, floor_y + 90 + 15 * (i % 3)), (x + 120, floor_y + 90 + 15 * (i % 3))], blend(LIGHT, DEEP, 0.25), 4)
    gx, gy = cam.p(1000, floor_y - 38)
    k = smooth((u - 0.7) / 0.2)
    if k > 0:
        draw_spark(cv, {"x": gx, "y": gy, "r": 34 * k * cam.z, "rays": 8, "spin": 1.2}, 1.0, t)
    if u > 0.55:                                                       # auto-focus square locks on the glint
        lock = smooth((u - 0.55) / 0.35)
        af_box(cv, gx, gy, lerp(520, 150, lock), BG if lock < 1 else ACCENT, 6)


def scene_stumps(cv: Canvas, t: float, u: float, spec: dict):
    pan = smooth(u / 0.82)
    z = lerp(1.0, 1.28, smooth((u - 0.6) / 0.4))
    cam = Cam(cv, lerp(1000, 2850, pan), 540 + 40 * smooth((u - 0.6) / 0.4), z)

    def hill(x, k):
        return [480, 560, 640][k] + [60, 80, 90][k] * math.sin(x / [520, 430, 380][k] + k) + [30, 36, 40][k] * math.sin(x / 170 + 2 * k)
    xs = list(range(-800, 4400, 25))
    pars = (0.45, 0.72, 1.0)
    for k in range(3):
        c = cam.layer(pars[k])
        pts = [(x, hill(x, k)) for x in xs]
        c.poly(pts + [(4400, 1600), (-800, 1600)], BG)
        c.line(pts, MUTED if k == 0 else INK, [3, 4.5, 6][k])
    # rows of stumps on the three hills (rings on top), shrinking with distance
    for k in range(3):
        c = cam.layer(pars[k])
        sc = [0.5, 0.75, 1.0][k]
        for i, x in enumerate(range(-600, 4200, [150, 190, 235][k])):
            if k == 2 and abs(x - 3000) < 330:
                continue                                              # leave room for the one standing tree
            jit = ((i * 37 + k * 11) % 23) - 11
            bx, by = x + jit * 3, hill(x + jit * 3, k) + 14
            hh, ww = 58 * sc * (0.8 + 0.3 * ((i + k) % 3) / 2), 34 * sc
            col = INK if k else MUTED
            c.poly([(bx - ww, by), (bx - ww * 0.82, by - hh), (bx + ww * 0.82, by - hh), (bx + ww, by)], BG)
            c.line([(bx - ww, by), (bx - ww * 0.82, by - hh)], col, 4 * sc + 1)
            c.line([(bx + ww, by), (bx + ww * 0.82, by - hh)], col, 4 * sc + 1)
            c.ell(bx, by - hh, ww * 0.82, ww * 0.3, col, 4 * sc + 1, BG)
            c.ell(bx, by - hh, ww * 0.46, ww * 0.16, col, 2.5 * sc + 1)
    # the one tree that is still standing, with a drop at a cut in the bark
    c = cam.layer(1.0)
    tx, base = 3000, hill(3000, 2) + 14
    c.poly([(tx - 34, base), (tx - 24, base - 330), (tx + 24, base - 330), (tx + 34, base)], BG)
    c.line([(tx - 34, base), (tx - 24, base - 330)], INK, 7)
    c.line([(tx + 34, base), (tx + 24, base - 330)], INK, 7)
    for (dx, dy, r) in ((0, -440, 150), (-120, -380, 100), (120, -385, 105), (-60, -500, 90), (70, -505, 95)):
        c.ell(tx + dx + 5 * math.sin(t * 1.2 + dx), base + dy, r, r * 0.86, INK, 6, BG)
    c.ell(tx, base - 440, 150, 129, BG, 0, BG)
    c.ell(tx + 5 * math.sin(t * 1.2), base - 440, 148, 128, INK, 0, None)
    # (leaf outline re-drawn over the fill so the crown reads as one cloud)
    for (dx, dy, r) in ((0, -440, 150), (-120, -380, 100), (120, -385, 105)):
        c.ell(tx + dx, base + dy, r, r * 0.86, INK, 6, None)
    cut = (tx + 6, base - 210)
    c.line([(cut[0] - 14, cut[1] - 26), (cut[0] + 6, cut[1] + 6), (cut[0] - 6, cut[1] + 30)], INK, 5)
    wob = 1 + 0.06 * math.sin(t * 4)
    dx, dy = cut[0] + 36, cut[1] + 4
    c.poly([(dx, dy - 52), (dx + 22 * wob, dy - 8), (dx + 20 * wob, dy + 12), (dx, dy + 24), (dx - 20 * wob, dy + 12), (dx - 22 * wob, dy - 8)], ACCENT)
    c.dot(dx - 8, dy - 2, 3.5, INK)
    c.dot(dx + 8, dy - 2, 3.5, INK)
    sx, sy = c.p(dx, dy - 8)
    if u > 0.5:
        lock = smooth((u - 0.5) / 0.4)
        af_box(cv, sx, sy, lerp(460, 190, lock), INK, 6)


def scene_seabed(cv: Canvas, t: float, u: float, spec: dict):
    glide = smooth(u / 0.9)
    cam = Cam(cv, lerp(500, 1850, glide ** 0.8) + 25 * math.sin(t * 0.7), 540 + 8 * math.sin(t * 1.1), 1.0)
    cv.d.rectangle([0, 0, cv.s(W), cv.s(H)], fill=DEEP)
    # dune contour lines (light on dark)
    for k in range(7):
        c = cam.layer(0.55 + 0.07 * k)
        base = 560 + 62 * k
        pts = [(x, base + 26 * math.sin(x / 260 + k) + 12 * math.sin(x / 97 + 2 * k)) for x in range(-1200, 4600, 30)]
        c.line(pts, blend(LIGHT, DEEP, 0.18 + 0.08 * k), 4)
    c = cam.layer(1.0)
    for (rx, ry, rr) in ((900, 840, 60), (1500, 900, 80), (2600, 860, 70), (3300, 880, 50)):
        c.ell(rx, ry, rr, rr * 0.55, blend(LIGHT, DEEP, 0.5), 5, DEEP)
    # the cable: copper core with an orange ring, lying across the sand
    path = [(x, 760 + 60 * math.sin(x / 700 + 0.5) + 0.12 * (x - 1800)) for x in range(1500, 4200, 40)]
    c.line(path, INK, 48)
    c.line(path, ACCENT, 36)
    c.line(path, LIGHT, 11)
    for i in range(0, len(path), 2):
        x, y = path[i]
        c.line([(x, y - 21), (x, y + 21)], INK, 3)
    # small fish swims across, front to back
    fx = lerp(2300, 700, smooth((u - 0.45) / 0.55))
    fy = 470 + 24 * math.sin(t * 2.2)
    body = [(fx + 62 * math.cos(a), fy + 30 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28)]
    c.poly(body, DEEP)
    c.line(body + [body[0]], LIGHT, 4.5)
    c.line([(fx + 58, fy), (fx + 96, fy - 26 + 8 * math.sin(t * 9)), (fx + 96, fy + 26 + 8 * math.sin(t * 9)), (fx + 58, fy)], LIGHT, 4.5)
    c.dot(fx - 34, fy - 6, 5.5, LIGHT)
    # drifting particles
    rng = np.random.default_rng(3)
    for i in range(90):
        x = rng.uniform(0, 1920)
        y = (rng.uniform(0, 1080) - t * rng.uniform(8, 26)) % 1080
        cv.circle(x + 18 * math.sin(t + i), y, rng.uniform(1.5, 3.2), blend(LIGHT, DEEP, 0.45), 0, fill=blend(LIGHT, DEEP, 0.45))


SCENE_FN = {"ocean-wire": scene_ocean_wire, "coil-ship": scene_coil_ship, "descent": scene_descent,
            "stumps": scene_stumps, "seabed": scene_seabed}


def clip_tag(spec: dict, t: float) -> str:
    if spec["scene"] == "descent":
        d = int(3800 * smooth(t / spec["duration"] / 0.92))
        return f"DEPTH {d:,} m"
    return spec["tag"]


def draw_clip_frame(spec: dict, t: float, ss=2) -> Image.Image:
    cv = Canvas(ss)
    SCENE_FN[spec["scene"]](cv, t, clamp(t / spec["duration"]), spec)
    hud(cv, t, clip_tag(spec, t), spec.get("credit", CREDIT))
    return cv.finish()


# ============================================================ planning
def script_duration(visual: str) -> float | None:
    m = re.search(r"\b(three|four|five|six|seven|eight)\s+seconds?\b", visual, re.I)
    return float(NUM_WORDS[m.group(1).lower()]) if m else None


def plan(ep: Path, timing=None, timing_source=None, model="uniform") -> dict:
    script = load_script(ep)
    if timing is None:
        timing, timing_source = load_timing(ep)
    segs = {s["id"]: s for s in timing["segments"]}
    notes = [p for p in script["paragraphs"] if re.match(r"\s*DRAWN CLIP", p.get("visual", ""), re.I)]
    warnings, clips, used = [], [], set()
    for idx, p in enumerate(notes):
        vis = p["visual"].lower()
        best = max((i for i in range(len(SCENES)) if i not in used),
                   key=lambda i: (sum(k in vis for k in SCENES[i]["keys"]), i == idx), default=None)
        if best is None:
            warnings.append(f"{p['id']}: more DRAWN CLIP notes than drawings - skipped")
            continue
        used.add(best)
        sc = SCENES[best]
        seg = segs[p["id"]]
        want = script_duration(p["visual"]) or 6.0
        dur = clamp(want, MIN_DUR, MAX_DUR)
        if dur != want:
            warnings.append(f"{p['id']}: script asks for {want:g} s, clip capped at {dur:g} s (owner brief: {MIN_DUR:g}-{MAX_DUR:g} s)")
        words = len(p["tts_text"].split())
        at, _ = resolve_when(sc["when"], seg, words, p["tts_text"], model)
        latest = seg["end"] - dur - 0.15
        if at > latest:
            at = max(seg["speech_start"], latest)
        if at + dur > seg["end"] + 0.01:
            warnings.append(f"{p['id']}: clip ({dur:g} s) is longer than its paragraph ({seg['duration']:.1f} s)")
        clips.append({"id": f"c{len(clips) + 1}", "paragraph": p["id"], "scene": sc["scene"], "tag": sc["tag"],
                      "at": round(at, 3), "duration": dur, "end": round(at + dur, 3), "mode": "full", "position": None,
                      "scale": None, "credit": CREDIT, "script_duration": want,
                      "file": f"work/renders/clips/c{len(clips) + 1}.mp4"})
    clips.sort(key=lambda c: c["at"])
    for i, c in enumerate(clips, 1):
        c["id"] = f"c{i}"
        c["file"] = f"work/renders/clips/c{i}.mp4"
    gaps = [round(b["at"] - a["end"], 2) for a, b in zip(clips, clips[1:])]
    for a, b, g in zip(clips, clips[1:], gaps):
        if g < MIN_GAP:
            warnings.append(f"{a['id']} -> {b['id']}: only {g:g} s apart (need >= {MIN_GAP:g} s)")
    if len(notes) != len(SCENES):
        warnings.append(f"script has {len(notes)} DRAWN CLIP notes, library has {len(SCENES)} drawings")
    return {"episode": ep.name, "timing_source": timing_source, "total": timing["total"], "min_gap_s": MIN_GAP,
            "gaps_s": gaps, "warnings": warnings, "clips": clips}


# ============================================================ rendering
def render_clip(spec: dict, out: Path, ss=2):
    n = int(round(spec["duration"] * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
    for f in range(n):
        ff.stdin.write(draw_clip_frame(spec, f / FPS, ss).tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit(f"ffmpeg failed on {spec['id']}")


def clip_path(ep: Path, spec: dict) -> Path:
    return ep / spec["file"]


def ensure_clips_rendered(ep: Path, clips: list[dict], ss=2, force=False):
    for c in clips:
        p = clip_path(ep, c)
        if force or not p.exists():
            print(f"rendering {c['id']} ({c['scene']}, {c['duration']:g}s) -> {p}", flush=True)
            render_clip(c, p, ss)


# ============================================================ overlay on the finished picture (used by assemble.py)
def overlay_clips(ep: Path, picture: Path, clips: list[dict], out: Path, fade=0.2):
    """Re-encode `picture` with every clip overlaid at its `at` time (full = whole frame, inset = picture-in-picture)."""
    inputs = ["-i", str(picture)]
    filt, last = [], "[0:v]"
    for i, c in enumerate(clips, 1):
        inputs += ["-i", str(clip_path(ep, c))]
        at, dur = float(c["at"]), float(c["duration"])
        chain = f"[{i}:v]format=yuva420p,"
        if c.get("mode", "full") == "inset":
            sc = float(c.get("scale") or 0.4)
            w = int(round(W * sc / 2) * 2)
            h = int(round(w * H / W / 2) * 2)
            chain += f"scale={w}:{h},"
            pos = c.get("position") or "top-right"
            mg = 60
            if isinstance(pos, (list, tuple)):
                x, y = int(pos[0]), int(pos[1])
            else:
                x = mg if "left" in pos else W - w - mg
                y = mg if "top" in pos else H - h - mg
        else:
            x = y = 0
        chain += (f"fade=t=in:st=0:d={fade}:alpha=1,fade=t=out:st={dur - fade:.3f}:d={fade}:alpha=1,"
                  f"setpts=PTS-STARTPTS+{at:.3f}/TB[c{i}]")
        filt.append(chain)
        nxt = f"[v{i}]"
        filt.append(f"{last}[c{i}]overlay={x}:{y}:eof_action=pass:enable='between(t,{at:.3f},{at + dur:.3f})'{nxt}")
        last = nxt
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", last, "-an",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "4", str(out)]
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


# ============================================================ CLI
def print_plan(pl: dict):
    print("timing:", pl["timing_source"])
    for c in pl["clips"]:
        print(f"  {c['id']}  {c['paragraph']}  {c['scene']:11s} at {c['at']:8.2f}s  dur {c['duration']:g}s  end {c['end']:8.2f}s  "
              f"{c['mode']}  (script said {c['script_duration']:g}s)")
    print("gaps between clips (s):", pl["gaps_s"], f"(min required {MIN_GAP:g})")
    for w in pl["warnings"]:
        print("WARN", w)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("cmd", choices=["plan", "check", "frames", "render"])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--ss", type=int, default=2, help="supersampling (1 = fast draft)")
    ap.add_argument("--timing")
    ap.add_argument("--word-model", choices=["uniform", "chars"], default="uniform")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    if a.cmd in ("plan", "check"):
        timing, src = load_timing(ep, a.timing)
        pl = plan(ep, timing, src, a.word_model)
        print_plan(pl)
        if a.cmd == "plan":
            (ep / "final").mkdir(exist_ok=True)
            save_json(ep / "final" / "clips.json", pl)
            print("wrote", ep / "final" / "clips.json")
        return
    pl = load_json(ep / "final" / "clips.json")
    if not pl:
        sys.exit("final/clips.json missing: run `clips.py EP plan` first")
    clips = [c for c in pl["clips"] if not a.only or c["id"] in a.only]
    if a.cmd == "frames":
        out = ep / "work" / "frames" / "clips"
        out.mkdir(parents=True, exist_ok=True)
        for c in clips:
            tiles = []
            for f in (0.02, 0.2, 0.4, 0.6, 0.8, 0.99):
                t = c["duration"] * f
                im = draw_clip_frame(c, t, a.ss)
                im.save(out / f"{c['id']}-{int(f * 100):02d}.png")
                tiles.append(im.resize((640, 360)))
            sheet = Image.new("RGB", (1920, 720), "white")
            for i, tl in enumerate(tiles):
                sheet.paste(tl, ((i % 3) * 640, (i // 3) * 360))
            sheet.save(out / f"{c['id']}-sheet.png")
            print("wrote", out / f"{c['id']}-sheet.png")
    else:
        ensure_clips_rendered(ep, clips, a.ss, a.force)


if __name__ == "__main__":
    main()
