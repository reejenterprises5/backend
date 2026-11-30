"""Helpers to compose scenes.json for ep03 (generator, modelled on ep02's scenes-src)."""
import json
import math
import re
import sys

ROOT = "/home/user/backend"
EP = ROOT + "/episodes/ep03-undersea-cables"
sys.path.insert(0, ROOT + "/pipeline")
from stickman import text_bbox  # noqa: E402
from render_scenes import SUB_BOX  # noqa: E402

SCRIPT = json.load(open(EP + "/script.json"))
TIMING = {s["id"]: s for s in json.load(open(EP + "/work/timing.json"))["segments"]}
TXT = {p["id"]: p["tts_text"] for p in SCRIPT["paragraphs"]}

SEPIA = "#7A5C3E"      # 1858 sketches
PEACH = "#FFC9A0"      # the faded blink
COPPER = "#9A6B45"     # copper ring (not the accent; it only turns orange in the twist)
GREY = "#C9C5BC"       # faded / background things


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

    def travel(self, pts, t0, t1, n=12, r=26, until_last=None, color=None, last_r=None):
        """the blink moving along a polyline: n sparks shown one after another."""
        dt = (t1 - t0) / n
        for i in range(n + 1):
            x, y = point_at(pts, i / n)
            a = round(t0 + i * dt, 2)
            u = round(t0 + (i + 1) * dt, 2) if i < n else until_last
            rr = last_r if (i == n and last_r) else r
            e = spark(R(x), R(y), rr, dur=0.12, allow_overlap=True) if not color else \
                dot(x, y, rr * 0.45, color)
            e["at"] = a
            if u is not None:
                e["until"] = u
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


def seglen(p):
    return [math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1)]


def point_at(p, f):
    L = seglen(p)
    tot = sum(L)
    d = tot * max(0.0, min(1.0, f))
    for i, l in enumerate(L):
        if d <= l or i == len(L) - 1:
            k = d / l if l else 0
            return p[i][0] + (p[i + 1][0] - p[i][0]) * k, p[i][1] + (p[i + 1][1] - p[i][1]) * k
        d -= l
    return p[-1]


def sub_path(p, f0, f1, n=30):
    return [point_at(p, f0 + (f1 - f0) * i / n) for i in range(n + 1)]


def offset_y(p, dy):
    return [(x, y + dy) for x, y in p]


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


def spark(x, y, r=40, **kw):
    e = {"type": "spark", "x": x, "y": y, "r": r}
    e.update(kw)
    return e


def blink(x, y, r=30, side="above", t="the blink", gap=22, size=44):
    """the orange spark with its label."""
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
    return {"type": "circle", "x": R(x), "y": R(y), "r": R(r), "width": R(2 * r), "color": color, "dur": 0.2,
            "allow_overlap": True}


def disc(x, y, r, color, dur=0.4):
    """filled disc (circle drawn with width = r, radius r/2)."""
    return {"type": "circle", "x": R(x), "y": R(y), "r": R(r / 2), "width": R(r), "color": color, "dur": dur,
            "allow_overlap": True}


def xmark(cx, cy, s=60, color="ink", width=10):
    return [path([(cx - s, cy - s), (cx + s, cy + s)], color, width, dur=0.3),
            path([(cx + s, cy - s), (cx - s, cy + s)], color, width, dur=0.3)]


def tick(cx, cy, s=50, color="ink", width=10):
    return path([(cx - s, cy), (cx - s * 0.35, cy + s * 0.65), (cx + s, cy - s * 0.8)], color, width, dur=0.3)


def wavy_h(x0, x1, y, amp=10, waves=6, width=6, color="ink", n=None):
    n = n or max(16, waves * 8)
    return path([(x0 + (x1 - x0) * i / n, y + amp * math.sin(i / n * waves * 2 * math.pi)) for i in range(n + 1)],
                color, width)


def wavy_pts(a, b, amp=10, waves=3, n=None):
    n = n or max(16, waves * 8)
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    return [(a[0] + dx * i / n + nx * amp * math.sin(i / n * waves * 2 * math.pi),
             a[1] + dy * i / n + ny * amp * math.sin(i / n * waves * 2 * math.pi)) for i in range(n + 1)]


def wavy_arrow(a, b, color="ink", width=6, amp=10, waves=3, head=24, **kw):
    p = wavy_pts(a, b, amp, waves)
    ang = math.atan2(b[1] - p[-2][1], b[0] - p[-2][0])
    hd = [(b[0] + math.cos(ang + da) * head, b[1] + math.sin(ang + da) * head) for da in (2.6, -2.6)]
    return [path(p, color, width, **kw), path([hd[0], b, hd[1]], color, width, **kw)]


def ellipse(cx, cy, rx, ry, a0=0, a1=360, n=36):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def arc(a, b, h=120, n=24):
    """smooth quadratic curve from a to b bulging up by h (negative = down)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 2 * h
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * mx + t * t * b[0],
                    (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * my + t * t * b[1]))
    return out


def dashed(p, dash=26, gap=18, color="ink", width=6, dur=0.15, t0=0, t1=None):
    """dashed polyline; returns list of path elements; optionally staggered from t0 to t1."""
    L = sum(seglen(p))
    out, d, segs = [], 0.0, []
    while d < L:
        segs.append((d / L, min(L, d + dash) / L))
        d += dash + gap
    for k, (f0, f1) in enumerate(segs):
        e = path(sub_path(p, f0, f1, 3), color, width, dur=dur)
        e["at"] = R(t0 + (t1 - t0) * k / max(1, len(segs) - 1)) if t1 is not None else t0
        out.append(e)
    return out


def burst(cx, cy, r0=30, r1=70, n=8, color="accent", width=7, rot=0):
    return [path([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                 color, width, dur=0.3) for a in [rot + i * 2 * math.pi / n for i in range(n)]]


def clock(cx, cy, r=60, hand_a=0):
    a = math.radians(hand_a - 90)
    return [circ(cx, cy, r, width=7), path([(cx, cy), (cx, cy - r * 0.7)], "ink", 6),
            path([(cx, cy), (cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55)], "ink", 6)]


def clock_hand(cx, cy, r, deg):
    a = math.radians(deg - 90)
    return path([(cx, cy), (cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75)], "ink", 6, dur=0.1)


def stopwatch(cx, cy, r=70):
    return [circ(cx, cy, r, width=8), box(cx - 16, cy - r - 30, cx + 16, cy - r - 6, width=6, allow_overlap=True),
            path([(cx + r * 0.7, cy - r * 0.7), (cx + r * 0.9, cy - r * 0.9)], "ink", 8),
            path([(cx, cy), (cx + r * 0.45, cy - r * 0.5)], "ink", 7)]


def calendar(cx, cy, w=160, h=150, txt=None, size=40):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    els = [box(x0, y0, x1, y1, width=7), path([(x0, y0 + 38), (x1, y0 + 38)], "ink", 7),
           path([(cx - w / 4, y0 - 14), (cx - w / 4, y0 + 14)], "ink", 7),
           path([(cx + w / 4, y0 - 14), (cx + w / 4, y0 + 14)], "ink", 7)]
    if txt:
        els.append(text(txt, cx, cy + 19, size, allow_overlap=True))
    return els


def magnifier(cx, cy, r=60):
    return [circ(cx, cy, r, width=8),
            path([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.6, cy + r * 1.6)], "ink", 14)]


def phone(cx, cy, w=60, h=100, width=5):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=width, allow_overlap=True),
            box(cx - w / 2 + 8, cy - h / 2 + 12, cx + w / 2 - 8, cy + h / 2 - 18, width=max(2, width - 2), allow_overlap=True)]


def screen_lines(cx, cy, w, h, n=3, width=3):
    """little web-page lines on a phone screen"""
    return [path([(cx - w / 2, cy - h / 2 + h * (i + 0.5) / n), (cx + w / 2 - (i % 2) * w * 0.35, cy - h / 2 + h * (i + 0.5) / n)],
                 "ink", width, dur=0.2) for i in range(n)]


def satellite(cx, cy, s=1.0, color="ink"):
    b = 26 * s
    els = [box(cx - b, cy - b, cx + b, cy + b, width=max(3, 6 * s), color=color, allow_overlap=True)]
    for sx in (-1, 1):
        x0 = cx + sx * (b + 14 * s)
        x1 = cx + sx * (b + 14 * s + 70 * s)
        els.append(path([(cx + sx * b, cy), (x0, cy)], color, max(3, 5 * s)))
        els.append(box(min(x0, x1), cy - 22 * s, max(x0, x1), cy + 22 * s, width=max(3, 5 * s), color=color,
                       allow_overlap=True))
        for k in (1, 2):
            xx = x0 + (x1 - x0) * k / 3
            els.append(path([(xx, cy - 22 * s), (xx, cy + 22 * s)], color, max(2, 3 * s)))
    return els


def house(cx, base, s=1.0, width=6):
    w = 70 * s
    return [path([(cx - w / 2, base), (cx - w / 2, base - w * 0.8), (cx + w / 2, base - w * 0.8), (cx + w / 2, base)], "ink", width),
            path([(cx - w / 2 - 8 * s, base - w * 0.8), (cx, base - w * 1.35), (cx + w / 2 + 8 * s, base - w * 0.8)], "ink", width)]


def cabin_on_hill(cx, base):
    return [path(arc((cx - 160, base), (cx + 160, base), 40), "ink", 6)] + house(cx, base - 76, 1.0)


def ship(cx, wl, s=1.0, color="ink", lights=False):
    """side view, bow to the right. wl = waterline y."""
    P = lambda l: [(cx + x * s, wl + y * s) for x, y in l]
    els = [path(P([(-170, -40), (-150, 20), (150, 20), (190, -50), (-170, -40)]), color, max(4, 8 * s)),
           path(P([(-110, -40), (-110, -100), (10, -100), (10, -40)]), color, max(4, 7 * s)),
           path(P([(-80, -100), (-80, -140), (-50, -140), (-50, -100)]), color, max(4, 7 * s))]
    for x in (-85, -50, -15):
        els.append(path(P([(x, -75), (x + 15, -75)]), color, max(3, 6 * s)))
    return els


def cutaway_ship(cx, wl, s=1.0):
    """big cable ship cut open: hull with two round tanks inside (seen from the side as boxes with coil lines)."""
    P = lambda l: [(cx + x * s, wl + y * s) for x, y in l]
    els = [path(P([(-380, -110), (-350, 70), (330, 70), (400, -130), (-380, -110)]), "ink", 9),
           path(P([(-300, -110), (-300, -230), (-120, -230), (-120, -110)]), "ink", 8),
           path(P([(-260, -230), (-260, -290), (-210, -290), (-210, -230)]), "ink", 8),
           path(P([(300, -122), (380, -190)]), "ink", 7)]
    return els


def tank_xy(cx, wl, s=1.0):
    """two tanks inside the cutaway ship: list of (x0,y0,x1,y1)."""
    return [(cx - 300 * s, wl - 90 * s, cx - 40 * s, wl + 50 * s), (cx + 20 * s, wl - 90 * s, cx + 280 * s, wl + 50 * s)]


def coil_lines(x0, y0, x1, y1, n=4, color="ink"):
    return [path(ellipse((x0 + x1) / 2, y1 - 18 - i * (y1 - y0 - 30) / n, (x1 - x0) / 2 - 18, 10, 0, 360, 24), color, 4,
                 dur=0.3) for i in range(n)]


def anchor(cx, cy, s=1.0):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [circ(cx, cy - 60 * s, 12 * s, width=6), path(P([(0, -48), (0, 50)]), "ink", 8),
            path(P([(-26, -28), (26, -28)]), "ink", 7),
            path(P([(-45, 20), (-35, 42), (-15, 52), (0, 50), (15, 52), (35, 42), (45, 20)]), "ink", 8)]


def net(x0, y0, x1, y1, n=4):
    els = [path([(x0, y0), (x1, y0), (x1 - 30, y1), (x0 + 30, y1), (x0, y0)], "ink", 5)]
    for i in range(1, n):
        f = i / n
        els.append(path([(x0 + (x1 - x0) * f, y0), (x0 + 30 + (x1 - x0 - 60) * f, y1)], "ink", 3))
    els.append(path([(x0 + 15, (y0 + y1) / 2), (x1 - 15, (y0 + y1) / 2)], "ink", 3))
    return els


def rock(cx, cy, s=1.0):
    return path([(cx - 30 * s, cy + 18 * s), (cx - 34 * s, cy - 6 * s), (cx - 12 * s, cy - 24 * s), (cx + 20 * s, cy - 20 * s),
                 (cx + 34 * s, cy + 2 * s), (cx + 26 * s, cy + 18 * s), (cx - 30 * s, cy + 18 * s)], "ink", 6)


def shield(cx, cy, s=1.0, color="ink"):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(0, -60), (50, -42), (46, 10), (0, 62), (-46, 10), (-50, -42), (0, -60)]), color, 8),
            path(P([(-20, 0), (-4, 18), (24, -20)]), color, 7)]


def fish(cx, cy, s=1.0, flip=False):
    k = -1 if flip else 1
    P = lambda l: [(cx + k * x * s, cy + y * s) for x, y in l]
    return [path(P([(40, 0), (20, -18), (-15, -18), (-35, 0), (-15, 18), (20, 18), (40, 0)]), "ink", 5),
            path(P([(-35, 0), (-55, -16), (-55, 16), (-35, 0)]), "ink", 5),
            circ(cx + k * 22 * s, cy - 5 * s, 3 * s, width=4)]


def shark(cx, cy, s=1.0, mood="happy", flip=False):
    k = -1 if flip else 1
    P = lambda l: [(cx + k * x * s, cy + y * s) for x, y in l]
    body = [(150, 10), (110, -30), (40, -48), (-60, -40), (-150, -6), (-210, -55), (-195, 0), (-210, 50), (-150, 10),
            (-60, 35), (40, 40), (110, 30), (150, 10)]
    els = [path(P(body), "ink", 8), path(P([(10, -46), (-25, -110), (-50, -42)]), "ink", 8),
           path(P([(0, 38), (-30, 75), (-45, 34)]), "ink", 6),
           circ(cx + k * 95 * s, cy - 18 * s, 6 * s, width=6)]
    if mood == "happy":
        els.append(path(P([(70, 14), (95, 24), (125, 16)]), "ink", 5))
    else:
        els.append(path(P([(70, 24), (95, 14), (125, 22)]), "ink", 5))
        els.append(path(P([(80, -32), (110, -26)]), "ink", 5))
    return els


def volcano(cx, base, s=1.0):
    return [path([(cx - 130 * s, base), (cx - 30 * s, base - 150 * s), (cx + 30 * s, base - 150 * s), (cx + 130 * s, base)], "ink", 7),
            path([(cx - 10 * s, base - 165 * s), (cx - 20 * s, base - 200 * s)], "ink", 5),
            path([(cx + 12 * s, base - 168 * s), (cx + 24 * s, base - 205 * s)], "ink", 5)]


def wreck(cx, base, s=1.0):
    P = lambda l: [(cx + x * s, base + y * s) for x, y in l]
    return [path(P([(-110, 0), (-120, -45), (100, -70), (95, -10), (-110, 0)]), "ink", 7),
            path(P([(-20, -55), (-35, -150)]), "ink", 7), path(P([(-35, -150), (10, -130)]), "ink", 5)]


def mountains(x0, x1, base, peaks):
    """peaks: list of (x, y_top). returns (els, profile points)."""
    p = [(x0, base)]
    for (x, y), nxt in zip(peaks, peaks[1:] + [(x1, base)]):
        p.append((x, y))
        p.append(((x + nxt[0]) / 2, base - 20))
    p[-1] = (x1, base)
    return p


def plough(cx, base, s=1.0):
    P = lambda l: [(cx + x * s, base + y * s) for x, y in l]
    return [path(P([(-90, 0), (-70, -60), (80, -60), (110, 0), (-90, 0)]), "ink", 8),
            path(P([(60, 0), (40, 40), (10, 0)]), "ink", 7),
            box(cx - 50 * s, base - 95 * s, cx + 40 * s, base - 60 * s, width=6)]


def moon(cx, cy, r=50):
    return path(ellipse(cx, cy, r, r, 60, 300, 30) + ellipse(cx + r * 0.45, cy, r * 0.8, r * 0.85, 250, 110, 30)[::-1][::-1],
                "ink", 6)


def crescent(cx, cy, r=50):
    outer = ellipse(cx, cy, r, r, 70, 290, 30)
    inner = ellipse(cx + r * 0.5, cy, r * 0.75, r * 0.78, 250, 110, 30)
    return path(outer + inner, "ink", 6)


def top_hat(cx, top, s=1.0):
    return [box(cx - 16 * s, top, cx + 16 * s, top + 34 * s, width=4, allow_overlap=True), path([(cx - 28 * s, top + 34 * s), (cx + 28 * s, top + 34 * s)], "ink", 5)]


def crown(cx, base, s=1.0):
    return path([(cx - 30 * s, base), (cx - 34 * s, base - 36 * s), (cx - 15 * s, base - 16 * s), (cx, base - 42 * s),
                 (cx + 15 * s, base - 16 * s), (cx + 34 * s, base - 36 * s), (cx + 30 * s, base), (cx - 30 * s, base)],
                SEPIA, 6)


def instrument(cx, cy, w=260, h=180, needle=0, color="ink", flat_line=False):
    """old telegraph receiver: box with a dial and a needle (deg from vertical)."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    els = [box(x0, y0, x1, y1, width=8, color=color),
           path(ellipse(cx, cy + h * 0.25, w * 0.32, w * 0.32, 200, 340, 20), color, 5)]
    return els


def needle(cx, cy, w, h, deg, color="ink"):
    a = math.radians(deg - 90)
    px, py = cx, cy + h * 0.25
    L = w * 0.36
    return path([(px, py), (px + math.cos(a) * L, py + math.sin(a) * L)], color, 6, dur=0.1)


def lever(cx, base, up=True, color="ink"):
    els = [box(cx - 80, base - 60, cx + 80, base, width=8, color=color)]
    a = math.radians(-60 if up else -120)
    tip = (cx + math.cos(a) * 170, base - 60 + math.sin(a) * 170)
    els += [path([(cx, base - 60), tip], color, 10), circ(tip[0], tip[1], 20, width=10, color=color)]
    return els


def bolt(cx, cy, s=1.0, color="accent", width=8):
    return path([(cx + 15 * s, cy - 60 * s), (cx - 20 * s, cy + 2 * s), (cx + 10 * s, cy + 2 * s), (cx - 15 * s, cy + 60 * s)],
                color, width, dur=0.25)


def battery_h(cx, cy, w=120, h=56, color="ink"):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=7, color=color),
            box(cx + w / 2, cy - h / 5, cx + w / 2 + 12, cy + h / 5, width=6, color=color)]


def plug(cx, cy, color="ink"):
    return [box(cx - 30, cy - 22, cx + 30, cy + 22, width=6, color=color),
            path([(cx + 30, cy - 10), (cx + 55, cy - 10)], color, 6),
            path([(cx + 30, cy + 10), (cx + 55, cy + 10)], color, 6),
            path([(cx - 30, cy), (cx - 90, cy), (cx - 120, cy + 40)], color, 6)]


def repeater(cx, cy, w=70, h=34, width=6, color="ink"):
    """sealed cylinder seen from the side (rounded ends)."""
    return [path([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2)], color, width),
            path([(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2)], color, width),
            path(ellipse(cx - w / 2, cy, h * 0.35, h / 2, 90, 270, 12), color, width),
            path(ellipse(cx + w / 2, cy, h * 0.35, h / 2, -90, 90, 12), color, width)]


def coil(cx, cy, rx=150, ry=60, loops=4, spread=200, color="ink", width=6):
    """a coil of fibre seen from the side: loops along x."""
    p = []
    n = loops * 24
    for i in range(n + 1):
        t = i / n
        a = t * loops * 2 * math.pi
        p.append((cx - spread / 2 + spread * t + rx * 0.25 * math.sin(a), cy + ry * math.cos(a)))
    return path(p, color, width, dur=0.8)


def spring(x0, y, x1, amp=14, n=6, color="ink", width=4):
    p = [(x0, y)]
    for i in range(1, 2 * n):
        p.append((x0 + (x1 - x0) * i / (2 * n), y + (amp if i % 2 else -amp)))
    p.append((x1, y))
    return path(p, color, width, dur=0.25)


def circuit_box(cx, cy, w=240, h=170):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    els = [box(x0, y0, x1, y1, width=8)]
    import random
    rnd = random.Random(7)
    for i in range(7):
        x = x0 + 25 + rnd.random() * (w - 70)
        y = y0 + 25 + rnd.random() * (h - 60)
        els.append(box(x, y, x + 24 + rnd.random() * 18, y + 16, width=3))
    for i in range(6):
        y = y0 + 20 + rnd.random() * (h - 40)
        xa = x0 + 15 + rnd.random() * (w / 2)
        els.append(path([(xa, y), (xa + 40, y), (xa + 40, y + 20 * rnd.choice((-1, 1))), (xa + 80, y + 20)], "ink", 2))
    return els


def pie(cx, cy, r, big=0.75):
    """circle with the largest slice marked (hatched)."""
    els = [circ(cx, cy, r, width=8)]
    a0, a1 = -90, -90 + 360 * big
    for a in (a0, a1):
        els.append(path([(cx, cy), (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))], "ink", 6))
    return els


def pie_hatch(cx, cy, r, big=0.75, step=26):
    """hatch lines inside the big slice (clipped roughly by sampling)."""
    els = []
    a0, a1 = math.radians(-90), math.radians(-90 + 360 * big)

    def inside(x, y):
        d = math.hypot(x - cx, y - cy)
        if d > r - 8:
            return False
        a = math.atan2(y - cy, x - cx)
        while a < a0:
            a += 2 * math.pi
        return a <= a1
    k = -2 * r
    while k < 2 * r:
        seg = []
        for i in range(81):
            x = cx - r + 2 * r * i / 80
            y = cy + (x - cx) + k
            if inside(x, y):
                seg.append((x, y))
            elif seg:
                if len(seg) > 2:
                    els.append(path(seg, "muted", 3, dur=0.2))
                seg = []
        if len(seg) > 2:
            els.append(path(seg, "muted", 3, dur=0.2))
        k += step
    return els


def pile(cx, base, w, h):
    return path([(cx - w / 2, base), (cx - w * 0.2, base - h), (cx + w * 0.15, base - h * 0.95), (cx + w / 2, base),
                 (cx - w / 2, base)], "ink", 7)


def buoy(cx, wl):
    return [disc(cx, wl - 18, 56, "ink"), path([(cx, wl - 46), (cx, wl - 90)], "ink", 6), circ(cx, wl - 96, 8, width=8)]


def grapnel(cx, cy, s=1.0):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(0, -60), (0, 30)]), "ink", 9),
            path(P([(0, 30), (-30, 40), (-45, 15)]), "ink", 8),
            path(P([(0, 30), (30, 40), (45, 15)]), "ink", 8),
            path(P([(0, 30), (0, 58), (-18, 50)]), "ink", 7)]


def scissors(cx, cy, s=1.0):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [circ(cx - 40 * s, cy - 18 * s, 14 * s, width=6), circ(cx - 40 * s, cy + 18 * s, 14 * s, width=6),
            path(P([(-28, -10), (40, 18)]), "ink", 7), path(P([(-28, 10), (40, -18)]), "ink", 7)]


def money(cx, base, n=4, w=150, h=34):
    els = []
    for i in range(n):
        y1 = base - i * h
        els.append(box(cx - w / 2 + (i % 2) * 8, y1 - h, cx + w / 2 + (i % 2) * 8, y1, width=6))
    els.append(text("$", cx + 4, base - n * h + h / 2 + 2, 30, allow_overlap=True))
    return els


def bridge(x0, x1, deck, tower_h=170):
    tw = [(x0 + (x1 - x0) * 0.25), (x0 + (x1 - x0) * 0.75)]
    els = [path([(x0, deck), (x1, deck)], "ink", 8)]
    for t in tw:
        els.append(path([(t, deck + 40), (t, deck - tower_h)], "ink", 8))
    els.append(path(arc((x0, deck - 20), (tw[0], deck - tower_h), -30), "ink", 5))
    els.append(path(arc((tw[0], deck - tower_h), (tw[1], deck - tower_h), -tower_h * 0.42), "ink", 5))
    els.append(path(arc((tw[1], deck - tower_h), (x1, deck - 20), -30), "ink", 5))
    mid = arc((tw[0], deck - tower_h), (tw[1], deck - tower_h), -tower_h * 0.42)
    for i in range(3, 22, 3):
        x, y = mid[i]
        els.append(path([(x, y), (x, deck)], "ink", 3))
    return els


def hose(x0, y, x1, r=26, color="ink"):
    """garden hose lying horizontally, open end at x1 seen as an ellipse."""
    return [path([(x0, y - r), (x1, y - r)], color, 6), path([(x0, y + r), (x1, y + r)], color, 6),
            path(ellipse(x1, y, r * 0.4, r, 0, 360, 24), color, 6),
            path(ellipse(x0, y, r * 0.4, r, 90, 270, 12), color, 6)]


def cable_side(x0, y, x1, r=10, color="ink"):
    """thin cable drawn as a tube (two lines)."""
    return [path([(x0, y - r), (x1, y - r)], color, 5), path([(x0, y + r), (x1, y + r)], color, 5),
            path(ellipse(x1, y, r * 0.45, r, 0, 360, 16), color, 5)]


# ---------- cable cross-section (the slice)
def slice_parts(cx, cy, s=1.0):
    """returns dict of element lists for each layer of the deep-sea cable slice."""
    d = {}
    d["fibres"] = [dot(cx + dx * s, cy + dy * s, 7 * s) for dx, dy in ((-14, -8), (12, -12), (-6, 14), (16, 10))]
    d["gel"] = [disc(cx, cy, 70 * s, GREY)]
    d["tube"] = [circ(cx, cy, 36 * s, width=max(3, 5 * s))]
    d["steel"] = [circ(cx + math.cos(a) * 58 * s, cy + math.sin(a) * 58 * s, 13 * s, width=max(3, 5 * s), dur=0.15)
                  for a in [i * 2 * math.pi / 14 for i in range(14)]]
    d["copper"] = [circ(cx, cy, 80 * s, width=max(4, 9 * s), color=COPPER)]
    d["shine"] = [path(ellipse(cx, cy, 80 * s, 80 * s, 215, 245, 6), "#FFFFFF", max(2, 3 * s))]
    d["plastic"] = [circ(cx, cy, 108 * s, width=max(6, 34 * s), color="ink")]
    return d


def rings_side(cx, cy, s=1.0):
    """tree-ring look for the cut end (beat 1 of p010)."""
    return [circ(cx, cy, r * s, width=6) for r in (30, 60, 90, 115)]


# ---------- the journey map (signature shot)
SEA = 300
LAND_L = [(60, SEA), (300, SEA)]
LAND_R = [(1620, SEA), (1860, SEA)]
BED = [(300, SEA), (390, 360), (610, 410), (760, 730), (1160, 730), (1310, 410), (1530, 360), (1620, SEA)]
CABLE = [(230, SEA - 2), (300, SEA + 10), (390, 348), (610, 398), (760, 716), (1160, 716), (1310, 398), (1530, 348),
         (1620, SEA + 10), (1690, SEA - 2)]
ME = (130, SEA)       # stickman feet on the left coast
FRIEND = (1790, SEA)  # friend on the right coast
STATION_L = (230, SEA)
STATION_R = (1690, SEA)
REPEATERS = [0.33, 0.43, 0.53, 0.63]  # fractions along CABLE (abyss part)


def sea_surface(x0=300, x1=1620, y=SEA, color="ink"):
    return wavy_h(x0, x1, y, 6, 14, 4, color)


def journey_map(with_cable=True, me=True, friend=True, cable_dur=1.2, bed_color="muted"):
    els = [path(LAND_L, "ink", 8), path(LAND_R, "ink", 8), path(BED, bed_color, 6, dur=1.0), sea_surface()]
    if with_cable:
        els.append(path(CABLE, "ink", 7, dur=cable_dur))
    if me:
        els.append(man(ME[0], ME[1], 200, "stand"))
    if friend:
        els.append(man(FRIEND[0], FRIEND[1], 200, "stand", flip=True))
    return els


def map_phone(who="me"):
    x, y = ME if who == "me" else FRIEND
    hx = x + 60 if who == "me" else x - 60
    return phone(hx, y - 140, 34, 56, 4)


def station(cx, base, w=110, h=80, lab=None, size=36):
    els = [box(cx - w / 2, base - h, cx + w / 2, base, width=7, allow_overlap=True),
           path([(cx - w / 2 - 10, base - h), (cx, base - h - 30), (cx + w / 2 + 10, base - h)], "ink", 7),
           box(cx - 12, base - 40, cx + 12, base, width=5, allow_overlap=True)]
    return els


def write():
    out = {pid: {"elements": SCENES[pid].els} for pid in sorted(SCENES)}
    warn = path_warnings(out)
    for w_ in warn:
        print("WARN", w_)
    json.dump(out, open(EP + "/scenes.json", "w"), indent=1)
    return out


def path_warnings(out):
    """render_scenes only checks text/box/circle/spark bboxes; check path & arrow points against SUB_BOX + edges."""
    x0, y0, x1, y1 = SUB_BOX
    warn = []
    for pid, sc in out.items():
        for el in sc["elements"]:
            if el["type"] not in ("path", "arrow"):
                continue
            p = el["points"] if el["type"] == "path" else [el["from"], el["to"]]
            if el["type"] == "path":
                dense = []
                for a, b in zip(p, p[1:]):
                    for i in range(8):
                        dense.append((a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8))
                dense.append(tuple(p[-1]))
                p = dense
            hw = el.get("width", 8) / 2
            for x, y in p:
                if x0 - hw < x < x1 + hw and y0 - hw < y < y1 + hw:
                    warn.append(f"{pid}: {el['type']} reaches into subtitle area at ({x:.0f},{y:.0f})")
                    break
                if x < 40 or x > 1880 or y < 40 or y > 1040:
                    warn.append(f"{pid}: {el['type']} near frame edge at ({x:.0f},{y:.0f})")
                    break
    return warn


# ---------- faces / people extras
def head_of(x, y, h):
    """(cx, cy, r) of a stickman head at full size."""
    neck = y - h * 0.80
    r = h * 0.1
    return x, neck - r, r


def moustache(x, y, h, color="ink"):
    cx, cy, r = head_of(x, y, h)
    my = cy + r * 0.45
    return [path([(cx, my), (cx - r * 0.35, my - r * 0.08), (cx - r * 0.75, my + r * 0.25)], color, max(4, h * 0.02)),
            path([(cx, my), (cx + r * 0.35, my - r * 0.08), (cx + r * 0.75, my + r * 0.25)], color, max(4, h * 0.02))]


def beard(x, y, h, color="ink"):
    cx, cy, r = head_of(x, y, h)
    return path(ellipse(cx, cy + r * 0.25, r * 1.0, r * 1.15, 15, 165, 16), color, max(4, h * 0.02))


def hard_hat(x, y, h):
    cx, cy, r = head_of(x, y, h * 1.0)
    return path(ellipse(cx, cy - r * 0.2, r * 1.25, r * 1.0, 180, 360, 12), "ink", max(3, h * 0.04))


def sailing_ship(cx, wl, s=1.0, color=SEPIA):
    P = lambda l: [(cx + x * s, wl + y * s) for x, y in l]
    els = [path(P([(-220, -30), (-190, 30), (190, 30), (240, -40), (-220, -30)]), color, 7)]
    for mx, top in ((-90, -300), (60, -330)):
        els.append(path(P([(mx, -30), (mx, top)]), color, 7))
        els.append(path(P([(mx - 70, top + 40), (mx + 70, top + 40), (mx + 80, top + 130), (mx - 80, top + 130),
                           (mx - 70, top + 40)]), color, 5))
        els.append(path(P([(mx - 80, top + 160), (mx + 80, top + 160), (mx + 90, top + 240), (mx - 90, top + 240),
                           (mx - 80, top + 160)]), color, 5))
    els.append(path(P([(140, -320), (140, -20)]), color, 0.1) if False else path(P([(60, -330), (230, -45)]), color, 4))
    return els


def machine(cx, cy, w=380, h=340):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    els = [box(x0, y0, x1, y1, width=9)]
    els += [circ(cx - w * 0.22, cy - h * 0.18, 42, width=7), circ(cx + w * 0.2, cy - h * 0.18, 42, width=7)]
    for i in range(5):
        y = cy + h * 0.12 + i * 18
        els.append(path([(x0 + 40, y), (x1 - 40, y)], "ink", 5))
    return els


# ---------- slide-ins (pipeline `enter`): a whole diagram slides as one piece
def slide(els, direction="from-right", dur=None):
    from stickman import bounds, W as _W, H as _H
    els = [dict(e) for e in flat(els)]
    bb = [bounds(e) for e in els]
    l, t = min(b[0] for b in bb), min(b[1] for b in bb)
    r, b_ = max(b[2] for b in bb), max(b[3] for b in bb)
    d = {"from-right": _W + 20 - l, "from-left": r + 20, "from-top": b_ + 20, "from-bottom": _H + 20 - t}[direction]
    for e in els:
        e["enter"] = direction
        e["enter_dist"] = round(d, 1)
        if dur:
            e["enter_dur"] = dur
    return els
