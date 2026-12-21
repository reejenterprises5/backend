"""Helpers to compose scenes.json for ep03 (Tacoma Narrows). Run gen.py."""
import json
import math
import re
import sys

ROOT = "/home/user/backend"
EP = ROOT + "/episodes/ep03-why-the-tacoma-narrows-bridge-collapsed"
sys.path.insert(0, ROOT + "/pipeline")
from stickman import text_bbox  # noqa: E402

SCRIPT = json.load(open(EP + "/script.json"))
TIMING = {s["id"]: s for s in json.load(open(EP + "/work/timing.json"))["segments"]}
TXT = {p["id"]: p["tts_text"] for p in SCRIPT["paragraphs"]}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


SCENES = {}
MOVING = {"ribbon", "deck", "swing", "metronome"}


class S:
    def __init__(self, pid):
        self.pid = pid
        self.words = [norm(w) for w in TXT[pid].split()]
        seg = TIMING[pid]
        self.speech = seg["speech"]
        self.off = seg["speech_start"] - seg["start"]
        self.end = seg["duration"] - self.off  # last usable 'at' (speech-relative)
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
            if e["type"] in MOVING and ("grow" in e or "pool" in e):
                e["at_s"] = round(float(e["at"]) + self.off, 2)
            self.els.append(e)
        return self


def flat(x):
    out = []
    for e in x:
        if isinstance(e, (list, tuple)):
            out += flat(e)
        elif e is not None:
            out.append(e)
    return out


R = lambda v: round(v, 1)


def pts(p):
    return [[R(x), R(y)] for x, y in p]


def write():
    out = {pid: {"elements": SCENES[pid].els} for pid in sorted(SCENES)}
    json.dump(out, open(EP + "/scenes.json", "w"), indent=1)
    return out


# ---------------- primitives
def man(x, y, h=300, pose="stand", mood="smile", flip=False, **kw):
    e = {"type": "stickman", "x": R(x), "y": R(y), "h": h, "pose": pose, "mood": mood}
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
    e = {"type": "spark", "x": R(x), "y": R(y), "r": r}
    e.update(kw)
    return e


def dot(x, y, r=11, color="accent", **kw):
    e = {"type": "circle", "x": R(x), "y": R(y), "r": r, "width": 2 * r, "color": color, "dur": 0.25,
         "allow_overlap": True}
    e.update(kw)
    return e


def fillrect(x0, y0, x1, y1, color="accent", **kw):
    """solid filled rectangle (a thick horizontal path)."""
    h = y1 - y0
    return path([(x0 + h / 2, (y0 + y1) / 2), (x1 - h / 2, (y0 + y1) / 2)], color, h, **kw) if x1 - x0 > h else \
        path([((x0 + x1) / 2, y0 + (x1 - x0) / 2), ((x0 + x1) / 2, y1 - (x1 - x0) / 2)], color, x1 - x0, **kw)


def ribbon(x0, x1, y, amp=40, **kw):
    e = {"type": "ribbon", "x0": R(x0), "x1": R(x1), "y": R(y), "amp": amp}
    e.update(kw)
    return e


def deck(x, y, w, d=None, **kw):
    e = {"type": "deck", "x": R(x), "y": R(y), "w": w}
    if d is not None:
        e["d"] = d
    e.update(kw)
    if not e.get("amp"):
        e.setdefault("still", True)
    return e


def car(x, y, s=160, **kw):
    e = {"type": "car", "x": R(x), "y": R(y), "s": s}
    e.update(kw)
    return e


def metronome(x, y, h=200, **kw):
    e = {"type": "metronome", "x": R(x), "y": R(y), "h": h}
    e.update(kw)
    if not e.get("amp", 25):
        e["still"] = True
    return e


def swing(x, y, L=300, **kw):
    e = {"type": "swing", "x": R(x), "y": R(y), "L": L}
    e.update(kw)
    return e


def xmark(cx, cy, s=60, color="ink", width=10):
    return [path([(cx - s, cy - s), (cx + s, cy + s)], color, width, dur=0.3),
            path([(cx + s, cy - s), (cx - s, cy + s)], color, width, dur=0.3)]


def tick(cx, cy, s=60, color="accent", width=12):
    return path([(cx - s, cy), (cx - s * 0.3, cy + s * 0.7), (cx + s, cy - s * 0.8)], color, width, dur=0.4)


def arc(a, b, h=120, n=24):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 2 * h
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * mx + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * my + t * t * b[1]) for t in [i / n for i in range(n + 1)]]


def sag(a, b, s=200, n=28):
    """hanging cable from a to b sagging down by s at mid (parabola)."""
    return [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 4 * s * u * (1 - u)) for u in [i / n for i in range(n + 1)]]


def dashed(a, b, dash=24, gap=16, color="ink", width=6, **kw):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(L // (dash + gap)))
    out = []
    for i in range(n + 1):
        s0 = i * (dash + gap)
        if s0 >= L:
            break
        s1 = min(L, s0 + dash)
        f0, f1 = s0 / L, s1 / L
        out.append(path([(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0),
                         (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)], color, width, dur=0.15, **kw))
    return out


def dashed_poly(points, **kw):
    out = []
    for a, b in zip(points, points[1:]):
        out += dashed(a, b, **kw)
    return out


def water(x0, x1, y, n=None, amp=10, width=6, color="ink", rows=1, gap=34):
    out = []
    for r in range(rows):
        yy = y + r * gap
        xs0 = x0 + (r % 2) * 30
        L = x1 - xs0
        k = n or max(2, int(L / 120))
        pts_ = [(xs0 + L * i / (k * 8), yy + amp * math.sin(i / 8 * 2 * math.pi)) for i in range(k * 8 + 1)]
        out.append(path(pts_, color if r == 0 else "muted", width if r == 0 else width - 2, dur=0.8))
    return out


def wave_marks(cx, cy, n=3, w=70, gap=60, color="muted"):
    """little isolated wave squiggles (open water)."""
    out = []
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * (w + gap)
        out.append(path([(x - w / 2, cy), (x - w / 4, cy - 10), (x, cy), (x + w / 4, cy - 10), (x + w / 2, cy)],
                        color, 5, dur=0.3))
    return out


def wind(x0, x1, ys, color="ink", width=6, head=22, dur=0.5):
    return [arrow((x0, y), (x1, y), color, width, head, dur=dur) for y in ys]


def wind_lines(x0, x1, ys, color="muted", width=5):
    """streamlines without heads, gently wavy."""
    out = []
    for y in ys:
        out.append(path([(x0 + (x1 - x0) * i / 12, y + 6 * math.sin(i / 12 * 4 * math.pi)) for i in range(13)],
                        color, width, dur=0.6))
    return out


# ---------------- bridge pieces
class Bridge:
    """side view of a suspension bridge: towers tx0/tx1, deck y, tower top ty."""

    def __init__(self, tx0=560, tx1=1360, deck_y=560, ty=280, side=280, cable_low=None, water_y=None, tw=26):
        self.tx0, self.tx1, self.y, self.ty, self.side, self.tw = tx0, tx1, deck_y, ty, side, tw
        self.low = cable_low if cable_low is not None else deck_y - 36
        self.water_y = water_y if water_y is not None else deck_y + 150

    def towers(self, w=9):
        out = []
        for x in (self.tx0, self.tx1):
            out.append(path([(x - self.tw / 2, self.water_y), (x - self.tw / 2 + 4, self.ty), (x + self.tw / 2 - 4, self.ty),
                             (x + self.tw / 2, self.water_y)], "ink", w, dur=0.6))
            out.append(path([(x - self.tw / 2 + 2, self.y + 34), (x + self.tw / 2 - 2, self.y + 34)], "ink", 6, dur=0.3))
        return out

    def main_cable(self, slack=0, color="ink", w=7):
        a, b = (self.tx0, self.ty + 6), (self.tx1, self.ty + 6)
        return path(sag(a, b, (self.low - self.ty - 6) + slack), color, w, dur=0.8)

    def side_cables(self, slack=0, w=7):
        out = []
        for x, sgn in ((self.tx0, -1), (self.tx1, 1)):
            end = (x + sgn * self.side, self.y - 6)
            out.append(path(sag((x, self.ty + 6), end, 28 + slack), "ink", w, dur=0.6))
        return out

    def cable_y(self, x):
        u = (x - self.tx0) / (self.tx1 - self.tx0)
        return self.ty + 6 + 4 * (self.low - self.ty - 6) * u * (1 - u)

    def hangers(self, n=13, color="muted", w=4, skip=()):
        out = []
        for i in range(1, n + 1):
            if i in skip:
                continue
            x = self.tx0 + (self.tx1 - self.tx0) * i / (n + 1)
            out.append(path([(x, self.cable_y(x)), (x, self.y - 4)], color, w, dur=0.3))
        return out

    def hanger_xs(self, n=13):
        return [self.tx0 + (self.tx1 - self.tx0) * i / (n + 1) for i in range(1, n + 1)]

    def deck(self, w=10, x0=None, x1=None, sides=True):
        out = [path([(self.tx0 if x0 is None else x0, self.y), (self.tx1 if x1 is None else x1, self.y)], "ink", w, dur=0.7)]
        if sides:
            out += [path([(self.tx0 - self.side, self.y), (self.tx0, self.y)], "ink", w, dur=0.4),
                    path([(self.tx1, self.y), (self.tx1 + self.side, self.y)], "ink", w, dur=0.4)]
        return out

    def side_decks(self, droop=0, w=10):
        out = []
        for x, sgn in ((self.tx0, -1), (self.tx1, 1)):
            a, b = (x + sgn * self.side, self.y), (x, self.y + droop)
            out.append(path(sag(a, b, droop * 0.3) if droop else [a, b], "ink", w, dur=0.4))
        return out

    def ribbon(self, amp=36, **kw):
        return ribbon(self.tx0, self.tx1, self.y, amp, **kw)

    def water(self, x0=None, x1=None, rows=2):
        return water(self.tx0 - self.side - 60 if x0 is None else x0, self.tx1 + self.side + 60 if x1 is None else x1,
                     self.water_y, rows=rows)

    def full(self, deck=True, hangers=True, water_=True):
        out = self.towers() + [self.main_cable()] + self.side_cables()
        if hangers:
            out += self.hangers()
        if deck:
            out += self.deck()
        if water_:
            out += self.water()
        return out


def truss_block(x0, top, w, h, wl=7, panels=None, color="ink"):
    """side elevation of an open stiffening truss (Warren), top-left at (x0, top)."""
    n = panels or max(2, round(w / (h * 0.9)))
    pw = w / n
    out = [path([(x0, top), (x0 + w, top)], color, wl + 2, dur=0.4), path([(x0, top + h), (x0 + w, top + h)], color, wl, dur=0.4),
           path([(x0, top), (x0, top + h)], color, wl, dur=0.3), path([(x0 + w, top), (x0 + w, top + h)], color, wl, dur=0.3)]
    zig = []
    for i in range(n + 1):
        zig.append((x0 + i * pw, top + h if i % 2 == 0 else top))
    out.append(path(zig, color, wl - 2, dur=0.6))
    return out


def girder_block(x0, top, w, h, wl=8, color="ink"):
    """side elevation of a solid plate girder: a filled-looking wall."""
    out = [box(x0, top, x0 + w, top + h, width=wl, dur=0.4)]
    step = 26
    x = x0 + step
    while x < x0 + w - 4:
        out.append(path([(x, top + h - 6), (min(x + h * 0.6, x0 + w - 6), top + 6 + max(0, x + h * 0.6 - (x0 + w - 6)))],
                        "muted", 3, dur=0.3))
        x += step
    return out


def calendar(cx, cy, top, big, w=300, h=260, size=56):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=8),
            fillrect(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 56, "ink"),
            text(top, cx, cy - h / 2 + 28, 34, "bg"),
            text(big, cx, cy + 30, size)]


def clockface(cx, cy, r=80, hh=(0, -0.55), mh=(0.1, -0.8)):
    out = [circ(cx, cy, r, width=8)]
    for i in range(12):
        a = i * math.pi / 6
        out.append(path([(cx + math.sin(a) * r * 0.8, cy - math.cos(a) * r * 0.8),
                         (cx + math.sin(a) * r * 0.9, cy - math.cos(a) * r * 0.9)], "ink", 4, dur=0.1))
    out += [path([(cx, cy), (cx + hh[0] * r, cy + hh[1] * r)], "ink", 8), path([(cx, cy), (cx + mh[0] * r, cy + mh[1] * r)], "ink", 5)]
    return out


def moneybag(cx, cy, s=1.0, lab=None):
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    out = [path(P([(-40, -120), (-60, -90), (-110, -20), (-120, 50), (-90, 100), (90, 100), (120, 50), (110, -20),
                   (60, -90), (40, -120)]), "ink", max(5, 8 * s)),
           path(P([(-55, -95), (55, -95)]), "ink", max(5, 8 * s)),
           text("$", cx, cy + 15 * s, int(110 * s))]
    if lab:
        out.append(label(lab, cx, cy + 150 * s))
    return out


def ell(cx, cy, rx, ry, a0=0, a1=360, n=28):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def dog(cx, cy, s=1.0, col="ink"):
    """gentle sitting cocker spaniel, side view facing right; (cx, cy) = ground under it."""
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]
    w = max(4, 6 * s)
    return [path(P(ell(-8, -48, 50, 46, 140, 400)), col, w, dur=0.5),          # round sitting body
            path(P([(-58, -6), (40, -6)]), col, w, dur=0.2),                     # ground line under it
            path(P([(26, -60), (30, -6), (44, -6)]), col, w, dur=0.2),           # front leg + paw
            path(P([(12, -50), (14, -6)]), col, w, dur=0.2),
            path(P(ell(34, -116, 28, 24)), col, w, dur=0.4),                     # head
            path(P(ell(62, -106, 16, 11, -100, 120)), col, w, dur=0.2),          # muzzle
            circ(cx + 76 * s, cy - 108 * s, 4 * s, width=8 * s),                 # nose
            circ(cx + 44 * s, cy - 122 * s, 3 * s, width=6 * s),                 # eye
            path(P(ell(18, -96, 13, 32)), col, w, dur=0.3),                      # long floppy ear
            path(P([(-56, -40), (-74, -58), (-80, -48)]), col, w, dur=0.2)]      # little tail


def fish(cx, cy, s=1.0, flip=False, col="ink"):
    f = -1 if flip else 1
    P = lambda l: [(cx + f * x * s, cy + y * s) for x, y in l]
    return [path(P([(-40, 0), (-10, -18), (25, -12), (40, 0), (25, 12), (-10, 18), (-40, 0), (-58, -14), (-58, 14),
                    (-40, 0)]), col, max(3, 5 * s), dur=0.4),
            circ(cx + f * 22 * s, cy - 3 * s, 2.5 * s, width=5 * s)]


def tower_icon(cx, base, h=200, w=24):
    return path([(cx - w / 2, base), (cx - w / 2 + 3, base - h), (cx + w / 2 - 3, base - h), (cx + w / 2, base)], "ink", 8)


def textbook(cx, cy, w=200, h=150, swing_icon=True):
    out = [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=7), path([(cx, cy - h / 2), (cx, cy + h / 2)], "ink", 6)]
    if swing_icon:
        out += [path([(cx + w * 0.12, cy - h * 0.3), (cx + w * 0.38, cy - h * 0.3)], "ink", 4),
                path([(cx + w * 0.25, cy - h * 0.3), (cx + w * 0.32, cy + h * 0.15)], "ink", 4),
                path([(cx + w * 0.27, cy + h * 0.15), (cx + w * 0.38, cy + h * 0.15)], "ink", 5)]
        out += [path([(cx - w * 0.4, cy - h * 0.2 + i * 22), (cx - w * 0.1, cy - h * 0.2 + i * 22)], "muted", 4) for i in range(4)]
    return out


def paper(cx, cy, w=240, h=300, lines=5, title=None, size=30, **kw):
    out = [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=6, **kw)]
    y0 = cy - h / 2 + (90 if title else 50)
    if title:
        out.append(text(title, cx, cy - h / 2 + 46, size))
    out += [path([(cx - w / 2 + 30, y0 + i * 34), (cx + w / 2 - 30 - (40 if i == lines - 1 else 0), y0 + i * 34)], "muted", 4,
                 dur=0.2) for i in range(lines)]
    return out


def thought(cx, cy, w, h, tail_to):
    out = [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=5)]
    tx, ty = tail_to
    for i, r in enumerate((14, 10, 7)):
        f = (i + 1) / 4
        out.append(circ(cx + (tx - cx) * f, cy + h / 2 + (ty - cy - h / 2) * f, r, width=5))
    return out


def bubble(cx, cy, w, h, tail_to, lab=None, size=40):
    out = [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, lab, size=size, width=5)]
    tx, ty = tail_to
    out.append(path([(cx - 20, cy + h / 2), (tx, ty), (cx + 20, cy + h / 2)], "ink", 5))
    return out


def stamp(cx, cy, word, w=None, size=56, color="ink"):
    l, t, r, b = text_bbox(word, cx, cy, size)
    w = w or (r - l + 60)
    return [box(cx - w / 2, cy - (b - t) / 2 - 22, cx + w / 2, cy + (b - t) / 2 + 22, word, size=size, width=8, color=color)]


def magnifier(cx, cy, r=60):
    return [circ(cx, cy, r, width=8), path([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.6, cy + r * 1.6)], "ink", 14)]


def fan(cx, cy, r=90):
    out = [circ(cx, cy, r, width=8), circ(cx, cy, 12, width=12)]
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        b = a + 0.6
        out.append(path([(cx, cy), (cx + math.cos(a) * r * 0.85, cy + math.sin(a) * r * 0.85),
                         (cx + math.cos(b) * r * 0.6, cy + math.sin(b) * r * 0.6), (cx, cy)], "ink", 6))
    return out


def tunnel(x0, x1, top, bot, fan_=True):
    out = [path([(x0, top), (x1, top)], "ink", 9, dur=0.6), path([(x0, bot), (x1, bot)], "ink", 9, dur=0.6)]
    if fan_:
        out += fan(x0 + 110, (top + bot) / 2, (bot - top) * 0.36)
    return out


def bucket(cx, top, w=300, h=340):
    """open bucket outline; returns (els, inner bounds)."""
    bw = w * 0.8
    els = [path([(cx - w / 2, top), (cx - bw / 2, top + h), (cx + bw / 2, top + h), (cx + w / 2, top)], "ink", 9, dur=0.6),
           path(arc((cx - w / 2, top), (cx + w / 2, top), 70), "muted", 5, dur=0.5)]
    return els


def bucket_level(cx, top, w, h, f, color="accent", dur=0.6, **kw):
    """orange fill to fraction f of the bucket (drawn as a stack of horizontal strokes)."""
    bw = w * 0.8
    out = []
    y_bot = top + h - 8
    y_top = top + h - (h - 16) * f
    n = max(1, int((y_bot - y_top) / 16))
    for i in range(n + 1):
        y = y_bot - (y_bot - y_top) * i / max(1, n)
        u = (top + h - y) / h
        half = bw / 2 + (w - bw) / 2 * u - 16
        out.append(path([(cx - half, y), (cx + half, y)], color, 16, dur=dur, **kw))
    return out


def tap(x, y, flow=1.0, color="accent", length=None):
    """tap above a bucket: spout ends at (x, y); a stream of `length` px falls below."""
    out = [path([(x - 160, y - 60), (x - 20, y - 60), (x, y - 40), (x, y)], "ink", 14, dur=0.4),
           path([(x - 90, y - 60), (x - 90, y - 100)], "ink", 8, dur=0.2),
           path([(x - 125, y - 100), (x - 55, y - 100)], "ink", 10, dur=0.2)]
    if length:
        out.append(path([(x, y + 6), (x, y + length)], color, 8 + 10 * flow, dur=0.6))
    return out


def podium(cx, base, w=160):
    out = []
    for i, (dx, h, n) in enumerate(((0, 180, "1"), (-w, 130, "2"), (w, 90, "3"))):
        out.append(box(cx + dx - w / 2, base - h, cx + dx + w / 2, base, n, size=48, width=7))
    return out


def bridge_icon(cx, cy, w=200, h=80, slim=False):
    """tiny suspension-bridge sketch for cards and thought bubbles."""
    t0, t1 = cx - w * 0.3, cx + w * 0.3
    out = [path([(cx - w / 2, cy), (cx + w / 2, cy)], "ink", 4 if slim else 7, dur=0.3),
           path([(t0, cy + h * 0.3), (t0, cy - h * 0.7)], "ink", 6, dur=0.2),
           path([(t1, cy + h * 0.3), (t1, cy - h * 0.7)], "ink", 6, dur=0.2),
           path(sag((t0, cy - h * 0.7), (t1, cy - h * 0.7), h * 0.55), "ink", 4, dur=0.3),
           path(sag((cx - w / 2, cy - 4), (t0, cy - h * 0.7), -h * 0.1, 6), "ink", 4, dur=0.2),
           path(sag((t1, cy - h * 0.7), (cx + w / 2, cy - 4), -h * 0.1, 6), "ink", 4, dur=0.2)]
    return out


def card(cx, cy, w=300, h=200, **kw):
    return box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=7, **kw)
