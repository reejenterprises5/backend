"""Episode 3 drawing helpers: shots, props, the shelter cutaway, split screens, outdoors.

Every paragraph is a list of shots. `s.shot(t)` ends what is on screen and starts a new picture;
`s.add(...)` puts things in it. Times are seconds of speech; `s.w("phrase")` = when it is said.
"""
import json
import math
import re
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
SCRIPT = json.load(open(EP / "script.json"))["paragraphs"]
TIMING = {x["id"]: x for x in json.load(open(EP / "work/timing.json"))["segments"]}
TXT = {p["id"]: p["tts_text"] for p in SCRIPT}
WT = EP / "work/word-times.json"
WORDS = json.load(open(WT)) if WT.exists() else {}

# ---- palette
INK, TEAL, HEAT, COOL = "#EDEAE0", "#1FA6A0", "#FF7A1A", "#C9805A"
SUIT, MYCOAT = "#5A6C96", "#75688C"
LAMP, WOOD, DARKWOOD = "#FFDC8C", "#6B4A34", "#2B1D14"
GAS, ICE, ICE2 = "#A4CF3A", "#A9D3F2", "#7FB2DE"
NIGHT = ["#03050D", "#0C1631", "#1D3160"]
DAY = ["#2B5C94", "#5B8FC2"]
SNOW = ["#6F8CBD", "#334A7C", "#1E2C50", "#141D38"]
LIT, DIM, COLD = ["#5A3E28", "#8A6440"], ["#30241D", "#4C392B"], ["#242838", "#3C3C4A"]
SLATE, SLATECOLD = ["#2C3342", "#4C5365"], ["#161C2C", "#2B3449"]
PAPER, PENCIL = "#EDE3C8", "#3A2A20"
LEAF = "#5FB85A"
SCENERY = {"polygon", "glow", "stars", "circle", "path", "box", "flow", "water", "steam", "snow", "stickman"}

SCENES = {}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def flat(x):
    if isinstance(x, dict):
        x = [x]
    for e in x:
        if isinstance(e, (list, tuple)):
            yield from flat(e)
        elif e:
            yield e


class S:
    def __init__(self, pid, fade_in=0, fade_out=0, camera=None):
        seg = TIMING[pid]
        self.pid, self.speech = pid, seg["speech"]
        self.off = seg["speech_start"] - seg["start"]
        self.end = seg["duration"] - self.off
        self.words = [norm(w) for w in TXT[pid].split()]
        self.times = WORDS.get(pid) or [self.speech * i / len(self.words) for i in range(len(self.words))]
        self.els, self.t0 = [], -self.off
        self.scene = {"background": "#070C1C", "elements": self.els}
        if fade_in:
            self.scene["fade_in"] = fade_in
        if fade_out:
            self.scene["fade_out"] = fade_out
        if camera:
            a, b, *rest = camera
            self.scene["camera"] = {"from": a, "to": b, **(rest[0] if rest else {})}
        SCENES[pid] = self

    def w(self, phrase, d=0.0, occ=1):
        ph = [norm(x) for x in phrase.split()]
        for i in range(len(self.words)):
            got = self.words[i:i + len(ph)]
            if len(got) == len(ph) and got[:-1] == ph[:-1] and got[-1].startswith(ph[-1]):
                occ -= 1
                if occ == 0:
                    return round(max(0.0, self.times[i] + d), 2)
        raise ValueError(f"{self.pid}: {phrase!r} not found")

    def shot(self, t, *els):
        """Cut to a new picture at t. Things added with hud=True or keep=True stay."""
        for e in self.els:
            if not e.pop("keep", None) and not e.get("hud") and e.get("until", 1e9) > t:
                e["until"] = t
        self.els[:] = [e for e in self.els if e.get("until", 1e9) > e["at"]]
        self.t0 = t
        return self.add(*els)

    def add(self, *els, at=None, until=None, dur=None):
        t = self.t0 if at is None else at
        for e in flat(els):
            e = dict(e)
            e.setdefault("at", t)
            e["at"] = round(e["at"], 2)
            if until is not None:
                e.setdefault("until", round(until, 2))
            if dur is not None:
                e.setdefault("dur", dur)
            elif e["at"] <= self.t0:
                e.setdefault("dur", 0.01 if e["type"] in SCENERY else 0.5)
            self.els.append(e)
        return self

    def day(self, *steps):
        """Day counter, always in the same place: day("DAY 1") or day(("DAY 196", 0), ("DAY 207", 5.2))."""
        steps = [(d, -self.off) if isinstance(d, str) else d for d in steps]
        for i, (txt, t) in enumerate(steps):
            e = {"type": "text", "text": txt, "x": 235, "y": 110, "size": 76, "hud": True, "at": round(t, 2),
                 "dur": 0.4 if i == 0 else 0.01}
            if i + 1 < len(steps):
                e["until"] = round(steps[i + 1][1], 2)
            self.els.append(e)
        return self


def write():
    # hud last, so the counter sits on top of every shot
    out = {}
    for pid in sorted(SCENES):
        sc = SCENES[pid].scene
        off = SCENES[pid].off
        # Snap instant swaps to just before a video frame. An element with dur 0.01 is still invisible at the
        # exact moment it starts, so without this a swap landing on a frame flickers.
        snap = lambda v: round((math.ceil((v + off) * 30 - 1e-6) / 30) - 0.015 - off, 4)
        for e in sc["elements"]:
            e.pop("keep", None)
            e["at"] = snap(e["at"])
            if "until" in e:
                e["until"] = snap(e["until"])
        sc["elements"] = [e for e in sc["elements"] if not e.get("hud")] + [e for e in sc["elements"] if e.get("hud")]
        out[pid] = sc
    json.dump(out, open(EP / "scenes.json", "w"), indent=1, ensure_ascii=False)
    return out


# ================= primitives
def r1(v):
    return round(float(v), 1)


def poly(p, fill, **kw):
    return {"type": "polygon", "points": [[r1(x), r1(y)] for x, y in p], "fill": fill, **kw}


def rect(x0, y0, x1, y1, fill, **kw):
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, **kw)


def full(fill, **kw):
    return rect(-10, -10, 1930, 1090, fill, **kw)


def line(p, color=INK, width=6, **kw):
    return {"type": "path", "points": [[r1(x), r1(y)] for x, y in p], "color": color, "width": width, **kw}


def ell_pts(cx, cy, rx, ry, a0=0, a1=360, n=36):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ell(cx, cy, rx, ry, fill, **kw):
    return poly(ell_pts(cx, cy, rx, ry), fill, **kw)


def arc(cx, cy, r, a0, a1, color=INK, width=6, ry=None, **kw):
    return line(ell_pts(cx, cy, r, ry or r, a0, a1, 20), color, width, **kw)


def text(t, x, y, size=56, color=INK, **kw):
    return {"type": "text", "text": t, "x": x, "y": y, "size": size, "color": color, **kw}


def label(t, x, y, to=None, size=44, color=INK, **kw):
    return {"type": "label", "text": t, "x": x, "y": y, "size": size, "color": color, **({"to": list(to)} if to else {}), **kw}


def glow(x, y, r, color=LAMP, strength=0.5, **kw):
    return {"type": "glow", "x": x, "y": y, "r": r, "color": color, "strength": strength, **kw}


def glowline(p, color=HEAT, width=26, spread=20, strength=0.45, **kw):
    return {"type": "glow", "points": [list(q) for q in p], "color": color, "width": width, "spread": spread, "strength": strength, **kw}


def flow(p, color=HEAT, width=17, end=None, speed=130, **kw):
    e = {"type": "flow", "points": [[r1(x), r1(y)] for x, y in p], "color": color, "width": width, "speed": speed, "round": 24, **kw}
    if end:
        e["color_end"] = end
    return e


def dashed(p, color=INK, back="#0C1326", width=8, **kw):
    """Dashed line (a flow whose pipe has the colour behind it)."""
    return flow(p, back, width, speed=1, dash_color=color, dash=18, gap=18, allow_overlap=True, **{"round": 0, **kw})


def steam(x, y, w=60, h=160, size=30, puffs=10, strength=0.3, speed=45, **kw):
    return {"type": "steam", "x": x, "y": y, "w": w, "h": h, "size": size, "puffs": puffs, "strength": strength, "speed": speed, **kw}


def stars(x0=0, y0=0, x1=1920, y1=600, count=120, seed=5, size=0.8, **kw):
    return {"type": "stars", "xy": [x0, y0, x1, y1], "count": count, "seed": seed, "size": size, **kw}


def snow(x0=0, y0=0, x1=1920, y1=830, count=110, floor=None, **kw):
    e = {"type": "snow", "xy": [x0, y0, x1, y1], "count": count, "size": 4.5, "speed": 75, "seed": 9, **kw}
    if floor:
        e["floor"] = [list(q) for q in floor]
    return e


def dot(x, y, r=8, fill=HEAT, **kw):
    return {"type": "circle", "x": r1(x), "y": r1(y), "r": r, "width": 0, "fill": fill, "allow_overlap": True, "allow_edge": True, **kw}


def ring(x, y, r, color=INK, width=6, **kw):
    return line(ell_pts(x, y, r, r, -90, 270, 40), color, width, **kw)


def you(x, y, h=400, pose="stand", mood="none", **kw):
    return {"type": "stickman", "x": x, "y": y, "h": h, "pose": pose, "mood": mood, "head": 1.3, "color": INK, **kw}


def noor(x, y, h=400, pose="stand", mood="none", **kw):
    return you(x, y, h, pose, mood, scarf=TEAL, **kw)


def polar(**kw):
    """Noor's walk: suit, hood, mask, snowshoes, sledge."""
    return {"coat": SUIT, "hood": True, "mask": True, "snowshoes": True, "sledge": True, **kw}


def cross(x, y, r=60, color="#E8E4DA", width=12, **kw):
    return [line([(x - r, y - r), (x + r, y + r)], color, width, **kw), line([(x + r, y - r), (x - r, y + r)], color, width, **kw)]


def xf(els, k=1.0, dx=0, dy=0):
    """Scale and shift a finished group."""
    out = []
    for e in flat(els):
        e = json.loads(json.dumps(e))
        for key in ("x", "y"):
            if key in e:
                e[key] = r1(e[key] * k + (dx if key == "x" else dy))
        for key in ("points", "floor"):
            if key in e:
                e[key] = [[r1(x * k + dx), r1(y * k + dy)] for x, y in e[key]]
        for key in ("from", "to"):
            if key in e:
                e[key] = [r1(e[key][0] * k + dx), r1(e[key][1] * k + dy)]
        if "xy" in e:
            a, b, c, d = e["xy"]
            e["xy"] = [r1(a * k + dx), r1(b * k + dy), r1(c * k + dx), r1(d * k + dy)]
        for key in ("width", "h", "w", "r", "size", "spread", "round", "wave"):
            if key in e:
                e[key] = round(e[key] * k, 2)
        if e["type"] in ("text", "label"):
            e["size"] = int(e.get("size", 44))
        for m in (e.get("move") if isinstance(e.get("move"), list) else [e["move"]] if e.get("move") else []):
            if "by" in m:
                m["by"] = [r1(v * k) for v in m["by"]]
            if "to" in m:
                m["to"] = [r1(m["to"][0] * k + dx), r1(m["to"][1] * k + dy)]
        out.append(e)
    return out


def mv(els, by, start, end, ease=True):
    return [{**e, "move": {"by": list(by), "start": start, "end": end, "ease": ease}} for e in flat(els)]


# ================= props (x, y = middle of the bottom unless noted)
def radio(x, y, k=1.0, on=True):
    w, h = 230 * k, 130 * k
    x0, y0 = x - w / 2, y - h
    return [line([(x0 + 26 * k, y0), (x0 + 6 * k, y0 - 95 * k)], "#B9BFCC", 5 * k),
            rect(x0, y0, x0 + w, y, "#8A7F78", color="#1E1A1C", width=6 * k),
            dot(x0 + 62 * k, y0 + 66 * k, 44 * k, "#3A3336"),
            [line([(x0 + 30 * k, y0 + q * k), (x0 + 94 * k, y0 + q * k)], "#8A7F78", 5 * k) for q in (50, 66, 82)],
            rect(x0 + 124 * k, y0 + 24 * k, x0 + 208 * k, y0 + 58 * k, LAMP if on else "#4A4448"),
            line([(x0 + (172 if on else 140) * k, y0 + 26 * k), (x0 + (172 if on else 140) * k, y0 + 56 * k)], "#3A3336", 4 * k),
            dot(x0 + 145 * k, y0 + 94 * k, 15 * k, "#3A3336"), dot(x0 + 188 * k, y0 + 94 * k, 15 * k, "#3A3336")]


def waves(x, y, side=1, k=1.0, color=INK, n=3):
    """Sound arcs leaving a point to the right (side 1) or left (-1)."""
    a = (-38, 38) if side > 0 else (142, 218)
    return [arc(x, y, (28 + 24 * i) * k, *a, color, 6 * k) for i in range(n)]


def pulse(s, t0, t1, make, on=0.5, off=0.35):
    """Blink a group between t0 and t1."""
    t = t0
    while t < t1 - 0.1:
        s.add(make, at=t, until=min(t + on, t1), dur=0.15)
        t += on + off


def table(x0, x1, y, floor=850, w=14):
    return [line([(x0 + 24, y), (x0 + 24, floor)], DARKWOOD, w), line([(x1 - 24, y), (x1 - 24, floor)], DARKWOOD, w),
            rect(x0, y, x1, y + w + 4, DARKWOOD)]


def thermometer(x, y, h=300, level=0.4, color="#7FC4F5", k=1.0):
    """x, y = centre of the bulb."""
    w = 24 * k
    return [line([(x, y), (x, y - h)], INK, w + 14 * k), dot(x, y, 34 * k, INK), line([(x, y), (x, y - h)], "#232A3C", w),
            dot(x, y, 25 * k, color), line([(x, y), (x, y - h * level)], color, w * 0.6),
            [line([(x + 28 * k, y - h * q), (x + 44 * k, y - h * q)], INK, 4 * k) for q in (0.3, 0.45, 0.6, 0.75, 0.9)]]


def sack(x, y, k=1.0, name=None, fill="#B59A6E", size=34):
    p = [(-62, 0), (-74, -50), (-58, -112), (-22, -128), (-34, -152), (34, -152), (22, -128), (58, -112), (74, -50), (62, 0)]
    out = [poly([(x + a * k, y + b * k) for a, b in p], fill, color="#4A3A26", width=5 * k, round=16 * k),
           line([(x - 24 * k, y - 128 * k), (x + 24 * k, y - 128 * k)], "#4A3A26", 7 * k)]
    if name:
        out.append(text(name, x, y - 58 * k, size, "#2B1D14"))
    return out


def book(x, y, k=1.0, lines=True):
    """Open log book lying on a table, seen slightly from above."""
    L = [(0, -8), (-110, -20), (-122, 14), (0, 26)]
    out = [poly([(x + a * k, y + b * k) for a, b in L], PAPER, color="#5B4636", width=4 * k),
           poly([(x - a * k, y + b * k) for a, b in L], "#E0D4B4", color="#5B4636", width=4 * k)]
    if lines:
        out += [line([(x - 100 * k, y + (-8 + 9 * i) * k), (x - 14 * k, y + (0 + 9 * i) * k)], "#8C7A62", 3 * k) for i in range(3)]
    return out


def pencil(x, y, ang=-50, L=120, k=1.0):
    """Tip at (x, y), body going away at `ang` degrees."""
    a = math.radians(ang)
    u = lambda d: (x + math.cos(a) * d * k, y + math.sin(a) * d * k)
    return [line([u(16), u(L)], "#E3C04A", 14 * k), line([u(3), u(16)], "#E8D3B0", 9 * k), line([u(0), u(5)], "#2B2320", 5 * k),
            line([u(L - 8), u(L)], "#C98A8A", 14 * k)]


BOARD_W, BOARD_B = "#D9CDB0", "#5D4A3E"


def board_top(x, y, a=52):
    """Chessboard from above, x, y = top left, a = one square."""
    return [rect(x - 12, y - 12, x + 8 * a + 12, y + 8 * a + 12, DARKWOOD), rect(x, y, x + 8 * a, y + 8 * a, BOARD_W),
            [rect(x + c * a, y + r * a, x + c * a + a, y + r * a + a, BOARD_B) for r in range(8) for c in range(8) if (r + c) % 2]]


def piece_top(x, y, a, c, r, white=True, crown=False, **kw):
    px, py = x + (c + 0.5) * a, y + (r + 0.5) * a
    out = [{**dot(px, py, a * 0.34, "#F6F2E6" if white else "#191316"), "width": 3, "color": "#191316" if white else "#CFC6B4", **kw}]
    if crown:
        out.append(dot(px, py, a * 0.12, "#191316" if white else "#F6F2E6", **kw))
    return out


def board_side(x, y, w=170, k=1.0):
    """Chessboard on a table seen from the front, with a few pieces."""
    out = [poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 16, y - 16 * k), (x - w / 2 + 16, y - 16 * k)], BOARD_W, color=DARKWOOD, width=3)]
    n = 8
    for i in range(0, n, 2):
        a, b = x - w / 2 + 6 + i * (w - 12) / n, x - w / 2 + 6 + (i + 1) * (w - 12) / n
        out.append(rect(a, y - 9 * k, b, y - 2, BOARD_B))
    for q, h, white in ((-0.36, 30, 1), (-0.24, 22, 1), (-0.08, 40, 1), (0.10, 22, 0), (0.24, 44, 0), (0.36, 26, 0)):
        c = "#F6F2E6" if white else "#191316"
        px = x + q * w
        out += [poly([(px - 9 * k, y - 10 * k), (px + 9 * k, y - 10 * k), (px + 4 * k, y - (8 + h) * k), (px - 4 * k, y - (8 + h) * k)], c),
                dot(px, y - (10 + h) * k, 7 * k, c)]
    return out


def lamp(x, y, top=0, k=1.0, on=True, r=300, strength=0.5):
    out = [line([(x, top), (x, y - 34 * k)], DARKWOOD, 6 * k)]
    if on:
        out.append(glow(x, y + 20 * k, r, "#FFD080", strength))
    return out + [poly([(x - 40 * k, y), (x - 20 * k, y - 38 * k), (x + 20 * k, y - 38 * k), (x + 40 * k, y)], DARKWOOD),
                  dot(x, y + 8 * k, 17 * k, "#FFF0C0" if on else "#55504A")]


def window(x0, y0, x1, y1, seed=3, frost=False, lit=None):
    out = [rect(x0, y0, x1, y1, lit or "#070C1C")]
    if not lit:
        out.append(stars(x0 + 10, y0 + 10, x1 - 10, y1 - 10, 16, seed, 0.8))
    out += [rect(x0, y0, x1, y1, None, color=DARKWOOD, width=14), line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], DARKWOOD, 9),
            line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], DARKWOOD, 9)]
    return out


def cup(x, y, k=1.0, fill="#EDEAE0"):
    return [poly([(x - 20 * k, y - 38 * k), (x + 20 * k, y - 38 * k), (x + 15 * k, y), (x - 15 * k, y)], fill),
            arc(x + 21 * k, y - 21 * k, 10 * k, -80, 80, fill, 5 * k)]


def pot(x, y, k=1.0, fill=ICE2, level=0.8):
    """Open pot with its content showing. x, y = middle of the bottom."""
    w, h = 74 * k, 84 * k
    return [rect(x - w, y - h, x + w, y, "#39404F"), rect(x - w + 9 * k, y - 9 * k - (h - 9 * k) * level, x + w - 9 * k, y - 9 * k, fill),
            line([(x - w, y - h), (x - w, y), (x + w, y), (x + w, y - h)], "#A6AEBD", 8 * k),
            line([(x - w - 18 * k, y - h * 0.75), (x - w, y - h * 0.75)], "#A6AEBD", 8 * k),
            line([(x + w, y - h * 0.75), (x + w + 18 * k, y - h * 0.75)], "#A6AEBD", 8 * k)]


def bowl(x, y, k=1.0, level=0.75, fill="#C9A06A"):
    """Glass bowl, so the level can be read. x, y = middle of the bottom."""
    R, H = 120 * k, 110 * k
    w = lambda v: R * math.sqrt(max(0, 1 - (1 - v) ** 2))
    vs = [i / 14 * level for i in range(15)]
    food = [(x - w(v), y - H * v) for v in reversed(vs)] + [(x + w(v), y - H * v) for v in vs]
    rim = [(x - w(v), y - H * v) for v in [1 - i / 14 for i in range(15)]] + [(x + w(i / 14), y - H * i / 14) for i in range(15)]
    return [poly(food, fill), line(rim, INK, 9 * k), line([(x - 34 * k, y + 6 * k), (x + 34 * k, y + 6 * k)], INK, 11 * k)]


def leaf(x, y, k=1.0, ang=0):
    """Lettuce leaf, stalk at (x, y), pointing up (ang tilts it)."""
    p = [(0, 0), (-16, -24), (-34, -44), (-26, -66), (-36, -88), (-14, -104), (0, -116), (16, -104), (36, -90), (26, -66), (34, -44), (16, -24)]
    a = math.radians(ang)
    q = [(x + (u * math.cos(a) - v * math.sin(a)) * k, y + (u * math.sin(a) + v * math.cos(a)) * k) for u, v in p + [(0, -92)]]
    return [poly(q[:-1], LEAF, color="#2F6B3A", width=3 * k, round=10 * k), line([q[0], q[-1]], "#C6E6A8", 5 * k)]


def bunk(x0, x1, y=656, floor=736, blanket="#6F86AD"):
    return [rect(x0, y + 20, x1, y + 40, DARKWOOD), rect(x0 + 4, y, x1, y + 22, blanket),
            line([(x0 + 14, y + 34), (x0 + 14, floor)], DARKWOOD, 10), line([(x1 - 10, y + 34), (x1 - 10, floor)], DARKWOOD, 10)]


def gaswave(x, y, h=150, amp=14, color=GAS, width=8, n=2.0):
    return line([(x + amp * math.sin(i / 24 * n * 2 * math.pi), y - h * i / 24) for i in range(25)], color, width)


def hwave(x0, x1, y, amp=12, color=GAS, width=8, n=2.0):
    return line([(x0 + (x1 - x0) * i / 30, y + amp * math.sin(i / 30 * n * 2 * math.pi)) for i in range(31)], color, width)


def airlines(x0, x1, ys, color=HEAT, width=9, amp=9, wave=150, speed=110, end=None, tip=None):
    """Moving air: level, evenly spaced waves, all in step so they never cross. Dashes and tips run x0 -> x1.
    tip = when the arrow tips show, if later than the lines."""
    d, n = 1 if x1 > x0 else -1, max(2, int(abs(x1 - x0) / 12))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    out = []
    for y in ys:
        out.append({**flow([(x, y + amp * math.sin((x - x0) / wave * 2 * math.pi)) for x in xs], color, width, end, speed, dash=30, gap=60), "round": 0})
        ye = y + amp * math.sin((x1 - x0) / wave * 2 * math.pi)
        out.append(poly([(x1 - d * 4, ye - 15), (x1 + d * 26, ye), (x1 - d * 4, ye + 15)], end or color, **({"at": tip, "dur": 0.2} if tip else {})))
    return out


def bubble(x, y, w, h, tail=None):
    """Thought bubble outline with two trailing dots."""
    out = [ell(x, y, w / 2, h / 2, "#1A2036", color=INK, width=6)]
    if tail:
        out += [dot(x + (tail[0] - x) * q, y + (tail[1] - y) * q, r, INK) for q, r in ((0.72, 13), (0.88, 8))]
    return out


def qmark(x, y, size=110, color=INK, **kw):
    return text("?", x, y, size, color, **kw)


def snowflake(x, y, r=30, color=INK, width=5):
    return [line([(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], color, width)
            for a in (0, math.pi / 3, 2 * math.pi / 3)]


# ================= notebook page, close up
ROWS = {"30": ("-31", "51"), "99": ("-43", "38"), "170": (None, "29"), "214": (None, "54"), "365": ("-70", "54")}


def page(x0=560, y0=70, x1=1360, y1=850, heads=("day", "air", "drain")):
    """Log book page: paper, ruled lines and column heads. Returns (elements, column x, row y function)."""
    n = len(heads)
    cols = [x0 + (x1 - x0) * (i + 0.5) / n for i in range(n)]
    row = lambda i: y0 + 190 + i * 116
    els = [rect(x0 + 16, y0 + 16, x1 + 16, y1 + 16, "#0B0E1B"), rect(x0, y0, x1, y1, [PAPER, "#DCCFAC"]),
           [line([(x0 + 40, row(i) + 54), (x1 - 40, row(i) + 54)], "#C2B28C", 3) for i in range(int((y1 - y0 - 190) / 116))],
           [line([(x0 + (x1 - x0) * i / n, y0 + 40), (x0 + (x1 - x0) * i / n, y1 - 40)], "#C2B28C", 3) for i in range(1, n)],
           line([(x0 + 40, y0 + 124), (x1 - 40, y0 + 124)], PENCIL, 5),
           [text(h, c, y0 + 80, 58, "#6B543F") for h, c in zip(heads, cols)]]
    return els, cols, row


def desk():
    return [full(["#3B2A1F", "#2A1D16", "#17100D"]), glow(960, 300, 900, "#FFD080", 0.18)]


# ================= the shelter cutaway (one room, always the same layout)
# pool 520-640 | door 665-745 | table 765-885 | bunk 2 905-1135 | bunk 1 1165-1400 | drain goes right
FLOOR = 740
LOOPS3 = [(690, 770), (835, 905), (1240, 1330)]
LOOPNOOR = (980, 1070)
LOOPS4 = [LOOPS3[0], LOOPS3[1], LOOPNOOR, LOOPS3[2]]
LOOP1 = [(1095, 1205)]
MATT = "#5F6E92"


def snow_line(surf=0):
    """Snow surface; surf = how much lower than full depth (0 = buried)."""
    L = [(-300, 345), (180, 372), (380, 352), (560, 384), (760, 392), (1160, 392), (1330, 372), (1470, 392)]
    if surf:
        return [(x, y + surf) for x, y in L] + [(1560, 392 + surf + 40), (1640, 790), (1730, 868), (2200, 872)]
    return L + [(1575, 500), (1625, 690), (1665, 830), (1730, 868), (2200, 872)]


GROUND = [(0, 770), (230, 762), (500, 772), (1440, 772), (1640, 850), (1760, 905), (1920, 910), (1920, 1090), (0, 1090)]


def terrain(surf=0, dim=False):
    L = snow_line(surf)
    fill = ["#43587F", "#26365C", "#18223F", "#10172C"] if dim else SNOW
    return [full(NIGHT), stars(0, 190, 1920, 840, 120, 5), stars(470, 0, 1920, 190, 36, 8),
            poly(L + [(2200, 1400), (-300, 1400)], fill, round=90), line(L, "#7F93B8" if dim else "#B9CCEB", 7, round=90),
            poly(GROUND, ["#1B2036", "#0B0E1B"])]


def shell(wall=LIT, win=True, roofsnow=False):
    out = [poly([(850, 480), (850, 285), (960, 212), (1070, 285), (1070, 480)], "#4A3426"),
           poly([(820, 292), (960, 196), (1100, 292), (1092, 306), (960, 222), (828, 306)], "#D5E1F5"),
           rect(486, 452, 1434, 868, "#33241B"), rect(506, 474, 1414, FLOOR, wall), rect(506, 756, 1414, 862, "#17131A")]
    if roofsnow:
        out.append(line([(480, 446), (845, 446)], "#D5E1F5", 16))
        out.append(line([(1075, 446), (1440, 446)], "#D5E1F5", 16))
    if win:
        out += [{"type": "glow", "xy": [905, 295, 1015, 375], "spread": 48, "color": "#FFC96B", "strength": 0.75}]
    return out + [rect(912, 300, 1008, 372, LAMP if win else "#0B1226", color=DARKWOOD, width=8), line([(960, 302), (960, 370)], DARKWOOD, 5)]


def mattresses():
    out = [rect(508, 478 + i * 65, 528, 538 + i * 65, MATT, color="#3F4B69", width=3) for i in range(4)]
    out += [rect(1392, 478 + i * 44, 1412, 518 + i * 44, MATT, color="#3F4B69", width=3) for i in range(4)]
    return out + [rect(540 + i * 85, 476, 618 + i * 85, 490, MATT, color="#3F4B69", width=3) for i in range(10) if i != 3]


def door(x0=665, x1=745, y0=575, tape=False):
    return [rect(x0, y0, x1, FLOOR, "#4A3324", color=DARKWOOD, width=5), dot(x1 - 13, 662, 4, LAMP),
            tape and rect(x0, y0, x1, FLOOR, None, color="#C8C2B2", width=7)]


def roomlamp(on=True, x=825, strength=0.55):
    return xf(lamp(x, 552, 474, 0.75, on, 440, strength))


def furniture(bunk2=False, tbl=True, cup_=True, shelf=True):
    return [shelf and [line([(560, 575), (648, 575)], DARKWOOD, 9), rect(566, 540, 590, 570, "#7C8FA8"), rect(596, 532, 618, 570, "#A9A08C"),
                       rect(624, 540, 644, 570, "#7C8FA8")],
            tbl and [line([(770, 668), (884, 668)], DARKWOOD, 11), line([(782, 670), (782, 736)], DARKWOOD, 8), line([(872, 670), (872, 736)], DARKWOOD, 8)],
            tbl and cup_ and rect(842, 642, 862, 663, INK),
            bunk2 and bunk(905, 1135), bunk(1165, 1400)]


def scribble():
    """The line scratched above the bunks, too small to read from here."""
    return [line([(a, y), (b, y)], "#2B1D14", 4) for y, a, b in ((566, 1098, 1146), (566, 1156, 1206), (584, 1098, 1130), (584, 1140, 1200))]


def pool(color=HEAT, lid=False, level=1.0):
    y = 752 + (1 - level) * 90
    out = [rect(520, 742, 640, 862, "#201821"), rect(526, y, 634, 858, color), line([(526, y), (634, y)], "#FFC08A", 4),
           glow(580, 790, 210, HEAT, 0.35), line([(516, 740), (516, 862), (644, 862), (644, 740)], "#7D7168", 8)]
    if lid:
        out += [rect(508, 728, 652, 742, "#8A7F78", color="#1E1A1C", width=3)]
    return out


GASPIPE = [(545, 728), (545, 340)]


def gaspipe(gas=True):
    """Pipe from the pool lid up through the snow, with the gas inside it."""
    return [line(GASPIPE, "#56657F", 20), line(GASPIPE, "#20283A", 11), flow([(545, 728), (545, 336)], "#4F6B1E", 9, speed=70, dash_color=GAS, dash=20, gap=26),
            gas and steam(545, 340, 40, 130, 18, 7, 0.4, 40, color=GAS)]


def vents(open_=True, fan=False):
    out = [rect(1318, 340, 1342, 476, "#56657F"), rect(1323, 336, 1337, 478, "#161B2B"), rect(1310, 332, 1350, 342, "#8FA0BC"),
           rect(1412, 700, 1612, 724, "#56657F"), rect(1410, 705, 1616, 719, "#161B2B")]
    if fan:
        out += [rect(1300, 478, 1360, 512, "#39404F", color="#8FA0BC", width=3)]
    return out


FEED = [(300, 1100), (300, 838), (522, 838)]
PLATES = [(300, 902 + i * 44) for i in range(4)]


def plates(n=4):
    return [[rect(x - 34, y - 16, x - 9, y + 16, "#8FB4DC", color="#1E2636", width=3), rect(x + 9, y - 16, x + 34, y + 16, "#8FB4DC", color="#1E2636", width=3)]
            for x, y in PLATES[:n]] + [line([(262, 902), (240, 902), (240, 690), (486, 690)], "#D9D3A8", 4)] if n else []


def loop_points(loops, x0=640, x1=1434):
    p = [(x0, 838)]
    for a, b in loops:
        p += [(a, 838), (a, 784), (b, 784), (b, 838)]
    return p + [(x1, 838)]


def cut_pipes(loops=(), end=COOL, width=17, drain="old", heat=0.5, speed=130, feedw=17):
    """The orange line: in from below, through the pool, under the floor, out of the drain."""
    pts = loop_points(loops)
    tail = {"old": [(1712, 838), (1736, 874)], "short": [(1470, 838)]}[drain]
    out = [glowline(FEED[:2] + [(520, 838)], HEAT, 26, 20, heat), glowline(pts, HEAT, 26, 20, heat * 0.8), line([(1655, 838), (1700, 838)], "#56657F", 29)]
    if drain == "old":
        out += [glow(1760, 870, 150, HEAT, heat * 0.7), ell(1772, 884, 66, 14, end, color=blend(end, "#FFFFFF", 0.75), width=4)]
    return out + [flow(FEED, HEAT, feedw, speed=speed), flow(pts + tail, HEAT, width, end, speed)]


def blend(a, b, k):
    h = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x * k + y * (1 - k)) for x, y in zip(h(a), h(b)))


def cupboard(state="on"):
    """Mushroom cupboard next door, on the left: 'on', 'cold' or None."""
    out = [rect(326, 590, 486, 748, "#33241B"), rect(338, 602, 476, 736, ["#3E3026", "#5C4632"] if state == "on" else ["#152038", "#1E2F52"]),
           line([(344, 672), (470, 672)], DARKWOOD, 7)]
    return out


def mushrooms(frozen=False):
    cap, stem = ("#C9B9A6", "#EDE6D6") if not frozen else ("#8FB9DE", "#C7DFF3")
    out = []
    for x, y, k in ((362, 668, 0.8), (396, 668, 1.0), (438, 668, 0.85), (374, 732, 0.95), (424, 732, 0.8), (454, 732, 0.7)):
        out += [rect(x - 5 * k, y - 22 * k, x + 5 * k, y, stem), poly(ell_pts(x, y - 20 * k, 17 * k, 17 * k, 180, 360, 14), cap)]
    return out


BRANCH = [(400, 838), (400, 752), (458, 752), (458, 838)]


def branch():
    return [glowline(BRANCH, HEAT, 18, 14, 0.4), flow(BRANCH, HEAT, 11, speed=110)]


def outside_fx(surf=0, drainsteam=True, flakes=130, strength=0.3):
    L = [q for q in snow_line(surf)]
    i = next(i for i, q in enumerate(L) if q[0] == 760)
    fl = L[:i + 1] + [(819, L[i][1]), (820, 292), (960, 196), (1100, 292), (1101, L[i][1])] + L[i + 1:]
    if surf:
        fl = L[:3] + [(478, L[2][1]), (480, 440), (819, 440), (820, 292), (960, 196), (1100, 292), (1101, 440), (1440, 440), (1441, 392 + surf)] + L[-5:]
        fl = sorted(fl)
    return [drainsteam and steam(1765, 870, 100, 380, 46, 14, strength, 55), flakes and snow(count=flakes, floor=fl)]


def cutaway(people=(), loops=(), end=COOL, width=17, drain="old", wall=LIT, lampon=True, surf=0, bunk2=False, lid=False, vent=False, fan=False,
            matt=True, nplates=0, mush=None, text_=False, tape=False, heat=0.5, fx=True, flakes=130, table_=True, win=True, pool_=True, extra=(), speed=130, pipes=True):
    return [terrain(surf), mush and cupboard(mush), shell(wall, win, bool(surf)), matt and mattresses(), door(tape=tape), text_ and scribble(),
            roomlamp(lampon), furniture(bunk2, table_), pool_ and pool(lid=lid), vent and vents(fan=fan), mush and mushrooms(mush == "cold"),
            plates(nplates), pipes and cut_pipes(loops, end, width, drain, heat, speed), mush == "on" and branch(), lid and gaspipe(), extra, list(people),
            fx and outside_fx(surf, drain == "old", flakes)]


# cutaway people: h 205, floor 736, seats at 748
def c_you(x=700, pose="stand", mood="none", y=736, **kw):
    return you(x, y, 205, pose, mood, **kw)


def c_noor(x=1010, pose="stand", mood="none", y=736, **kw):
    return noor(x, y, 205, pose, mood, **kw)


# ---- wide version: the whole hillside, new covered drain
WK, WDX, WDY = 0.76, -60, 92


def wide(people=(), loops=LOOP1, wall=LIT, bunk2=True, drain=True, fx=True, lampon=True, flakes=110):
    """Cutaway pulled back: same room, with the steep bank and the ice at the bottom of the hill."""
    g = lambda els: xf(els, WK, WDX, WDY)
    top = [(x * WK + WDX, y * WK + WDY) for x, y in snow_line()[:8]]
    L = [(-300, 354), *top[1:], (1150, 440), (1330, 640), (1400, 706)]
    bank = [(1400, 712), (1452, 770), (1500, 900), (1530, 1010), (1700, 1030), (1930, 1034)]
    out = [full(NIGHT), stars(0, 0, 1920, 900, 150, 5), poly(L + bank + [(1930, 1200), (-300, 1200)], SNOW, round=60), line(L + bank, "#B9CCEB", 6, round=60),
           poly([(0, 676), (1020, 678), (1400, 742), (1440, 790), (1486, 910), (1516, 1024), (1930, 1050), (1930, 1090), (0, 1090)], ["#1B2036", "#0B0E1B"]),
           g([shell(wall), mattresses(), door(), scribble(), roomlamp(lampon), furniture(bunk2), pool(lid=True), vents(fan=True), plates(2)])]
    if drain:
        out.append(newdrain())
    out += [g([glowline(FEED[:2] + [(520, 838)], HEAT, 26, 20, 0.5), flow([(300, 1330)] + FEED[1:], HEAT, 17, speed=130), gaspipe()]), widepipe(loops), list(people)]
    if fx:
        out += [steam(1450, 740, 90, 360, 44, 13, 0.3, 55),
                snow(count=flakes, floor=L[:5] + [(561, 390), (562, 314), (670, 240), (776, 314), (777, 390)] + L[5:] + bank)]
    return out


def newdrain():
    """Boards, mattresses and snow over a straight pipe, and the frozen fall below."""
    ice = [(1490, 1034), (1520, 960), (1560, 930), (1620, 960), (1690, 945), (1760, 985), (1850, 1000), (1905, 1036)]
    return [rect(1030, 690, 1400, 704, MATT, color="#3F4B69", width=3), rect(1030, 706, 1400, 714, "#8A6440"),
            poly(ice, [ICE, "#5B8FC4"], round=26), line(ice[:-1], "#E3F1FC", 5, round=26)]


def widepipe(loops=LOOP1):
    pts = [(x * WK + WDX, y * WK + WDY) for x, y in loop_points(loops)]
    y = pts[-1][1]
    run = pts + [(1430, y), (1484, y + 34), (1524, y + 130), (1552, y + 226), (1578, 962)]
    return [glowline(pts + [(1420, y)], HEAT, 20, 16, 0.5), {**flow(run, HEAT, 14, "#F08A48", 150), "round": 18}]


# ================= outdoors
def hills(color="#141F3E", y=640, seed=0):
    return poly([(-20, y + 40), (180, y - 120 + seed), (420, y - 210), (690, y - 60), (900, y - 10), (1080, y - 40), (1330, y - 190), (1560, y - 250 + seed),
                 (1790, y - 110), (1940, y - 40), (1940, 1090), (-20, 1090)], color, round=120)


def field(y=700, day=False):
    return [poly([(-300, y), (500, y - 10), (1100, y + 8), (2220, y - 6), (2220, 1300), (-300, 1300)], ["#5F7BAE", "#26375F", "#121B33", "#0E152A"] if not day else ["#8CA9D2", "#46618F", "#26385C", "#1B2744"], round=100)]


def house(cx, gy, k=1.0, lit=True, open_=False, day=False, depth=0):
    """The bathhouse from the front. gy = ground. Door on the right, window on the left, three steps."""
    X, Y = (lambda v: cx + v * k), (lambda v: gy - v * k)
    wallc = ["#7A5A3E", "#5E432E"] if day else ["#4A3426", "#372619"]
    out = [rect(X(150), Y(380), X(195), Y(250), "#5B4B45"), rect(X(143), Y(392), X(202), Y(376), "#D5E1F5"),
           rect(X(-250), Y(230), X(250), Y(0), wallc), [line([(X(-248), Y(v)), (X(248), Y(v))], "#2F2017" if not day else "#533A27", 3 * k) for v in (55, 110, 165)],
           poly([(X(-290), Y(222)), (X(0), Y(372)), (X(290), Y(222)), (X(290), Y(250)), (X(0), Y(404)), (X(-290), Y(250))], "#D5E1F5"),
           poly([(X(-250), Y(230)), (X(0), Y(362)), (X(250), Y(230))], wallc[0])]
    if lit:
        out.append({"type": "glow", "xy": [X(-180), Y(170), X(-60), Y(80)], "spread": 50 * k, "color": "#FFC96B", "strength": 0.7})
    out += [rect(X(-180), Y(170), X(-60), Y(80), LAMP if lit else ("#8FB4D6" if day else "#0B1226"), color=DARKWOOD, width=8 * k),
            line([(X(-120), Y(168)), (X(-120), Y(82))], DARKWOOD, 5 * k), line([(X(-178), Y(125)), (X(-62), Y(125))], DARKWOOD, 5 * k)]
    if open_:
        out.append({"type": "glow", "xy": [X(60), Y(190), X(150), Y(30)], "spread": 45 * k, "color": "#FFC96B", "strength": 0.6})
    out += [rect(X(55), Y(195), X(155), Y(28), "#C99A5E" if open_ else "#3A281C", color=DARKWOOD, width=7 * k)]
    if not open_:
        out.append(dot(X(137), Y(108), 6 * k, LAMP))
    return out + [rect(X(40 - 14 * i), Y(28 - 9 * i), X(170 + 14 * i), Y(17 - 9 * i), "#9DAAC2") for i in range(3)]


def fence(x0, x1, gy, k=1.0):
    n = int((x1 - x0) / (46 * k))
    return [line([(x0, gy - 60 * k), (x1, gy - 60 * k)], "#6B5340", 8 * k), line([(x0, gy - 28 * k), (x1, gy - 28 * k)], "#6B5340", 8 * k),
            [line([(x0 + i * 46 * k, gy), (x0 + i * 46 * k, gy - 84 * k)], "#6B5340", 11 * k) for i in range(n + 1)]]


def night(y=700, hill=True, count=130):
    return [full(NIGHT), stars(0, 0, 1920, y - 20, count, 5), hill and hills(), field(y)]


def drainyard(width=26, color=HEAT, end=COOL, water=True, warm=0.5, speed=150, ice=None, x1=1960, lampx=None):
    """Side view of the drain channel leaving the wall on the left, between snow banks. Water at y 800."""
    out = [full(NIGHT), stars(420, 0, 1920, 560, 100, 5), hills("#111A35", 640),
           poly([(420, 640), (600, 620), (900, 655), (1300, 630), (1700, 660), (1960, 640), (1960, 1090), (420, 1090)], ["#6F8CBD", "#3A5284", "#1E2C50"], round=80),
           lampx and glow(lampx, 700, 620, "#FFD080", 0.28),
           rect(400, 776, 1960, 1090, ["#1B2036", "#0E1222"]), rect(400, 776, 1960, 824, "#0B0E1B")]
    if water:
        out += [glowline([(420, 802), (x1, 802)], HEAT, 24, 22, warm)]
    out += [rect(-10, -10, 420, 1090, ["#4A3426", "#372619", "#17100D"]), [line([(-10, v), (418, v)], "#2F2017", 4) for v in range(60, 860, 90)],
            rect(405, -10, 424, 1090, DARKWOOD), rect(390, 764, 470, 838, "#56657F")]
    if water:
        out += [{**flow([(430, 802), (x1, 802)], color, width, end, speed), "round": 0}]
    return out


def indoors(wall=LIT, floor=850, planks=True):
    a, b = wall
    dark = blend(a, "#000000", 0.82)
    return [full(wall), planks and [line([(-10, y), (1930, y)], blend(a, b, 0.72), 4) for y in range(140, floor, 140)],
            rect(-10, floor, 1930, 1090, ["#241912", "#140E0C"] if wall is not SLATE and wall is not SLATECOLD else ["#1A1F2B", "#0D111B"]),
            line([(-10, floor), (1930, floor)], dark, 12)]


def half(side, wall, floor=850):
    """One half of a split screen."""
    x0, x1 = (-10, 952) if side == "l" else (968, 1930)
    slate = wall in (SLATE, SLATECOLD)
    return [rect(x0, -10, x1, 1090, wall), [line([(x0 + 10, y), (x1 - 10, y)], blend(wall[0], wall[1], 0.72), 4) for y in range(140, floor, 140)],
            rect(x0, floor, x1, 1090, ["#1A1F2B", "#0D111B"] if slate else ["#241912", "#140E0C"])]


def split(wl=LIT, wr=SLATE, link=True, ll=True, lr=True, tables=True, radios=True, rr=(1185, 1.0)):
    """You on the left, Noor's station on the right. Table tops at y 668, radios at x 690 / 1230."""
    out = [half("l", wl), half("r", wr), window(1660, 190, 1840, 390, 4), ll and lamp(560, 170, 0, 1, True, 420, 0.35), lr and lamp(1440, 170, 0, 1, True, 420, 0.3)]
    if tables:
        out += [table(560, 890, 668), table(1030, 1360, 668)]
    if radios:
        out += [radio(735, 668), radio(rr[0], 668, rr[1])]
    out.append(rect(952, -10, 968, 1090, "#05070F"))
    if link:
        out += [radiolink()]
    return out


def radiolink(color=INK, **kw):
    """Dotted line over the divider from one radio to the other."""
    a = [(q, 380 - 60 * math.sin((q - 640) / 450 * math.pi)) for q in range(640, 1091, 25)]
    a = [(x + 0, y + 10) for x, y in a]
    return [dot(x, y, 5, color, **kw) for x, y in a]


# ================= space
def space(count=170, seed=4):
    return [full(["#020309", "#060A18", "#03050D"]), stars(0, 0, 1920, 1080, count, seed, 0.9)]


def darksun(x, y, r=130):
    return [glow(x, y, r * 2.3, "#7C89A8", 0.35), dot(x, y, r + 5, "#C9D2E4"), dot(x, y, r, "#05060C")]


LAND = [[(-0.75, -0.35), (-0.35, -0.75), (0.05, -0.62), (-0.1, -0.25), (-0.4, -0.05), (-0.62, 0.02)], [(-0.3, 0.15), (0.05, 0.2), (0.0, 0.55), (-0.2, 0.8), (-0.35, 0.45)],
        [(0.35, -0.5), (0.75, -0.3), (0.82, 0.1), (0.5, 0.05), (0.3, -0.15)], [(0.5, 0.4), (0.7, 0.35), (0.62, 0.62), (0.45, 0.62)]]


def earth(x, y, r=110, lit=True, halo=True):
    sea, land, rim = ("#2F6FB0", "#5C9A6E", "#A9CDEE") if lit else ("#14233F", "#22344F", "#5D759B")
    return [halo and glow(x, y, r * 2.2, "#6FA8E0" if lit else "#33507F", 0.35), dot(x, y, r + 4, rim), dot(x, y, r, sea),
            [poly([(x + a * r, y + b * r) for a, b in p], land, round=r * 0.16) for p in LAND]]


# ================= rock, deep underground
def rock(hot=True, y0=0):
    """Brown layers from y0 down to a band of hot rock, dark below (subtitles)."""
    h = (740 - y0) / 4
    cols = ["#6A4C36", "#5A3F2D", "#4B3425", "#3D2A20"]
    out = [full("#140D0C")]
    for i, c in enumerate(cols):
        t = y0 + i * h
        out.append(poly([(-300, t), (400, t + 22), (900, t - 12), (1400, t + 18), (2220, t - 6), (2220, 900), (-300, 900)], c, round=100) if i else rect(-20, t, 1940, 900, c))
    if hot:
        out += [{"type": "glow", "xy": [0, 760, 1920, 840], "spread": 50, "color": HEAT, "strength": 0.55},
                poly([(-300, 752), (300, 736), (700, 756), (1200, 738), (1600, 758), (2220, 742), (2220, 852), (-300, 852)], ["#FF7A1A", "#B5480F"], round=70)]
    return out + [rect(-20, 850, 1940, 1090, ["#1E1210", "#0E0908"])]


def orbit_moves(cx, cy, rx, ry, a0, a1, t0, t1, n=24):
    """Move legs that carry something along an ellipse."""
    p = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    dt = (t1 - t0) / n
    return [{"by": [r1(b[0] - a[0]), r1(b[1] - a[1])], "start": round(t0 + i * dt, 3), "end": round(t0 + (i + 1) * dt, 3)} for i, (a, b) in enumerate(zip(p, p[1:]))]


def legs(els, *steps):
    """Several moves in a row: (by, start, end)."""
    m = [{"by": list(b), "start": a, "end": z, "ease": True} for b, a, z in steps]
    return [{**e, "move": m} for e in flat(els)]


def drop(x, y, k=1.0, fill=ICE2):
    """Water drop, x, y = its centre."""
    p = [(0, -40), (13, -14)] + [(a, b + 8) for a, b in ell_pts(0, 0, 24, 24, -20, 200, 16)] + [(-13, -14)]
    return poly([(x + a * k, y + b * k) for a, b in p], fill, color="#EDEAE0", width=4 * k)


def note(x, y, k=1.0, color=INK):
    return [ell(x, y, 13 * k, 10 * k, color), line([(x + 11 * k, y), (x + 11 * k, y - 52 * k), (x + 30 * k, y - 40 * k)], color, 6 * k)]


def dense(p, step=8):
    out = []
    for a, b in zip(p, p[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out + [p[-1]]


def broom(x0, y0, x1, y1):
    a = math.atan2(y1 - y0, x1 - x0)
    ux, uy = math.cos(a), math.sin(a)
    return [line([(x0 - ux * 60, y0 - uy * 60), (x1 - ux * 34, y1 - uy * 34)], "#C9A06A", 9),
            poly([(x1 - ux * 40 - uy * 10, y1 - uy * 40 + ux * 10), (x1 - ux * 40 + uy * 10, y1 - uy * 40 - ux * 10), (x1 + uy * 26, y1 - ux * 26), (x1 - uy * 26, y1 + ux * 26)], "#D9C27A")]


def dial(cx, cy, r, t0, t1, turns=1.0, n=12, col=INK, a0=-90):
    """Clock hand as a set of positions, one after the other."""
    out = []
    for i in range(n):
        a = math.radians(a0 + 360 * turns * i / (n - 1))
        e = line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)], col, 9, dur=0.01, at=round(t0 + (t1 - t0) * i / n, 2))
        if i < n - 1:
            e["until"] = round(t0 + (t1 - t0) * (i + 1) / n, 2)
        out.append(e)
    return out


def plate(x0, y0, x1, y1, fill="#0C1326", **kw):
    """Dark plate behind words that sit on something busy."""
    return rect(x0, y0, x1, y1, fill, **kw)


def poolcorner(x0=180, x1=700, floor=850, lid=False):
    """Close view of the spring pool, sunk into the floor. Water top at y 760."""
    return [rect(x0 - 30, 700, x1 + 30, floor + 14, "#5B626E"), rect(x0, 712, x1, floor, "#201821"), rect(x0, 746, x1, floor, [HEAT, "#D9600F"]),
            glow((x0 + x1) / 2, 740, 420, HEAT, 0.35), [line([(x0 - 30, y), (x1 + 30, y)], "#474D58", 4) for y in ()],
            line([(x0, 747), (x1, 747)], "#FFC08A", 5), lid and rect(x0 - 40, 676, x1 + 40, 704, "#8A7F78", color="#1E1A1C", width=5)]


def bigbunk(x0=560, x1=1240, y=650, floor=850):
    return [rect(x0, y + 34, x1, y + 66, DARKWOOD), rect(x0 + 6, y, x1, y + 36, "#6F86AD"), rect(x0 - 16, y - 90, x0 + 6, floor, DARKWOOD),
            rect(x1, y - 10, x1 + 18, floor, DARKWOOD), rect(x0 + 14, y - 26, x0 + 130, y + 4, "#C9D2E4")]


def bigdoor(x0, x1, y0=330, floor=850, tape=False):
    return [rect(x0, y0, x1, floor, "#4A3324", color=DARKWOOD, width=14), [line([(x0 + (x1 - x0) * q, y0 + 10), (x0 + (x1 - x0) * q, floor - 6)], "#3A281C", 5) for q in (0.33, 0.67)],
            dot(x1 - 40, (y0 + floor) / 2 + 20, 13, LAMP), tape and tapes(x0, x1, y0, floor)]


def tapes(x0, x1, y0=330, floor=850):
    return line([(x0, floor - 8), (x0, y0), (x1, y0), (x1, floor - 8)], "#C8C2B2", 22)


def nose(fill="#B98A8E"):
    """Side view of a face, looking left."""
    p = [(1330, 90), (1240, 230), (1215, 330), (1060, 520), (1052, 566), (1110, 596), (1170, 600), (1150, 650), (1180, 690), (1160, 740), (1220, 800), (1360, 834), (1380, 849), (1600, 849), (1756, 849), (1768, 760), (1880, 560), (1880, 260), (1760, 90), (1540, 50)]
    return [poly(p, fill, color=INK, width=9, round=70), ell(1128, 566, 24, 11, "#2A1E22"), line([(1290, 330), (1350, 318), (1400, 332)], INK, 9)]


def wallwords(t1=None, t2=None):
    """The rule scratched into the wall. Returns (backdrop, first line, second line)."""
    back = [full(["#5A3E28", "#6B4A30", "#3A281B"]), [line([(-10, y), (1930, y)], "#463020", 7) for y in (150, 330, 510, 690, 850)], glow(960, 380, 800, "#FFD080", 0.25),
            rect(-10, 850, 1930, 1090, ["#241912", "#140E0C"])]
    a = [text("WHATEVER COMES IN", 960, 330, 104, "#F0DDB8", allow_overlap=True)]
    b = [text("HAS TO BE ABLE TO LEAVE", 960, 510, 104, "#F0DDB8", allow_overlap=True)]
    a[0]["allow_overlap"] = b[0]["allow_overlap"] = True
    return back, a, b


def scene_wall(x=1380, w=90):
    """Room on the left, night on the right, the wall between them seen from the side."""
    return [indoors(LIT), rect(x, -10, 1930, 1090, NIGHT), stars(x + w, 0, 1920, 600, 40, 7), poly([(x, 640), (1600, 620), (1960, 650), (1960, 1090), (x, 1090)], SNOW, round=60),
            rect(x, -10, x + w, 1090, "#33241B"), [rect(x - 34, 10 + i * 150, x, 150 + i * 150, MATT, color="#3F4B69", width=5) for i in range(5) if True]]


def fanblades(x, y, r, ang, col="#A9B7CE"):
    out = []
    for k in range(3):
        a = math.radians(ang + k * 120)
        out.append(poly([(x, y), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + 0.55), y + r * math.sin(a + 0.55)), (x + r * 0.5 * math.cos(a + 0.75), y + r * 0.5 * math.sin(a + 0.75))], col))
    return out + [dot(x, y, r * 0.16, INK)]


def fanbox(x, y, r):
    return [dot(x, y, r * 1.18, "#2A3040"), ring(x, y, r * 1.18, "#7D8AA3", r * 0.1)]


def spin(s, x, y, r, t0, t1, step=0.12, turn=40, end_ang=None):
    """Turning fan: blade positions one after the other."""
    n = max(1, round((t1 - t0) / step))
    for i in range(n):
        s.add(fanblades(x, y, r, i * turn), at=t0 + i * step, until=t0 + (i + 1) * step, dur=0.01)


def lettucetray(x, y, w=420, n=6, dark=False):
    """Tray of lettuce; x, y = middle of its foot."""
    out = [leaf(x - w / 2 + 50 + i * (w - 100) / (n - 1) + d, y - 44, 0.62, a) for i in range(n) for d, a in ((0, 0), (-10, -34), (10, 34))]
    out = list(flat(out + [poly([(x - w / 2, y - 50), (x + w / 2, y - 50), (x + w / 2 - 18, y), (x - w / 2 + 18, y)], "#6C5A4C", color=DARKWOOD, width=5)]))
    if dark:
        out = [{**e, **{k: blend(e[k], "#0E1118", 0.35) for k in ("fill", "color") if e.get(k)}} for e in out]
    return out


def poles(p0, p1, n=9, h0=150, h1=34):
    """Marker poles, near (p0) to far (p1)."""
    out = []
    for i in range(n):
        q = 1 - (1 - i / (n - 1)) ** 1.6
        x, y, h = p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q, h0 + (h1 - h0) * q
        out += [line([(x, y), (x, y - h)], "#8E9DB8", max(3, h * 0.055)), line([(x, y - h), (x, y - h * 0.8)], "#F27C93", max(3, h * 0.075))]
    return out


def bean(x, y, k=1.0, col="#8A4B43", a=0):
    c, s_ = math.cos(a), math.sin(a)
    return poly([(x + (u * c - v * s_) * k, y + (u * s_ + v * c) * k) for u, v in ell_pts(0, 0, 21, 13, 0, 360, 16)], col, color="#5A2D2A", width=3)


def shelf(x0, x1, y):
    return [rect(x0, y, x1, y + 20, DARKWOOD), line([(x0 + 40, y + 20), (x0 + 40, y + 60)], DARKWOOD, 10), line([(x1 - 40, y + 20), (x1 - 40, y + 60)], DARKWOOD, 10)]


def blanket(x, y, h, col="#7F93B8"):
    """Blanket wrapped round someone sitting at (x, y) with height h."""
    return poly([(x - 0.14 * h, y - 0.78 * h), (x + 0.14 * h, y - 0.78 * h), (x + 0.27 * h, y - 0.52 * h), (x + 0.33 * h, y - 0.36 * h), (x - 0.33 * h, y - 0.36 * h), (x - 0.27 * h, y - 0.52 * h)], col, color="#C9D2E4", width=5, round=20)


def bigtable(x0=480, x1=1440, y=690, floor=850):
    """Table with a closed front (a kitchen counter): hides the legs of whoever sits behind it."""
    return [rect(x0 + 14, y + 10, x1 - 14, floor, ["#4A3324", "#38261B"]), [line([(x, y + 24), (x, floor - 6)], "#2F2017", 5) for x in range(x0 + 130, x1 - 60, 130)], rect(x0, y, x1, y + 22, "#6B4A34", color=DARKWOOD, width=4)]


def chesstable(me="sad", her="sad", h=420, wall=DIM, board=True, mk=None, nk=None, lampst=0.42):
    """The two of you at the table. You left, Noor right. Table top at y 690."""
    return [indoors(wall), window(1560, 180, 1780, 400, 6), lamp(960, 250, 0, 1.2, True, 560, lampst), you(690, 850, h, "sit", me, **(mk or {})), noor(1230, 850, h, "sit", her, **(nk or {})),
            bigtable(), board and board_side(960, 688, 300, 1.5)]


def marks(ys, x0=860, x1=1060):
    return [line([(x0, y), (x1, y)], INK, 9) for y in ys]


def poolwall():
    """Close view inside the pool: stone wall, no water yet."""
    return [full(["#4A505C", "#363B46", "#1A1D25"]), [line([(-10, y), (1930, y)], "#2C3039", 6) for y in (170, 340, 510, 680)],
            [line([(x + (170 if i % 2 else 0), y), (x + (170 if i % 2 else 0), y + 170)], "#2C3039", 6) for i, y in enumerate((0, 170, 340, 510, 680)) for x in range(80, 1900, 340)], rect(-10, 850, 1930, 1090, "#0F1118")]


def ironbar(x0, y0, x1, y1):
    return [line([(x0, y0), (x1, y1)], "#1A1F2B", 20), line([(x0, y0), (x1, y1)], "#AEB9CC", 13)]


def tally(x, y, n, k=1.0, col=INK):
    out = []
    for i in range(n):
        g, j = divmod(i, 5)
        X = x + g * 170 * k
        out.append(line([(X + j * 28 * k, y), (X + j * 28 * k, y + 90 * k)], col, 9 * k) if j < 4 else line([(X - 18 * k, y + 74 * k), (X + 102 * k, y + 16 * k)], col, 9 * k))
    return out


def swinghammer(x, y, up):
    return [line([(x, y), (x + 60, y - 90 if up else y + 6)], "#C9A06A", 13), rect(x + 30, y - 118, x + 96, y - 82, "#A6AEBD") if up else rect(x + 48, y - 28, x + 84, y + 40, "#A6AEBD")]


def swinghammer_l(x, y, up):
    """Same hammer, held by someone who faces left."""
    return [line([(x, y), (x - 60, y - 90 if up else y + 6)], "#C9A06A", 13), rect(x - 96, y - 118, x - 30, y - 82, "#A6AEBD") if up else rect(x - 84, y - 28, x - 48, y + 40, "#A6AEBD")]


def feetshot(pairs, y=600):
    """Close-up of socks on the warm floor, the hot pipe running under it. pairs = [(x, sock colour)]"""
    pp = [(-20, 830), (260, 830), (260, 750), (660, 750), (660, 830), (1060, 830), (1060, 750), (1460, 750), (1460, 830), (1940, 830)]
    sock = lambda x, d, c: [line([(x, -20), (x, 500)], INK, 26), line([(x, 430), (x, 596), (x + d * 130, 610)], c, 56, round=40), line([(x - 28, 432), (x + 28, 432)], "#D5E1F5", 18)]
    return [full(["#6B4A30", "#8A6440"]), rect(-10, 640, 1930, 1090, ["#241912", "#17131A", "#0E0B10"]), rect(-10, 640, 1930, 690, "#6B4A34"), [line([(x, 642), (x, 688)], DARKWOOD, 6) for x in range(90, 1920, 260)],
            [[sock(x - 80, -1, c), sock(x + 80, 1, c)] for x, c in pairs], glowline(pp, HEAT, 40, 34, 0.45), flow(pp, HEAT, 34, speed=150)]
