"""Helpers to compose scenes.json for ep02 (generator, not part of the repo)."""
import json
import math
import re
import sys

ROOT = "/home/user/backend"
EP = ROOT + "/episodes/ep02-how-batteries-work"
sys.path.insert(0, ROOT + "/pipeline")
from stickman import text_bbox  # noqa: E402

SCRIPT = json.load(open(EP + "/script.json"))
TIMING = {s["id"]: s for s in json.load(open(EP + "/work/timing.json"))["segments"]}
TXT = {p["id"]: p["tts_text"] for p in SCRIPT["paragraphs"]}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


SCENES = {}


class S:
    def __init__(self, pid):
        self.pid = pid
        self.words = [norm(w) for w in TXT[pid].split()]
        seg = TIMING[pid]
        self.speech = seg["speech"]
        self.end = seg["duration"] - (seg["speech_start"] - seg["start"])
        self.els = []
        SCENES[pid] = self

    def w(self, phrase, d=0.0, occ=1):
        ph = [norm(x) for x in phrase.split()]
        ph = [p for p in ph if p]
        found = 0
        for i in range(len(self.words)):
            if self.words[i:i + len(ph)] == ph:
                found += 1
                if found == occ:
                    return round(max(0.0, self.speech * i / len(self.words) + d), 2)
        raise ValueError(f"{self.pid}: phrase {phrase!r} not found")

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


def hand(x, y, h, side="r", pose="point_right"):
    """approx hand position for point poses"""
    sh = y - h * 0.75
    return (x + 0.4 * h, sh) if side == "r" else (x - 0.4 * h, sh)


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


def spark(x, y, r=40, **kw):
    e = {"type": "spark", "x": x, "y": y, "r": r}
    e.update(kw)
    return e


def li(x, y, r=34, side="above", t="Li", gap=22, size=44):
    """Li = the orange spark, always labelled."""
    l, tp, rr, b = text_bbox(t, 0, 0, size)
    tw, th = rr - l, b - tp
    if isinstance(side, tuple):
        lx, ly = side
        d = math.hypot(lx - x, ly - y) or 1
        lab = label(t, lx, ly, to=(x + (lx - x) / d * (r + 8), y + (ly - y) / d * (r + 8)), size=size)
    elif side == "above":
        lab = label(t, x, y - r - gap - th / 2, size=size)
    elif side == "below":
        lab = label(t, x, y + r + gap + th / 2, size=size)
    elif side == "left":
        lab = label(t, x - r - gap - tw / 2, y, size=size)
    else:
        lab = label(t, x + r + gap + tw / 2, y, size=size)
    lab["x"], lab["y"] = R(lab["x"]), R(lab["y"])
    return [spark(x, y, r), lab]


def dot(x, y, r=11, color="accent"):
    return {"type": "circle", "x": R(x), "y": R(y), "r": r, "width": 2 * r, "color": color, "dur": 0.25, "allow_overlap": True}


def xmark(cx, cy, s=60, color="ink", width=10):
    return [path([(cx - s, cy - s), (cx + s, cy + s)], color, width, dur=0.3),
            path([(cx + s, cy - s), (cx - s, cy + s)], color, width, dur=0.3)]


def wavy(x, y0, y1, amp=10, waves=2, width=6, color="ink"):
    n = 16
    return path([(x + amp * math.sin(i / n * waves * 2 * math.pi), y0 + (y1 - y0) * i / n) for i in range(n + 1)],
                color, width)


def heat(cx, cy, n=3, h=90, gap=40, color="ink"):
    return [wavy(cx + (i - (n - 1) / 2) * gap, cy, cy - h, color=color) for i in range(n)]


def flame(cx, cy, s=1.0):
    outer = [(0, -95), (20, -60), (42, -25), (44, 8), (30, 34), (0, 44), (-30, 34), (-44, 8), (-38, -22), (-22, -42),
             (-10, -30), (-4, -70), (0, -95)]
    inner = [(0, -30), (14, -5), (16, 15), (0, 28), (-16, 15), (-12, -6), (0, -30)]
    return [path([(cx + x * s, cy + y * s) for x, y in outer], "accent", max(5, 7 * s)),
            path([(cx + x * s, cy + y * s) for x, y in inner], "accent", max(4, 5 * s))]


def battery(cx, cy, w=180, h=80, level=None, lab=None, size=36, bars=4):
    els = [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, lab, size=size, width=7),
           box(cx + w / 2, cy - h / 5, cx + w / 2 + max(10, w * 0.07), cy + h / 5, width=7)]
    if level:
        n = round(level * bars)
        inner = w - 28
        bw = inner / bars
        for i in range(n):
            x = cx - w / 2 + 14 + bw * (i + 0.5)
            els.append(path([(x, cy - h / 2 + 18), (x, cy + h / 2 - 18)], "ink", bw * 0.55, dur=0.2))
    return els


def battery_bars(cx, cy, w, h, i0, i1, bars=4):
    inner = w - 28
    bw = inner / bars
    out = []
    for i in range(i0, i1):
        x = cx - w / 2 + 14 + bw * (i + 0.5)
        out.append(path([(x, cy - h / 2 + 18), (x, cy + h / 2 - 18)], "ink", bw * 0.55, dur=0.2))
    return out


def battery_v(cx, cy, w=110, h=300, lab=None, size=36):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, lab, size=size, width=7),
            box(cx - w / 5, cy - h / 2 - 22, cx + w / 5, cy - h / 2, width=7)]


def phone(cx, cy, w=200, h=360):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=8),
            box(cx - w / 2 + 16, cy - h / 2 + 34, cx + w / 2 - 16, cy + h / 2 - 46, width=4),
            path([(cx - 18, cy + h / 2 - 22), (cx + 18, cy + h / 2 - 22)], "ink", 6)]


def glow(cx, cy, w, h, n=10, color="accent", gap=14, ln=28):
    """rays around a rectangle (screen lit)"""
    els = []
    for i in range(n):
        a = i * 2 * math.pi / n + 0.3
        dx, dy = math.cos(a), math.sin(a)
        # point on rectangle edge in direction a
        k = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
        x0, y0 = cx + dx * (k + gap), cy + dy * (k + gap)
        els.append(path([(x0, y0), (x0 + dx * ln, y0 + dy * ln)], color, 6, dur=0.3))
    return els


def burst(cx, cy, r0=30, r1=70, n=8, color="accent", width=7):
    return [path([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                 color, width, dur=0.3) for a in [i * 2 * math.pi / n for i in range(n)]]


def dresser(cx, cy, open_=True):
    """side-ish view: cabinet with top drawer pulled out to the right. cy = cabinet centre."""
    els = [box(cx - 260, cy - 170, cx + 40, cy + 170, width=8),
           path([(cx - 260, cy + 10), (cx + 40, cy + 10)], "ink", 6),
           circ(cx - 110, cy + 90, 9, width=18)]
    if open_:
        els += [path([(cx - 260, cy - 165), (cx + 40, cy - 165)], "ink", 5),
                path([(cx + 40, cy - 40), (cx + 300, cy - 40), (cx + 300, cy - 150)], "ink", 8),
                path([(cx + 300, cy - 165), (cx + 300, cy - 30)], "ink", 14),
                circ(cx + 322, cy - 95, 9, width=18)]
    else:
        els += [path([(cx - 260, cy - 80), (cx + 40, cy - 80)], "ink", 6),
                circ(cx - 110, cy - 125, 9, width=18)]
    return els


def tank(cx, cy, w=300, h=380):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    els = [box(x0, y0, x1, y1, width=8), box(cx - 30, y0 - 30, cx + 30, y0, width=7)]
    for k, (ox, oy) in enumerate([(-70, -90), (40, -20), (-30, 80)]):
        bx, by = cx + ox, cy + oy
        els.append(path([(bx - 20, by - 50), (bx + 15, by - 10), (bx - 10, by), (bx + 25, by + 45)], "ink", 6))
    return els


def turbine(cx, cy, r=110):
    els = [path([(cx, cy), (cx, cy + r + 90)], "ink", 8), path([(cx - 60, cy + r + 90), (cx + 60, cy + r + 90)], "ink", 8),
           circ(cx, cy, 14, width=14)]
    for k in range(3):
        a = k * 2 * math.pi / 3 - math.pi / 2
        b = a + 0.35
        els.append(path([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r),
                         (cx + math.cos(b) * r * 0.75, cy + math.sin(b) * r * 0.75), (cx, cy)], "ink", 7))
    return els


def sheets(x0, x1, ys, width=7, color="ink"):
    return [path([(x0, y), (x1, y)], color, width, dur=0.4) for y in ys]


def cliff(xb, xe, ytop, yg=860, slope=120, color="ink", width=8):
    return path([(xb - slope, yg), (xb, ytop), (xe, ytop), (xe, yg)], color, width, dur=0.8)


def ground(x0, x1, y=860):
    return path([(x0, y), (x1, y)], "ink", 6)


def clock(cx, cy, r=60):
    return [circ(cx, cy, r, width=7), path([(cx, cy), (cx, cy - r * 0.7)], "ink", 6),
            path([(cx, cy), (cx + r * 0.5, cy + r * 0.1)], "ink", 6)]


def scale(cx, beam_y=320, half=300, tilt=0, base_y=860, pan_drop=240, pan_w=120):
    """balance scale; tilt = px the left end goes down. returns (els, (lx,ly), (rx,ry)) pan centres (bottom)."""
    els = [path([(cx - 90, base_y), (cx + 90, base_y)], "ink", 8),
           path([(cx - 60, base_y), (cx, base_y - 70), (cx + 60, base_y)], "ink", 8),
           path([(cx, base_y - 70), (cx, beam_y)], "ink", 8),
           path([(cx - half, beam_y + tilt), (cx + half, beam_y - tilt)], "ink", 8),
           circ(cx, beam_y, 12, width=12)]
    pans = []
    for sx, dy in ((-1, tilt), (1, -tilt)):
        ex, ey = cx + sx * half, beam_y + dy
        py = ey + pan_drop
        els += [path([(ex, ey), (ex - pan_w, py)], "ink", 4), path([(ex, ey), (ex + pan_w, py)], "ink", 4),
                path([(ex - pan_w - 20, py), (ex - pan_w + 10, py + 22), (ex + pan_w - 10, py + 22), (ex + pan_w + 20, py)],
                     "ink", 8)]
        pans.append((ex, py))
    return els, pans[0], pans[1]


def flask(cx, cy, s=1.0):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(-28, -150), (-28, -55), (-115, 120), (115, 120), (28, -55), (28, -150)]), "ink", 8),
            path(P([(-42, -150), (42, -150)]), "ink", 8),
            path(P([(-82, 55), (-50, 45), (-15, 60), (20, 45), (55, 60), (82, 55)]), "ink", 5)]


def carpark(x0, y0, x1, y1, floors=3, width=8):
    els = [box(x0, y0, x1, y1, width=width)]
    ys = [y0 + (y1 - y0) * (i + 1) / (floors + 1) for i in range(floors)]
    els += [path([(x0, y), (x1, y)], "ink", 6) for y in ys]
    return els, [*ys, y1]


def minimen(xs, y, h=90, **kw):
    return [man(x, y, h, **kw) for x in xs]


def domino(cx, base_y, w=70, h=300, angle=0):
    """rectangle pivoting on its bottom-right corner, angle degrees clockwise (tips to the right)."""
    px, py = cx + w / 2, base_y
    a = math.radians(angle)
    corners = [(cx - w / 2, base_y), (cx - w / 2, base_y - h), (cx + w / 2, base_y - h), (cx + w / 2, base_y)]
    rot = []
    for x, y in corners:
        dx, dy = x - px, y - py
        rot.append((px + dx * math.cos(a) - dy * math.sin(a), py + dx * math.sin(a) + dy * math.cos(a)))
    rot.append(rot[0])
    top = ((rot[1][0] + rot[2][0]) / 2, (rot[1][1] + rot[2][1]) / 2)
    return path(rot, "ink", 8, dur=0.4), top


def sun(cx, cy, r=60, n=10):
    els = [circ(cx, cy, r, width=8)]
    for i in range(n):
        a = i * 2 * math.pi / n
        els.append(path([(cx + math.cos(a) * (r + 18), cy + math.sin(a) * (r + 18)),
                         (cx + math.cos(a) * (r + 50), cy + math.sin(a) * (r + 50))], "ink", 7, dur=0.2))
    return els


def snowflake(cx, cy, s=26):
    return [path([(cx + math.cos(a) * s, cy + math.sin(a) * s), (cx - math.cos(a) * s, cy - math.sin(a) * s)], "ink", 5,
                 dur=0.2) for a in (0, math.pi / 3, 2 * math.pi / 3)]


def magnifier(cx, cy, r=60):
    return [circ(cx, cy, r, width=8),
            path([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.6, cy + r * 1.6)], "ink", 14)]


def chip(cx, cy, s=50):
    els = [box(cx - s, cy - s * 0.7, cx + s, cy + s * 0.7, width=7)]
    for i in range(4):
        x = cx - s + (i + 0.5) * (2 * s / 4)
        els += [path([(x, cy - s * 0.7), (x, cy - s * 0.7 - 16)], "ink", 5),
                path([(x, cy + s * 0.7), (x, cy + s * 0.7 + 16)], "ink", 5)]
    return els


def bubble_trail(x0, y0, x1, y1, n=3):
    return [circ(x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * i / (n - 1), 8 + 6 * i, width=6) for i in range(n)]


def pencil(cx, cy, L=300, wdt=60):
    """pencil lying diagonal, tip at bottom-right (cx,cy)."""
    a = math.radians(35)
    ux, uy = -math.cos(a), -math.sin(a)  # from tip back to end
    nx, ny = -uy, ux
    tip = (cx, cy)
    cone = 70
    b1 = (cx + ux * cone + nx * wdt / 2, cy + uy * cone + ny * wdt / 2)
    b2 = (cx + ux * cone - nx * wdt / 2, cy + uy * cone - ny * wdt / 2)
    e1 = (b1[0] + ux * L, b1[1] + uy * L)
    e2 = (b2[0] + ux * L, b2[1] + uy * L)
    lead = (cx + ux * 22, cy + uy * 22)
    return [path([b1, e1, e2, b2, b1], "ink", 7), path([b1, tip, b2], "ink", 7),
            path([(lead[0] + nx * 9, lead[1] + ny * 9), tip, (lead[0] - nx * 9, lead[1] - ny * 9)], "ink", 10)]


def bricks(x0, y_bottom, cols, rows, bw=110, bh=50, skip=()):
    """returns list of (row, box) bottom row first."""
    out = []
    for r in range(rows):
        off = 0 if r % 2 == 0 else bw / 2
        y1 = y_bottom - r * bh
        n = cols if r % 2 == 0 else cols - 1
        for c in range(n):
            if (r, c) in skip:
                continue
            x = x0 + off + c * bw
            out.append((r, box(x, y1 - bh, x + bw, y1, width=5)))
    return out


def gate(x, y0, y1, w=60):
    els = [box(x - w / 2, y0, x + w / 2, y1, width=7)]
    for i in (1, 2):
        xx = x - w / 2 + w * i / 3
        els.append(path([(xx, y0), (xx, y1)], "ink", 5))
    return els


def plug(cx, cy, facing="left"):
    s = -1 if facing == "left" else 1
    return [box(cx - 30, cy - 22, cx + 30, cy + 22, width=6),
            path([(cx + s * 30, cy - 10), (cx + s * 55, cy - 10)], "ink", 6),
            path([(cx + s * 30, cy + 10), (cx + s * 55, cy + 10)], "ink", 6),
            path([(cx - s * 30, cy), (cx - s * 90, cy), (cx - s * 120, cy + 40)], "ink", 6)]


def stage_line(x0, x1, y):
    return path([(x0, y), (x1, y), (x1, y + 40), (x0, y + 40), (x0, y)], "ink", 7)


def write():
    out = {pid: {"elements": SCENES[pid].els} for pid in sorted(SCENES)}
    json.dump(out, open(EP + "/scenes.json", "w"), indent=1)
    return out


def arc(a, b, h=120, n=24):
    """smooth quadratic curve from a to b bulging up by h (negative = down)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 2 * h
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * mx + t * t * b[0],
                    (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * my + t * t * b[1]))
    return out


def fall(a, b, n=20):
    """ballistic-looking curve: leaves a horizontally, lands at b."""
    return [(a[0] + (b[0] - a[0]) * (i / n), a[1] + (b[1] - a[1]) * (i / n) ** 2) for i in range(n + 1)]


def paperclip(cx, cy, s=1.0):
    """classic paperclip outline, vertical, centred at (cx, cy)."""
    def semi(ox, oy, r, a0, a1, n=10):
        return [(ox + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), oy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n + 1)]
    P = [(-30, 150)]
    P += [(-30, -120)] + semi(0, -120, 30, 180, 360)[1:]
    P += [(30, 140)] + semi(10, 140, 20, 0, 180)[1:]
    P += [(-10, -100)] + semi(0, -100, 10, 180, 360)[1:]
    P += [(10, 110)]
    return [(cx + x * s, cy + y * s) for x, y in P]
