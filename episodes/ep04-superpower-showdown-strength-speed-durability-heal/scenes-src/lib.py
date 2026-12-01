"""Helpers to compose scenes.json for ep04 (generator, not part of the pipeline)."""
import json
import math
import re
import sys

ROOT = "/home/user/backend"
EP = ROOT + "/episodes/ep04-superpower-showdown-strength-speed-durability-heal"
sys.path.insert(0, ROOT + "/pipeline")
from stickman import text_bbox  # noqa: E402

SCRIPT = json.load(open(EP + "/script.json"))
TIMING = {s["id"]: s for s in json.load(open(EP + "/work/timing.json"))["segments"]}
TXT = {p["id"]: p["tts_text"] for p in SCRIPT["paragraphs"]}
R = lambda v: round(v, 1)


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


SCENES = {}


def flat(x):
    out = []
    for e in x:
        if isinstance(e, (list, tuple)):
            out += flat(e)
        else:
            out.append(e)
    return out


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


class S:
    def __init__(self, pid):
        self.pid = pid
        self.words = [norm(w) for w in TXT[pid].split()]
        seg = TIMING[pid]
        self.speech = seg["speech"]
        self.end = seg["duration"] - (seg["speech_start"] - seg["start"])
        self.els = []
        SCENES[pid] = self

    # --- time helpers (all return seconds after speech start)
    def w(self, phrase, d=0.0, occ=1):
        ph = [p for p in (norm(x) for x in phrase.split()) if p]
        found = 0
        for i in range(len(self.words)):
            if self.words[i:i + len(ph)] == ph:
                found += 1
                if found == occ:
                    return round(max(0.0, self.speech * i / len(self.words) + d), 2)
        raise ValueError(f"{self.pid}: phrase {phrase!r} not found")

    def c(self, spec):
        """time of a sound-cue spec exactly as sfx.py resolves it"""
        spec = str(spec)
        n = len(self.words)
        if spec.startswith("word:"):
            return round(self.speech * min(max(int(spec[5:]), 1) - 1, n) / n, 2)
        if spec.endswith("%"):
            return round(self.speech * float(spec[:-1]) / 100, 2)
        return float(spec)

    def pct(self, p):
        return round(self.speech * p / 100, 2)

    # --- adding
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

    def snap(self, frames, until=None):
        """frames: [(t, elements)...]; each shown from t to the next t (last until `until`). instant appearance."""
        for i, (t, els) in enumerate(frames):
            end = frames[i + 1][0] if i + 1 < len(frames) else until
            self.add(els, at=t, until=end, dur=0.0001)
        return self

    def tween(self, fn, a, b, t0, t1, step=0.07, hold_until=None, ease=True):
        """call fn(v) for v interpolated a->b (numbers or lists) and show as snapshots."""
        n = max(1, int(round((t1 - t0) / step)))
        frames = []
        for i in range(n + 1):
            u = smooth(i / n) if ease else i / n
            if isinstance(a, (list, tuple)):
                v = [x + (y - x) * u for x, y in zip(a, b)]
            else:
                v = a + (b - a) * u
            frames.append((round(t0 + (t1 - t0) * i / n, 3), fn(v)))
        self.snap(frames, until=hold_until)
        return self


# ---------------- primitives
def man(x, y, h=380, pose="stand", mood="smile", flip=False, **kw):
    e = {"type": "stickman", "x": x, "y": y, "h": h, "pose": pose, "mood": mood}
    if flip:
        e["flip"] = True
    e.update(kw)
    return e


def text(t, x, y, size=64, color="ink", **kw):
    e = {"type": "text", "text": t, "x": R(x), "y": R(y), "size": size, "color": color}
    e.update(kw)
    return e


def label(t, x, y, to=None, size=44, **kw):
    e = {"type": "label", "text": t, "x": R(x), "y": R(y), "size": size}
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
    e = {"type": "circle", "x": R(x), "y": R(y), "r": R(r)}
    if lab:
        e["label"] = lab
    e.update(kw)
    return e


def path(p, color="ink", width=8, **kw):
    e = {"type": "path", "points": [[R(x), R(y)] for x, y in p], "color": color, "width": width}
    e.update(kw)
    return e


def spark(x, y, r=40, **kw):
    e = {"type": "spark", "x": R(x), "y": R(y), "r": R(r)}
    e.update(kw)
    return e


def dot(x, y, r=9, color="accent"):
    return {"type": "circle", "x": R(x), "y": R(y), "r": r, "width": 2 * r, "color": color, "dur": 0.25,
            "allow_overlap": True}


def pt(*a):
    return a


# ---------------- Sam = stickman + spark in the chest
def chest(x, y, h):
    return (x, y - 0.62 * h)


def sam(x, y=850, h=380, poses=(("stand", "smile"),), times=None, until=None, at=None, lw=None, **kw):
    """Sam's body. poses: [(pose, mood)...] changing at `times` (seconds; first = at)."""
    times = list(times) if times else [at] * len(poses)
    if at is not None:
        times[0] = at
    out = []
    for i, (pose, mood) in enumerate(poses):
        e = man(x, y, h, pose, mood, **kw)
        if lw:
            e["lw"] = lw
        if times[i] is not None:
            e["at"] = times[i]
        e["until"] = times[i + 1] if i + 1 < len(poses) else until
        if e["until"] is None:
            del e["until"]
        if i:
            e["dur"] = 0.0001
        out.append(e)
    return out


def sspark(x, y=850, h=380, seq=((0, 1.0),), until=None):
    """spark in Sam's chest. seq: [(time, size factor)...] (size 1.0 = normal)."""
    cx, cy = chest(x, y, h)
    out = []
    for i, (t, k) in enumerate(seq):
        e = spark(cx, cy, 0.11 * h * k)
        e["at"] = t
        e["until"] = seq[i + 1][0] if i + 1 < len(seq) else until
        if e["until"] is None:
            del e["until"]
        e["dur"] = 0.5 if i == 0 else 0.15
        out.append(e)
    return out


def samfull(x, y=850, h=380, poses=(("stand", "smile"),), times=None, spk=((0.3, 1.0),), until=None, at=None, **kw):
    return sam(x, y, h, poses, times, until, at, **kw) + sspark(x, y, h, spk, until)


# ---------------- shapes
def star(cx, cy, r0, r1, n=8, color="ink", width=7, rot=0.0):
    pts = []
    for i in range(n * 2 + 1):
        a = rot + i * math.pi / n
        r = r1 if i % 2 == 0 else r0
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return path(pts, color, width, dur=0.3)


def burst(cx, cy, r0=30, r1=70, n=8, color="ink", width=7, rot=0.0):
    return [path([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                 color, width, dur=0.25) for a in [rot + i * 2 * math.pi / n for i in range(n)]]


def fillrect(x0, y0, x1, y1, col="bg", step=22):
    """paint over things with background colour (thick horizontal strokes)"""
    out = []
    y = y0 + step / 2
    while y < y1:
        out.append(path([(x0, y), (x1, y)], col, step + 2, dur=0.0001))
        y += step
    out.append(path([(x0, y1 - step / 2), (x1, y1 - step / 2)], col, step + 2, dur=0.0001))
    return out


def ground(x0, x1, y=850, color="muted", width=5):
    return path([(x0, y), (x1, y)], color, width)


def mlines(x, y, n=3, length=140, gap=34, color="muted", width=6, direction=-1):
    """speed lines trailing behind (direction -1 = to the left of x)"""
    return [path([(x, y + (i - (n - 1) / 2) * gap), (x + direction * length * (1 - 0.18 * abs(i - (n - 1) / 2)), y + (i - (n - 1) / 2) * gap)],
                 color, width, dur=0.2) for i in range(n)]


def zigzag(x0, y0, x1, y1, n=5, amp=18, color="ink", width=7, **kw):
    pts = [(x0, y0)]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    for i in range(1, n):
        s = (-1) ** i * amp
        pts.append((x0 + dx * i / n + nx * s, y0 + dy * i / n + ny * s))
    pts.append((x1, y1))
    return path(pts, color, width, **kw)


def stars(cx, cy, r=60, n=3, size=14, color="ink", t=0.0):
    out = []
    for i in range(n):
        a = t + i * 2 * math.pi / n
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.5
        out += [path([(x - size, y), (x + size, y)], color, 5, dur=0.0001), path([(x, y - size), (x, y + size)], color, 5, dur=0.0001)]
    return out


def fist(cx, cy, s=1.0, color="ink", width=7):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    w = width * max(0.6, s)
    out = [path(P([(-36, -8), (-36, 34), (30, 34), (36, -8)]), color, w)]
    for k in range(4):
        x0 = -36 + k * 18
        out.append(path(P([(x0, -8), (x0, -30), (x0 + 18, -30), (x0 + 18, -8)]), color, w * 0.8))
    out.append(path(P([(-36, 6), (-58, 0), (-56, -16), (-34, -14)]), color, w * 0.8))
    return out


def shield(cx, cy, s=1.0, color="ink", width=9):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(-42, -46), (42, -46), (42, 4), (0, 52), (-42, 4), (-42, -46)]), color, width * max(0.7, s))]


def speedicon(cx, cy, s=1.0, color="ink", width=7):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(-45, -22), (5, -22)]), color, width), path(P([(-55, 0), (15, 0)]), color, width),
            path(P([(-45, 22), (5, 22)]), color, width),
            path(P([(20, -34), (50, 0), (20, 34)]), color, width)]


def heart(cx, cy, s=1.0, color="ink", width=7):
    pts = []
    for i in range(41):
        a = i / 40 * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * 2.6 * s, cy + y * 2.6 * s))
    return [path(pts, color, width)]


def padlock(cx, cy, s=1.0, color="ink", width=7):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [box(cx - 36 * s, cy - 8 * s, cx + 36 * s, cy + 44 * s, width=width),
            path(P([(-22, -8), (-22, -34), (-10, -50), (10, -50), (22, -34), (22, -8)]), color, width),
            path(P([(0, 10), (0, 26)]), color, width)]


def germ(cx, cy, r=34, color="ink", width=6, face=True):
    out = [circ(cx, cy, r, width=width, color=color, allow_overlap=True)]
    for i in range(8):
        a = i * math.pi / 4
        out.append(path([(cx + math.cos(a) * r, cy + math.sin(a) * r), (cx + math.cos(a) * (r + 14), cy + math.sin(a) * (r + 14))],
                        color, width, dur=0.2))
    if face:
        out += [circ(cx - r * 0.3, cy - r * 0.1, 3, width=6, color=color, allow_overlap=True),
                circ(cx + r * 0.3, cy - r * 0.1, 3, width=6, color=color, allow_overlap=True),
                path([(cx - r * 0.35, cy + r * 0.4), (cx, cy + r * 0.25), (cx + r * 0.35, cy + r * 0.4)], color, 4)]
    return out


def calendar(cx, cy, w=260, h=300, n="1", color="ink", width=8, thick=0, size=110):
    """calendar page; thick = number of stacked page edges under it (older pages)"""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    out = []
    for k in range(thick, 0, -1):
        out.append(path([(x0 + 10 * k, y1 + 8 * k), (x1 + 10 * k, y1 + 8 * k), (x1 + 10 * k, y0 + 8 * k + 20)], "muted", 4, dur=0.0001))
    out += [box(x0, y0, x1, y1, width=width, color=color, dur=0.0001),
            path([(x0, y0 + 56), (x1, y0 + 56)], color, 6, dur=0.0001),
            circ(x0 + 55, y0 - 6, 9, width=16, color=color, allow_overlap=True, dur=0.0001),
            circ(x1 - 55, y0 - 6, 9, width=16, color=color, allow_overlap=True, dur=0.0001),
            text(n, cx, cy + 32, size, color, dur=0.0001)]
    return out


def calendar_flip(cx, cy, w, h, n0, n1, u):
    """page flipping: old page's lower part hinged on top; u 0..1 (squashes height then new page)"""
    if u < 0.5:
        k = 1 - u * 2
        hh = max(20, h * k)
        return calendar(cx, cy - (h - hh) / 2, w, hh, n0, "ink", size=int(110 * max(0.3, k)))
    k = (u - 0.5) * 2
    hh = max(20, h * k)
    return calendar(cx, cy - (h - hh) / 2, w, hh, n1, "ink", size=int(110 * max(0.3, k)))


def clipboard(cx=960, y0=70, y1=860, w=620, rows=5):
    x0, x1 = cx - w / 2, cx + w / 2
    els = [box(x0, y0 + 30, x1, y1, width=8),
           box(cx - 90, y0, cx + 90, y0 + 60, width=8)]
    ys = [y0 + 150 + i * (y1 - y0 - 200) / (rows - 1) for i in range(rows)]
    return els, ys, (x0, x1)


def tick(cx, cy, s=26, color="accent", width=9):
    return path([(cx - s, cy), (cx - s * 0.3, cy + s * 0.8), (cx + s, cy - s * 0.9)], color, width, dur=0.25)


def xmark(cx, cy, s=45, color="ink", width=9):
    return [path([(cx - s, cy - s), (cx + s, cy + s)], color, width, dur=0.2),
            path([(cx + s, cy - s), (cx - s, cy + s)], color, width, dur=0.2)]


def cup(cx, cy, s=1.0, color="ink", width=8):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(-60, -70), (-45, 20), (-20, 45), (20, 45), (45, 20), (60, -70), (-60, -70)]), color, width),
            path(P([(-60, -55), (-95, -50), (-85, -5), (-48, 5)]), color, width),
            path(P([(60, -55), (95, -50), (85, -5), (48, 5)]), color, width),
            path(P([(0, 45), (0, 95)]), color, width),
            path(P([(-42, 95), (42, 95)]), color, width)]


def bodyicon(cx, cy, h=130):
    return man(cx, cy + h / 2, h, "stand", "smile", face=False)


def thermo(cx, cy, s=1.0):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(-14, 40), (-14, -50), (14, -50), (14, 40)]), "ink", 7),
            circ(cx, cy + 56 * s, 26 * s, width=7), path(P([(0, 40), (0, -10)]), "ink", 7)]


# ---------------- vehicles & props
def car(cx, gy, w=300, crumple=0.0, color="ink", width=7):
    """car facing right. crumple 0..1 squeezes the length (front stays put)."""
    k = 1 - 0.55 * crumple
    front = cx + w / 2
    X = lambda u: front - (0.5 - u) * w * k
    Y = lambda v: gy - v * w
    body = [(-.5, .14), (-.5, .30), (-.32, .34), (-.2, .52), (.16, .52), (.3, .34), (.5, .30), (.5, .14), (-.5, .14)]
    els = [path([(X(u), Y(v)) for u, v in body], color, width),
           path([(X(-.14), Y(.36)), (X(-.08), Y(.49)), (X(.12), Y(.49)), (X(.19), Y(.36)), (X(-.14), Y(.36))], color, width * 0.7)]
    for u in (-.3, .3):
        els.append(circ(X(u), Y(.11), .1 * w, width=width, color=color, allow_overlap=True))
    if crumple > 0.2:
        for i in range(3):
            fx = X(.5 - 0.08 * (i + 1))
            els.append(path([(fx, Y(.44)), (fx - 12, Y(.36)), (fx + 12, Y(.28)), (fx - 8, Y(.2))], color, width * 0.6))
    return els


def bus(x0, x1, gy, color="ink", width=8):
    top = gy - 250
    els = [box(x0, top, x1, gy - 40, width=width),
           path([(x0, top + 150), (x1, top + 150)], color, 5)]
    n = 5
    wd = (x1 - x0 - 60) / n
    for i in range(n):
        xa = x0 + 30 + i * wd
        els.append(box(xa + 8, top + 30, xa + wd - 8, top + 110, width=5))
    for xx in (x0 + 110, x1 - 110):
        els.append(circ(xx, gy - 38, 40, width=width, color=color, allow_overlap=True))
    return els


def lamp(xp, gy=850, bend=0.0, height=480, color="ink", width=10):
    """lamp post; bend 0..1 curls the top to the right"""
    pts = []
    n = 14
    x, y = xp, gy
    th = 0.0
    for i in range(n + 1):
        s = i / n
        pts.append((x, y))
        th = bend * 1.9 * (s ** 1.6)
        x += math.sin(th) * height / n
        y -= math.cos(th) * height / n
    top = pts[-1]
    els = [path(pts, color, width)]
    ang = th
    ex, ey = top[0] - math.cos(ang) * 90, top[1] - math.sin(-ang) * 0
    els.append(path([top, (top[0] - 85 * math.cos(ang), top[1] - 85 * math.sin(ang) * -1 - 10)], color, width * 0.7))
    lx, ly = top[0] - 85 * math.cos(ang), top[1] - 85 * math.sin(ang) * -1 - 10
    els.append(path([(lx - 30, ly + 4), (lx + 30, ly + 4), (lx + 18, ly + 30), (lx - 18, ly + 30), (lx - 30, ly + 4)], color, 7))
    els.append(path([(xp - 38, gy), (xp + 38, gy)], color, width))
    return els


def door(x0, y0, x1, y1, color="ink", width=9):
    els = [box(x0, y0, x1, y1, width=width),
           box(x0 + 40, y0 + 50, x1 - 40, y0 + (y1 - y0) * 0.45, width=5),
           box(x0 + 40, y0 + (y1 - y0) * 0.55, x1 - 40, y1 - 50, width=5),
           circ(x0 + 38, (y0 + y1) / 2 + 10, 12, width=20, allow_overlap=True)]
    return els


def hammer(x, y, s=1.0, mode="hit", color="ink", width=9):
    """hammer coming from the left. (x, y) = where the head touches Sam. mode raised/hit"""
    L = 230 * s
    if mode == "raised":
        a = math.radians(-50)
        hx, hy = x - 60 * s, y - 70 * s
        end = (hx - math.cos(a) * L * -1 - L * 0.0, hy)
        hx2, hy2 = x - 40 * s - L * 0.55, y - L * 0.85
        head = [(hx2 - 40 * s, hy2 - 30 * s), (hx2 + 20 * s, hy2 - 62 * s), (hx2 + 62 * s, hy2 - 8 * s), (hx2 + 4 * s, hy2 + 28 * s), (hx2 - 40 * s, hy2 - 30 * s)]
        return [path([(x - 40 * s, y - 20 * s), (hx2 + 20 * s, hy2 - 20 * s)], color, width * 0.8), path(head, color, width)]
    return [path([(x - L - 50 * s, y), (x - 50 * s, y)], color, width * 0.8),
            path([(x - 50 * s, y - 55 * s), (x - 5 * s, y - 55 * s), (x - 5 * s, y + 55 * s), (x - 50 * s, y + 55 * s), (x - 50 * s, y - 55 * s)], color, width)]


def bed(x0, x1, y):
    """simple bed: mattress line, legs and a headboard on the left"""
    return [path([(x0, y), (x1, y)], "ink", 10), path([(x0, y - 150), (x0, y + 90)], "ink", 10),
            path([(x1, y), (x1, y + 90)], "ink", 10), path([(x0, y + 60), (x1, y + 60)], "ink", 6)]


def sunicon(cx, cy, r=46):
    els = [circ(cx, cy, r, width=7)]
    for i in range(10):
        a = i * 2 * math.pi / 10
        els.append(path([(cx + math.cos(a) * (r + 14), cy + math.sin(a) * (r + 14)), (cx + math.cos(a) * (r + 36), cy + math.sin(a) * (r + 36))], "ink", 6, dur=0.2))
    return els


def cloud(cx, cy, s=1.0):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    return [path(P([(-90, 40), (-110, 10), (-80, -20), (-50, -25), (-25, -60), (25, -60), (50, -25), (95, -20), (115, 15), (90, 40), (-90, 40)]), "ink", 7),
            path(P([(-40, 60), (-52, 90)]), "muted", 6), path(P([(0, 60), (-12, 90)]), "muted", 6), path(P([(40, 60), (28, 90)]), "muted", 6)]


# ---------------- podium
PCOL_X = [410 + i * 280 for i in range(4)]
PTOPS = [520, 620, 720, 790]
NAMES = ["strength", "speed", "durability", "regeneration"]


def podium_cols(color="ink", width=7):
    out = []
    for i in range(4):
        x0 = PCOL_X[i]
        out.append(box(x0, PTOPS[i], x0 + 260, 860, width=width, color=color))
        out.append(text(str(i + 1), x0 + 130, (PTOPS[i] + 860) / 2 + 4, 40, "muted"))
    return out


def ppos(rank):
    return PCOL_X[rank] + 130, PTOPS[rank] - 8


def pbox(name, cx, yb, glow=False, grey=None, big=False, **kw):
    regen = name == "regeneration" and not big
    grey = (name == "regeneration" and not big) if grey is None else grey
    w, h, size = (214, 66, 30) if regen else ((250, 84, 32) if name == "regeneration" else (250, 84, 34))
    col = "accent" if glow else ("muted" if grey else "ink")
    return box(cx - w / 2, yb - h, cx + w / 2, yb, name, size, color=col, width=7, **kw)


def pboxes(order, glow=(), **kw):
    out = []
    for r, n in enumerate(order):
        cx, yb = ppos(r)
        out.append(pbox(n, cx, yb, glow=(n in glow), **kw))
    return out


def pos_of(order):
    """name -> (cx, yb)"""
    return {n: ppos(r) for r, n in enumerate(order)}


def write():
    out = {pid: {"elements": SCENES[pid].els} for pid in sorted(SCENES)}
    json.dump(out, open(EP + "/scenes.json", "w"), indent=1)
    return out


def flame(cx, cy, s=1.0, color="ink"):
    """cartoon flame, base centre (cx, cy)"""
    outer = [(0, -95), (20, -60), (42, -25), (44, 8), (30, 34), (0, 44), (-30, 34), (-44, 8), (-38, -22), (-22, -42),
             (-10, -30), (-4, -70), (0, -95)]
    inner = [(0, -30), (14, -5), (16, 15), (0, 28), (-16, 15), (-12, -6), (0, -30)]
    return [path([(cx + x * s * 1.6, cy - 44 * s * 1.6 + y * s * 1.6) for x, y in outer], color, max(5, 7 * s)),
            path([(cx + x * s * 1.6, cy - 44 * s * 1.6 + y * s * 1.6) for x, y in inner], "muted", max(4, 5 * s))]


def sp(x, y=850, h=380, k=1.0):
    """untimed spark in Sam's chest (for tween/snapshot frames)"""
    cx, cy = chest(x, y, h)
    return spark(cx, cy, 0.11 * h * k, dur=0.0001)


def bed_scene(s, poses, times, spk, t_in=0.3, until=None):
    """Sam sitting up in bed (blanket over his lap). returns nothing; adds to s in the right drawing order."""
    bsx, bsh = 780, 320
    s.add(sam(bsx, 845, bsh, poses, times, until, at=t_in))
    s.add(sspark(bsx, 845, bsh, spk, until))
    s.add(fillrect(630, 706, 950, 852), at=t_in, dur=0.0001)
    s.add([path([(520, 775), (1100, 775)], "ink", 10), path([(520, 600), (520, 860)], "ink", 10),
           path([(1100, 775), (1100, 860)], "ink", 10), path([(520, 835), (1100, 835)], "ink", 6)], at=t_in)
    s.add([path([(640, 706), (940, 706), (940, 775)], "ink", 7), path([(640, 706), (640, 775)], "ink", 7)], at=t_in)


def _ao(fn):
    def w(*a, **k):
        out = fn(*a, **k)
        for e in flat([out]):
            e["allow_overlap"] = True
        return out
    return w


for _n in ("calendar", "calendar_flip", "thermo", "padlock", "germ", "fist", "car", "bus", "door", "lamp", "bed", "cloud", "sunicon", "shield",
           "heart", "speedicon", "cup", "bodyicon", "person"):
    if _n in globals():
        globals()[_n] = _ao(globals()[_n])
