"""Full-colour stickman drawing library for the history-battles channel.

Separate from stickman.py (first channel). Vector art drawn with pycairo:
    pip install pycairo fonttools numpy pillow

Every figure is a small jointed puppet. A pose is a flat dict of numbers
(hand/foot targets, lean, head tilt, look direction...), so animating means
blending two poses with `lerp_pose(a, b, t)` and drawing again. Hands and feet
are solved with IK, so weapons, shields and limbs always stay attached.

Figure space: feet at y=0, up is negative, a figure is about 400 units tall.
Colour rule: Caesar's cloak ("cloak_hero") is the brightest red on screen.

CLI:  python3 pipeline/battle_art.py --out DIR [--only 01,04] [--ss 2]
"""
from __future__ import annotations

import argparse
import math
import random
import time
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path

import cairo
import numpy as np
from PIL import Image

W, H = 1920, 1080
FONT = Path(__file__).resolve().parent.parent / "channel" / "assets" / "battle" / "BigShoulders-Bold.ttf"

# ------------------------------------------------------------------ palette
C = dict(
    ink="#241C22", skin="#F4D2AB", skin2="#EBC096", white="#FFFDF6", cream="#F6EBD0",
    cloak_hero="#F3202C", crimson="#AE2A33", crimson_d="#7E1D2B", crimson_l="#C2453F", tunic_r="#9C2730",
    mail="#A3A9AE", iron="#B9C0C6", iron_d="#7F888F",
    bronze="#C58A42", bronze_l="#E6B76E", brass="#D6A654", leather="#8A5532", leather_d="#5E3A26",
    blue="#2F6FA8", blue_d="#1F4B78", green="#4C8C4A", green_d="#2F6138", teal="#2E8C86",
    wood="#9A6A3F", wood_d="#6F4829", wood_l="#BC8A56",
    accent="#FF9A1F", gold="#F0B93A", fur="#8B7560",
)


def rgba(c, a=1.0):
    if isinstance(c, (tuple, list)):
        return (*c[:3], c[3] if len(c) > 3 else a)
    c = C.get(c, c).lstrip("#")
    return (*(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)), a)


def mix(a, b, t):
    a, b = rgba(a), rgba(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


# Layout checker hook: when set to a list, drawing functions append (type, name, x0, y0, x1, y1) in pixels.
LOG = None


def log_box(ctx, typ, name, x0, y0, x1, y1):
    if LOG is None:
        return
    q = [ctx.user_to_device(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    LOG.append((typ, name, min(a for a, _ in q), min(b for _, b in q), max(a for a, _ in q), max(b for _, b in q)))


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w=W, h=H, ss=2):
        self.w, self.h, self.ss = w, h, ss
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * ss, h * ss)
        self.ctx = cairo.Context(self.surf)
        self.ctx.scale(ss, ss)
        self.ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        self.ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    def image(self) -> Image.Image:
        self.surf.flush()
        a = np.ndarray((self.h * self.ss, self.surf.get_stride() // 4, 4), np.uint8, self.surf.get_data())
        im = Image.fromarray(a[:, :self.w * self.ss, 2::-1].copy())
        return im.reduce(self.ss) if self.ss > 1 else im


# ------------------------------------------------------------------ path helpers
def curve(ctx, pts, closed=False, k=1 / 6):
    """Smooth Catmull-Rom curve through the points."""
    n = len(pts)
    g = (lambda j: pts[j % n]) if closed else (lambda j: pts[max(0, min(n - 1, j))])
    ctx.move_to(*pts[0])
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k,
                     p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, *p2)
    if closed:
        ctx.close_path()


def poly(ctx, pts, closed=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if closed:
        ctx.close_path()


def ell(ctx, x, y, rx, ry=None, rot=0.0):
    ry = rx if ry is None else ry
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(max(rx, .01), max(ry, .01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.close_path()
    ctx.restore()


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        ctx.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    ctx.close_path()


def src(ctx, c, a=1.0):
    if isinstance(c, cairo.Pattern):
        ctx.set_source(c)
    else:
        ctx.set_source_rgba(*rgba(c, a))


def ink(ctx, fill=None, lw=7, line="ink", shade=None):
    """Fill + optional shadow (callable, clipped to the shape) + outline of the current path."""
    path = ctx.copy_path()
    ctx.new_path()
    if fill is not None:
        ctx.append_path(path)
        src(ctx, fill)
        ctx.fill()
    if shade:
        ctx.save()
        ctx.append_path(path)
        ctx.clip()
        shade(ctx)
        ctx.restore()
        ctx.new_path()
    if lw:
        ctx.append_path(path)
        src(ctx, line)
        ctx.set_line_width(lw)
        ctx.stroke()


def sh(pathfn, a=.20, c="#2A1030"):
    """Shadow helper for ink(shade=...)."""
    def f(ctx):
        ctx.new_path()
        pathfn(ctx)
        src(ctx, c, a)
        ctx.fill()
    return f


def line(ctx, pts, c="ink", lw=7, smooth=False):
    ctx.new_path()
    curve(ctx, pts) if smooth else poly(ctx, pts, False)
    src(ctx, c)
    ctx.set_line_width(lw)
    ctx.stroke()


def tube(ctx, pts, c, w, lw=7, smooth=True):
    """Thick coloured stroke with an ink outline (sleeves, trouser legs, shafts)."""
    line(ctx, pts, "ink", w + 2 * lw * .85, smooth)
    line(ctx, pts, c, w, smooth)


# ------------------------------------------------------------------ cloth patterns
def _tile(size, k, draw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size * k, size * k)
    c = cairo.Context(s)
    c.scale(k, k)
    draw(c)
    p = cairo.SurfacePattern(s)
    p.set_extend(cairo.EXTEND_REPEAT)
    p.set_matrix(cairo.Matrix(k, 0, 0, k, 0, 0))
    return p


@lru_cache(maxsize=32)
def check_pattern(base, stripe, stripe2, size=17):
    def d(c):
        src(c, base); c.paint()
        for col, pos, wd in ((stripe, .25, .30), (stripe2, .74, .13)):
            src(c, col, .75)
            c.rectangle(size * pos - size * wd / 2, 0, size * wd, size); c.fill()
            c.rectangle(0, size * pos - size * wd / 2, size, size * wd); c.fill()
    return _tile(size, 4, d)


@lru_cache(maxsize=4)
def mail_pattern(size=10):
    def d(c):
        src(c, "mail"); c.paint()
        c.set_line_width(1.5)
        src(c, "#5F666D")
        for x, y in ((size / 2, 0), (0, size / 2), (size, size / 2), (size / 2, size)):
            c.new_path(); c.arc(x, y, size * .36, .25, math.pi - .25); c.stroke()
    return _tile(size, 6, d)


# ------------------------------------------------------------------ poses
# Hands/feet are targets relative to the feet point. "f" = front (the side the
# figure faces, shield side), "b" = back (weapon side). Angles in degrees,
# 0 = weapon points up, positive = tips toward the facing side.
BASE = dict(lean=0, bob=0, tilt=0, turn=1.0, look=(.35, 0), hx=0, hy=0,
            hand_f=(64, -150), hand_b=(-66, -150), foot_f=(27, 0), foot_b=(-25, 0),
            weapon=0, shield_rot=0, wind=0, blink=0, flutter=0, over=0)   # over=1: front arm passes in front of the head
POSES = {
    "stand": {},
    "guard": dict(hand_f=(62, -165), hand_b=(-108, -168), weapon=0),
    "relaxed": dict(hand_f=(62, -128), hand_b=(-62, -128)),
    "akimbo": dict(hand_f=(92, -172), hand_b=(-46, -140), foot_f=(30, 0), foot_b=(-30, 0), weapon=-8),
    "command": dict(hand_f=(130, -250), hand_b=(-46, -140), foot_f=(34, 0), foot_b=(-32, 0), wind=-22),
    "plant": dict(hand_f=(72, -152), hand_b=(-104, -170), weapon=180, foot_f=(34, 0), foot_b=(-34, 0)),
    "raise": dict(hand_f=(66, -170), hand_b=(-112, -262), weapon=8, foot_f=(40, 0), foot_b=(-32, 0), lean=6),
    "throw": dict(hand_f=(78, -190), hand_b=(-96, -285), weapon=72, foot_f=(46, 0), foot_b=(-38, 0), lean=-8, tilt=-4),
    "charge": dict(hand_f=(88, -185), hand_b=(-122, -232), weapon=14, foot_f=(66, -12), foot_b=(-62, -10), lean=26, tilt=6, wind=-26),
    "thrust": dict(hand_f=(80, -180), hand_b=(-50, -200), weapon=82, foot_f=(54, 0), foot_b=(-50, 0), lean=16, tilt=3),
    "halt": dict(hand_f=(112, -262), hand_b=(-62, -140), lean=-3),
    "hold": dict(hand_f=(72, -182), hand_b=(-60, -140)),
    "offer": dict(hand_f=(108, -196), hand_b=(-60, -140), lean=5),
    "open": dict(hand_f=(98, -170), hand_b=(-98, -170)),
    "down": dict(hand_f=(52, -122), hand_b=(-52, -122)),
    "slump": dict(hand_f=(48, -116), hand_b=(-50, -116), lean=5, hy=7, tilt=5, bob=4),
    "fold": dict(hand_f=(-8, -182), hand_b=(6, -170), over=1),
    "chin": dict(hand_f=(34, -262), hand_b=(-20, -176), over=1, tilt=3),
    "scratch": dict(hand_f=(78, -338), hand_b=(-56, -130), over=1, tilt=-5),
    "wipe": dict(hand_f=(44, -336), hand_b=(-62, -138), over=1, tilt=4),
    "up": dict(hand_f=(56, -128), hand_b=(-60, -134), tilt=-17, look=(.5, -.75), lean=-5),
    "sit": dict(bob=46, foot_f=(58, 0), foot_b=(30, 0), hand_f=(54, -120), hand_b=(-20, -116)),
    "sit_ground": dict(bob=86, foot_f=(86, 0), foot_b=(64, 0), hand_f=(66, -70), hand_b=(-46, -44), lean=-4),
    "dig": dict(hand_f=(58, -150), hand_b=(-16, -182), weapon=158, lean=16, tilt=6),
    "dig_lift": dict(hand_f=(74, -196), hand_b=(-6, -206), weapon=118, lean=-3, tilt=-3),
    "hammer_up": dict(hand_f=(70, -150), hand_b=(-70, -318), weapon=-28, lean=-8, tilt=-3),
    "hammer_down": dict(hand_f=(66, -140), hand_b=(38, -238), weapon=86, lean=14, tilt=5),
    "poke": dict(hand_f=(84, -160), hand_b=(-10, -176), weapon=112, lean=12),
    "salute": dict(hand_f=(62, -150), hand_b=(-62, -322), weapon=6, lean=2),
    "write": dict(bob=46, foot_f=(50, 0), foot_b=(24, 0), hand_f=(88, -178), hand_b=(-22, -130), lean=12, hy=5, tilt=7, look=(.5, .7)),
}
EXPR = {
    # brow: inner end offset (+ = angry), lift; eye openness; pupil size; mouth
    "calm":    dict(brow=2, lift=0, open=.92, pupil=1, mouth="flat"),
    "proud":   dict(brow=5, lift=0, open=.78, pupil=1, mouth="smirk"),
    "fierce":  dict(brow=11, lift=1, open=.85, pupil=.9, mouth="grit"),
    "shout":   dict(brow=10, lift=0, open=.95, pupil=.8, mouth="shout"),
    "stern":   dict(brow=8, lift=1, open=.8, pupil=1, mouth="frown"),
    "worried": dict(brow=-9, lift=-5, open=1.08, pupil=.75, mouth="wobble"),
    "sad":     dict(brow=-6, lift=-1, open=.80, pupil=1, mouth="sad"),
    "blank":   dict(brow=-2, lift=-1, open=.80, pupil=1, mouth="flat"),
    "happy":   dict(brow=-3, lift=-4, open=.95, pupil=1.05, mouth="smile"),
    "cheer":   dict(brow=-3, lift=-5, open=1.0, pupil=1, mouth="laugh"),
    "smirk":   dict(brow=3, lift=-3, open=.72, pupil=1, mouth="smirk"),
    "caught":  dict(brow=-5, lift=-5, open=1.1, pupil=.8, mouth="wobble"),
    "shock":   dict(brow=-8, lift=-6, open=1.28, pupil=.52, mouth="gasp"),
}


def get_pose(name_or_dict="stand"):
    d = POSES[name_or_dict] if isinstance(name_or_dict, str) else name_or_dict
    return {**BASE, **d}


def lerp_pose(a, b, t):
    """Blend two poses (names or dicts). t in 0..1."""
    a, b = get_pose(a), get_pose(b)
    f = lambda x, y: tuple(f(i, j) for i, j in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * t
    return {k: f(a[k], b[k]) for k in a}


def walk_pose(phase, base="stand", stride=40):
    """Walk cycle. phase 0..1 loops."""
    p = get_pose(base)
    s, c = math.sin(2 * math.pi * phase), math.cos(2 * math.pi * phase)
    p["foot_f"] = (4 + stride * s, -16 * max(0, c))
    p["foot_b"] = (-4 - stride * s, -16 * max(0, -c))
    p["bob"] = -5 * abs(c)
    return p


def ik(a, b, l1, l2, bend):
    """Two-bone IK: returns (joint, reachable end)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or .01
    m = min(d, (l1 + l2) * .995)
    ux, uy = dx / d, dy / d
    end = (a[0] + ux * m, a[1] + uy * m)
    p = (l1 * l1 - l2 * l2 + m * m) / (2 * m)
    h = math.sqrt(max(0, l1 * l1 - p * p)) * bend
    return (a[0] + ux * p - uy * h, a[1] + uy * p + ux * h), end


# ------------------------------------------------------------------ outfits
OUTFITS = {
    "legionary": dict(body="mail", tunic="tunic_r", sleeve="short", legs="bare", head="montefortino", weapon="pilum",
                      shield="scutum", belt=True, hair="#5A3A28"),
    "legionary2": dict(body="mail", tunic="tunic_r", sleeve="short", legs="bare", head="coolus", weapon="gladius",
                       shield="scutum", belt=True, hair="#5A3A28"),
    "caesar": dict(body="cuirass", tunic="cream", sleeve="short", legs="bare", head="laurel", weapon=None, shield=None,
                   cloak="cloak_hero", hair="#8D7F76", nose=True, age=True, boots="leather_d"),
    "vercingetorix": dict(body="cloth", tunic="blue", sleeve="long", legs=("#3F7F4A", "#E3C65B", "#1F4B38"),
                          head="mane", weapon="longsword", shield=None, cloak="green_d", fur=True, torc=True,
                          hair="#C4792F", moustache="long", nose=True, belt=True),
    "gaul": dict(body="cloth", tunic="green", sleeve="long", legs=("#3A6FA0", "#E7DDB8", "#1B3552"), head="spikes",
                 weapon="spear", shield="gaul", hair="#EBDCAE", moustache="short", belt=True),
    "gaul_blue": dict(body="cloth", tunic="blue", sleeve="long", legs=("#55834A", "#E9D69A", "#25452B"), head="gallic",
                      weapon="longsword", shield="gaul_b", hair="#B8692F", moustache="long", belt=True),
    "gaul_teal": dict(body="cloth", tunic="teal", sleeve="long", legs=("#7B8A4B", "#E9D69A", "#33421F"), head="mane",
                      weapon="spear", shield="gaul", hair="#8A4B28", moustache="short", belt=True),
    "gaul_elder": dict(body="cloth", tunic="#8C6B43", sleeve="long", legs=("#5D7A4C", "#D9CFA0", "#2F4428"), head="bald", weapon="spear",
                       shield="gaul", shield_col="#B8862F", hair="#C9C6BE", moustache="short", beard=True, belt=True),
    "gaul_young": dict(body="cloth", tunic="#6FB0BF", sleeve="long", legs=("#7A6A52", "#E7DDB8", "#40341F"), head="short", weapon="longsword",
                       shield="gaul_b", shield_col="#4F7F3C", hair="#B4502C", belt=True),
    "gaul_bare": dict(body="bare", tunic="skin", sleeve="long", legs=("#2F6FA8", "#E3C65B", "#173A5C"), head="topknot", weapon="longsword",
                      shield="gaul", shield_col="#2A7F86", hair="#D9B25E", moustache="long", torc=True, belt=True),
    "gaul_noble": dict(body="mail", tunic="blue_d", sleeve="long", legs=("#4C8C4A", "#E9D69A", "#21472A"), head="gallic", weapon="spear",
                       shield="gaul_b", shield_col="#1F4B78", shield_dec="#F0B93A", hair="#8C4A26", moustache="short", beard=True, belt=True),
    "gaul_hunter": dict(body="cloth", tunic="#6C7C38", sleeve="long", legs=("#55708C", "#DDD3AE", "#23364B"), head="mane", weapon="spear",
                        shield="gaul", shield_col="#3E6B8E", hair="#E0BE72", beard=True, moustache="short", cloak="#4A5B3A", fur=True, belt=True),
    "gaul_tall": dict(body="cloth", tunic="#3C7D6B", sleeve="long", legs=("#8A8F4E", "#F0E6C0", "#3B431D"), head="topknot", weapon="spear",
                      shield="gaul_b", shield_col="#57803A", hair="#4B3226", moustache="long", belt=True),
}


# ------------------------------------------------------------------ weapons & shields (drawn at the hand)
def draw_weapon(ctx, kind, x, y, ang, lw=6, t=0.0):
    """ang 0 = up, +90 = toward facing side. Origin is the grip."""
    if not kind:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(ang))
    if kind in ("spear", "pilum"):
        if kind == "pilum":
            tube(ctx, [(0, 165), (0, -95)], "wood", 7, lw, False)
            line(ctx, [(0, -95), (0, -205)], "ink", 11)
            line(ctx, [(0, -95), (0, -205)], "iron", 3.5)
            poly(ctx, [(-10, -116), (10, -116), (8, -72), (-8, -72)]); ink(ctx, "wood_d", lw * .8)
            poly(ctx, [(0, -236), (9, -204), (-9, -204)]); ink(ctx, "iron", lw * .8)
        else:
            tube(ctx, [(0, 165), (0, -170)], "wood", 8, lw, False)
            curve(ctx, [(0, -250), (15, -205), (7, -168), (-7, -168), (-15, -205)], True)
            ink(ctx, "iron", lw, shade=sh(lambda c: c.rectangle(0, -260, 30, 100), .25))
    elif kind in ("gladius", "longsword"):
        L, w = (118, 12) if kind == "gladius" else (172, 12)
        tip = 24 if kind == "gladius" else 12
        poly(ctx, [(-w, -16), (-w * .86, -L + tip), (0, -L), (w * .86, -L + tip), (w, -16)])
        ink(ctx, "iron", lw, shade=sh(lambda c: c.rectangle(0, -L - 5, 30, L), .25))
        rrect(ctx, -24, -20, 48, 10, 5); ink(ctx, "brass", lw * .8)
        tube(ctx, [(0, -6), (0, 14)], "leather", 9, lw * .8, False)
        ell(ctx, 0, 22, 10); ink(ctx, "brass", lw * .8)
    elif kind == "shovel":
        tube(ctx, [(0, 70), (0, -130)], "wood", 8, lw, False)
        curve(ctx, [(-20, -128), (20, -128), (22, -168), (0, -196), (-22, -168)], True); ink(ctx, "iron", lw, shade=sh(lambda c: c.rectangle(2, -210, 40, 90)))
    elif kind == "hammer":
        tube(ctx, [(0, 24), (0, -78)], "wood", 9, lw, False)
        rrect(ctx, -32, -108, 64, 38, 7); ink(ctx, "wood_l", lw, shade=sh(lambda c: c.rectangle(6, -120, 40, 60)))
    elif kind == "stick":
        tube(ctx, [(0, 70), (4, -120), (0, -300)], "wood", 7, lw)
    elif kind == "stake":
        tube(ctx, [(0, 110), (0, -120)], "wood_l", 18, lw, False); poly(ctx, [(-13, -116), (0, -156), (13, -116)]); ink(ctx, "wood_l", lw)
    elif kind == "hookpole":
        tube(ctx, [(0, 130), (0, -230)], "wood", 8, lw, False)
        line(ctx, [(0, -230), (4, -268), (34, -272), (40, -240)], "ink", 15, True); line(ctx, [(0, -230), (4, -268), (34, -272), (40, -240)], "iron", 7, True)
    elif kind == "torch":
        tube(ctx, [(0, 70), (0, -50)], "wood", 9, lw, False)
        draw_flame(ctx, 0, -62, 30, t, lw)
    elif kind == "carnyx":   # Gallic boar-headed war trumpet
        tube(ctx, [(0, 60), (0, -190), (10, -225)], "bronze", 10, lw)
        poly(ctx, [(-6, -262), (-22, -282), (-4, -280), (-8, -302), (12, -288), (18, -308), (30, -284)]); ink(ctx, "bronze_l", lw * .8)
        poly(ctx, [(-10, -216), (-8, -262), (22, -286), (52, -276), (84, -284), (94, -262), (54, -248), (80, -230), (72, -214), (26, -204)])
        ink(ctx, "bronze", lw, shade=sh(lambda c: c.rectangle(-20, -232, 130, 40), .22))
        poly(ctx, [(64, -250), (76, -272), (74, -248)]); ink(ctx, "white", lw * .6)
        ell(ctx, 30, -262, 5); ink(ctx, "ink", 0)
    elif kind == "vexillum":
        tube(ctx, [(0, 165), (0, -290)], "wood", 8, lw, False)
        s, s2 = math.sin(t * 5) * 8, math.sin(t * 5 - 1.1) * 7 if t else 0
        poly(ctx, [(0, -318), (11, -294), (0, -280), (-11, -294)]); ink(ctx, "brass", lw * .8)
        ctx.new_path()
        ctx.move_to(-48, -270); ctx.line_to(48, -270)
        ctx.curve_to(54 + s2 * .4, -235, 44 + s, -205, 50 + s, -170 + s2 * .5)
        ctx.curve_to(18 + s, -160 - s2, -14 + s, -172 + s2, -46 + s, -166 - s2 * .5)
        ctx.curve_to(-54 + s, -205, -44, -235, -48, -270)
        ink(ctx, "crimson", lw, shade=sh(lambda c: c.rectangle(14, -280, 60, 130)))
        draw_sun_emblem(ctx, s / 2, -218, 24)
        tube(ctx, [(-56, -272), (56, -272)], "wood_d", 7, lw * .8, False)
    ctx.restore()


def draw_sun_emblem(ctx, x, y, r, c="gold"):
    """Our own legion mark: eight short rays round a disc."""
    for i in range(8):
        a = i * math.pi / 4
        line(ctx, [(x + math.cos(a) * r * .62, y + math.sin(a) * r * .62), (x + math.cos(a) * r, y + math.sin(a) * r)], c, r * .2)
    ctx.new_path(); ell(ctx, x, y, r * .36); ink(ctx, c, 0)


def draw_flame(ctx, x, y, r, t=0.0, lw=5):
    w = (math.sin(t * 9) + .6 * math.sin(t * 15.7)) * r * .13
    r *= 1 + (.07 * math.sin(t * 12.3) if t else 0)
    curve(ctx, [(x - r * .55, y + r * .3), (x - r * .6, y - r * .4), (x - r * .1 + w, y - r * 1.0), (x + r * .15 + w * 2, y - r * 1.9),
                (x + r * .35 + w, y - r * .9), (x + r * .65, y - r * .3), (x + r * .45, y + r * .35), (x, y + r * .55)], True)
    ink(ctx, "#F26A1B", lw)
    curve(ctx, [(x - r * .28, y + r * .2), (x - r * .2, y - r * .35), (x + r * .1 + w, y - r), (x + r * .34, y - r * .2), (x + r * .2, y + r * .3)], True)
    ink(ctx, "#FFD45A", 0)


def oval_long(ctx, w, h, p=2.5):
    pts = []
    for i in range(48):
        a = i / 48 * 2 * math.pi
        c, s = math.cos(a), math.sin(a)
        pts.append((w * math.copysign(abs(c) ** (2 / p), c), h * math.copysign(abs(s) ** (2 / p), s)))
    poly(ctx, pts)


def draw_shield(ctx, kind, x, y, rot=0.0, lw=7, s=1.0, col=None, dec="#F0DFA6"):
    """scutum = Republican curved oval; gaul = long oval; gaul_b = long hexagon."""
    if not kind:
        return
    ctx.save()
    ctx.translate(x, y); ctx.rotate(math.radians(rot)); ctx.scale(s, s)
    if kind == "scutum":
        w, h = 56, 112
        oval_long(ctx, w, h, 2.6); ink(ctx, "brass", lw)
        oval_long(ctx, w - 8, h - 8, 2.6)
        ink(ctx, "crimson", lw * .5, shade=lambda c: (
            sh(lambda q: q.rectangle(16, -130, 60, 260), .22)(c),
            sh(lambda q: q.rectangle(-44, -130, 10, 260), .22, "#FFFFFF")(c)))
        for sx in (-1, 1):       # paired arcs, own design
            for sy in (-1, 1):
                ctx.new_path()
                ctx.arc(sx * 48, sy * 54, 27, *((math.radians(110), math.radians(250)) if sx > 0 else (math.radians(-70), math.radians(70))))
                src(ctx, "gold"); ctx.set_line_width(6); ctx.stroke()
        line(ctx, [(0, -94), (0, 94)], "ink", 13)
        line(ctx, [(0, -94), (0, 94)], "wood_l", 6)
        ctx.new_path(); curve(ctx, [(0, -42), (19, -14), (19, 14), (0, 42), (-19, 14), (-19, -14)], True)
        ink(ctx, "bronze", lw * .85, shade=sh(lambda c: c.rectangle(5, -50, 40, 100), .25))
        ell(ctx, -6, -10, 4, 9); ink(ctx, "bronze_l", 0)
    else:
        w, h = 54, 116
        col = col or ("green" if kind == "gaul" else "blue")
        if kind == "gaul":
            shape = lambda d=0: oval_long(ctx, w - d, h - d, 2.15)
        else:
            shape = lambda d=0: poly(ctx, [(-28 + d * .5, -h + d), (28 - d * .5, -h + d), (w - d, -52), (w - d, 52), (28 - d * .5, h - d), (-28 + d * .5, h - d), (-w + d, 52), (-w + d, -52)])
        shape(); ink(ctx, "leather", lw)
        shape(8)
        ink(ctx, col, lw * .5, shade=sh(lambda q: q.rectangle(14, -130, 60, 260), .22))
        for sy in (-1, 1):       # La Tene style curls
            for sx in (-1, 1):
                pts = [(sx * (20 - (15 - i * .8) * math.cos(i * .5)), sy * (-60 - (15 - i * .8) * math.sin(i * .5))) for i in range(15)]
                line(ctx, pts, dec, 5, True)
        line(ctx, [(0, -100), (0, 100)], "ink", 12)
        line(ctx, [(0, -100), (0, 100)], "wood_l", 5)
        ctx.new_path(); curve(ctx, [(0, -40), (16, -12), (16, 12), (0, 40), (-16, 12), (-16, -12)], True); ink(ctx, "wood_l", lw * .8)
        rrect(ctx, -31, -12, 62, 24, 11); ink(ctx, "iron", lw * .85, shade=sh(lambda c: c.rectangle(-40, 2, 80, 20), .25))
    ctx.restore()


# ------------------------------------------------------------------ head
MOUTHS = {"flat": ((-12, 0), (-6, .5), (0, 1), (7, 0), (13, -1)), "smirk": ((-13, 1), (-5, 4), (4, 5), (12, 1), (19, -5)),
          "frown": ((-15, 5), (-8, 0), (0, -2), (8, 0), (15, 5)), "wobble": ((-18, 4), (-8, -2), (2, 4), (11, -1), (19, 5)),
          "sad": ((-11, 3), (-6, 0), (0, -1), (6, 0), (11, 3)), "smile": ((-17, -4), (-9, 3), (0, 5), (9, 3), (17, -4))}


def blend_expr(a, b, u):
    """Blend two expressions (names or dicts); mouth shapes morph instead of jumping."""
    a, b = ({"open_mouth": 1, **(EXPR[q] if isinstance(q, str) else q)} for q in (a, b))
    u = clamp(u)
    e = {k: a[k] + (b[k] - a[k]) * u for k in ("brow", "lift", "open", "pupil", "open_mouth")}
    pa, pb = (MOUTHS.get(q["mouth"], None) if isinstance(q["mouth"], str) else q["mouth"] for q in (a, b))
    if pa and pb:
        e["mouth"] = tuple((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) for p, q in zip(pa, pb))
    else:
        first = u < .5
        e["mouth"] = (a if first else b)["mouth"]
        if (pa if first else pb) is None:          # open mouths shrink to a slit at the switch
            e["open_mouth"] = (a if first else b)["open_mouth"] * max(.06, abs(1 - 2 * u))
        elif first:
            e["open_mouth"] = 1
        if u in (0, 1):
            e["open_mouth"] = (a if first else b)["open_mouth"]
    return e


R = 66


def draw_face(ctx, o, e, turn, look, lw, detail, blink, sweat=0.0, mouth_t=0.0):
    fx = 15 * turn
    helm = o["head"] in ("montefortino", "coolus", "gallic")
    ey = 10 if helm else 0
    op = e["open"]
    for sx in (-1, 1):
        far = max(0.0, sx * turn)               # 0..1: how far this eye turns away
        x = fx + sx * 22 * (1 - .10 * far)
        rx, ry = 14.5 * (1 - .08 * far) * (1 + .1 * clamp((op - 1.1) / .15)), 18 * min(op, 1.35)
        ctx.new_path(); ell(ctx, x, ey, rx, ry); path = ctx.copy_path()
        src(ctx, "white"); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        pr = 8.4 * e["pupil"]
        px, py = x + look[0] * 8, ey + look[1] * 9
        if detail:
            ell(ctx, px, py, pr + 3.4); ink(ctx, "#8A5A2B", 1.6)
        ell(ctx, px, py, pr, pr * 1.12); ink(ctx, "ink", 0)
        ell(ctx, px - pr * .3, py - pr * .42, pr * .34); ink(ctx, "white", 0)
        b, up = max(0, e["brow"]) * .45, 12 * (1 - clamp(e["brow"] / 5))      # upper lid lowers on stern faces
        if up < 12:
            poly(ctx, [(x - 24, ey - 40), (x + 24, ey - 40), (x + 24, ey - 12 - up - sx * b), (x - 24, ey - 12 - up + sx * b)])
            src(ctx, "skin2"); ctx.fill()
        if blink > 0:                           # eyelid slides down
            yl = ey - ry + 2 * ry * min(blink, 1)
            ctx.rectangle(x - 30, ey - 50, 60, yl - ey + 50); src(ctx, "skin2"); ctx.fill()
            line(ctx, [(x - rx - 2, yl - 3), (x, yl + 2 * (1 - blink)), (x + rx + 2, yl - 3)], "ink", lw * .7, True)
        ctx.restore()
        ctx.new_path(); ctx.append_path(path); src(ctx, "ink"); ctx.set_line_width(lw * .62); ctx.stroke()
        by = ey - 25 + e["lift"]
        b = e["brow"]
        inner, outer = (x - sx * 15, by + b), (x + sx * 17, by - b * .35 + 1)
        mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 - 4)
        line(ctx, [inner, mid, outer], "ink", lw * 1.45, True)
        if detail:
            line(ctx, [(x - 11, ey + 26), (x, ey + 29), (x + 11, ey + 25)], mix("skin2", "ink", .35), lw * .4, True)
    if o.get("nose"):
        d = o.get("nose_dir", 1 if turn >= 0 else -1)      # pass nose_dir -1..1 to turn it smoothly
        line(ctx, [(fx + d * 1, ey + 6), (fx + d * 11, ey + 21), (fx + d * 9, ey + 27), (fx - d * 1, ey + 27)], "ink", lw * .6, True)
    if o.get("age"):
        for sx in (-1, 1):
            line(ctx, [(fx + sx * 19, ey + 31), (fx + sx * 25, ey + 39), (fx + sx * 24, ey + 48)], mix("skin2", "ink", .45), lw * .42, True)
    my = ey + (38 if o.get("nose") or helm else 34)
    m = e["mouth"]
    ms = o.get("moustache")
    if ms:
        my += 3
    if o.get("beard"):
        ctx.new_path()
        curve(ctx, [(-62, 14), (-58, 50), (-34, 80), (fx * .6, 96), (40, 78), (59, 48), (63, 12), (fx + 34, 22), (fx, my - 16), (fx - 36, 22)], True)
        ink(ctx, o["hair"], lw * .85, shade=sh(lambda c: c.rectangle(-90, 0, 52, 120), .18))
    if not isinstance(m, str) or m in MOUTHS:
        line(ctx, [(fx + a, my + b) for a, b in (MOUTHS[m] if isinstance(m, str) else m)], "ink", lw * .8, True)
    elif m == "grit":
        ctx.new_path(); rrect(ctx, fx - 18, my - 7, 36, 15, 6); ink(ctx, "white", lw * .7)
        for i in (-9, 0, 9):
            line(ctx, [(fx + i, my - 5), (fx + i, my + 6)], "ink", lw * .32)
    else:
        big = m in ("shout", "laugh")
        rx, ry = (18, 13 + 4 * mouth_t) if big else (11, 12 + 3 * mouth_t)
        mo = e.get("open_mouth", 1)             # 0..1+, blends a shut mouth into an open one
        rx, ry = rx * (.75 + .25 * mo), max(1.2, ry * mo)
        cy = my + 6
        ctx.new_path(); ell(ctx, fx, cy, rx, ry)
        def inside(c):
            sh(lambda q: ell(q, fx, cy + ry, rx * .8, ry * .7), 1, "#E0665F")(c)
            if big:
                sh(lambda q: q.rectangle(fx - 30, cy - ry - 2, 60, ry * .55), 1, "#FFFDF6")(c)
        ink(ctx, "#6B1524", lw * .75, shade=inside)
    if ms:
        L = 46 if ms == "long" else 20
        for sx in (-1, 1):
            ctx.new_path()
            curve(ctx, [(fx, my - 14), (fx + sx * 13, my - 15), (fx + sx * 27, my - 5), (fx + sx * (32 if L > 30 else 30), my - 10 + L),
                        (fx + sx * 24, my - 6 + L * .55), (fx + sx * 14, my - 4)], True)
            ink(ctx, o["hair"], lw * .75)
    if sweat:      # True/number = two fixed drops, or a list of (x, y, scale) to animate
        for x, y, k in (sweat if isinstance(sweat, (list, tuple)) else ((-50, -22, 1), (52, 20, .8))):
            curve(ctx, [(x, y - 15 * k), (x + 8 * k, y + 3 * k), (x, y + 10 * k), (x - 8 * k, y + 3 * k)], True)
            ink(ctx, "#A9DDF2", lw * .5)


def draw_head_back(ctx, o, lw, wind, hsh):
    """Head seen from behind: no face, hair or helmet only."""
    hd, hair = o["head"], o["hair"]
    helm = hd in ("montefortino", "coolus", "gallic")
    for sx in (-1, 1):
        ell(ctx, sx * 65, 8, 9, 14); ink(ctx, "skin2", lw * .8)
    ell(ctx, 0, 0, R); ink(ctx, "skin" if hd == "bald" else hair, lw, shade=hsh)
    if hd == "bald":
        curve(ctx, [(-66, -8), (-30, 14), (0, 18), (30, 14), (66, -8), (58, 36), (0, 56), (-58, 36)], True); ink(ctx, hair, lw * .9)
    elif hd in ("mane", "braids"):
        curve(ctx, [(0, -78), (-56, -56), (-80, 0), (-86 + wind * .5, 60), (-78 + wind, 100), (-50 + wind, 88), (-28 + wind, 112), (0 + wind, 92), (30 + wind, 112), (52 + wind, 88), (80 + wind, 98),
                    (84 + wind * .5, 56), (78, 0), (56, -56)], True); ink(ctx, hair, lw, shade=hsh)
        for x in (-38, 0, 38):
            line(ctx, [(x * .7, -50), (x, 10), (x * 1.05 + wind * .7, 74)], mix(hair, "ink", .4), lw * .5, True)
    elif hd == "spikes":
        poly(ctx, [(-56, 30), (-84, 34), (-70, 12), (-94, -6), (-72, -18), (-88, -46), (-62, -44), (-66, -80), (-42, -62), (-32, -102), (-12, -74), (8, -110), (20, -74), (46, -98), (46, -62), (74, -70), (64, -38), (92, -34), (74, -12), (92, 8), (70, 14), (80, 38), (56, 30),
                   (40, 62), (22, 46), (4, 70), (-14, 46), (-34, 64), (-40, 42)]); ink(ctx, hair, lw, shade=hsh)
        for q in ([(-20, -40), (-30, -76)], [(8, -44), (10, -84)], [(34, -36), (46, -70)], [(-40, -14), (-66, -26)], [(44, -8), (70, -18)], [(0, 20), (4, 50)]):
            line(ctx, q, mix(hair, "ink", .5), lw * .5)
    elif hd in ("laurel", "short", "topknot"):
        line(ctx, [(-40, 44), (-20, 52), (0, 46), (20, 52), (40, 44)], mix(hair, "ink", .4), lw * .5, True)
        if hd == "topknot":
            curve(ctx, [(-10, -64), (-24, -104), (0, -118), (24, -104), (10, -64)], True); ink(ctx, hair, lw)
        if hd == "laurel":
            for sgn in (1, -1):
                line(ctx, [(0, 2), (sgn * 12, 34 + 4), (sgn * 20 + wind * .3, 66)], "ink", 11, True); line(ctx, [(0, 2), (sgn * 12, 38), (sgn * 20 + wind * .3, 66)], "gold", 4.5, True)
                for i in range(6):
                    a = .1 + i * .25
                    ctx.save(); ctx.translate(sgn * 68 * math.cos(a), -18 + 20 * math.sin(a)); ctx.scale(sgn, 1); ctx.rotate(a * .55 - .5)
                    for off in (.5, -.5):
                        ctx.save(); ctx.rotate(off); ctx.new_path(); curve(ctx, [(-3, 0), (10, -8), (26, 0), (10, 8)], True); ink(ctx, "gold" if off < 0 else "#D9992B", lw * .55); ctx.restore()
                    ctx.restore()
    if helm:
        m = ("iron", "brass") if hd == "gallic" else ("bronze", "bronze_l")
        curve(ctx, [(-72, 4), (-88, 30), (0, 46), (88, 30), (72, 4)], True); ink(ctx, m[0], lw)
        ctx.move_to(-73, 6); ctx.curve_to(-78, -62, -42, -94, 0, -95); ctx.curve_to(42, -94, 78, -62, 73, 6); ctx.curve_to(40, 20, -40, 20, -73, 6); ctx.close_path(); ink(ctx, m[0], lw, shade=hsh)
        line(ctx, [(-73, 2), (0, 13), (73, 2)], m[1], lw, True)
        draw_crest(ctx, o, lw, wind)
        ell(ctx, 0, -98, 10, 8); ink(ctx, m[1], lw * .85)
        if hd == "montefortino" and not o.get("crest"):
            curve(ctx, [(-7, -94), (-18 + wind * .3, -50), (-15 + wind * .6, 0), (wind * .6, 22), (15 + wind * .6, 0), (16 + wind * .3, -50), (7, -94)], True); ink(ctx, "crimson_d", lw)


def draw_crest(ctx, o, lw, wind=0):
    """Officer's crest: a fan of horsehair across the helmet."""
    if not o.get("crest"):
        return
    pts = [(-62, -78)]
    for i in range(13):
        a = math.pi * (1.0 - i / 12)
        pts.append((math.cos(a) * 82 + wind * .15, -84 - math.sin(a) * 62 + (6 if i % 2 else 0)))
    poly(ctx, pts + [(62, -78), (0, -98)]); ink(ctx, o["crest"], lw, shade=sh(lambda c: c.rectangle(-120, -200, 84, 200)))
    for i in range(1, 8):
        a = math.pi * i / 8
        line(ctx, [(math.cos(a) * 46, -92 - math.sin(a) * 12), (math.cos(a) * 72, -86 - math.sin(a) * 50)], mix(o["crest"], "ink", .35), lw * .45)


def draw_head(ctx, o, expr, turn=1.0, look=(.35, 0), lw=7, detail=False, blink=0.0, sweat=0.0, wind=0.0, mouth_t=0.0):
    e = EXPR[expr] if isinstance(expr, str) else expr
    hd, hair = o["head"], o["hair"]
    d = 1 if turn >= 0 else -1
    k = abs(turn)
    hsh = sh(lambda c: c.rectangle(-140, -140, 100, 300), .16)
    ctx.new_path()
    if o.get("back"):
        return draw_head_back(ctx, o, lw, wind, hsh)
    # --- behind the head
    if hd == "mane":
        curve(ctx, [(-10, -72), (-62, -44), (-82, 6), (-88 + wind * .5, 50), (-100 + wind, 88), (-80 + wind, 84), (-74 + wind, 106), (-54 + wind * .6, 86), (-36, 100), (-20, 78),
                    (36, 78), (50, 96), (60 + wind * .2, 82), (82 + wind * .2, 90), (76 + wind * .1, 48), (72, 0), (50, -52)], True)
        ink(ctx, mix(hair, "ink", .22), lw)
    if hd == "montefortino" and not o.get("crest"):
        curve(ctx, [(0, -98), (-30 + wind * .3, -122), (-64 + wind * .6, -114), (-90 + wind, -80), (-97 + wind, -34), (-82 + wind * .6, -46), (-66 + wind * .3, -62), (-34, -76)], True)
        ink(ctx, "crimson_d", lw)
    if hd == "gallic":
        for sx in (-1, 1):
            tube(ctx, [(sx * 56, 24), (sx * 68 + wind * .3, 60), (sx * 62 + wind * .5, 94)], hair, 15, lw)
    # --- skull
    ctx.new_path(); ell(ctx, 0, 0, R)
    def shade(c):
        c.new_path(); c.rectangle(-R * 2, -R * 2, R * 4, R * 4); ell(c, 9 + (15 * d - 9) * clamp((k - .3) / .4), -7, R * 1.02)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); src(c, "#8A3A2A", .27); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    ink(ctx, "skin", lw, shade=shade)
    if o.get("firelight"):       # torch light on both cheeks
        ctx.save(); ctx.new_path(); ell(ctx, 0, 0, R - lw * .5); ctx.clip()
        for sx in (-1, 1):
            ctx.new_path()
            pts = [(sx * R * math.cos(q), R * math.sin(q)) for q in np.linspace(-1.2, 1.35, 24)]
            pts += [(sx * (R * .80 * math.cos(q) + 2), R * math.sin(q)) for q in np.linspace(1.35, -1.2, 24)]
            poly(ctx, pts); src(ctx, "#FF8A2A", .62 * o["firelight"]); ctx.fill()
        ctx.restore()
    if hd in ("laurel", "spikes", "bald", "short", "topknot", "braids"):
        for sx in ((-1, 1) if k < .3 else (-1,)):
            ctx.new_path(); ell(ctx, sx * 64, 10, 10, 15); ink(ctx, "skin2", lw * .8)
            line(ctx, [(sx * 65, 4), (sx * 61, 11), (sx * 65, 16)], "ink", lw * .45, True)
    draw_face(ctx, o, e, turn, look, lw, detail, blink, sweat, mouth_t)
    fx = 15 * turn
    ctx.new_path()
    # --- headgear
    if hd in ("montefortino", "coolus"):
        for sx, w in ((-1, 18), (1, 8 if k > .3 else 18)):     # cheek guards
            x = sx * 62
            curve(ctx, [(x, -16), (x - sx * w, -16), (x - sx * (w + 3), 12), (x - sx * (w - 2), 30), (x - sx * (w - 2), 50), (x - sx * 4, 36), (x + sx * 5, 8)], True)
            ink(ctx, "bronze", lw * .85, shade=sh(lambda c: c.rectangle(-90, -40, 36, 120)))
        curve(ctx, [(-62, -22), (-88, -8), (-98, 8), (-80, 10), (-58, 2)], True); ink(ctx, "bronze", lw * .85)
        ctx.new_path(); ctx.move_to(-72, -12)
        ctx.curve_to(-76, -66, -40, -92, 2, -94); ctx.curve_to(44, -92, 78, -62, 72, -12)
        ctx.curve_to(40, -24, -34, -24, -72, -12); ctx.close_path()
        ink(ctx, "bronze", lw, shade=lambda c: (hsh(c), sh(lambda q: ell(q, 28, -62, 15, 8, .5), .75, "#FBE2AE")(c)))
        ctx.move_to(-74, -10); ctx.curve_to(-34, -25, 40, -25, 74, -10); ctx.line_to(74, -21); ctx.curve_to(40, -37, -34, -37, -74, -21); ctx.close_path()
        ink(ctx, "bronze_l", lw * .7)
        draw_crest(ctx, o, lw, wind)
        ell(ctx, 0, -99, *((11, 9) if hd == "montefortino" else (8, 7))); ink(ctx, "bronze_l", lw * .85)
    elif hd == "gallic":
        for sx, w in ((-1, 16), (1, 7 if k > .3 else 16)):
            x = sx * 62
            curve(ctx, [(x + sx * 4, -14), (x - sx * w, -14), (x - sx * w, 20), (x - sx * 6, 40), (x + sx * 4, 14)], True)
            ink(ctx, "iron_d", lw * .85)
        ctx.move_to(-73, -12); ctx.curve_to(-74, -76, -24, -88, 0, -106); ctx.curve_to(24, -88, 74, -76, 73, -12)
        ctx.curve_to(40, -24, -34, -24, -73, -12); ctx.close_path()
        ink(ctx, "iron", lw, shade=hsh)
        ctx.move_to(-76, -8); ctx.curve_to(-34, -24, 40, -24, 76, -8); ctx.line_to(75, -23); ctx.curve_to(40, -38, -34, -38, -75, -23); ctx.close_path()
        ink(ctx, "brass", lw * .7)
        ell(ctx, 0, -107, 8); ink(ctx, "brass", lw * .8)
    elif hd == "laurel":
        # short hair combed forward, thinning at the temples
        ctx.move_to(-69, 2); ctx.curve_to(-80, -50, -40, -80, 2, -78); ctx.curve_to(44, -80, 76, -50, 69, -2)
        ctx.curve_to(66, -14, 62, -22, 56, -30)
        for dx, yy in ((36, -47), (27, -43), (18, -51), (9, -43), (-1, -51), (-10, -43), (-19, -51), (-29, -44), (-38, -47)):
            ctx.line_to(fx * .6 + dx, yy)
        ctx.curve_to(-54, -34, -60, -20, -58, 0); ctx.close_path()
        ink(ctx, hair, lw, shade=hsh)
        for sgn in (1, -1):      # gold laurel wreath: leaves climbing each side
            for i in range(6):
                a = .02 + i * .235
                ctx.save(); ctx.translate(sgn * 70 * math.cos(a), -32 - 32 * math.sin(a)); ctx.scale(sgn, 1); ctx.rotate(-(a + 1.15))
                for off in (.5, -.5):
                    ctx.save(); ctx.rotate(off)
                    ctx.new_path(); curve(ctx, [(-3, 0), (10, -8), (26, 0), (10, 8)], True); ink(ctx, "gold" if off < 0 else "#D9992B", lw * .55)
                    ctx.restore()
                ctx.restore()
    elif hd == "mane":
        ctx.move_to(-72, 44); ctx.curve_to(-88, -40, -50, -84, 4, -80); ctx.curve_to(52, -80, 82, -40, 70, 20)
        ctx.curve_to(66, -6, 58, -24, fx + 30, -36); ctx.curve_to(fx + 18, -42, fx + 6, -46, fx, -54)
        ctx.curve_to(fx - 10, -40, fx - 30, -34, -48, -20); ctx.curve_to(-58, -8, -56, 14, -66, 46); ctx.close_path()
        ink(ctx, hair, lw, shade=hsh)
        for a in ([(-40, -62), (-58, -42), (-66, -14)], [(36, -64), (54, -46), (62, -22)], [(-16, -70), (-32, -56), (-42, -38)]):
            line(ctx, a, mix(hair, "ink", .4), lw * .5, True)
    elif hd == "spikes":   # lime-washed hair, combed stiffly back from the forehead
        tips = [(38, -98), (-6, -119), (-52, -117), (-92, -96), (-117, -60), (-121, -18), (-104, 24)]
        ctx.move_to(62, -24)
        prev = (62, -24)
        for i, (tx, ty) in enumerate(tips):
            an = math.radians(-58 - i * 21.5)          # valley on the skull between two locks
            vx, vy = 72 * math.cos(an), 72 * math.sin(an)
            ctx.curve_to(prev[0] + (4 if i == 0 else 0), prev[1] - 28 + i * 5, tx + 24, ty + 8 - i * 2, tx + wind * .3, ty)
            ctx.curve_to(tx + 20, ty + 14, vx - 2, vy - 4, vx, vy)
            prev = (vx, vy)
        ctx.line_to(-62, 26); ctx.curve_to(-56, 0, -50, -22, -30, -34); ctx.curve_to(0, -46, 34, -42, 62, -24); ctx.close_path()
        ink(ctx, hair, lw, shade=lambda c: sh(lambda q: oval_long(q, 78, 74, 2), .38, "#8A5A2B")(c))
        for q in ([(28, -48), (18, -70), (2, -88)], [(-2, -50), (-22, -70), (-44, -88)], [(-30, -40), (-56, -58), (-78, -68)], [(-48, -20), (-70, -30), (-94, -32)]):
            line(ctx, q, mix(hair, "ink", .55), lw * .5, True)
    elif hd == "braids":   # centre parting, two long braids
        for sx in (-1, 1):
            q = [(sx * 60, 16), (sx * 66 + wind * .2, 56), (sx * 58 + wind * .4, 104)]
            tube(ctx, q, hair, 17, lw)
            for yy in (44, 66, 88):
                line(ctx, [(sx * 64 - 9 + wind * .3, yy), (sx * 62 + 8 + wind * .3, yy + 7)], mix(hair, "ink", .45), lw * .5)
        ctx.move_to(-70, 22); ctx.curve_to(-86, -44, -46, -84, 0, -80); ctx.curve_to(46, -84, 86, -44, 70, 22)
        ctx.curve_to(62, -14, fx + 34, -34, fx, -56); ctx.curve_to(fx - 34, -34, -58, -14, -70, 22); ctx.close_path(); ink(ctx, hair, lw, shade=hsh)
        line(ctx, [(fx, -56), (0, -78)], mix(hair, "ink", .45), lw * .5)
    elif hd == "bald":     # older man: hair only round the sides
        for sx in (-1, 1):
            curve(ctx, [(sx * 60, -32), (sx * 78, -22), (sx * 80, 6), (sx * 70, 24), (sx * 60, 6), (sx * 62, -14)], True); ink(ctx, hair, lw * .9)
        ell(ctx, 20, -48, 11, 5, .4); ink(ctx, mix("skin", "white", .7), 0)
    elif hd in ("short", "topknot"):
        if hd == "topknot":
            curve(ctx, [(-22, -74), (-40, -104 + wind * .1), (-72 + wind * .4, -108), (-92 + wind, -78), (-70 + wind * .4, -84), (-44, -62)], True); ink(ctx, hair, lw)
            line(ctx, [(-40, -76), (-22, -84)], "ink", 15); line(ctx, [(-40, -76), (-22, -84)], "gold", 7)
        curve(ctx, [(-70, 10), (-76, -30), (-50, -68), (-8, -82), (40, -74), (70, -36), (70, -8), (60, -22), (48, -38), (34, -26), (20, -42), (2, -30), (-14, -44), (-32, -30), (-52, -22), (-58, 4)], True)
        ink(ctx, hair, lw, shade=hsh)


# ------------------------------------------------------------------ hand-held items (front hand)
def draw_item(ctx, kind, q, lw=7):
    if not kind:
        return
    ctx.save(); ctx.translate(*q)
    ctx.new_path()
    if kind == "scroll":
        ctx.translate(3, 0); ctx.rotate(.22)
        rrect(ctx, -12, -42, 24, 84, 5); ink(ctx, "#F3E3B8", lw * .85, shade=sh(lambda c: c.rectangle(3, -50, 20, 100), .16))
        for yy in (-46, 46):
            ctx.new_path(); rrect(ctx, -8, yy - 5, 16, 10, 4); ink(ctx, "leather", lw * .7)
    elif kind == "scroll_open":
        ctx.translate(18, -8); ctx.rotate(-.06)
        poly(ctx, [(-46, -44), (44, -44), (44, 46), (-46, 46)]); ink(ctx, "#F3E3B8", lw * .85)
        for i in range(5):
            line(ctx, [(-32, -28 + i * 14), (30 - (i % 3) * 9, -28 + i * 14)], "#9A7B52", 3.5)
        for yy in (-46, 48):
            ctx.new_path(); rrect(ctx, -54, yy - 8, 106, 16, 7); ink(ctx, "#E2CB95", lw * .8)
    elif kind == "bowl":
        ctx.translate(14, -10)
        ell(ctx, 0, -4, 30, 9); ink(ctx, "#E8C877", lw * .8)
        curve(ctx, [(-31, -4), (-24, 18), (0, 26), (24, 18), (31, -4), (0, 4)], True); ink(ctx, "#A8693C", lw * .85)
    elif kind == "flask":
        ctx.translate(12, 0)
        tube(ctx, [(0, -30), (0, -16)], "leather", 10, lw * .7, False)
        ell(ctx, 0, 8, 26); ink(ctx, "#A8693C", lw * .85, shade=sh(lambda c: c.rectangle(4, -30, 40, 70)))
        line(ctx, [(-22, -2), (0, -26), (22, -2)], "leather_d", 4, True)
    elif kind == "pen":
        line(ctx, [(-8, 14), (18, -36)], "ink", 11); line(ctx, [(-8, 14), (18, -36)], "#E8D9A8", 5)
    ctx.restore()


# ------------------------------------------------------------------ whole figure
def draw_figure(ctx, kind, x, y, h=400, facing=1, pose="stand", expr="calm", lw=7, t=0.0, detail=False, sweat=0.0, mouth_t=0.0, **over):
    """Draw one figure. (x, y) = ground point between the feet, h = height in px.

    pose: name or dict (see BASE); `over` replaces outfit keys, e.g. weapon="torch", shield=None.
    t drives idle motion (breathing, flags, flames)."""
    o = {**OUTFITS[kind], **over}
    p = get_pose(pose)
    s = h / 400
    ctx.save()
    ctx.translate(x, y); ctx.scale(s * facing, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path()
    br = math.sin(t * 2.4) * 1.6
    lean, bob, wind = p["lean"], p["bob"] + br, p["wind"]
    hip = (lean * .1, -112 + bob)
    ch = (lean, -232 + bob)
    c0 = ch[0]
    head = (lean * 1.35 + 4 * p["turn"] + p["hx"], -312 + bob * 1.2 + p["hy"])
    shb, shf = (c0 - 31, ch[1] + 10), (c0 + 31, ch[1] + 10)
    # cloak behind everything
    def cloak_back():
        cl = o["cloak"]
        b = min(-44 + bob, -14) if bob < 30 else -14
        pts = [(c0 - 34, ch[1] - 6), (c0 - 62, ch[1] + 50), (-88 + wind * .6, -110), (-102 + wind, b), (-70 + wind, b + 10), (-40 + wind * .8, b - 2), (-8 + wind * .6, b + 12),
               (28 + wind * .4, b), (66 + wind * .2, b + 8), (78 + wind * .1, -110), (c0 + 58, ch[1] + 50), (c0 + 34, ch[1] - 6)]
        if p["flutter"]:       # a wave travels along the hem
            k = (0, .1, .45, 1, 1, .85, .7, .55, .45, .25, .05, 0)
            pts = [(q[0] + p["flutter"] * k[i] * math.sin(t * 7 - i * .55), q[1] + p["flutter"] * .6 * k[i] * math.sin(t * 7 - i * 1.15)) for i, q in enumerate(pts)]
        curve(ctx, pts, True); ink(ctx, cl, lw, shade=sh(lambda c: c.rectangle(-48, -250, 104, 260), .28))
        for q in ([(-62 + wind * .5, -150), (pts[3][0] * .72, pts[4][1] - 8)], [(60, -150), (56 + wind * .2, b + 2)]):
            line(ctx, q, mix(cl, "ink", .45), lw * .6)
        if o.get("back"):
            line(ctx, [(c0 + 4, ch[1] + 40), (-4 + wind * .5, b - 6)], mix(cl, "ink", .45), lw * .6)
    back = o.get("back")
    if o.get("cloak") and not back:
        cloak_back()
    # legs
    bare = o["legs"] == "bare"
    for side in (("b",) if o.get("ride") else ("b", "f")):
        fx, fy = p["foot_" + side]
        hx = hip[0] + (15 if side == "f" else -15)
        knee, foot = ik((hx, hip[1]), (fx, fy - 15), 53, 52, -1)
        if bare:
            line(ctx, [(hx, hip[1]), knee, foot], "ink", 13, True)
        else:
            tube(ctx, [(hx, hip[1]), knee, foot], check_pattern(*o["legs"]), 29, lw)
        ctx.save(); ctx.translate(*foot)      # shoe
        bc = o.get("boots", "leather")
        ctx.new_path(); curve(ctx, [(-13, -6), (10, -7), (30, 5), (31, 14), (-14, 14)], True); ink(ctx, bc, lw * .85)
        if bare:
            for yy in (-13, -25):        # sandal straps round the shin
                line(ctx, [(-9, yy), (8, yy - 3)], "ink", 9); line(ctx, [(-8, yy), (7, yy - 3)], mix(bc, "wood_l", .5), 4.5)
        ctx.restore()

    def arm(side):
        sx, sy = shb if side == "b" else shf
        hx, hy = p["hand_" + side]
        el, hand = ik((sx, sy), (hx + lean * .6, hy + bob), 50, 52, 1 if side == "b" else -1)
        if o["sleeve"] == "long":
            tube(ctx, [(sx, sy), el, hand], o["tunic"], 21, lw)
        else:
            line(ctx, [(sx, sy), el, hand], "ink", 12.5, True)
            m = (sx + (el[0] - sx) * .74, sy + (el[1] - sy) * .74)
            tube(ctx, [(sx, sy), m], o["tunic"], 24, lw, False)
        return hand

    def hand_dot(q):
        ctx.new_path(); ell(ctx, *q, 13.5); ink(ctx, "skin", lw * .85)

    over = p["over"] > .02
    hf = ik(shf, (p["hand_f"][0] + lean * .6, p["hand_f"][1] + bob), 50, 52, -1)[1] if over else arm("f")
    tube(ctx, [(c0, ch[1] + 6), (head[0], head[1] + 30)], "skin2", 30, lw, False)      # neck: only shows when the head lifts
    if back and o["shield"]:
        draw_shield(ctx, o["shield"], hf[0] + 4, hf[1] + 16, p["shield_rot"], lw, 1.0, "leather", "#9A6A3F")
    # torso
    hem = -84 + bob
    ctx.new_path()
    if o["body"] in ("mail", "cuirass"):       # tunic skirt below the armour
        poly(ctx, [(hip[0] - 33, -128 + bob), (hip[0] - 48, hem + 2), (hip[0] - 16, hem + 8), (hip[0] + 16, hem + 8), (hip[0] + 48, hem + 2), (hip[0] + 33, -128 + bob)])
        ink(ctx, o["tunic"], lw, shade=sh(lambda c: c.rectangle(-70, -140, 52, 90)))
        if o["body"] == "cuirass":      # leather strips
            for i in range(6):
                rrect(ctx, hip[0] - 49 + i * 16.8, -132 + bob, 14, 40, 5); ink(ctx, "leather", lw * .6)
    low = {"mail": -106 + bob, "cuirass": -122 + bob, "cloth": hem, "bare": -128 + bob, "dress": -26 + min(bob, 0) * .3}[o["body"]]
    flare = {"mail": 43, "cuirass": 37, "cloth": 50, "bare": 38, "dress": 62}[o["body"]]
    def body():
        ctx.new_path()
        ctx.move_to(c0 - 24, ch[1] - 9); ctx.curve_to(c0 - 42, ch[1] - 6, c0 - 42, ch[1] + 14, c0 - 38, ch[1] + 30)
        ctx.curve_to(hip[0] * .5 + c0 * .5 - 33, -170 + bob, hip[0] - 36, -150 + bob, hip[0] - flare, low)
        ctx.curve_to(hip[0] - 15, low + 9, hip[0] + 15, low + 9, hip[0] + flare, low)
        ctx.curve_to(hip[0] + 36, -150 + bob, hip[0] * .5 + c0 * .5 + 33, -170 + bob, c0 + 38, ch[1] + 30)
        ctx.curve_to(c0 + 42, ch[1] + 14, c0 + 42, ch[1] - 6, c0 + 24, ch[1] - 9)
        ctx.close_path()
    tsh = sh(lambda c: c.rectangle(c0 - 80, -300, 62, 260), .22)
    body()
    dk = mix("bronze", "ink", .6)
    if o["body"] == "mail":
        ink(ctx, mail_pattern(), lw, shade=tsh)
        for sx in (-1, 1):      # shoulder doubling
            curve(ctx, [(c0 + sx * 8, ch[1] - 8), (c0 + sx * 38, ch[1] - 2), (c0 + sx * 38, ch[1] + 30), (c0 + sx * 14, ch[1] + 34)], True); ink(ctx, mail_pattern(), lw * .7)
        line(ctx, [(c0 - 10, ch[1] + 22), (c0 + 10, ch[1] + 22)], "brass", 6)
    elif o["body"] == "cuirass":
        ink(ctx, "bronze", lw, shade=tsh)
        line(ctx, [(c0 - 24, ch[1] + 42), (c0 - 12, ch[1] + 50), (c0, ch[1] + 43), (c0 + 12, ch[1] + 50), (c0 + 24, ch[1] + 42)], dk, lw * .6, True)
        line(ctx, [(c0, ch[1] + 46), (c0, ch[1] + 86)], dk, lw * .5)
        for yy in (62, 76):
            line(ctx, [(c0 - 14, ch[1] + yy), (c0 + 14, ch[1] + yy)], dk, lw * .42)
        ctx.new_path(); rrect(ctx, hip[0] - 35, -142 + bob, 70, 15, 6); ink(ctx, "crimson_d", lw * .7)
        ell(ctx, hip[0], -134 + bob, 9); ink(ctx, "gold", lw * .6)
    elif o["body"] == "bare":      # bare-chested fighter: trousers come up to the belt
        ctx.new_path(); poly(ctx, [(hip[0] - 37, -146 + bob), (hip[0] + 37, -146 + bob), (hip[0] + 36, -100 + bob), (hip[0], -90 + bob), (hip[0] - 36, -100 + bob)]); ink(ctx, check_pattern(*o["legs"]), lw)
        body(); ink(ctx, "skin", lw, shade=tsh)
        for sx in (-1, 1):
            line(ctx, [(c0 + sx * 5, ch[1] + 44), (c0 + sx * 16, ch[1] + 49), (c0 + sx * 27, ch[1] + 42)], mix("skin2", "ink", .5), lw * .5, True)
    else:
        ink(ctx, o["tunic"], lw, shade=tsh)
        ctx.save(); body(); ctx.clip()
        line(ctx, [(hip[0] - 54, low - 8), (hip[0], low + 1), (hip[0] + 54, low - 8)], "#F0DFA6", 7, True)
        ctx.restore(); body(); ink(ctx, None, lw)
    if o.get("belt"):
        bx = hip[0] * .8 + c0 * .2
        poly(ctx, [(bx - 36, -152 + bob), (bx + 36, -152 + bob), (bx + 38, -138 + bob), (bx - 38, -138 + bob)]); ink(ctx, "leather", lw * .7)
        rrect(ctx, bx - 9, -155 + bob, 18, 20, 4); ink(ctx, "brass", lw * .7)
    # cloak front
    if back and o.get("cloak"):
        cloak_back()
    if o.get("fur"):
        pts = []
        for i in range(23):
            a = math.pi * i / 22
            r = 1 if i % 2 else 1.2
            pts.append((c0 - math.cos(a) * 56 * r, ch[1] - 6 + math.sin(a) * 32 * r))
        poly(ctx, pts + [(c0 + 42, ch[1] - 26), (c0 - 42, ch[1] - 26)]); ink(ctx, "fur", lw, shade=sh(lambda c: c.rectangle(c0 - 90, -300, 66, 120)))
    elif o.get("cloak") and not back:
        cl = o["cloak"]
        curve(ctx, [(c0 - 46, ch[1] + 16), (c0 - 34, ch[1] - 12), (c0, ch[1] - 14), (c0 + 36, ch[1] - 12), (c0 + 50, ch[1] + 12), (c0 + 30, ch[1] + 20), (c0 - 6, ch[1] + 30), (c0 - 32, ch[1] + 34)], True)
        ink(ctx, cl, lw, shade=sh(lambda c: c.rectangle(c0 - 90, -300, 60, 120)))
        line(ctx, [(c0 - 26, ch[1] + 22), (c0 + 6, ch[1] + 14), (c0 + 32, ch[1] + 4)], mix(cl, "ink", .5), lw * .5, True)
        ctx.new_path(); ell(ctx, c0 + 32, ch[1] + 10, 10); ink(ctx, "gold", lw * .7)
    if o.get("torc") and not back:
        curve(ctx, [(c0 - 30, ch[1] - 14), (c0 - 20, ch[1] + 6), (c0, ch[1] + 12), (c0 + 20, ch[1] + 6), (c0 + 30, ch[1] - 14)])
        src(ctx, "ink"); ctx.set_line_width(20); ctx.stroke_preserve(); src(ctx, "gold"); ctx.set_line_width(10); ctx.stroke()
        for sx in (-1, 1):
            ell(ctx, c0 + sx * 9, ch[1] + 13, 8); ink(ctx, "gold", lw * .7)
    elif not o.get("cloak") and o["body"] != "bare":
        tube(ctx, [(c0 - 18, ch[1] - 6), (c0, ch[1] + 2), (c0 + 18, ch[1] - 6)], "crimson_l" if o["tunic"] == "tunic_r" else o["tunic"], 9, lw * .8)
    # weapon arm: always in front of the body and behind the head, so blends never pop
    _, hb = ik(shb, (p["hand_b"][0] + lean * .6, p["hand_b"][1] + bob), 50, 52, 1)
    draw_weapon(ctx, o["weapon"], *hb, p["weapon"], lw * .85, t)
    hand_dot(arm("b"))
    # head
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(p["tilt"]))
    draw_head(ctx, o, expr, p["turn"], p["look"], lw, detail, p["blink"], sweat, wind, mouth_t)
    ctx.restore()
    if LOG is not None and not back:
        log_box(ctx, "face", o.get("name", kind), head[0] - 62, head[1] - 46, head[0] + 62, head[1] + 62)
    if over:
        arm("f")
    if back and o["shield"]:
        pass
    elif o["shield"]:
        draw_shield(ctx, o["shield"], hf[0] + 4, hf[1] + 16, p["shield_rot"], lw, 1.0, o.get("shield_col"), o.get("shield_dec", "#F0DFA6"))
    else:
        draw_item(ctx, o.get("item"), hf, lw)
        hand_dot(hf)
    ctx.restore()


# ------------------------------------------------------------------ sprites (cached figures for crowds)
SPRITE_BUDGET = 1100 * 2 ** 20            # bytes of cached figures per process (4 render workers must fit in 15 GB)
_sprites, _sprite_bytes = OrderedDict(), 0


def sprite_cache(fn):
    """Like lru_cache, but all figure caches share one memory budget: big crowds of big figures used to fill the machine."""
    def get(*key):
        global _sprite_bytes
        k = (fn.__name__, key)
        if k in _sprites:
            _sprites.move_to_end(k)
            return _sprites[k][0]
        v = fn(*key)
        s = v[0] if isinstance(v, tuple) else v
        size = s.get_stride() * s.get_height()
        _sprites[k] = (v, size)
        _sprite_bytes += size
        while _sprite_bytes > SPRITE_BUDGET and len(_sprites) > 1:
            _sprite_bytes -= _sprites.popitem(last=False)[1][1]
        return v

    def clear():
        global _sprite_bytes
        _sprites.clear(); _sprite_bytes = 0
    get.cache_clear = clear
    return get


@sprite_cache
def _sprite(kind, px, facing, pose, expr, lw, over, tint, rim, ss):
    w, h = int(px * 2.2 * ss) + 4, int(px * 2.1 * ss) + 4
    ox, oy = w / ss / 2, px * 1.8
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    s.set_device_scale(ss, ss)
    c = cairo.Context(s)
    draw_figure(c, kind, ox, oy, px, facing, dict(pose) if isinstance(pose, tuple) else pose, expr, lw, **dict(over))
    if tint:
        c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(*rgba(tint[0], tint[1])); c.paint()
    if rim:
        out = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        out.set_device_scale(ss, ss)
        q = cairo.Context(out)
        for i in range(16):
            a = i * math.pi / 8
            src(q, rim[0]); q.mask_surface(s, rim[1] * math.cos(a), rim[1] * math.sin(a))
        q.set_source_surface(s, 0, 0); q.paint()
        s = out
    return s, ox, oy


def sprite(cv, kind, x, y, h, facing=1, pose="stand", expr="calm", lw=7, tint=None, rim=None, alpha=1.0, **over):
    """Like draw_figure but cached: fast for crowds. tint=(color, amount), rim=(color, px)."""
    if isinstance(pose, dict):
        pose = tuple(sorted(pose.items()))
    s, ox, oy = _sprite(kind, round(h), facing, pose, expr, lw, tuple(sorted(over.items())), tint, rim, cv.ss)
    cv.ctx.set_source_surface(s, x - ox, y - oy)
    cv.ctx.paint_with_alpha(alpha)


def formation(cv, kind, x, y, cols, rows, h, dx=None, dy=None, facing=1, pose="guard", expr="stern", seed=1, jitter=0.0, **kw):
    """Block of troops, back row first. (x, y) = front-row centre ground point."""
    rnd = random.Random(seed)
    dx, dy = dx or h * .42, dy or h * .2
    kinds = kind if isinstance(kind, (list, tuple)) else [kind]
    for r in range(rows - 1, -1, -1):
        for q in range(cols):
            px = x + (q - (cols - 1) / 2) * dx + (r % 2) * dx * .5 + rnd.uniform(-1, 1) * jitter * dx
            sprite(cv, kinds[rnd.randrange(len(kinds))], px, y - r * dy + rnd.uniform(-1, 1) * jitter * dy, h, facing, pose, expr, **kw)


# ------------------------------------------------------------------ horse and props
def draw_horse(ctx, x, y, h, facing=1, phase=None, col="#8A5A3A", deco=False, rider=None, rider_kw=None, lw=7, t=0.0):
    """Horse (no saddle horn, no stirrups: this is 52 BC). h = height of a standing man at this scale.
    phase: None = standing, 0..1 = gallop loop. rider = outfit name, rider_kw = draw_figure arguments."""
    s = h / 400
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    go = phase is not None
    w = 2 * math.pi * (phase or 0)
    bob = (-10 * math.sin(w) if go else math.sin(t * 2) * 1.5)
    rock = (.05 * math.cos(w) if go else 0)
    dark = mix(col, "ink", .28)
    mane = mix(col, "ink", .62)
    def leg(hx, off, c, front):
        sx, ly = (hx + 72 * math.sin(w + off), -48 * max(0, math.cos(w + off))) if go else (hx, 0)
        k, f = ik((hx, -168 + bob), (sx, -14 + ly), 82, 80, 1 if front else -1)
        tube(ctx, [(hx, -168 + bob), k, f], c, 24, lw); ctx.new_path()
        poly(ctx, [(f[0] - 15, f[1] - 2), (f[0] + 13, f[1] - 2), (f[0] + 18, 14 + f[1]), (f[0] - 17, 14 + f[1])]); ink(ctx, "ink", lw * .5)
    leg(-74, 2.6, dark, False); leg(98, .5, dark, True)
    sw = 14 * math.sin(w + 1) if go else 5 * math.sin(t * 1.7)
    ctx.save(); ctx.translate(0, bob); ctx.rotate(rock)
    curve(ctx, [(-120, -228), (-158, -222 - abs(sw)), (-186 - sw, -160), (-176 - sw, -96), (-158 - sw * .5, -128), (-136, -182)], True); ink(ctx, mane, lw)
    ctx.restore()
    leg(-98, 2.1, col, False); leg(74, 0, col, True)
    ctx.save(); ctx.translate(0, bob); ctx.rotate(rock)
    curve(ctx, [(-128, -212), (-96, -246), (-30, -236), (40, -240), (92, -262), (128, -330), (150, -352), (176, -344), (168, -290), (140, -226), (122, -172), (60, -146), (-50, -148), (-112, -158)], True)
    ink(ctx, col, lw, shade=sh(lambda c: ell(c, 0, -128, 150, 46), .22))
    curve(ctx, [(138, -352), (164, -374), (196, -358), (236, -312), (238, -290), (218, -282), (188, -300), (160, -306)], True); ink(ctx, col, lw)
    for q in (0, 16):
        poly(ctx, [(146 + q, -362), (150 + q, -396), (166 + q, -366)]); ink(ctx, col, lw * .8)
    ell(ctx, 186, -334, 6); ink(ctx, "ink", 0); ell(ctx, 226, -298, 3.5); ink(ctx, "ink", 0)
    curve(ctx, [(140, -372), (112, -352), (92, -304), (70, -256), (96, -262), (118, -296), (134, -336)], True); ink(ctx, mane, lw)
    line(ctx, [(196, -358), (190, -300)], "leather_d", 5); line(ctx, [(218, -322), (206, -288)], "leather_d", 5); line(ctx, [(208, -300), (110, -262), (40, -262)], "leather_d", 5, True)
    cl = "#B9852F" if deco else "#6B5B45"
    ctx.new_path(); curve(ctx, [(-48, -248), (0, -240), (46, -248), (52, -196), (0, -184), (-54, -196)], True); ink(ctx, cl, lw * .9)
    if deco:
        line(ctx, [(-50, -202), (0, -190), (50, -202)], "gold", 6, True)
        for q in ((112, -250), (124, -214), (116, -180)):
            ell(ctx, *q, 10); ink(ctx, "gold", lw * .7)
        for i in range(4):
            ell(ctx, -60 - i * 18, -196 + i * 2, 7); ink(ctx, "gold", lw * .6)
    ctx.restore()
    if rider:
        kw = dict(rider_kw or {})
        ps = {**get_pose(kw.pop("pose", "hold")), "foot_b": (34, -18), "foot_f": (30, -18)}
        draw_figure(ctx, rider, -2, -126 + bob, 400, 1, ps, kw.pop("expr", "stern"), lw, t=t, ride=True, **kw)
    ctx.restore()


def sack(ctx, x, y, s=1.0, lw=5):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.new_path()
    curve(ctx, [(-44, 0), (-52, -40), (-30, -74), (-10, -82), (12, -82), (32, -74), (52, -38), (44, 0), (0, 5)], True); ink(ctx, "#CDAE74", lw, shade=sh(lambda c: c.rectangle(14, -100, 60, 120)))
    poly(ctx, [(-14, -80), (-20, -102), (0, -96), (20, -104), (14, -80)]); ink(ctx, "#DCC290", lw)
    line(ctx, [(-15, -81), (15, -81)], "leather_d", 6)
    ctx.restore()


def grain_pile(ctx, x, y, n, s=1.0):
    """n sacks in rows of 4, 3, 2, 1; n may be fractional (the top one shrinks away)."""
    spots = [(-150 + i * 100, 0) for i in range(4)] + [(-100 + i * 100, -72) for i in range(3)] + [(-50 + i * 100, -144) for i in range(2)] + [(0, -216)]
    for i, (dx, dy) in enumerate(spots):
        k = clamp(n - i)
        if k > .03:
            sack(ctx, x + dx * s, y + dy * s, s * k)


def table(ctx, x, y, w=420, h=150, lw=6):
    for q in (-.42, .42):
        tube(ctx, [(x + w * q, y - h), (x + w * q * 1.04, y)], "wood_d", 18, lw, False)
    ctx.new_path(); rrect(ctx, x - w / 2, y - h - 20, w, 30, 6); ink(ctx, "wood", lw, shade=sh(lambda c: c.rectangle(x - w, y - h - 2, w * 2, 30)))


def lamp(ctx, x, y, t=0.0, s=1.0, lw=5):
    """Roman clay oil lamp with a small flame."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.new_path()
    curve(ctx, [(-34, -12), (-20, -30), (16, -30), (46, -24), (50, -12), (22, 0), (-22, 0)], True); ink(ctx, "#B4683C", lw)
    ell(ctx, -40, -16, 9); ink(ctx, None, lw)
    draw_flame(ctx, 46, -38, 17, t, lw * .8); ctx.restore()


def chair(ctx, x, y, s=1.0, lw=6):
    """Folding camp stool; (x, y) is under the sitter's feet, seat height matches the 'sit' pose."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for a, b in ((-52, 34), (34, -52)):
        tube(ctx, [(a, 0), (b, -62)], "wood_d", 11, lw, False)
    ctx.new_path(); rrect(ctx, -60, -72, 104, 17, 6); ink(ctx, "#8E3B36", lw)
    ctx.restore()


def column(ctx, x, y, h, w, lw=5):
    ctx.new_path(); ctx.rectangle(x - w / 2, y - h, w, h); ink(ctx, "#DCD5C4", lw, shade=sh(lambda c: c.rectangle(x + w * .1, y - h, w, h), .16))
    for q in (-.25, 0, .25):
        line(ctx, [(x + w * q, y - h + 20), (x + w * q, y - 14)], "#B9B09C", lw * .6)
    for yy, k in ((y - h, 1.45), (y - 16, 1.3)):
        ctx.new_path(); rrect(ctx, x - w * k / 2, yy - 12, w * k, 28, 5); ink(ctx, "#E8E2D3", lw)


# ------------------------------------------------------------------ backgrounds & scenery
SKIES = {
    "day":   ["#8FBFC9", "#C9DCCF", "#F2E6C4"],
    "dawn":  ["#6F86A8", "#D9A99A", "#F8D9A0"],
    "dusk":  ["#35284F", "#8A3F62", "#E0693F", "#FFC25E"],
    "night": ["#0E1730", "#1E3056", "#3C5878"],
    "overcast": ["#8C959B", "#AAB0AF", "#C9CAC0"],
    "morning": ["#86AFC4", "#DCD3BE", "#F7DDAA"],
    "golden": ["#6F9DB0", "#E3C48E", "#FBC86B"],
}


def sky(cv, time_of_day="day", horizon=600):
    g = cairo.LinearGradient(0, 0, 0, horizon)
    cs = SKIES[time_of_day]
    for i, c in enumerate(cs):
        g.add_color_stop_rgb(i / (len(cs) - 1), *rgba(c)[:3])
    cv.ctx.set_source(g); cv.ctx.paint()


def glow(ctx, x, y, r, c, a=.8):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgba(c, a)); g.add_color_stop_rgba(.4, *rgba(c, a * .38)); g.add_color_stop_rgba(1, *rgba(c, 0))
    ctx.new_path(); ctx.set_source(g); ctx.rectangle(x - r, y - r, 2 * r, 2 * r); ctx.fill()


def cloud(ctx, x, y, s, c="#FFFFFF", a=.7):
    ctx.new_path()
    for dx, dy, r in ((-70, 0, 30), (-30, -18, 42), (22, -24, 48), (66, -4, 34)):
        ell(ctx, x + dx * s, y + dy * s, r * s, r * s * .72)
    ctx.rectangle(x - 74 * s, y - 4 * s, 142 * s, 25 * s)
    src(ctx, c, a); ctx.fill()


def hills(cv, y, amp, c, seed=0, step=240, off=0, lw=0):
    rnd = random.Random(seed)
    pts = [(i * step - step + off, y + rnd.uniform(-amp, amp)) for i in range(int(cv.w / step) + 4)]
    ctx = cv.ctx
    ctx.new_path(); curve(ctx, pts); ctx.line_to(cv.w + step * 2, cv.h + 50); ctx.line_to(-step * 2, cv.h + 50); ctx.close_path()
    ink(ctx, c, lw)


def tree(ctx, x, y, h, kind="oak", leaf="#6F8F4E", lw=5, sway=0.0):
    w = h * .5
    tube(ctx, [(x, y), (x + sway * .3, y - h * .5)], "wood_d", h * .07, lw)
    if kind == "oak":
        pts = [(x - w * .55 + sway * .5, y - h * .42), (x - w * .72 + sway * .7, y - h * .64), (x - w * .4 + sway, y - h * .84), (x + sway, y - h), (x + w * .42 + sway, y - h * .84),
               (x + w * .74 + sway * .7, y - h * .62), (x + w * .5 + sway * .5, y - h * .42), (x, y - h * .36)]
    else:
        pts = [(x - w * .22, y - h * .22), (x - w * .26 + sway * .5, y - h * .55), (x + sway, y - h), (x + w * .26 + sway * .5, y - h * .55), (x + w * .22, y - h * .22)]
    ctx.new_path(); curve(ctx, pts, True)
    ink(ctx, leaf, lw, shade=sh(lambda c: c.rectangle(x - w * 2, y - h * 1.1, w * 1.75, h * 1.2), .18))


def grass(cv, y0, y1, n, c, seed=3, s=1.0):
    rnd = random.Random(seed)
    for _ in range(n):
        v = rnd.random()
        x, y = rnd.uniform(0, cv.w), y0 + (y1 - y0) * v
        k = (.5 + v) * s
        for d in (-6, 0, 6):
            line(cv.ctx, [(x + d * .5 * k, y), (x + d * 1.3 * k, y - (13 - abs(d) * .6) * k)], c, 3 * k)


def tent(ctx, x, y, w, lw=5, c="#D9C08C", door="leather_d"):
    """Ridge tent, 3/4 view."""
    h = w * .52
    ctx.new_path()
    poly(ctx, [(x - w * .18, y), (x + w * .06, y - h), (x + w * .62, y - h * .94), (x + w * .5, y)]); ink(ctx, mix(c, "ink", .16), lw)
    line(ctx, [(x + w * .22, y - h * .6), (x + w * .56, y - h * .58)], mix(c, "ink", .4), lw * .6)
    ctx.new_path()
    poly(ctx, [(x - w * .5, y), (x + w * .06, y - h), (x + w * .2, y)]); ink(ctx, c, lw)
    poly(ctx, [(x - w * .2, y), (x - w * .02, y - h * .62), (x + w * .06, y)]); ink(ctx, door, lw * .8)


def hut(ctx, x, y, s=1.0, lw=4):
    ctx.new_path()
    rrect(ctx, x - 26 * s, y - 26 * s, 52 * s, 26 * s, 3); ink(ctx, "#E2CFA2", lw)
    poly(ctx, [(x - 8 * s, y), (x - 8 * s, y - 17 * s), (x + 8 * s, y - 17 * s), (x + 8 * s, y)]); ink(ctx, "leather_d", 0)
    poly(ctx, [(x - 38 * s, y - 20 * s), (x, y - 66 * s), (x + 38 * s, y - 20 * s)])
    ink(ctx, "#B08D4C", lw, shade=sh(lambda c: c.rectangle(x - 50 * s, y - 80 * s, 40 * s, 70 * s)))


def palisade(ctx, x0, x1, y, h, lw=5, stake=None, c="wood", seed=5):
    """Flat palisade seen from the front."""
    rnd = random.Random(seed)
    sw = stake or h * .17
    n = max(1, round(abs(x1 - x0) / sw)); sw = (x1 - x0) / n
    ctx.new_path()
    for i in range(n):
        hh = h * rnd.uniform(.94, 1.06); a = x0 + i * sw
        poly(ctx, [(a, y), (a, y - hh + abs(sw) * .6), (a + sw / 2, y - hh), (a + sw, y - hh + abs(sw) * .6), (a + sw, y)])
        ink(ctx, mix(c, "ink", rnd.uniform(0, .16)), lw)
    line(ctx, [(x0, y - h * .5), (x1, y - h * .5)], "wood_d", h * .07)


def arrow(ctx, pts, c="accent", w=26, lw=7, t=1.0, head=2.3):
    """Fat curved arrow through pts; t = 0..1 draws it progressively."""
    n, m, P = 40, len(pts) - 1, []
    for i in range(n + 1):           # sample the Catmull-Rom curve
        u = i / n * max(t, .05) * m; j = min(int(u), m - 1); v = u - j
        g = lambda q: pts[max(0, min(m, q))]
        p0, p1, p2, p3 = g(j - 1), g(j), g(j + 1), g(j + 2)
        P.append(tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * v + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * v * v + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * v ** 3) for k in (0, 1)))
    L, acc, i = w * head * .8, 0, n
    while i > 1 and acc < L:
        acc += math.dist(P[i], P[i - 1]); i -= 1
    tip, base = P[-1], P[i]
    a = math.atan2(tip[1] - base[1], tip[0] - base[0]) + math.pi / 2
    left, right = [], []
    for j in range(i + 1):
        q, r = P[max(0, j - 1)], P[min(n, j + 1)]
        b = math.atan2(r[1] - q[1], r[0] - q[0]) + math.pi / 2
        ww = w * (.38 + .12 * j / max(1, i))
        left.append((P[j][0] + math.cos(b) * ww, P[j][1] + math.sin(b) * ww)); right.append((P[j][0] - math.cos(b) * ww, P[j][1] - math.sin(b) * ww))
    hw = w * head / 2
    ctx.new_path()
    poly(ctx, left + [(base[0] + math.cos(a) * hw, base[1] + math.sin(a) * hw), tip, (base[0] - math.cos(a) * hw, base[1] - math.sin(a) * hw)] + right[::-1]); ink(ctx, c, lw)


# ------------------------------------------------------------------ text
@lru_cache(maxsize=1)
def _font():
    from fontTools.ttLib import TTFont
    f = TTFont(str(FONT))
    return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm, f["OS/2"].sCapHeight


def text_width(s, size, track=1.0):
    gs, cmap, upm, _ = _font()
    return sum(gs[cmap[ord(c)]].width for c in s) * size / upm + track * (len(s) - 1)


def text_path(ctx, s, x, y, size, anchor="m", track=1.0):
    """Adds glyph outlines; y = baseline."""
    from fontTools.pens.basePen import BasePen
    gs, cmap, upm, _ = _font()
    k = size / upm
    x -= {"l": 0, "m": .5, "r": 1}[anchor] * text_width(s, size, track)

    class P(BasePen):
        def _moveTo(self, p): ctx.move_to(x + p[0] * k, y - p[1] * k)
        def _lineTo(self, p): ctx.line_to(x + p[0] * k, y - p[1] * k)
        def _curveToOne(self, a, b, c): ctx.curve_to(x + a[0] * k, y - a[1] * k, x + b[0] * k, y - b[1] * k, x + c[0] * k, y - c[1] * k)
        def _closePath(self): ctx.close_path()
    for c in s:
        g = gs[cmap[ord(c)]]
        g.draw(P(gs)); x += g.width * k + track


def text(ctx, s, x, y, size, c="white", outline="ink", lw=None, anchor="m", track=1.0, shadow=0):
    ctx.new_path()
    text_path(ctx, s, x, y, size, anchor, track)
    path = ctx.copy_path(); ctx.new_path()
    lw = size * .2 if lw is None else lw
    if outline and lw:
        for dy in ((shadow, 0) if shadow else (0,)):
            ctx.save(); ctx.translate(0, dy); ctx.append_path(path); ctx.restore()
            src(ctx, outline); ctx.set_line_width(lw); ctx.stroke()
    ctx.append_path(path); src(ctx, c); ctx.fill()


def label(ctx, s, x, y, size=46, c="white", bg="ink", bar=None, t=1.0):
    """Name plate centred on (x, y) with a coloured strip under it. t = pop-in 0..1."""
    _, _, upm, cap = _font()
    ph, pw = size * 1.5, text_width(s, size, 1.5) + size * 1.3
    k = ease(t) or .001
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.new_path()
    if bar:
        rrect(ctx, -pw / 2, -ph / 2 + 9, pw, ph, 12); ink(ctx, bar, 0)
    rrect(ctx, -pw / 2, -ph / 2, pw, ph, 12); ink(ctx, bg, 0)
    log_box(ctx, "label", s, -pw / 2, -ph / 2, pw / 2, ph / 2 + (9 if bar else 0))
    text_path(ctx, s, 0, cap / upm * size / 2, size, "m", 1.5); src(ctx, c); ctx.fill()
    ctx.restore()


def stamp(ctx, x, y, u, second=None, size=62, rot=-8, text_="CAESAR SAYS"):
    """Rubber stamp that thumps down. u = seconds since it was triggered."""
    if u <= 0:
        return
    k = 1 + 1.3 * (1 - clamp(u / .16)) ** 2 if u < .16 else 1 + .07 * math.exp(-(u - .16) * 14) * math.cos((u - .16) * 45)
    _, _, upm, cap = _font()
    w = max(text_width(text_, size, 3), text_width(second, size * 1.05, 3) if second else 0) + size * .9
    hh = size * 1.55 + (size * 1.15 if second else 0)
    ctx.save(); ctx.translate(x, y)
    if .1 < u < .6:               # dust ring on impact
        q = seg_(u, .1, .6)
        for i in range(12):
            a = i * math.pi / 6
            ell(ctx, math.cos(a) * w * (.5 + .18 * q), math.sin(a) * hh * (.55 + .5 * q), 13 * (1 - q)); ink(ctx, "#F6EBD0", 0)
    ctx.rotate(math.radians(rot)); ctx.scale(k, k); ctx.new_path()
    if u >= .16:
        rrect(ctx, -w / 2 + 6, -hh / 2 + 8, w, hh, 12); src(ctx, "#2A1030", .3); ctx.fill()
    a = clamp(u / .1)
    rrect(ctx, -w / 2, -hh / 2, w, hh, 12); src(ctx, "#F8EED6", a); ctx.fill()
    for d, l in ((7, 7), (17, 2.5)):
        rrect(ctx, -w / 2 + d, -hh / 2 + d, w - 2 * d, hh - 2 * d, 9); src(ctx, "#A81F2B", a); ctx.set_line_width(l); ctx.stroke()
    rows = [(text_, size)] + ([(second, size * 1.05)] if second else [])
    for i, (s, z) in enumerate(rows):
        yy = (i - (len(rows) - 1) / 2) * size * 1.12 + cap / upm * z / 2
        ctx.new_path(); text_path(ctx, s, 0, yy, z, "m", 3); src(ctx, "#A81F2B", a); ctx.fill()
    if u >= .16:
        log_box(ctx, "stamp", text_, -w / 2, -hh / 2, w / 2, hh / 2)
    ctx.restore()


def seg_(t, a, b):
    return clamp((t - a) / (b - a))


def finish(cv, vignette=.28, grain=5, seed=1):
    """Downsample + soft vignette + faint paper grain."""
    a = np.asarray(cv.image()).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    d = ((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2
    a *= (1 - vignette * np.clip(d - .25, 0, 1) * 1.33)[..., None]
    if grain:
        a += np.random.default_rng(seed).normal(0, grain * .5, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def ground_shadow(ctx, x, y, w, a=.25):
    ctx.new_path(); ell(ctx, x, y, w, w * .16); src(ctx, "#2A1030", a); ctx.fill()


# ------------------------------------------------------------------ map pieces
def ring_pt(cx, cy, rx, ry, a):
    return cx + rx * math.cos(a), cy + ry * math.sin(a)


def map_hill(ctx, x, y, rx, ry, levels=3, rise=26, c0="#97A064", c1="#C3C78B", lw=4):
    """Stacked contour hill for top-down maps."""
    for i in range(levels):
        k = 1 - i * .2
        col = mix(c0, c1, i / max(1, levels - 1))
        ctx.new_path(); ell(ctx, x, y - i * rise, rx * k, ry * k); ink(ctx, col, lw, mix(col, "ink", .4))


def ring_wall(ctx, cx, cy, rx, ry, a0, a1, n=150, h=30, towers=14, grow=None):
    """Palisade + towers along part of an ellipse, painted back to front.
    grow(angle, is_tower) -> height factor 0..1+ lets the wall rise piece by piece."""
    items = [(a0 + (a1 - a0) * i / n, 0) for i in range(n + 1)] + [(2 * math.pi * i / towers + .11, 1) for i in range(towers)]
    ctx.new_path()
    for a, k in sorted((q for q in items if a0 <= q[0] <= a1), key=lambda q: math.sin(q[0])):
        x, y = ring_pt(cx, cy, rx, ry, a)
        g = grow(a, k) if grow else 1
        if g <= .02:
            continue
        ctx.save(); ctx.translate(0, y * (1 - g)); ctx.scale(1, g)
        if k:
            rrect(ctx, x - 16, y - 54, 32, 54, 3); ink(ctx, "wood", 4)
            line(ctx, [(x - 12, y - 6), (x + 12, y - 32)], "wood_d", 4); line(ctx, [(x + 12, y - 6), (x - 12, y - 32)], "wood_d", 4)
            ctx.new_path(); rrect(ctx, x - 22, y - 68, 44, 22, 3); ink(ctx, "crimson", 4)
        else:
            poly(ctx, [(x - 7, y), (x - 7, y - h + 7), (x, y - h), (x + 7, y - h + 7), (x + 7, y)]); ink(ctx, "wood_l", 2.6)
        ctx.restore()


# ------------------------------------------------------------------ perspective camera for wall scenes
class Cam:
    """Places a straight wall in perspective. cam(s, o, y): s metres along, o metres outward, y height."""

    def __init__(self, f=1200, cx=960, hy=430, ch=4.2, x0=-7.0, z0=7.5, x1=10.0, z1=40.0):
        self.f, self.cx, self.hy, self.ch = f, cx, hy, ch
        L = math.hypot(x1 - x0, z1 - z0)
        self.o, self.d = (x0, z0), ((x1 - x0) / L, (z1 - z0) / L)
        self.n = (self.d[1], -self.d[0])          # outward (enemy side)

    def z(self, s, o):
        return self.o[1] + self.d[1] * s + self.n[1] * o

    def __call__(self, s, o, y=0.0):
        X = self.o[0] + self.d[0] * s + self.n[0] * o
        k = self.f / max(self.z(s, o), .8)
        return self.cx + k * X, self.hy + k * (self.ch - y), k


def wall_stake(ctx, cam, s, ds, base, top, col, rnd):
    a, b = cam(s, 0, base), cam(s + ds, 0, base)
    hh = top + rnd.uniform(-.06, .06)
    ctx.new_path()
    poly(ctx, [a[:2], cam(s, 0, hh - .22)[:2], cam(s + ds / 2, 0, hh)[:2], cam(s + ds, 0, hh - .22)[:2], b[:2]]); ink(ctx, col, max(1.2, a[2] * .035))


def tower3(ctx, cam, s, size=2.6, base=2.0, deck=6.1, lw=.04, crew=None):
    """Square timber tower on the wall. crew(P, k) is drawn between back and front parapets."""
    k = cam(s, 0)[2]; L = k * lw
    P = lambda a, b, y: cam(s + a * size, -size if b == 0 else .25, y)[:2]
    for a in (1, 0):
        tube(ctx, [P(a, 0, base - .6), P(a, 0, deck + 1.0)], "wood_d", k * .2, L, False)
    ctx.new_path()
    poly(ctx, [P(0, 0, deck), P(1, 0, deck), P(1, 0, deck + .9), P(0, 0, deck + .9)]); ink(ctx, mix("wood", "ink", .35), L)
    if crew:
        crew(P, k)
    ctx.new_path()       # floor seen from below hides the crew's feet
    poly(ctx, [P(0, 0, deck), P(1, 0, deck), P(1, 1, deck), P(0, 1, deck)]); ink(ctx, "#5A3B27", L)
    for a in (1, 0):
        tube(ctx, [P(a, 1, base - .35), P(a, 1, deck + 1.0)], "wood", k * .22, L, False)
    for (a0, b0), (a1, b1) in (((0, 0), (0, 1)), ((0, 1), (1, 1))):
        for q in ([P(a0, b0, base + .4), P(a1, b1, deck - .3)], [P(a1, b1, base + .4), P(a0, b0, deck - .3)]):
            line(ctx, q, "ink", k * .2); line(ctx, q, "wood", k * .11)
        ctx.new_path()
        poly(ctx, [P(a0, b0, deck - .15), P(a1, b1, deck - .15), P(a1, b1, deck + 1.05), P(a0, b0, deck + 1.05)])
        ink(ctx, "wood_l" if a1 == 1 else "wood", L)
        for v in (.25, .65):
            line(ctx, [P(a0, b0, deck + v), P(a1, b1, deck + v)], "wood_d", L * .8)


# ================================================================== sample scenes
for _k, _v in {
    "labienus": dict(body="cuirass", tunic="tunic_r", sleeve="short", legs="bare", head="montefortino", crest="#EFE3C8", weapon="gladius", shield=None,
                     cloak="#6E2A33", hair="#5A3A28", boots="leather_d"),
    "roman_rider": dict(OUTFITS["legionary2"], weapon="spear", shield=None, cloak="#7A3A3C"),
    "german_rider": dict(OUTFITS["gaul_hunter"], tunic="#8A6A4A", cloak=None, fur=True, head="topknot", hair="#D8B56A", shield=None, weapon="spear"),
    "gaul_cousin": dict(OUTFITS["gaul_blue"], tunic="#2B5F8F", cloak="#3F6E4A", fur=True, torc=True, hair="#A8602A", shield=None),
    "verc_plain": dict(OUTFITS["vercingetorix"], tunic="#B9A988", cloak=None, fur=False, torc=False, weapon=None, belt=False),
    "verc_disarmed": dict(OUTFITS["vercingetorix"], weapon=None),
    "verc_gold": dict(OUTFITS["vercingetorix"], body="cuirass", tunic="blue_d", cloak="#2C64A8", fur=False, torc=True, belt=False, head="gallic", weapon="spear"),
    "chief1": dict(OUTFITS["gaul_elder"], weapon=None, shield=None, cloak="#5B6E4A", fur=True), "chief2": dict(OUTFITS["gaul_noble"], weapon=None, shield=None),
    "chief3": dict(OUTFITS["gaul_hunter"], weapon=None, shield=None), "chief4": dict(OUTFITS["gaul_tall"], weapon=None, shield=None, cloak="#4A5F7A"),
    "villager_m": dict(body="cloth", tunic="#9A8A66", sleeve="long", legs=("#7C7A5A", "#C9BE97", "#4A472F"), head="short", weapon=None, shield=None, hair="#6B4A33", beard=True, belt=True),
    "villager_f": dict(body="dress", tunic="#7E8C7A", sleeve="long", legs=("#7C7A5A", "#C9BE97", "#4A472F"), head="braids", weapon=None, shield=None, hair="#A06A3C", belt=True),
    "villager_f2": dict(body="dress", tunic="#A07E62", sleeve="long", legs=("#7C7A5A", "#C9BE97", "#4A472F"), head="braids", weapon=None, shield=None, hair="#4E3A30", belt=True, cloak="#6F7A86"),
    "villager_old": dict(body="cloth", tunic="#7A7F8C", sleeve="long", legs=("#8A8266", "#C9BE97", "#4A472F"), head="bald", weapon=None, shield=None, hair="#CFCBC2", beard=True, moustache="short", belt=True),
    "child_b": dict(body="cloth", tunic="#8FA08A", sleeve="long", legs=("#7C7A5A", "#C9BE97", "#4A472F"), head="short", weapon=None, shield=None, hair="#C79A55", belt=True),
    "child_g": dict(body="dress", tunic="#B59A78", sleeve="long", legs=("#7C7A5A", "#C9BE97", "#4A472F"), head="braids", weapon=None, shield=None, hair="#B8692F", belt=True),
}.items():
    OUTFITS[_k] = _v

GAULS = ("gaul", "gaul_blue", "gaul_teal")
ALL_GAULS = GAULS + ("gaul_elder", "gaul_young", "gaul_bare", "gaul_noble", "gaul_hunter", "gaul_tall")


def scene_characters(ss=2):
    cv = Canvas(ss=ss); c = cv.ctx
    sky(cv, "day", 620)
    for x, y, s in ((300, 130, 1.3), (980, 90, 1.0), (1600, 170, 1.5)):
        cloud(c, x, y, s, a=.55)
    hills(cv, 470, 40, "#B9C6A4", 4, 330)
    hills(cv, 545, 26, "#A3B184", 9, 300)
    for x, y, w in ((470, 590, 130), (110, 600, 190), (300, 612, 190)):      # Roman camp
        tent(c, x, y, w, 4)
    c.new_path()                                                            # Gallic hill town
    curve(c, [(1130, 660), (1240, 520), (1420, 462), (1640, 458), (1830, 500), (2000, 640), (1600, 720)], True); ink(c, "#8EA06D", 0)
    for x, y, s in ((1390, 478, 1), (1500, 462, 1.2), (1750, 478, 1.1), (1640, 458, 1)):
        hut(c, x, y, s)
    palisade(c, 1270, 1890, 508, 48, 3, 15)
    hills(cv, 640, 12, "#C9B983", 12, 380)
    hills(cv, 742, 8, "#B8A26A", 2, 500)
    grass(cv, 665, 900, 46, "#93814E")
    for k, x, f, p, e, o in (("legionary", 285, 1, "guard", "stern", dict(look=(.5, 0))), ("caesar", 735, 1, "akimbo", "proud", dict(look=(.7, 0), wind=-16)),
                             ("vercingetorix", 1190, -1, "plant", "fierce", dict(look=(.7, 0), wind=-14)), ("gaul", 1640, -1, "guard", "shout", dict(look=(.5, 0)))):
        ground_shadow(c, x, 800, 170)
        draw_figure(c, k, x, 800, 590, f, {**get_pose(p), **o}, e, 7, item="scroll" if k == "caesar" else None)
    for s, x, b in (("Roman legionary", 285, "crimson"), ("Julius Caesar", 735, "cloak_hero"), ("Vercingetorix", 1190, "blue"), ("Gallic warrior", 1640, "green")):
        label(c, s, x, 876, 50, bar=b)
    return finish(cv)


def scene_map(ss=2):
    """Schematic, north up. Ring widths keep the 16:21 inner/outer length ratio."""
    cv = Canvas(ss=ss); c = cv.ctx
    src(c, "#C9BF8D"); c.paint()
    cx, cy, orx, ory = 1210, 580, 590, 325
    irx, iry = orx * .74, ory * .69
    rnd = random.Random(4)
    for _ in range(26):
        ell(c, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(80, 220), rnd.uniform(30, 70)); src(c, "#BBB37E", .5); c.fill()
    for w, col in ((40, "#9DAE8D"), (28, "#8DB9BE")):
        line(c, [(-40, 985), (300, 960), (620, 1000), (1000, 985), (1400, 1010), (1960, 960)], col, w, True)
    hx, hy = 1010, 212                                                     # northern hill
    map_hill(c, hx, hy + 14, 300, 128, 3, 30)
    map_hill(c, 250, 640, 300, 225, 3, 34)                                 # relief army's hill
    c.set_dash([26, 20]); c.new_path(); ell(c, hx, hy + 14, 312, 138); src(c, "accent"); c.set_line_width(9); c.stroke(); c.set_dash([])
    for x, y, h in ((560, 120, 90), (90, 300, 100), (470, 300, 80), (1600, 180, 90), (1690, 220, 70), (1870, 330, 95), (1850, 860, 90), (560, 900, 80)):
        tree(c, x, y, h, lw=4, leaf="#7E9657")
    c.new_path()
    ell(c, cx, cy, orx + 30, ory + 22); ink(c, "#6E5B41", 0)                # outer ditch
    ell(c, cx, cy, orx + 8, ory + 4); ink(c, "#EFC06C", 0)                  # the Roman corridor
    ell(c, cx, cy, irx - 4, iry - 2); ink(c, "#6E5B41", 0)                  # inner ditch
    ell(c, cx, cy, irx - 28, iry - 18); ink(c, "#B9B77E", 0)
    map_hill(c, cx, cy + 24, 330, 158, 3, 26)
    ring_wall(c, cx, cy, orx, ory, math.pi, 2 * math.pi, 130)
    ring_wall(c, cx, cy, irx, iry, math.pi, 2 * math.pi, 90, 26, 10)
    for x, y, s in ((-150, -38, .9), (-78, -62, 1), (0, -70, 1), (80, -62, 1), (152, -38, .9)):
        hut(c, cx + x, cy + y, s, 3.5)
    it = []
    for i in range(24):                    # alternate: outer rank faces out, inner rank faces in
        a = 2 * math.pi * (i + .5) / 24
        out = i % 2 == 0
        x, y = ring_pt(cx, cy, (orx + irx) / 2 + (30 if out else -28), (ory + iry) / 2 + (18 if out else -14), a)
        if (abs(x - cx) < 190 and y > cy) or (x < cx - 410 and -95 < y - cy < 190):
            continue                       # room for the label and for Caesar
        it.append((y + 26, "legionary2" if i % 4 < 2 else "legionary", x, 88, 1 if (math.cos(a) > 0) == out else -1, "stern", {}))
    for x, y in ((-120, 30), (-60, 48), (4, 56), (70, 48), (130, 28)):
        it.append((cy + y, "vercingetorix" if x == 4 else "gaul", cx + x, 112 if x == 4 else 88, 1 if x > 0 else -1, "worried", {}))
    for r in range(5):                     # relief army, one block on its own hill
        for q in range(7 - (r in (0, 4))):
            it.append((530 + r * 54 + rnd.uniform(-5, 5), GAULS[rnd.randrange(3)], 78 + q * 56 + (r in (0, 4)) * 28 + rnd.uniform(-6, 6), 100, 1, "shout", {}))
    for y, k, x, h, f, e, o in sorted(it, key=lambda q: q[0]):
        sprite(cv, k, x, y, h, f, "guard", e, lw=10, weapon="spear" if k.startswith("gaul") else "pilum" if k.startswith("leg") else "longsword")
    ring_wall(c, cx, cy, irx, iry, 0, math.pi, 90, 26, 10)
    ring_wall(c, cx, cy, orx, ory, 0, math.pi, 130)
    sprite(cv, "caesar", cx - 512, cy + 76, 158, -1, {**get_pose("command"), "wind": -30}, "stern", lw=8, rim=("white", 4))
    arrow(c, [(468, 655), (525, 650), (592, 640)], "green", 44)
    arrow(c, [(450, 440), (555, 290), (770, 205)], "green", 40)
    label(c, "WEAK POINT", hx, 92, 46, c="ink", bg="accent")
    label(c, "RELIEF ARMY", 255, 356, 50, bar="green")
    label(c, "TRAPPED GAULS", cx, cy + 118, 44, bar="blue")
    label(c, "ROMANS", cx, cy + 260, 44, bar="cloak_hero")
    text(c, "North is up. Not to scale.", 1890, 52, 30, "ink", None, anchor="r")
    return finish(cv, .2)


def scene_wall(ss=2):
    cv = Canvas(ss=ss); c = cv.ctx
    cam = Cam()
    sky(cv, "dusk", 440)
    glow(c, 1420, 410, 620, "#FFD27A", .9)
    ell(c, 1420, 392, 74); ink(c, "#FFF0BE", 0)
    for x, y, s, a in ((250, 120, 1.9, .30), (1150, 190, 1.5, .35), (1700, 110, 2.1, .32), (800, 70, 1.2, .25)):
        c.save(); c.translate(x, y); c.scale(1.5, .42); cloud(c, 0, 0, s, "#FFB070", a); c.restore()
    hills(cv, 408, 22, "#7E4A63", 5, 300)
    hills(cv, 436, 9, "#6A4156", 7, 260)
    c.rectangle(0, 438, W, H); g = cairo.LinearGradient(0, 438, 0, H)
    for q, col in ((0, "#CF9A5E"), (.3, "#A08A54"), (1, "#565239")):
        g.add_color_stop_rgb(q, *rgba(col)[:3])
    c.set_source(g); c.fill()

    def strip(o0, o1, col, y0=0, y1=0):
        poly(c, [cam(s, o0, y0)[:2] for s in np.linspace(-3, 70, 40)] + [cam(s, o1, y1)[:2] for s in np.linspace(70, -3, 40)]); ink(c, col, 0)
    for o in (3.0, 6.4):                    # two ditches, the inner one holds water
        strip(o, o + 2.0, "#3B2531"); strip(o + 1.15, o + 2.0, "#6E4A3C")
        if o == 3.0:
            strip(o + .3, o + 1.35, "#5E7796"); strip(o + .5, o + .62, "#C9A7A0"); strip(o + .86, o + .92, "#A9A3B4")
    strip(1.9, 0, "#75714A", 0, 2.0); strip(1.9, 1.0, "#5F5C3E", 0, 1.0)     # earth bank

    rnd = random.Random(21)
    for _ in range(34):                     # tufts on the bank and the open ground
        o = rnd.choice((.6, 1.4, 2.4, 5.7, 9.5, 11, 13))
        x, y, m = cam(rnd.uniform(-2, 16), o + rnd.uniform(-.25, .25), 2 * max(0, 1 - o / 1.9))
        for d in (-1, 0, 1):
            line(c, [(x + d * m * .03, y), (x + d * m * .09, y - m * (.2 - .05 * abs(d)))], "#3F422C", m * .035)
    rnd = random.Random(11)
    tint = lambda z: ("#D98A5A", round(clamp((z - 11) / 45, 0, .62), 2))
    it, ds, s = [], .42, -3.0
    while s < 62:
        it.append((cam.z(s, 0), "stake", s)); s += ds
    for s in (2.0, 11.6, 13.8, 16.0, 18.4, 26.8, 29.3, 31.5, 34, 36.5, 46, 49, 52):
        it.append((cam.z(s, -1.1), "roman", s))
    it.append((cam.z(4.4, -1.0), "caesar", 4.4))
    for s in (13.4, 25):
        it.append((cam.z(s, 1.3), "ladder", s))
    for s in (7.0, 21.5, 39.5, 56):
        it.append((cam.z(s, -.2), "tower", s))
    for o, n, lo, hi in ((5.7, 7, 8.5, 52), (9.4, 10, 6, 55), (11.6, 11, 13, 60), (14, 12, 13, 64), (17, 13, 16, 66), (20.5, 14, 20, 70), (25, 15, 26, 76)):
        for i in range(n):
            s = lo + (hi - lo) * (i / n) ** 1.25 + rnd.uniform(-.7, .7)
            it.append((cam.z(s, o), "gaul", (s, o + rnd.uniform(-.3, .3), rnd.randrange(99))))
    for s, o, q in ((5.9, 2.35, 7), (10.4, 2.3, 4)):        # first attackers under the wall
        it.append((cam.z(s, o), "gaul", (s, o, q)))
    near, kept = [], []                     # keep the closest attackers from hiding each other
    for q in sorted(it, key=lambda q: q[0]):
        if q[1] == "gaul" and q[0] < 16:
            x, y, m = cam(*q[2][:2])
            if any(abs(x - a) < n * 1.15 and abs(y - b) < n * 2 for a, b, n in near):
                continue
            near.append((x, y, m))
        kept.append(q)
    it = kept
    for z, k, v in sorted(it, key=lambda q: -q[0]):
        if k == "stake":
            wall_stake(c, cam, v, ds, 1.9, 3.75, mix(mix("#A8703E", "ink", rnd.uniform(0, .2)), "#D98A5A", tint(z)[1]), rnd)
            if round(v / ds) % 3 == 0 and z < 34:       # sharpened "stag's antler" branches in the bank
                A, B = cam(v, .1, 2.0), cam(v - .1, 1.25, 2.5)
                C1, C2 = cam(v + .02, .6, 2.22), cam(v + .35, 1.0, 2.75)
                for col, w in (("ink", .15), ("wood_l", .075)):
                    line(c, [A[:2], B[:2]], col, A[2] * w); line(c, [C1[:2], C2[:2]], col, A[2] * w * .9)
        elif k == "ladder":
            m = cam(v, 1.2)[2]
            foot, top = (lambda q: cam(v + q, 2.3, 0)[:2]), (lambda q: cam(v + q, -.1, 3.95)[:2])
            at = lambda q, u: tuple(foot(q)[i] * (1 - u) + top(q)[i] * u for i in (0, 1))
            for q in (0, .9):
                tube(c, [at(q, 0), at(q, 1)], "wood_l", m * .09, m * .035, False)
            for u in np.linspace(.08, .94, 9):
                tube(c, [at(0, u), at(.9, u)], "wood_l", m * .06, m * .03, False)
            x, y = at(.45, .38)
            sprite(cv, "gaul_blue" if v < 13 else "gaul", x, y, m * 2.3, -1, {**get_pose("raise"), "foot_f": (20, -34), "foot_b": (-16, 0), "lean": 12}, "shout", tint=tint(z), weapon="longsword")
        elif k == "caesar":
            x, y, m = cam(v, -1.0, 3.3)
            sprite(cv, "caesar", x, y, m * 2.75, 1, {**get_pose("command"), "wind": -62}, "stern", rim=("#FFE3A8", 3))
        elif k == "roman":
            x, y, m = cam(v, -1.1, 2.35)
            sprite(cv, "legionary" if int(v * 10) % 2 else "legionary2", x, y, m * 2.45, 1, "throw" if int(v) % 3 else "raise", "fierce", tint=tint(z), weapon="pilum", shield=None if int(v) % 3 else "scutum")
        elif k == "tower":
            def crew(P, m, v=v, z=z):
                for a in (.75, .25):
                    x, y, q = cam(v + a * 2.6, -1.2, 6.3)
                    sprite(cv, "legionary", x, y, q * 2.3, 1, "throw" if a > .5 else "guard", "shout", tint=tint(z), shield=None, weapon="pilum" if a > .5 else "vexillum")
            tower3(c, cam, v, crew=crew)
        else:
            s, o, r = v
            x, y, m = cam(s, o)
            if not -200 < x < W + 200:
                continue
            ground_shadow(c, x, y, m * .7, .3)
            w = ("spear", "longsword", "spear", "torch", "spear", "carnyx")[r % 6]
            sprite(cv, GAULS[r % 3], x, y, m * 2.35, -1, "guard" if w == "carnyx" else "charge" if r % 3 else "raise", "shout" if r % 2 else "fierce", tint=tint(z), weapon=w, shield=None if w == "carnyx" else ("gaul", "gaul_b")[r % 2])
    for x, y, k, a in ((880, 330, .40, 78), (1560, 285, .36, 104), (1745, 350, .42, 118)):      # pila in flight
        c.save(); c.translate(x, y); c.scale(k, k); draw_weapon(c, "pilum", 0, 0, a, 6); c.restore()
    return finish(cv, .35)


def scene_closeup(ss=2):
    cv = Canvas(ss=ss); c = cv.ctx
    sky(cv, "dusk", 900)
    glow(c, 130, 560, 640, "accent", .75); glow(c, 1790, 560, 640, "accent", .75)
    hills(cv, 700, 20, "#5B3550", 5, 300)
    rnd = random.Random(3)
    for row, (y, h, amt) in enumerate(((800, 300, .62), (900, 380, .42), (1040, 480, .2))):   # a hostile crowd on each side
        for sgn in (-1, 1):
            for i in range(4 - (row > 1)):
                x = 960 + sgn * (890 - i * (128 + row * 24) + rnd.uniform(-18, 18) + row * 20)
                sprite(cv, GAULS[(i + row + (sgn > 0)) % 3], x, y + rnd.uniform(-12, 12), h, -sgn, ("raise", "charge")[i % 2], "shout" if (i + row) % 2 else "fierce",
                       tint=("#4A2547", amt), weapon=("spear", "torch", "longsword")[(i + row) % 3])
    glow(c, 960, 480, 560, "#FFB35C", .55)
    draw_figure(c, "caesar", 960, 1930, 1800, 1, {**get_pose("relaxed"), "turn": 0.0, "look": (.95, .05), "tilt": -3}, "shock", 4.4, detail=True, sweat=1, firelight=1)
    return finish(cv, .5)


def scene_thumbnail(ss=2):
    cv = Canvas(1280, 720, ss=ss); c = cv.ctx
    sky(cv, "dusk", 640)
    glow(c, 800, 420, 620, "#FFCB6B", .9)
    for i in range(20):        # burst
        a = i * math.pi / 10 + .1
        poly(c, [(800, 440)] + [(800 + 1500 * math.cos(b), 440 + 1500 * math.sin(b)) for b in (a, a + .13)]); src(c, "#FFE0A0", .14); c.fill()
    for x, y, h, f, k, p, w in ((1190, 690, 400, -1, "gaul_teal", "raise", "spear"), (1085, 850, 440, -1, "gaul_blue", "guard", "spear"),
                                (95, 765, 320, 1, "gaul_blue", "guard", None), (270, 800, 360, 1, "gaul", "guard", "spear")):
        sprite(cv, k, x, y, h, f, p, "shout", lw=8, rim=("white", 5), weapon=w)
    draw_figure(c, "caesar", 735, 1150, 850, 1, {**get_pose("relaxed"), "turn": 0, "look": (.9, 0), "tilt": -3}, "shock", 6, detail=True, sweat=1, firelight=.8)
    text(c, "SURROUNDED", 640, 190, 204, "white", lw=42, shadow=8)
    text(c, "TWICE?", 275, 384, 176, "accent", lw=38, shadow=8)
    return finish(cv, 0, 0)


SCENES = {"01-characters": scene_characters, "02-map": scene_map, "03-wall": scene_wall, "04-closeup": scene_closeup, "05-thumbnail": scene_thumbnail}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--only", default=""); ap.add_argument("--ss", type=int, default=2)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    want = [w for w in a.only.split(",") if w]
    for n, fn in SCENES.items():
        if want and not any(n.startswith(w) for w in want):
            continue
        t0 = time.time(); _sprite.cache_clear()
        im = fn(a.ss); t1 = time.time()
        im.save(out / f"{n}.png")
        print(f"{n}.png {im.size[0]}x{im.size[1]} {t1 - t0:.2f}s")


if __name__ == "__main__":
    main()
