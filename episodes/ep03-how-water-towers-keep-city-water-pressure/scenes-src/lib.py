"""Helpers to compose scenes.json for ep03 (generator; based on ep02's scenes-src/lib.py)."""
import json
import math
import re
import sys

ROOT = "/home/user/backend"
EP = ROOT + "/episodes/ep03-how-water-towers-keep-city-water-pressure"
sys.path.insert(0, ROOT + "/pipeline")
sys.path.insert(0, ROOT + "/channel/intro-sting")
from stickman import text_bbox  # noqa: E402

SCRIPT = json.load(open(EP + "/script.json"))
TIMING = {s["id"]: s for s in json.load(open(EP + "/work/timing.json"))["segments"]}
TXT = {p["id"]: p["tts_text"] for p in SCRIPT["paragraphs"]}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


SCENES = {}
MISSING = []


class S:
    def __init__(self, pid):
        self.pid = pid
        self.words = [norm(w) for w in TXT[pid].split()]
        seg = TIMING[pid]
        self.speech = seg["speech"]
        self.end = round(seg["duration"] - (seg["speech_start"] - seg["start"]), 2)
        self.els = []
        SCENES[pid] = self

    def w(self, phrase, d=0.0, occ=1):
        ph = [p for p in (norm(x) for x in phrase.split()) if p]
        found = 0
        for i in range(len(self.words)):
            if self.words[i:i + len(ph)] == ph:
                found += 1
                if found == occ:
                    return round(max(0.0, self.speech * i / len(self.words) + d), 2)
        MISSING.append(f"{self.pid}: phrase {phrase!r} not found")
        return 0.0

    def pct(self, p):
        return round(self.speech * p / 100, 2)

    def add(self, *els, at=0, until=None, dur=None):
        for e in flat(els):
            e = dict(e)
            e.setdefault("at", at)
            if until is not None:
                e.setdefault("until", until)
            if dur is not None:
                e.setdefault("dur", dur)
            self.els.append(e)
        return self


def flat(x):
    out = []
    for e in x:
        if isinstance(e, (list, tuple)):
            out += flat(e)
        else:
            out.append(e)
    return out


R = lambda v: round(v, 1)


def pts(p):
    return [[R(x), R(y)] for x, y in p]


# ---------------- primitives
def man(x, y, h=340, pose="stand", mood="smile", flip=False, **kw):
    e = {"type": "stickman", "x": x, "y": y, "h": h, "pose": pose, "mood": mood}
    if flip:
        e["flip"] = True
    e.update(kw)
    return e


def text(t, x, y, size=64, color="ink", **kw):
    e = {"type": "text", "text": t, "x": x, "y": y, "size": size, "color": color}
    e.update(kw)
    return e


def label(t, x, y, to=None, size=44, **kw):
    e = {"type": "label", "text": t, "x": x, "y": y, "size": size}
    if to:
        e["to"] = [R(to[0]), R(to[1])]
    e.update(kw)
    return e


def arrow(a, b, color="ink", width=8, head=34, **kw):
    e = {"type": "arrow", "from": [R(a[0]), R(a[1])], "to": [R(b[0]), R(b[1])], "color": color, "width": width,
         "head": head}
    e.update(kw)
    return e


def box(x0, y0, x1, y1, lab=None, size=44, **kw):
    e = {"type": "box", "xy": [R(x0), R(y0), R(x1), R(y1)]}
    if lab:
        e["label"] = lab
        e["size"] = size
    e.update(kw)
    return e


def circ(x, y, r, lab=None, **kw):
    e = {"type": "circle", "x": R(x), "y": R(y), "r": r}
    if lab:
        e["label"] = lab
    e.update(kw)
    return e


def path(p, color="ink", width=8, **kw):
    e = {"type": "path", "points": pts(p), "color": color, "width": width}
    e.update(kw)
    return e


def dashed(p, color="ink", width=6, on=22, off=16, **kw):
    return path(p, color, width, dash=[on, off], **kw)


def spark(x, y, r=40, **kw):
    e = {"type": "spark", "x": x, "y": y, "r": r}
    e.update(kw)
    return e


def drop(x, y, r=30, arms="none", mood="smile", **kw):
    """Drip (orange) or a crowd drop (color='muted', mood='none', legs=False)."""
    e = {"type": "drop", "x": R(x), "y": R(y), "r": r, "arms": arms, "mood": mood}
    e.update(kw)
    return e


def travel(points, r=26, dur=1.5, trail=True, **kw):
    e = {"type": "drop", "path": pts(points), "r": r, "dur": dur, "trail": trail, "arms": "none", "mood": "smile"}
    e.update(kw)
    return e


def crowd(x, y, r=15):
    return drop(x, y, r, "none", "none", color="muted", legs=False, dur=0.25)


def dot(x, y, r=11, color="accent"):
    return {"type": "circle", "x": R(x), "y": R(y), "r": r, "width": 2 * r, "color": color, "dur": 0.25,
            "allow_overlap": True}


def xmark(cx, cy, s=60, color="ink", width=10):
    return [path([(cx - s, cy - s), (cx + s, cy + s)], color, width, dur=0.3),
            path([(cx + s, cy - s), (cx - s, cy + s)], color, width, dur=0.3)]


def arcpts(cx, cy, r, a0, a1, n=24):
    """points on a circle arc, angles in degrees (0 = right, 90 = down)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ground(x0, x1, y=860, width=6):
    return path([(x0, y), (x1, y)], "ink", width)


def burst(cx, cy, r0=30, r1=70, n=8, color="accent", width=7):
    return [path([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                 color, width, dur=0.3) for a in [i * 2 * math.pi / n + 0.2 for i in range(n)]]


def hatch(x0, x1, y0, y1, step=34, color="muted", width=3):
    """diagonal hatching inside a rectangle (shading)."""
    els = []
    x = x0 - (y1 - y0)
    while x < x1:
        a = (x, y1)
        b = (x + (y1 - y0), y0)
        if a[0] < x0:
            a = (x0, y1 - (x0 - a[0]))
        if b[0] > x1:
            b = (x1, y0 + (b[0] - x1))
        if a[0] < b[0]:
            els.append(path([a, b], color, width, dur=0.3))
        x += step
    return els


# ---------------- water tower pieces
def water(x0, x1, ysurf, ybot, lines=2):
    """water fill: wavy surface line + a few muted ripples below."""
    n = 16
    surf = [(x0 + (x1 - x0) * i / n, ysurf + 4 * math.sin(i * 1.3)) for i in range(n + 1)]
    els = [path(surf, "ink", 5, dur=0.4)]
    for k in range(lines):
        yy = ysurf + (ybot - ysurf) * (k + 1) / (lines + 1)
        if ybot - ysurf > 40:
            xa, xb = x0 + (x1 - x0) * (0.15 + 0.1 * k), x0 + (x1 - x0) * (0.55 + 0.1 * k)
            els.append(path([(xa, yy), (xb, yy)], "muted", 4, dur=0.3))
    return els


def ball_tower(cx, gy=860, r=150, leg_h=330, legs=4):
    """classic golf-ball tower on tall legs. returns (els, tank_centre_y)."""
    cy = gy - leg_h - r
    els = [circ(cx, cy, r, width=8, dur=0.7)]
    # legs from the lower sphere to the ground, splayed
    for f, sx in ((0.75, -1), (0.75, 1), (0.3, -1), (0.3, 1))[:legs]:
        top = (cx + sx * r * f, cy + r * math.sqrt(1 - f * f))
        els.append(path([top, (cx + sx * (r * f + 40), gy)], "ink", 7, dur=0.4))
    yb = cy + r + leg_h * 0.45
    els.append(path([(cx - r * 0.75 - 18, yb), (cx + r * 0.75 + 18, yb)], "ink", 5, dur=0.3))
    els.append(path([(cx, cy + r), (cx, gy)], "ink", 9, dur=0.3))  # riser
    els += [path([(cx, cy - r), (cx, cy - r - 26)], "ink", 6), path([(cx - 16, cy - r - 26), (cx + 16, cy - r - 26)], "ink", 6)]
    return els, cy


def golf_tower(cx, gy=860, r=140, stem=300):
    """golf-ball tower on a single fat column."""
    cy = gy - stem - r
    els = [circ(cx, cy, r, width=8, dur=0.6),
           path([(cx - 28, cy + r - 4), (cx - 40, gy)], "ink", 8), path([(cx + 28, cy + r - 4), (cx + 40, gy)], "ink", 8),
           path([(cx - 70, gy), (cx + 70, gy)], "ink", 7)]
    for (dx, dy) in ((-60, -60), (0, -85), (60, -60), (-80, 0), (-25, -20), (35, -15), (85, 5), (-45, 50), (20, 60), (75, 55)):
        els.append(circ(cx + dx * r / 140, cy + dy * r / 140, 7 * r / 140, width=4, dur=0.2))
    return els, cy


class Tower:
    """cutaway tower: rectangular tank, conical roof + vent, 4 legs, central riser (two lines)."""

    def __init__(self, cx, gy=860, w=360, th=260, leg_h=300, riser=46):
        self.cx, self.gy, self.w, self.th, self.leg_h, self.rw = cx, gy, w, th, leg_h, riser
        self.x0, self.x1 = cx - w / 2, cx + w / 2
        self.yb = gy - leg_h
        self.yt = self.yb - th
        self.roof = self.yt - w * 0.22

    def frame(self, vent=True, legs=True, riser=True, roof=True):
        cx, x0, x1, yt, yb, gy = self.cx, self.x0, self.x1, self.yt, self.yb, self.gy
        els = [path([(x0, yt), (x0, yb), (x1, yb), (x1, yt)], "ink", 8, dur=0.6)]
        if roof:
            els.append(path([(x0 - 14, yt), (cx, self.roof), (x1 + 14, yt)], "ink", 8, dur=0.4))
        if vent and roof:
            els += [path([(cx, self.roof), (cx, self.roof - 24)], "ink", 7),
                    path([(cx - 18, self.roof - 24), (cx + 18, self.roof - 24)], "ink", 7)]
        if legs:
            for sx in (-1, 1):
                els.append(path([(cx + sx * self.w * 0.42, yb), (cx + sx * (self.w * 0.5 + 30), gy)], "ink", 7, dur=0.4))
                els.append(path([(cx + sx * self.w * 0.18, yb), (cx + sx * self.w * 0.24, gy)], "ink", 5, dur=0.4))
            ym = yb + self.leg_h * 0.5
            els.append(path([(cx - self.w * 0.47, ym), (cx + self.w * 0.47, ym)], "ink", 5, dur=0.3))
        if riser:
            els += self.riser_lines(gy)
        return els

    def riser_lines(self, ybot):
        return [path([(self.cx - self.rw / 2, self.yb), (self.cx - self.rw / 2, ybot)], "ink", 6, dur=0.4),
                path([(self.cx + self.rw / 2, self.yb), (self.cx + self.rw / 2, ybot)], "ink", 6, dur=0.4)]

    def level(self, f):
        """y of the water surface at fill fraction f."""
        return self.yb - (self.th - 14) * f

    def water(self, f=0.85, lines=2):
        return water(self.x0 + 6, self.x1 - 6, self.level(f), self.yb - 8, lines)


def house(cx, gy=860, w=150, h=110, window=True):
    x0, x1, yt = cx - w / 2, cx + w / 2, gy - h
    els = [path([(x0, yt), (x0, gy), (x1, gy), (x1, yt)], "ink", 7, dur=0.4),
           path([(x0 - 16, yt + 4), (cx, yt - h * 0.6), (x1 + 16, yt + 4)], "ink", 7, dur=0.3),
           path([(cx - 16, gy), (cx - 16, gy - 50), (cx + 16, gy - 50), (cx + 16, gy)], "ink", 5, dur=0.2)]
    if window and w >= 120:
        els.append(box(x0 + 14, yt + 18, x0 + 46, yt + 46, width=4, dur=0.2))
    return els


def tap(x, y, flow=False, s=1.0, color="accent"):
    """wall tap: pipe stub from the left, spout down at (x, y)."""
    els = [path([(x - 60 * s, y - 26 * s), (x, y - 26 * s), (x, y)], "ink", 8 * s, dur=0.3),
           path([(x - 30 * s, y - 26 * s), (x - 30 * s, y - 44 * s)], "ink", 6 * s, dur=0.2),
           path([(x - 44 * s, y - 44 * s), (x - 16 * s, y - 44 * s)], "ink", 6 * s, dur=0.2)]
    if flow:
        els += flowlines(x, y + 12 * s, 60 * s, color)
    return els


def flowlines(x, y, L=60, color="accent"):
    return [path([(x + dx, y), (x + dx * 1.6, y + L)], color, 5, dur=0.3) for dx in (-8, 0, 8)]


def shower(x, y, s=1.0):
    """showerhead: pipe comes down from (x, y-120s) and bends; head faces down at (x+60s, y)."""
    return [path([(x, y - 120 * s), (x, y - 40 * s), (x + 50 * s, y - 40 * s)], "ink", 8 * s, dur=0.3),
            path([(x + 25 * s, y - 10 * s), (x + 50 * s, y - 40 * s), (x + 75 * s, y - 10 * s), (x + 25 * s, y - 10 * s)],
                 "ink", 7 * s, dur=0.3)]


def shower_spray(x, y, s=1.0, color="accent", L=90):
    """spray lines below a shower() head at (x, y)."""
    return [path([(x + 50 * s + dx * 0.4, y), (x + 50 * s + dx, y + L * s)], color, 5, dur=0.3) for dx in (-34, -12, 12, 34)]


def gauge(cx, cy, r=70, v=0.5, band=None, needle_color="ink", lab=None):
    """semicircle dial, needle at fraction v (0 = left, 1 = right). band = (v0, v1) shaded arc."""
    els = [path(arcpts(cx, cy, r, 180, 360), "ink", 7, dur=0.4), path([(cx - r - 6, cy), (cx + r + 6, cy)], "ink", 6, dur=0.3)]
    for i in range(5):
        a = math.radians(180 + 180 * i / 4)
        els.append(path([(cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8), (cx + math.cos(a) * r, cy + math.sin(a) * r)],
                        "ink", 4, dur=0.2))
    if band:
        els.append(path(arcpts(cx, cy, r * 0.62, 180 + 180 * band[0], 180 + 180 * band[1], 12), "muted", 12, dur=0.4))
    els.append(needle(cx, cy, r, v, needle_color))
    return els


def needle(cx, cy, r, v, color="ink", **kw):
    a = math.radians(180 + 180 * v)
    kw.setdefault("dur", 0.3)
    return path([(cx, cy), (cx + math.cos(a) * r * 0.85, cy + math.sin(a) * r * 0.85)], color, 7, **kw)


def clock(cx, cy, r=60, h=0, m=0):
    """h, m set the hands (hours 0-12)."""
    am = math.radians(-90 + m * 6)
    ah = math.radians(-90 + (h % 12) * 30 + m * 0.5)
    els = [circ(cx, cy, r, width=7)]
    for i in range(12):
        a = math.radians(i * 30)
        els.append(path([(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82),
                         (cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)], "ink", 4, dur=0.1))
    els += [path([(cx, cy), (cx + math.cos(am) * r * 0.75, cy + math.sin(am) * r * 0.75)], "ink", 5),
            path([(cx, cy), (cx + math.cos(ah) * r * 0.5, cy + math.sin(ah) * r * 0.5)], "ink", 7)]
    return els


def spinning_clock(cx, cy, r, t0, t1, steps=8):
    """clock whose minute hand spins between t0 and t1 (seconds)."""
    els = [circ(cx, cy, r, width=7, at=t0), path([(cx, cy), (cx, cy - r * 0.45)], "ink", 7, at=t0)]
    dt = (t1 - t0) / steps
    for i in range(steps):
        a = math.radians(-90 + 360 * i / steps * 2)
        e = path([(cx, cy), (cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75)], "ink", 5, at=round(t0 + i * dt, 2), dur=0.05)
        if i < steps - 1:
            e["until"] = round(t0 + (i + 1) * dt, 2)
        els.append(e)
    return els


def sun(cx, cy, r=50, n=10):
    els = [circ(cx, cy, r, width=7)]
    for i in range(n):
        a = i * 2 * math.pi / n
        els.append(path([(cx + math.cos(a) * (r + 16), cy + math.sin(a) * (r + 16)),
                         (cx + math.cos(a) * (r + 42), cy + math.sin(a) * (r + 42))], "ink", 6, dur=0.2))
    return els


def moon(cx, cy, r=50):
    outer = arcpts(cx, cy, r, 60, 300, 20)
    inner = arcpts(cx + r * 0.45, cy, r * 0.82, 245, 115, 20)
    return [path(outer + inner[1:], "ink", 7, dur=0.5)]


def snowflake(cx, cy, s=22, color="ink"):
    return [path([(cx + math.cos(a) * s, cy + math.sin(a) * s), (cx - math.cos(a) * s, cy - math.sin(a) * s)], color, 5,
                 dur=0.2) for a in (0, math.pi / 3, 2 * math.pi / 3)]


def snow(xs_ys, s=14):
    return flat([snowflake(x, y, s) for x, y in xs_ys])


def thermometer(cx, top, h=200, level=0.5, color="ink"):
    """vertical thermometer, bulb at the bottom. level 0..1."""
    bot = top + h
    els = [path([(cx - 16, bot - 20), (cx - 16, top + 16)] + arcpts(cx, top + 16, 16, 180, 360, 8)[1:] + [(cx + 16, bot - 20)],
                "ink", 6, dur=0.4),
           circ(cx, bot, 28, width=6), dot(cx, bot, 16, color)]
    els.append(path([(cx, bot - 20), (cx, bot - 20 - (h - 40) * level)], color, 12, dur=0.4))
    return els


def battery(cx, cy, w=180, h=90, lab=None, size=36):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, lab, size=size, width=7),
            box(cx + w / 2, cy - h / 5, cx + w / 2 + max(10, w * 0.07), cy + h / 5, width=7)]


def battery_v(cx, cy, w=110, h=240):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=7),
            box(cx - w / 5, cy - h / 2 - 20, cx + w / 5, cy - h / 2, width=7)]


def battery_v_bars(cx, cy, w, h, i0, i1, bars=4, color="accent"):
    inner = h - 28
    bh = inner / bars
    out = []
    for i in range(i0, i1):
        y = cy + h / 2 - 14 - bh * (i + 0.5)
        out.append(path([(cx - w / 2 + 18, y), (cx + w / 2 - 18, y)], color, bh * 0.6, dur=0.2))
    return out


def cliff(xb, xe, ytop, yg=860, slope=120, color="ink", width=8):
    return path([(xb - slope, yg), (xb, ytop), (xe, ytop), (xe, yg)], color, width, dur=0.8)


def card(x0, y0, x1, y1, num, size=56, width=7, **kw):
    """small numbered question card (number centred)."""
    return [box(x0, y0, x1, y1, str(num), size=size, width=width, **kw)]


def corner_card(num, at=0, slide=False):
    """small numbered card kept in the top-right corner during a question chapter."""
    xy = (1750, 50, 1866, 160)
    e = box(*xy, str(num), size=64, width=7, at=at)
    if slide:
        e["from"] = [660, 260, 1260, 640]
        e["from_size"] = 220
        e["dur"] = 0.8
    return e


def big_card(num, at, until):
    return box(660, 260, 1260, 640, str(num), size=220, width=9, at=at, until=until, dur=0.4)


def pump(cx, gy=860, s=1.0):
    """pump box with a big wheel/crank on its front."""
    w, h = 140 * s, 110 * s
    els = [box(cx - w / 2, gy - h, cx + w / 2, gy, width=7, allow_overlap=True), circ(cx, gy - h / 2, 30 * s, width=6),
           path([(cx, gy - h / 2), (cx + 22 * s, gy - h / 2 - 22 * s)], "ink", 6)]
    return els


def skyline(x0, gy, specs):
    """specs: list of (width, height); returns (els, roofs[(cx, top_y, w)])."""
    els, roofs, x = [], [], x0
    for w, h in specs:
        els.append(path([(x, gy), (x, gy - h), (x + w, gy - h), (x + w, gy)], "ink", 6, dur=0.4))
        roofs.append((x + w / 2, gy - h, w))
        x += w + 10
    return els, roofs


def barrel(cx, base_y, w=60, h=60, legs=18, color="ink", width=5):
    """little wooden rooftop tank: barrel + conical lid + short legs. base_y = roof line."""
    yb = base_y - legs
    yt = yb - h
    els = [path([(cx - w / 2, yt), (cx - w / 2, yb), (cx + w / 2, yb), (cx + w / 2, yt)], color, width, dur=0.3),
           path([(cx - w / 2 - 4, yt), (cx, yt - h * 0.35), (cx + w / 2 + 4, yt)], color, width, dur=0.2),
           path([(cx - w / 2, yt + h * 0.35), (cx + w / 2, yt + h * 0.35)], color, max(2, width - 2), dur=0.2),
           path([(cx - w / 2, yt + h * 0.7), (cx + w / 2, yt + h * 0.7)], color, max(2, width - 2), dur=0.2)]
    if legs:
        els += [path([(cx - w * 0.35, yb), (cx - w * 0.4, base_y)], color, width), path([(cx + w * 0.35, yb), (cx + w * 0.4, base_y)], color, width)]
    return els


def bucket(cx, by, s=1.0):
    return [path([(cx - 55 * s, by - 110 * s), (cx - 40 * s, by), (cx + 40 * s, by), (cx + 55 * s, by - 110 * s)], "ink", 7, dur=0.3),
            path(arcpts(cx, by - 110 * s, 55 * s, 180, 360, 12), "ink", 4, dur=0.3)]


def glass(cx, by, s=1.0):
    return [path([(cx - 36 * s, by - 110 * s), (cx - 28 * s, by), (cx + 28 * s, by), (cx + 36 * s, by - 110 * s)], "ink", 6, dur=0.3)]


def ice_lines(x0, x1, y0, y1):
    """frozen: a few diagonal glints + crack"""
    return [path([(x0 + (x1 - x0) * 0.2, y0 + 10), (x0 + (x1 - x0) * 0.35, y0 + (y1 - y0) * 0.4)], "ink", 4),
            path([(x0 + (x1 - x0) * 0.6, y0 + 10), (x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * 0.35),
                  (x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.55), (x0 + (x1 - x0) * 0.52, y0 + (y1 - y0) * 0.8)], "ink", 4)]


def thumbs_up(cx, cy, s=1.0):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [box(cx - 70 * s, cy - 10 * s, cx - 30 * s, cy + 80 * s, width=7),
            path(P([(-30, 0), (0, -30), (10, -80), (30, -80), (35, -40), (30, -10), (80, -10), (85, 15), (75, 40),
                    (70, 65), (55, 80), (-30, 80)]), "ink", 7, dur=0.5)]


def speech_bubble(cx, cy, w=200, h=130):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return [path([(x0 + 20, y0), (x1 - 20, y0), (x1, y0 + 20), (x1, y1 - 20), (x1 - 20, y1), (x0 + 70, y1), (x0 + 30, y1 + 40),
                  (x0 + 40, y1), (x0 + 20, y1), (x0, y1 - 20), (x0, y0 + 20), (x0 + 20, y0)], "ink", 7, dur=0.5)]


def thought(cx, cy, w=420, h=260, tail=None):
    """cloud-ish thought bubble (rounded box made of arcs) + trail of circles to `tail`."""
    els = []
    n = 12
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = cx + math.cos(a) * w / 2, cy + math.sin(a) * h / 2
        els.append(path(arcpts(x, y, 40, math.degrees(a) - 80, math.degrees(a) + 80, 8), "ink", 6, dur=0.3))
    if tail:
        tx, ty = tail
        for k, f in enumerate((0.25, 0.55, 0.8)):
            bx = cx + (tx - cx) * (0.55 + 0.45 * f)
            by = cy + (ty - cy) * (0.55 + 0.45 * f)
            els.append(circ(bx, by, 16 - 4 * k, width=5, dur=0.2))
    return els


def gear(cx, cy, r=50, teeth=8):
    P = []
    for i in range(teeth * 2):
        a = math.pi * i / teeth
        rr = r if i % 2 == 0 else r * 0.75
        a2 = a + math.pi / teeth
        P += [(cx + math.cos(a) * rr, cy + math.sin(a) * rr), (cx + math.cos(a2) * rr, cy + math.sin(a2) * rr)]
    P.append(P[0])
    return [path(P, "ink", 6, dur=0.5), circ(cx, cy, r * 0.25, width=6)]


def stamp(cx, cy, txt, size=64, w=None, at=0):
    """rubber-stamp box with text, slightly heavy line."""
    l, t, r, b = text_bbox(txt, cx, cy, size)
    ww = (w or (r - l + 60)) / 2
    return [box(cx - ww, cy - (b - t) / 2 - 24, cx + ww, cy + (b - t) / 2 + 24, txt, size=size, width=10)]


def write():
    if MISSING:
        sys.exit("\n".join(MISSING))
    out = {pid: {"elements": SCENES[pid].els} for pid in sorted(SCENES)}
    json.dump(out, open(EP + "/scenes.json", "w"), indent=1)
    return out


def units(main, metric, x, y, size=44, to=None, gap=None, **kw):
    """label with the metric equivalent in small muted text underneath."""
    l, t, r, b = text_bbox(main, x, y, size)
    my = b + (gap or 34)
    return [label(main, x, y, to=to, size=size, **kw), text(metric, x, my, 30, "muted", **kw)]
