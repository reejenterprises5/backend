"""Episode 6 drawing kit: composes the channel's primitives (path/box/circle/text/stickman/pip)
into the recurring characters and props. Everything returns plain element dicts for scenes.json.

Characters: Gerald (thick grumpy glove), the Sausage (tiny hat), the Chip (bored accountant
with a clipboard), Pip (orange spark with a backpack, the `pip` element).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline"))
from stickman import POSES, anchor  # noqa: E402

INK = "ink"
BG = "#F7F4EC"
PALE = "#D9D5CB"      # faded grey for "everything freezes"
SOFT = "#FFC9A0"      # light orange (scan bar, faint field)
FIELD = "#FF9B55"     # field arcs (orange family, a little softer than Pip)


# ---------------------------------------------------------------- basics
def r1(v):
    return round(v, 1)


def pts(p):
    return [[r1(x), r1(y)] for x, y in p]


def _t(d, at=None, until=None, dur=None):
    if at is not None:
        d["at"] = at
    if until is not None:
        d["until"] = until
    if dur is not None:
        d["dur"] = dur
    return d


def path(points, at=None, until=None, dur=None, **kw):
    return _t(dict(type="path", points=pts(points), **kw), at, until, dur)


def text(txt, x, y, size=64, at=None, until=None, dur=None, **kw):
    return _t(dict(type="text", text=txt, x=x, y=y, size=size, **kw), at, until, dur)


def label(txt, x, y, to, size=44, at=None, until=None, dur=None, **kw):
    return _t(dict(type="label", text=txt, x=x, y=y, to=list(to), size=size, **kw), at, until, dur)


def box(x0, y0, x1, y1, lab=None, size=44, at=None, until=None, dur=None, **kw):
    d = dict(type="box", xy=[x0, y0, x1, y1], size=size, **kw)
    if lab:
        d["label"] = lab
    return _t(d, at, until, dur)


def circle(x, y, r, at=None, until=None, dur=None, **kw):
    return _t(dict(type="circle", x=r1(x), y=r1(y), r=r1(r), **kw), at, until, dur)


def dot(x, y, r, col="ink", at=None, until=None, dur=0.2):
    return circle(x, y, r, at, until, dur, color=col, fill=col, width=2)


def spark(x, y, r, at=None, until=None, dur=None, **kw):
    return _t(dict(type="spark", x=r1(x), y=r1(y), r=r1(r), **kw), at, until, dur)


def pip(x, y, r=45, at=None, until=None, dur=None, **kw):
    return _t(dict(type="pip", x=r1(x), y=r1(y), r=r1(r), **kw), at, until, dur)


def stick(x, y, h, pose="stand", at=None, until=None, dur=None, **kw):
    return _t(dict(type="stickman", x=x, y=y, h=h, pose=pose, **kw), at, until, dur)


def arrow(a, b, at=None, until=None, dur=None, **kw):
    return _t(dict(type="arrow", **{"from": list(a)}, to=list(b), **kw), at, until, dur)


def tm(els, at=None, until=None, dur=None):
    """Give a group of elements the same at/until/dur (only where not set already)."""
    for e in els:
        if at is not None and "at" not in e:
            e["at"] = at
        if until is not None and "until" not in e:
            e["until"] = until
        if dur is not None and "dur" not in e:
            e["dur"] = dur
    return els


def gm(els, offsets, at, dur=1.0, smooth=False, ease="inout", r_to=None):
    """Move a whole group: offsets = [(dx,dy),...] relative to where each element is drawn."""
    for e in els:
        if "move" in e:
            continue
        ax, ay = anchor(e)
        m = {"via": [[r1(ax + dx), r1(ay + dy)] for dx, dy in offsets], "at": at, "dur": dur, "ease": ease}
        if smooth:
            m["smooth"] = True
        if r_to is not None and e["type"] in ("pip", "spark", "circle"):
            m["r_to"] = r_to
        e["move"] = m
    return els


def shake(amp=6, n=8, y_amp=0, base=(0, 0)):
    """Trembling around `base` (offsets are relative to the drawn position)."""
    out = []
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        out.append((base[0] + s * amp, base[1] + s * y_amp))
    out.append(base)
    return out


def press(dy, amp=5, n=10, hold=True):
    """Move down by dy, then tremble on the spot (straining)."""
    return [(0, dy)] + shake(amp, n, 2, (0, dy))


# ---------------------------------------------------------------- geometry
def rrect(x0, y0, x1, y1, r, n=6):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    out = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def ellipse(cx, cy, rx, ry, a0=0, a1=360, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def smooth_closed(ctrl, n=8):
    out = []
    m = len(ctrl)
    for i in range(m):
        p0, p1, p2, p3 = ctrl[(i - 1) % m], ctrl[i], ctrl[(i + 1) % m], ctrl[(i + 2) % m]
        for k in range(n):
            f = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * f + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * f * f
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * f ** 3) for j in (0, 1)))
    return out


def bez(p0, p1, p2, n=14):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def zigzag(x0, y0, x1, y1, n, amp):
    out = []
    for i in range(n + 1):
        f = i / n
        side = 0 if i in (0, n) else (amp if i % 2 else -amp)
        out.append((x0 + (x1 - x0) * f + (side if abs(x1 - x0) < abs(y1 - y0) else 0),
                    y0 + (y1 - y0) * f + (side if abs(x1 - x0) >= abs(y1 - y0) else 0)))
    return out


def wave(x0, y0, x1, y1, cycles, amp, n=40):
    L = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    out = []
    for i in range(n + 1):
        f = i / n
        o = math.sin(f * cycles * 2 * math.pi) * amp
        out.append((x0 + (x1 - x0) * f + nx * o, y0 + (y1 - y0) * f + ny * o))
    return out


# ---------------------------------------------------------------- characters
def _face(fx, fy, s, mood, ink=INK):
    """Gerald/sausage-style face centred at fx, fy (screen-upright)."""
    out = []
    if mood == "annoyed":
        for sx in (-1, 1):
            out.append(dot(fx + sx * 20 * s, fy - 6 * s, 5 * s))
            out.append(path([(fx + sx * 36 * s, fy - 28 * s), (fx + sx * 8 * s, fy - 18 * s)], width=max(3, 5 * s)))
        out.append(path([(fx - 16 * s, fy + 30 * s), (fx - 8 * s, fy + 24 * s), (fx + 8 * s, fy + 24 * s),
                         (fx + 16 * s, fy + 30 * s)], width=max(3, 5 * s)))
    elif mood == "strain":
        for sx in (-1, 1):  # squeezed-shut eyes  > <
            out.append(path([(fx + sx * 34 * s, fy - 16 * s), (fx + sx * 12 * s, fy - 6 * s), (fx + sx * 34 * s, fy + 2 * s)],
                            width=max(3, 5 * s)))
        out.append(path(zigzag(fx - 22 * s, fy + 30 * s, fx + 22 * s, fy + 30 * s, 6, 5 * s), width=max(3, 5 * s)))
    elif mood == "smug":
        for sx in (-1, 1):  # closed, pleased-with-himself eyes
            out.append(path(ellipse(fx + sx * 20 * s, fy - 8 * s, 10 * s, 7 * s, 200, 340, 8), width=max(3, 5 * s)))
        out.append(path([(fx - 14 * s, fy + 26 * s), (fx + 14 * s, fy + 26 * s)], width=max(3, 5 * s)))
    elif mood == "sigh":
        for sx in (-1, 1):
            out.append(path([(fx + sx * 30 * s, fy - 6 * s), (fx + sx * 10 * s, fy - 6 * s)], width=max(3, 5 * s)))
        out.append(path(wave(fx - 18 * s, fy + 28 * s, fx + 18 * s, fy + 28 * s, 1.5, 4 * s, 14), width=max(3, 5 * s)))
    return out


def gerald(x, y, s=1.0, mode="down", mood="annoyed", arms=False, headband=False, thumb=-1, at=None, until=None):
    """Gerald the Glove. (x, y) = the FINGERTIP. mode 'down': fingertip at the bottom, cuff above (pressing).
    mode 'up': fingertip at the top, cuff below, little legs (standing around, crossing arms)."""
    sg = -1 if mode == "down" else 1

    def P(px, u):
        return (x + px * s, y + sg * u * s)

    out = []
    th = smooth_closed([P(thumb * 52, 58), P(thumb * 92, 74), P(thumb * 106, 106), P(thumb * 88, 124), P(thumb * 52, 108)], 6)
    out.append(path(th, closed=True, fill=BG, width=8))
    body = [P(px, u) for px, u in [(a, b) for a, b in rrect(-55, 0, 55, 168, 44, 7)]]
    out.append(path(body, closed=True, fill=BG, width=8))
    cuff = [P(px, u) for px, u in rrect(-64, 168, 64, 210, 8, 3)]
    out.append(path(cuff, closed=True, fill=BG, width=8))
    out.append(path([P(-40, 190), P(40, 190)], width=4, color="muted"))
    fx, fy = x, y + sg * 92 * s
    out += _face(fx, fy, s, mood)
    if headband:
        out.append(path([(fx - 58 * s, fy - 46 * s), (fx + 58 * s, fy - 46 * s)], width=max(6, 12 * s)))
    if mode == "up":
        legs = []
        for sx in (-1, 1):
            legs.append(path([P(sx * 24, 210), P(sx * 28, 262), P(sx * 28 + sx * 18, 266)], width=8))
        out += legs
        if arms:
            out.append(path([P(-58, 128), P(-20, 150), P(40, 140)], width=8))
            out.append(path([P(58, 128), P(20, 150), P(-40, 140)], width=8))
        else:
            for sx in (-1, 1):
                out.append(path([P(sx * 58, 128), P(sx * 92, 150), P(sx * 100, 190)], width=8))
    return tm(out, at, until)


def sausage(x, y, s=1.0, hat=True, mood="smile", arms=True, at=None, until=None):
    """The Sausage in a tiny hat. (x, y) = the bottom tip (like a stylus). Returns (body_parts, hat_parts)."""
    def P(px, u):
        return (x + px * s, y - u * s)

    body = []
    cap = [P(px, u) for px, u in rrect(-40, 0, 40, 190, 40, 8)]
    body.append(path(cap, closed=True, fill=BG, width=8))
    body.append(path([P(-16, 60), P(-10, 100), P(-16, 140)], width=4, color="muted"))   # a few grill marks
    body.append(path([P(18, 66), P(12, 106), P(18, 146)], width=4, color="muted"))
    for sx in (-1, 1):
        body.append(dot(*P(sx * 15, 128), 5 * s))
    if mood == "smile":
        body.append(path(ellipse(x, y - 108 * s, 14 * s, 9 * s, 15, 165, 8), width=max(3, 5 * s)))
    elif mood == "proud":
        body.append(path(ellipse(x, y - 108 * s, 18 * s, 12 * s, 10, 170, 8), width=max(3, 5 * s)))
    if arms:
        for sx in (-1, 1):
            body.append(path([P(sx * 40, 100), P(sx * 66, 90), P(sx * 76, 62)], width=7))
    hats = []
    if hat:
        hats.append(path([P(-44, 188), P(44, 188)], width=8))
        hats.append(path([P(-26, 188), P(-26, 236), P(26, 236), P(26, 188)], closed=True, fill=INK, width=6))
        hats.append(path([P(-26, 202), P(26, 202)], width=6, color=BG))
    return tm(body, at, until), tm(hats, at, until)


def finger(x, tip_y, length=420, w=56, at=None, until=None, dur=None):
    """A bare fingertip pointing down; its top runs off the top of the frame."""
    r = w / 2
    cy = tip_y - r
    pl = [(x - r, tip_y - length)]
    pl += [(x + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(180, -1, -15)]
    pl += [(x + r, tip_y - length)]
    return [_t(dict(type="path", points=pts(pl), closed=True, fill=BG, width=7), at, until, dur)]


def hand_pos(x, y, h, pose, flip=False, which="r"):
    p = POSES[pose]
    up, low = (p["ru"], p["rl"]) if which == "r" else (p["lu"], p["ll"])
    if flip:
        up, low = -up, -low
    sh = (x, y - h * 0.75)
    el = (sh[0] + math.sin(math.radians(up)) * h * 0.2, sh[1] + math.cos(math.radians(up)) * h * 0.2)
    return (el[0] + math.sin(math.radians(low)) * h * 0.2, el[1] + math.cos(math.radians(low)) * h * 0.2)


def chip(x, y, h=300, pose="hold", flip=False, mood="none", clip=True, glasses=False, at=None, until=None, cb=0.34):
    """The Chip: tiny bored stickman (flat face) with a clipboard and a little chip badge.
    Returns (elements, (cx, cy, w, h) of the clipboard)."""
    out = [stick(x, y, h, pose, mood=mood, flip=flip)]
    sg = -1 if flip else 1
    bx, by = x, y - h * 0.55                       # the chip badge on his shirt
    bs = h * 0.04
    out.append(path([(bx - bs, by - bs), (bx + bs, by - bs), (bx + bs, by + bs), (bx - bs, by + bs)], closed=True, width=max(3, h * 0.012)))
    for k in (-0.5, 0.5):
        out.append(path([(bx + k * bs * 1.2, by - bs), (bx + k * bs * 1.2, by - bs * 1.9)], width=max(3, h * 0.01)))
        out.append(path([(bx + k * bs * 1.2, by + bs), (bx + k * bs * 1.2, by + bs * 1.9)], width=max(3, h * 0.01)))
    info = None
    if clip:
        hx, hy = hand_pos(x, y, h, pose, flip)
        w, hh = h * cb, h * cb * 1.25
        cx, cy = hx + sg * w * 0.28, hy - hh * 0.12
        out.append(path(rrect(cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2, 8, 3), closed=True, fill=BG, width=max(4, h * 0.016)))
        out.append(path([(cx - w * 0.16, cy - hh / 2 - 8), (cx + w * 0.16, cy - hh / 2 - 8)], width=max(5, h * 0.022)))
        info = (cx, cy, w, hh)
    if glasses:
        hr = h * 0.1
        hy = y - h * 0.91
        ex = hr * 0.35
        for sx in (-1, 1):
            out.append(circle(x + sx * ex, hy, hr * 0.32, width=3))
        out.append(path([(x - ex + hr * 0.32, hy), (x + ex - hr * 0.32, hy)], width=3))
    return tm(out, at, until), info


def brow(x, y, h, raised=True, at=None, until=None):
    """A raised eyebrow over the Chip's right eye."""
    hr = h * 0.1
    ex = hr * 0.35
    cy = y - h * 0.91
    up = hr * (0.85 if raised else 0.6)
    return _t(path([(x + ex - hr * 0.3, cy - up), (x + ex + hr * 0.3, cy - up - hr * 0.28)], width=max(3, h * 0.014)), at, until)


def phone(cx, cy, w, h, at=None, until=None, r=34):
    return tm([path(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, r, 6), closed=True, fill=BG, width=9),
               path([(cx - w * 0.08, cy - h / 2 + 24), (cx + w * 0.08, cy - h / 2 + 24)], width=6, color="muted")], at, until)


def slab(x0, x1, y0, y1, at=None, until=None, dur=None):
    """Glass pane seen from the side."""
    return tm([path(rrect(x0, y0, x1, y1, 14, 4), closed=True, fill=BG, width=8)], at, until, dur)


def grid(x0, y0, x1, y1, nr, nc, at=0.0, step=0.12, col="ink", width=5, fast=False):
    """Rows then columns (staggered draw-in). Returns (elements, ys, xs)."""
    ys = [y0 + (y1 - y0) * i / (nr - 1) for i in range(nr)]
    xs = [x0 + (x1 - x0) * j / (nc - 1) for j in range(nc)]
    out = []
    for i, yy in enumerate(ys):
        out.append(path([(x0, yy), (x1, yy)], at=at + i * step, dur=0.4, color=col, width=width))
    for j, xx in enumerate(xs):
        out.append(path([(xx, y0), (xx, y1)], at=at + nr * step + j * step, dur=0.4, color=col, width=width))
    return out, ys, xs


# ---------------------------------------------------------------- the crossing (row wire, gap, column wire)
class Crossing:
    """A row wire ending at a gap, with the column wire just beyond. (gx, gy) = middle of the gap, sc = scale."""

    def __init__(self, gx, gy, sc=1.0, row_len=620, col_up=340, col_down=230):
        self.gx, self.gy, self.sc = gx, gy, sc
        self.row_x0 = gx - (80 + row_len) * sc
        self.row_x1 = gx - 80 * sc
        self.col_x = gx + 80 * sc
        self.col_y0, self.col_y1 = gy - col_up * sc, gy + col_down * sc

    def wires(self, at=0.0, dur=0.7, rows=(0,), until=None):
        out = []
        w = max(5, 9 * self.sc)
        for dy in rows:
            y = self.gy + dy * self.sc
            out.append(path([(self.row_x0, y), (self.row_x1, y)], at=at, dur=dur, width=w))
            out.append(dot(self.row_x1, y, w * 0.9, at=at + dur))
        out.append(path([(self.col_x, self.col_y0), (self.col_x, self.col_y1)], at=at + 0.2, dur=dur, width=w))
        return tm(out, None, until)

    def arcs(self, at=0.0, dy=0, upper=(70, 130, 190), lower=(70, 130, 190), step=0.2, until=None, col=FIELD, width=None):
        out = []
        s = self.sc
        y = self.gy + dy * s
        width = width or max(3, 5 * s)
        i = 0
        for ry in upper:
            out.append(path(ellipse(self.gx, y, 80 * s, ry * s, 180, 360, 18), at=at + i * step, dur=0.5, color=col, width=width))
            i += 1
        for ry in lower:
            out.append(path(ellipse(self.gx, y, 80 * s, ry * s, 0, 180, 18), at=at + i * step, dur=0.5, color=col, width=width))
            i += 1
        return tm(out, None, until)

    def bent_arcs(self, tip, at=0.0, dy=0, n=2, step=0.25, until=None, col=FIELD, width=None):
        """Field lines pulled up into a fingertip at tip=(x,y)."""
        s = self.sc
        y = self.gy + dy * s
        width = width or max(3, 5 * s)
        out = []
        for i in range(n):
            tx = tip[0] + (i - (n - 1) / 2) * 34 * s
            start = (self.row_x1 + 4 * s, y - 6 * s)
            out.append(path(bez(start, (start[0] + 20 * s, (start[1] + tip[1]) / 2 - 50 * s * i), (tx, tip[1] + 6)), at=at + i * step,
                            dur=0.5, color=col, width=width))
        return tm(out, None, until)

    def run_hop(self, t_run, run_dur, hop_dur=0.8, dy=0, r=45, r_land=None, hop_h=120, t0=0.0, mood="smile", until=None):
        """Pip stands at the row start, runs to the gap edge at t_run, then hops over (arc) onto the column.
        Returns elements (swap at the hop so each leg has its own easing). `extra` = seconds Pip waits at row start."""
        s = self.sc
        y = self.gy + dy * s
        x0 = self.row_x0 + 20 * s
        xa = self.row_x1
        xb = self.col_x
        t_hop = t_run + run_dur
        arc = [(xa + (xb - xa) * f, y - hop_h * s * 4 * f * (1 - f)) for f in [i / 8 for i in range(1, 9)]]
        out = [
            _t(dict(type="pip", x=r1(x0), y=r1(y), r=r, mood=mood, move=dict(to=[r1(xa), r1(y)], at=t_run, dur=run_dur)), t0, t_hop, 0.3),
            _t(dict(type="pip", x=r1(xa), y=r1(y), r=r, mood=mood, move=dict(via=[[r1(a), r1(b)] for a, b in arc], at=t_hop, dur=hop_dur,
                                                                          ease="inout", **({"r_to": r_land} if r_land else {}))),
               t_hop - 0.06, until, 0.02),
        ]
        return out

    def land_pos(self, dy=0):
        return (self.col_x, self.gy + dy * self.sc)


def clip_text(info, txt, size=36, at=None, until=None, col="ink", dy=6):
    cx, cy, w, h = info
    return _t(dict(type="text", text=txt, x=r1(cx), y=r1(cy + dy), size=size, color=col, allow_overlap=True), at, until, 0.3)


def cup(x, y, s=1.0, at=None, until=None):
    out = [path(rrect(x - 30 * s, y - 40 * s, x + 30 * s, y + 22 * s, 8, 3), closed=True, fill=BG, width=6),
           path(ellipse(x + 38 * s, y - 10 * s, 16 * s, 16 * s, -80, 80, 10), width=6),
           path([(x - 14 * s, y - 56 * s), (x - 8 * s, y - 70 * s), (x - 14 * s, y - 84 * s)], width=4, color="muted"),
           path([(x + 8 * s, y - 56 * s), (x + 14 * s, y - 70 * s), (x + 8 * s, y - 84 * s)], width=4, color="muted")]
    return tm(out, at, until)


def drop(x, y, s=1.0, at=None, until=None, fill=BG):
    """A raindrop (teardrop, point up). (x, y) = bottom centre."""
    ctrl = [(x, y - 70 * s), (x + 22 * s, y - 36 * s), (x + 30 * s, y - 16 * s), (x + 16 * s, y - 2 * s), (x, y),
            (x - 16 * s, y - 2 * s), (x - 30 * s, y - 16 * s), (x - 22 * s, y - 36 * s)]
    return [_t(dict(type="path", points=pts(smooth_closed(ctrl, 5)), closed=True, fill=fill, width=6), at, until)]


def spring(x, y0, y1, n=7, amp=28, at=None, until=None, dur=None, **kw):
    return path(zigzag(x, y0, x, y1, n * 2, amp), at, until, dur, width=7, **kw)


def cross_out(x0, y0, x1, y1, at=None, until=None, width=14):
    return tm([path([(x0, y0), (x1, y1)], width=width, dur=0.25), path([(x1, y0), (x0, y1)], width=width, dur=0.25, at=None)], at, until)


def bubble(txt, x0, y0, x1, y1, at=None, until=None, size=44):
    return box(x0, y0, x1, y1, txt, size, at, until, dur=0.4, width=6)


def battery(x, y, w=300, h=190, at=None, until=None):
    out = [path(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 22, 5), closed=True, fill=BG, width=9),
           path(rrect(x + w / 2, y - 28, x + w / 2 + 28, y + 28, 6, 3), closed=True, fill=INK, width=4)]
    return tm(out, at, until)
