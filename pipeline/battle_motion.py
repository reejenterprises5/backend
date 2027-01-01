"""Animation layer for battle_art.py: timing helpers, walk/fight cycles, actors, video writer.

Every frame is a pure function of time, so frames can be rendered in any order,
in parallel, and re-rendered alone. Build a shot as a function shot(cv, t) that
draws the picture at t seconds, then pass [(shot, seconds), ...] to render_video.

CLI (motion test):  pipeline/heavy.sh python3 pipeline/battle_motion.py --out test.mp4
                    python3 pipeline/battle_motion.py --still 3.5 --out frame.png
"""
from __future__ import annotations

import argparse
import math
import random
import subprocess
import time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cairo
import numpy as np
from PIL import Image

from battle_art import (ALL_GAULS, EXPR, H, W, Cam, Canvas, arrow, clamp, cloud, curve, draw_figure, draw_weapon, ease, ell, get_pose,
                        glow, hills, hut, ink, label, lerp_pose, line, map_hill, mix, poly, rgba, ring_pt, ring_wall, sky, src, text, tower3,
                        tree, tube, walk_pose, wall_stake, sprite_cache)

FPS = 30
TAU = 2 * math.pi


# ------------------------------------------------------------------ timing
def seg(t, a, b):
    """0..1 progress of t through the interval a..b."""
    return clamp((t - a) / (b - a))


def out(u):
    return 1 - (1 - clamp(u)) ** 3


def back(u, s=1.6):
    """Ease out with overshoot (pops, arrivals)."""
    u = clamp(u) - 1
    return 1 + (s + 1) * u ** 3 + s * u * u


def linear(u):
    return clamp(u)


def blend(a, b, u):
    if isinstance(a, dict):
        return {k: blend(a[k], b[k], u) for k in a}
    if isinstance(a, tuple):
        return tuple(blend(i, j, u) for i, j in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a + (b - a) * u
    return b if u > .5 else a


def track(t, *keys):
    """Keyframes: (time, value[, easing into this key]). Values: numbers, tuples or dicts."""
    if t <= keys[0][0]:
        return keys[0][1]
    for k0, k1 in zip(keys, keys[1:]):
        if t < k1[0]:
            return blend(k0[1], k1[1], (k1[2] if len(k1) > 2 else ease)(seg(t, k0[0], k1[0])))
    return keys[-1][1]


def expr(name, **kw):
    """Full expression dict, ready for track()/blend()."""
    return {"open_mouth": 1, **EXPR[name], **kw}


def blink_at(t, *times, d=.2):
    """Blink amount 0..1 for blinks starting at the given times: fast shut, slower open."""
    b = 0
    for s in times:
        u = (t - s) / d
        if 0 < u < 1:
            b = max(b, ease(u / .35) if u < .35 else 1 - ease((u - .35) / .65))
    return b


# ------------------------------------------------------------------ living poses
def idle(pose, t, seed=0.0, amount=1.0):
    """Adds breathing, weight shift and lagging head/hands/weapon to any pose."""
    p = get_pose(pose)
    w = lambda f, ph: math.sin(t * f + seed * 2.4 + ph) * amount
    p["lean"] += 2.4 * w(1.5, 0)
    p["bob"] += 1.4 * w(3.0, .4)
    p["hx"] += 1.6 * w(1.5, -.7); p["hy"] += 1.2 * w(3.0, -.5)
    p["tilt"] += 1.8 * w(1.5, -1.0)
    hf, hb = p["hand_f"], p["hand_b"]
    p["hand_f"] = (hf[0] + 1.5 * w(1.5, -.6), hf[1] + 3 * w(3.0, -.9))
    p["hand_b"] = (hb[0] + 1.5 * w(1.5, -.8), hb[1] + 3 * w(3.0, -1.1))
    p["weapon"] += 1.6 * w(1.5, -1.3)
    p["shield_rot"] += 1.5 * w(1.5, -1.5)
    return p


def run_pose(u, base="charge", stride=46):
    """Run cycle, u 0..1 loops. One loop covers 4*stride units of ground."""
    p = walk_pose(u, base, stride)
    s = lambda k, ph: math.sin(TAU * (k * u + ph))
    p["bob"] = -9 * abs(math.cos(TAU * u))
    p["lean"] += 3 * s(2, .1); p["tilt"] += 2.2 * s(2, -.1); p["hy"] += 2.5 * s(2, -.15)
    hf, hb = p["hand_f"], p["hand_b"]
    p["hand_f"] = (hf[0] + 4 * s(1, .0), hf[1] + 5 * s(2, -.12))
    p["hand_b"] = (hb[0] - 8 * s(1, .0), hb[1] + 7 * s(2, -.18))
    p["weapon"] += 7 * s(1, -.15); p["shield_rot"] += 3.5 * s(1, -.2)
    p["wind"] = -20 + 7 * s(2, -.25)
    return p


RUN_UNITS = 4 * 46 / 400        # ground covered per run loop, in figure heights


def _shake(u):
    """Weapon pumped over the head, with a dip first."""
    a = track(u, (0, 0), (.16, -1), (.38, 1, back), (.62, .75), (1, 0))
    return {**get_pose("raise"), "hand_b": (-112 + 4 * a, -250 - 42 * a), "bob": -5 * a, "weapon": 8 + 9 * a, "lean": 6 + 4 * a,
            "tilt": -3 * a, "hy": -2 * a, "hand_f": (66, -170 - 7 * track(u, (0, 0), (.25, -1), (.5, 1), (1, 0)))}


def _bang(u):
    """Shield shoved forward and pulled back twice."""
    k = track(u, (0, 0), (.1, -.5), (.2, 1, out), (.42, 0), (.52, -.5), (.62, 1, out), (1, 0))
    return {**get_pose("guard"), "hand_f": (66 + 26 * k, -172 - 8 * k), "shield_rot": 5 * k, "lean": 4 + 9 * k, "bob": 3 * k, "foot_f": (40, 0), "foot_b": (-32, 0),
            "hand_b": (-108 + 6 * k, -176), "weapon": 7 * k, "tilt": 3 * k}


def _taunt(u):
    """Leans in to shout, then rocks back."""
    k = track(u, (0, 0), (.15, -.7), (.35, 1, back), (.7, .9), (1, 0))
    return {**get_pose("raise"), "lean": 6 + 13 * k, "hx": 5 * k, "tilt": 4 * k, "hand_b": (-110 - 6 * k, -240 - 8 * k), "weapon": 6 - 12 * k,
            "hand_f": (66 - 6 * k, -160 + 12 * k), "shield_rot": -8 * k, "bob": 2 * k}


def _idle_cycle(u):
    p = get_pose("guard")
    s = lambda k, ph: math.sin(TAU * (k * u + ph))
    p.update(lean=2.6 * s(1, 0), bob=1.5 * s(2, .1), hx=1.6 * s(1, -.1), tilt=2 * s(1, -.15), weapon=2 * s(1, -.2), shield_rot=1.6 * s(1, -.22),
             hand_f=(62, -165 + 3 * s(2, -.1)), blink=blink_at(u, .6, d=.07))
    return p


# name: (frames in the loop, seconds per loop, pose(u), mouth opening(u))
CYCLES = {
    "run":   (24, .75, run_pose, lambda u: .8),
    "shake": (30, 1.15, _shake, lambda u: .45 + .8 * max(0, math.sin(TAU * u - .6))),
    "bang":  (36, 1.45, _bang, lambda u: .5 + .6 * abs(math.sin(TAU * u))),
    "taunt": (42, 1.7, _taunt, lambda u: .4 + .5 * abs(math.sin(TAU * 2.5 * u)) + .2 * math.sin(math.pi * u)),
    "idle":  (48, 2.6, _idle_cycle, lambda u: 1),
}


def cycle_pose(cycle, u):
    return CYCLES[cycle][2](u % 1)


# ------------------------------------------------------------------ actors
def draw_live(cv, kind, x, y, h, facing=1, pose="stand", expr="calm", sx=1.0, sy=1.0, tint=None, rim=None, **kw):
    """Vector figure with squash/stretch, tint=(colour, amount) and rim=(colour, px)."""
    c = cv.ctx
    c.save(); c.translate(x, y); c.scale(sx, sy)
    if tint and tint[1] or rim:
        c.new_path(); c.rectangle(-h * 1.1, -h * 1.75, h * 2.2, h * 1.9); c.clip()
        c.push_group()
        draw_figure(c, kind, 0, 0, h, facing, pose, expr, **kw)
        if tint and tint[1]:
            c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(*rgba(*tint)); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        g = c.pop_group()
        if rim:
            for i in range(12):
                a = i * TAU / 12
                c.save(); c.translate(rim[1] * math.cos(a), rim[1] * math.sin(a)); src(c, rim[0]); c.mask(g); c.restore()
        c.set_source(g); c.paint()
    else:
        draw_figure(c, kind, 0, 0, h, facing, pose, expr, **kw)
    c.restore()


@sprite_cache
def _cycle_sprite(kind, cycle, i, px, facing, expr_name, lw, over):
    n, dur, fn, mouth = CYCLES[cycle]
    u = i / n
    w, h = int(px * 1.9), int(px * 1.95)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    draw_figure(cairo.Context(s), kind, w / 2, px * 1.72, px, facing, fn(u), expr(expr_name, open_mouth=mouth(u)), lw, **dict(over))
    return s


SIZES = (70, 100, 130, 170, 220, 290, 380)


def draw_cycle(cv, kind, x, y, h, cycle, u, facing=1, expr_name="shout", lw=7, sx=1.0, sy=1.0, tint=None, **over):
    """Cached figure at loop position u: cheap enough for big crowds."""
    px = next((s for s in SIZES if s >= h * .98), SIZES[-1])
    n = CYCLES[cycle][0]
    s = _cycle_sprite(kind, cycle, int((u % 1) * n + 1e-6) % n, px, facing, expr_name, lw, tuple(sorted(over.items())))
    k = h / px
    c = cv.ctx
    c.save(); c.translate(x, y); c.scale(k * sx, k * sy); c.translate(-s.get_width() / 2, -px * 1.72)
    c.set_source_surface(s, 0, 0); c.paint()
    if tint and tint[1]:
        src(c, tint[0], tint[1]); c.mask_surface(s, 0, 0)
    c.restore()


def soldier(cv, kind, x, y, h, t, dist, arrive, cycle, seed, facing=1, live=False, tint=None, lw=7, settle=.38, expr_name="shout", **over):
    """Runs (feet driven by `dist`, metres in figure heights, so they never slide), then blends into a fighting loop.

    The loop always starts at u=0, which is where the blend ends, so there is no jump."""
    n, dur, _, mouth = CYCLES[cycle]
    dur *= .88 + .3 * ((seed * .618) % 1)
    ru = dist / RUN_UNITS + seed * .37
    if t < arrive:
        cyc, u = "run", ru
    elif t < arrive + settle:
        p = blend(cycle_pose("run", ru), cycle_pose(cycle, 0), ease(seg(t, arrive, arrive + settle)))
        e = expr(expr_name, open_mouth=.8 + (mouth(0) - .8) * seg(t, arrive, arrive + settle))
        return draw_live(cv, kind, x, y, h, facing, p, e, tint=tint, lw=lw, t=t + seed if live else 0, **over)
    else:
        cyc, u = cycle, (t - arrive - settle) / dur
    if live:
        draw_live(cv, kind, x, y, h, facing, cycle_pose(cyc, u), expr(expr_name, open_mouth=CYCLES[cyc][3](u % 1)), tint=tint, lw=lw, t=t + seed, **over)
    else:
        draw_cycle(cv, kind, x, y, h, cyc, u, facing, expr_name, lw, tint=tint, **over)


def pop(u):
    """(sx, sy) for something springing up from the ground."""
    sy = back(u, 2.2) if u > 0 else 0
    return max(sy * (1 + .4 * (1 - sy)), .001), max(sy, .001)


def pop_label(cv, s, x, y, size, u, **kw):
    if u <= 0:
        return
    k = max(back(u, 2.0), .01)
    c = cv.ctx
    c.save(); c.translate(x, y); c.scale(k, k); label(c, s, 0, 0, size, **kw); c.restore()


# ------------------------------------------------------------------ static layers
RES = 1.12      # static layers are drawn slightly larger so camera pushes stay sharp


@lru_cache(maxsize=16)
def layer(fn, grain=4):
    """Draw fn(cv) once, with faint paper grain, and keep it. Returns a surface."""
    cv = Canvas(W, H, 1)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * RES), int(H * RES))
    c = cairo.Context(s); c.scale(RES, RES); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    cv.ctx, cv.surf = c, s
    fn(cv)
    if grain:
        s.flush()
        a = np.ndarray((s.get_height(), s.get_stride() // 4, 4), np.uint8, s.get_data())
        n = np.random.default_rng(1).normal(0, grain * .5, a.shape[:2] + (1,))
        a[..., :3] = np.where(a[..., 3:] == 255, np.clip(a[..., :3] + n, 0, 255), a[..., :3]).astype(np.uint8)
        s.mark_dirty()
    return s


def put(cv, fn, **kw):
    c = cv.ctx
    c.save(); c.scale(1 / RES, 1 / RES); c.set_source_surface(layer(fn, **kw), 0, 0); c.paint(); c.restore()


@lru_cache(maxsize=4)
def _vignette(a):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    yy, xx = np.ogrid[:H, :W]
    d = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2
    v = a * np.clip(d - .25, 0, 1) * 1.33 * 255 + np.random.default_rng(2).uniform(0, 1, (H, W))      # dithered
    np.ndarray((H, W, 4), np.uint8, s.get_data())[..., 3] = v.astype(np.uint8)
    s.mark_dirty()
    return s


def vignette(cv, a):
    cv.ctx.save(); cv.ctx.identity_matrix(); cv.ctx.set_source_surface(_vignette(a), 0, 0); cv.ctx.paint(); cv.ctx.restore()


def push(cv, x, y, k):
    """Camera push by factor k, keeping (x, y) still."""
    cv.ctx.translate(x, y); cv.ctx.scale(k, k); cv.ctx.translate(-x, -y)


# ------------------------------------------------------------------ video
_SHOTS = []


def frame(i):
    t = i / FPS
    for fn, dur in _SHOTS:
        if t < dur - 1e-6:
            break
        t -= dur
    else:
        t += dur - 1 / FPS
    cv = Canvas(W, H, 1)
    fn(cv, t)
    cv.surf.flush()
    return bytes(cv.surf.get_data())


def render_video(shots, path, workers=4, crf=19):
    global _SHOTS
    _SHOTS = shots
    n = round(sum(d for _, d in shots) * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                           "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
    t0 = time.time()
    with Pool(workers) as pool:
        for b in pool.imap(frame, range(n), chunksize=8):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    return n, time.time() - t0


# ================================================================== motion test, shot 1: the map builds itself
CX, CY, ORX, ORY = 1210, 580, 590, 325
IRX, IRY = ORX * .74, ORY * .69
HX, HY = 1010, 212


def _map_base(cv):
    c = cv.ctx
    src(c, "#C9BF8D"); c.paint()
    rnd = random.Random(4)
    for _ in range(26):
        ell(c, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(80, 220), rnd.uniform(30, 70)); src(c, "#BBB37E", .5); c.fill()
    for w, col in ((40, "#9DAE8D"), (28, "#8DB9BE")):
        line(c, [(-40, 985), (300, 960), (620, 1000), (1000, 985), (1400, 1010), (1960, 960)], col, w, True)
    map_hill(c, HX, HY + 14, 300, 128, 3, 30)
    map_hill(c, 250, 640, 300, 225, 3, 34)
    for x, y, h in ((560, 120, 90), (90, 300, 100), (470, 300, 80), (1600, 180, 90), (1690, 220, 70), (1870, 330, 95), (1850, 860, 90), (560, 900, 80)):
        tree(c, x, y, h, lw=4, leaf="#7E9657")
    c.new_path(); ell(c, CX, CY, IRX - 28, IRY - 18); ink(c, "#B9B77E", 0)


def _north(a):
    """0 at the north of the ring, 1 at the south."""
    return abs((a + math.pi / 2 + math.pi) % TAU - math.pi) / math.pi


def _wedge(c, p):
    """Clip to the part of the ring already built (spreads from north both ways)."""
    c.new_path(); c.move_to(CX, CY)
    for i in range(61):
        c.line_to(*ring_pt(CX, CY, ORX * 1.3, ORY * 1.3, -math.pi / 2 + (i / 30 - 1) * math.pi * min(p, 1)))
    c.close_path(); c.clip()


def _annulus(c, r0, r1, col):
    c.new_path(); ell(c, CX, CY, *r1); ell(c, CX, CY, *r0)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); src(c, col); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)


def _map_troops():
    """Fixed cast for the map shot."""
    rnd = random.Random(8)
    romans, relief = [], []
    for i in range(24):
        a = TAU * (i + .5) / 24
        o = i % 2 == 0
        x, y = ring_pt(CX, CY, (ORX + IRX) / 2 + (30 if o else -28), (ORY + IRY) / 2 + (18 if o else -14), a)
        if (abs(x - CX) < 190 and y > CY) or (x < CX - 410 and -95 < y - CY < 190):
            continue
        t0 = (3.75 if o else 2.15) + 1.05 * _north(a) + rnd.uniform(-.05, .05)
        romans.append((x, y + 26, "legionary2" if i % 4 < 2 else "legionary", 1 if (math.cos(a) > 0) == o else -1, t0, rnd.random()))
    for r in range(5):
        for q in range(7 - (r in (0, 4))):
            relief.append((78 + q * 56 + (r in (0, 4)) * 28 + rnd.uniform(-6, 6), 530 + r * 54 + rnd.uniform(-5, 5), ALL_GAULS[rnd.randrange(9)],
                           5.0 + (6 - q) * .09 + rnd.uniform(0, .28), ("shake", "taunt", "bang", "idle")[rnd.randrange(4)], rnd.uniform(0, 9)))
    return romans, relief


MAP_ROMANS, MAP_RELIEF = _map_troops()


def shot_map(cv, t):
    c = cv.ctx
    push(cv, 1000, 560, 1 + .03 * ease(t / 8.4))
    put(cv, _map_base)
    # hill rises in steps, then huts and people
    for i in range(3):
        k = back(seg(t, .12 + .13 * i, .62 + .13 * i))
        if k > .02:
            col = mix("#97A064", "#C3C78B", i / 2)
            c.new_path(); ell(c, CX, CY + 24 - i * 26 * k, 330 * (1 - .2 * i) * k, 158 * (1 - .2 * i) * k); ink(c, col, 4, mix(col, "ink", .4))
    pi, po = 1.12 * ease(seg(t, 1.9, 3.25)), 1.12 * ease(seg(t, 3.4, 4.9))
    c.save(); _wedge(c, pi); _annulus(c, (IRX - 28, IRY - 18), (IRX - 4, IRY - 2), "#6E5B41"); c.restore()
    c.save(); _wedge(c, po)
    _annulus(c, (IRX - 4, IRY - 2), (ORX + 8, ORY + 4), "#EFC06C"); _annulus(c, (ORX + 8, ORY + 4), (ORX + 30, ORY + 22), "#6E5B41"); c.restore()
    rise = lambda p: lambda a, tower: back((p - _north(a) - (.05 if tower else 0)) / (.16 if tower else .11), 2.4) if p - _north(a) > (.05 if tower else 0) else 0
    ring_wall(c, CX, CY, ORX, ORY, math.pi, TAU, 130, grow=rise(po))
    ring_wall(c, CX, CY, IRX, IRY, math.pi, TAU, 90, 26, 10, grow=rise(pi))
    for i, (x, y, s) in enumerate(((0, -70, 1), (-78, -62, 1), (80, -62, 1), (-150, -38, .9), (152, -38, .9))):
        sx, sy = pop(seg(t, .6 + .09 * i, .98 + .09 * i))
        if sy > .02:
            c.save(); c.translate(CX + x, CY + y); c.scale(sx, sy); hut(c, 0, 0, s, 3.5); c.restore()
    it = []
    for i, (x, y, k) in enumerate(((4, 56, "vercingetorix"), (-60, 48, "gaul_bare"), (70, 48, "gaul_young"), (-120, 30, "gaul"), (130, 28, "gaul_elder"))):
        it.append((CY + y, "in", (CX + x, k, .95 + .1 * i, 1 if x > 0 else -1, i * 1.7)))
    it += [(y, "roman", (x, k, t0, f, sd)) for x, y, k, f, t0, sd in MAP_ROMANS]
    it += [(y, "relief", (x, k, ta, cyc, sd)) for x, y, k, ta, cyc, sd in MAP_RELIEF]
    for y, role, v in sorted(it, key=lambda q: q[0]):
        if role == "relief":
            x, k, ta, cyc, sd = v
            u = seg(t, ta - 1.9, ta)
            d = 640 * (1 - u) * (1 + .35 * (1 - u)) / 1.35        # slows down a little before stopping
            if u > 0:
                soldier(cv, k, x - d, y, 100, t, -d / 100, ta, cyc, sd, 1, lw=10)
            continue
        if role == "in":
            x, k, t0, f, sd = v
            sx, sy = pop(seg(t, t0, t0 + .4))
            if sy > .02:
                worried = ease(seg(t, 2.3 + .1 * sd, 2.9 + .1 * sd))       # they notice the wall
                e = blend(expr("stern", mouth="wobble"), expr("worried"), worried)
                p = idle("guard", t, sd, 1 + worried)
                p["look"] = (.35 + .5 * math.sin(t * 2.1 + sd) * worried, 0); p["blink"] = blink_at(t, 2.6 + .3 * sd, 5.1 + .2 * sd)
                draw_live(cv, k, x, y, 112 if k == "vercingetorix" else 88, f, p, e, sx, sy, lw=10)
        else:
            x, k, t0, f, sd = v
            sx, sy = pop(seg(t, t0, t0 + .38))
            if sy > .02:
                draw_cycle(cv, k, x, y, 88, "idle", (t - t0) / 2.6 + sd, f, "stern", 10, sx, sy, weapon="pilum")
    ring_wall(c, CX, CY, IRX, IRY, 0, math.pi, 90, 26, 10, grow=rise(pi))
    ring_wall(c, CX, CY, ORX, ORY, 0, math.pi, 130, grow=rise(po))
    # Caesar hops in, then points at the relief army
    u = seg(t, 4.55, 4.95)
    if u > 0:
        land = track(t, (4.95, 0), (5.02, 1), (5.3, 0, back))
        y = CY + 76 - 170 * (1 - u * u)
        rest = get_pose({"hand_f": (62, -130), "hand_b": (-46, -140), "wind": -14})
        p = track(t, (5.9, rest), (6.15, {**rest, "hand_f": (48, -205), "lean": -9, "tilt": -4}), (6.36, {**get_pose("command"), "hand_f": (134, -262), "lean": 9, "tilt": 4}, out),
                  (6.7, {**get_pose("command"), "lean": 3}))
        p = idle(p, t, .3); p["flutter"] = 7; p["wind"] = -20 + 7 * math.sin(t * 2.3); p["blink"] = blink_at(t, 5.45, 7.2)
        draw_live(cv, "caesar", CX - 512, y, 158, -1, p, "stern", (1 + .16 * land) * out(.3 + 2 * u), (1 - .16 * land) * out(.3 + 2 * u), rim=("white", 4), lw=8, t=t)
    # weak point: dashes march, then arrows draw on
    k = ease(seg(t, 6.3, 6.8))
    if k:
        c.save()
        c.new_path()       # keep the dashes off the ring wall
        c.rectangle(0, 0, W, H); ell(c, CX, CY, ORX + 30, ORY + 22); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        c.set_dash([26, 20], -t * 26); c.new_path(); ell(c, HX, HY + 14, 312 * (.9 + .1 * k), 138 * (.9 + .1 * k)); src(c, "accent", k); c.set_line_width(9); c.stroke(); c.restore()
    for a, pts in ((6.45, [(468, 655), (525, 650), (592, 640)]), (6.75, [(450, 440), (555, 290), (770, 205)])):
        u = ease(seg(t, a, a + .6))
        if u:
            nudge = 5 * math.sin((t - a) * 4) * seg(t, a + .6, a + .9)
            c.save(); c.translate(nudge, 0); arrow(c, pts, "green", 44 * min(1, .25 + u * 1.5), lw=7 * min(1, .25 + u * 1.5), t=max(u, .15)); c.restore()
    pop_label(cv, "TRAPPED GAULS", CX, CY + 118, 44, seg(t, 1.35, 1.7), bar="blue")
    pop_label(cv, "ROMANS", CX, CY + 260, 44, seg(t, 4.75, 5.1), bar="cloak_hero")
    pop_label(cv, "RELIEF ARMY", 255, 356, 50, seg(t, 5.55, 5.9), bar="green")
    pop_label(cv, "WEAK POINT", HX, 92, 46, seg(t, 6.95, 7.3), c="ink", bg="accent")
    text(c, "North is up. Not to scale.", 1880, 62, 30, "ink", None, anchor="r")
    vignette(cv, .2)


# ================================================================== shot 2: the wall at dusk
def _dusk(cv):
    sky(cv, "dusk", 440)
    glow(cv.ctx, 1420, 410, 620, "#FFD27A", .9)
    ell(cv.ctx, 1420, 392, 74); ink(cv.ctx, "#FFF0BE", 0)
    hills(cv, 408, 22, "#7E4A63", 5, 300); hills(cv, 436, 9, "#6A4156", 7, 260)


def _wall_tint(z):
    return "#D98A5A", round(clamp((z - 11) / 45, 0, .62), 2)


def _wall_cast():
    """Gauls: (kind, goal s, goal o, start s, start o, arrival time, loop, seed, weapon). Near ones never overlap."""
    rnd = random.Random(11)
    cam, near, cast = Cam(z0=6.2, z1=38.7), [], []
    hero = [("gaul_blue", 7.2, 9.3, 8.4, 13.3, 2.3, "shake", 1.0, "longsword"), ("gaul_noble", 5.9, 2.35, 10.2, 2.45, 2.5, "taunt", 2.0, "spear"),
            ("gaul_bare", 10.4, 2.3, 12.7, 2.45, 1.6, "shake", 3.3, "longsword"), ("gaul_tall", 10.6, 11.0, 11.6, 15.2, 3.1, "bang", 4.1, "torch")]
    rest = []
    for o, n, lo, hi in ((5.7, 6, 12, 52), (9.4, 10, 8, 55), (11.6, 11, 12, 60), (14, 12, 13, 64), (17, 13, 16, 66), (20.5, 14, 20, 70), (25, 15, 26, 76)):
        for i in range(n):
            s = lo + (hi - lo) * (i / n) ** 1.25 + rnd.uniform(-.7, .7)
            oo = o + rnd.uniform(-.3, .3)
            s0, o0 = (s + 3.2, oo) if o < 6 else (s + .8, oo + rnd.uniform(3, 4.5))
            rest.append((ALL_GAULS[rnd.randrange(9)], s, oo, s0, o0, rnd.uniform(1.2, 5.6), ("shake", "bang", "taunt", "idle")[rnd.choices(range(4), (4, 3, 4, 1))[0]],
                         rnd.uniform(0, 20), ("spear", "longsword", "spear", "torch", "spear")[rnd.randrange(5)]))
    near.append(cam(8.6, 5.7))
    for g in hero + sorted(rest, key=lambda q: cam.z(q[1], q[2])):
        x, y, m = cam(g[1], g[2])
        if cam.z(g[1], g[2]) < 20:
            if g not in hero and any(abs(x - a) < max(n, m) * 1.05 and abs(y - b) < n * 2.5 for a, b, n in near):
                continue
            near.append((x, y, m))
        cast.append(g)
    return cast


WALL_GAULS = _wall_cast()
THROWS = {11.6: (.55, 3.6), 13.8: (2.3, 5.2), 16.0: (1.15, 4.1), 18.4: (3.0, 5.6), 26.8: (.9, 3.9), 29.3: (2.0, 4.8), 31.5: (1.4, 4.4), 34: (2.7, 5.3), 36.5: (.5, 3.3)}
READY = {**get_pose("throw"), "hand_b": (-98, -280), "weapon": 70}


def throw_pose(t, times):
    """Ready -> wind up -> release -> reach down for the next pilum -> ready. Returns (pose, has pilum)."""
    for r in times:
        u = t - r
        if -.55 < u < 1.7:
            p = track(u, (-.55, READY), (-.13, {**READY, "hand_b": (-118, -262), "lean": -20, "tilt": -8, "weapon": 62, "bob": 4, "hand_f": (92, -214)}),
                      (0, {**READY, "hand_b": (44, -312), "lean": 14, "tilt": 5, "weapon": 84, "hand_f": (62, -170)}, linear),
                      (.14, {**READY, "hand_b": (84, -238), "lean": 22, "tilt": 9, "weapon": 100, "hand_f": (52, -150)}, out),
                      (.55, {**READY, "hand_b": (10, -128), "lean": 8, "weapon": 84, "hand_f": (64, -165)}), (.95, {**READY, "hand_b": (-84, -120), "lean": 0, "weapon": 80}), (1.7, READY))
            return p, not 0 <= u < .8
    return READY, True


def _flights():
    """Each throw becomes one javelin flight: (release, s0, landing s, landing o)."""
    rnd = random.Random(5)
    goals = iter([(16.8, 7.4), (18.6, 10.6), (14.6, 7.3), (12.6, 5.6), (19.5, 7.2), (16.5, 9.0), (18.5, 5.6), (20.0, 8.7)])       # open ground, spread out
    return [(r, s, *(next(goals) if s < 20 else (s + rnd.uniform(-3, 1), rnd.uniform(6, 13)))) for s, rs in THROWS.items() for r in rs]


FLIGHTS = _flights()


def _pilum(cv, cam, t, r, s0, s1, o1, tint):
    dur = .95
    pos = lambda u: cam(s0 + (s1 - s0) * u, -.75 + (o1 + .75) * u, 4.55 * (1 - u) + 7.2 * u * (1 - u))
    u = min((t - r) / dur, 1)
    x, y, m = pos(u)
    x0, y0, _ = pos(max(0, u - .03)); x1, y1, _ = pos(min(1, max(u, .03) if u < 1 else 1))
    a = math.degrees(math.atan2(x1 - x0, -(y1 - y0)))
    if u >= 1:
        a += 7 * math.exp(-(t - r - dur) * 7) * math.sin((t - r - dur) * 38)      # quivers when it sticks
    c, k = cv.ctx, m * 2.45 / 400
    c.save()
    if u >= 1:
        c.rectangle(x - 300, y - 400, 600, 400 + m * .04); c.clip()
    c.translate(x, y); c.rotate(math.radians(a)); c.scale(k, k); c.translate(0, 160 * u)
    draw_weapon(c, "pilum", 0, 0, 0, 6); c.restore()


def _night_sky(cv):
    sky(cv, "night", 440)
    rnd = random.Random(2)
    for _ in range(80):
        ell(cv.ctx, rnd.uniform(0, W), rnd.uniform(0, 340), rnd.uniform(1.2, 2.8)); ink(cv.ctx, "#E8ECF6", 0)
    hills(cv, 408, 22, "#22305A", 5, 300); hills(cv, 436, 9, "#1C274C", 7, 260)


def shot_wall(cv, t, light="dusk", caesar=True, look_both=False, horn=True, speed=1):
    c = cv.ctx
    t *= speed
    flames = []
    d = 1.3 * (.12 * ease(t / 6.2) + .88 * (t / 6.2))            # slow dolly toward the wall, real parallax
    cam = Cam(z0=7.5 - d, z1=40 - d)
    c.save(); push(cv, 1100, 430, 1 + .018 * d); put(cv, _dusk if light != "night" else _night_sky)
    for x, y, s, a, v in ((250, 120, 1.9, .30, 9), (1150, 190, 1.5, .35, 6), (1700, 110, 2.1, .32, 11), (800, 70, 1.2, .25, 7)):
        c.save(); c.translate(x + v * t, y); c.scale(1.5, .42); cloud(c, 0, 0, s, "#FFB070" if light != "night" else "#5A6C9A", a); c.restore()
    c.restore()
    g = cairo.LinearGradient(0, 438, 0, H)
    for q, col in ((0, "#CF9A5E"), (.3, "#A08A54"), (1, "#565239")):
        g.add_color_stop_rgb(q, *rgba(col)[:3])
    c.new_path(); c.rectangle(0, 438, W, H); c.set_source(g); c.fill()

    def strip(o0, o1, col, y0=0, y1=0):
        s0 = lambda o: max(-4, (.95 - cam.o[1] - cam.n[1] * o) / cam.d[1])
        poly(c, [cam(s, o0, y0)[:2] for s in np.linspace(s0(o0), 70, 30)] + [cam(s, o1, y1)[:2] for s in np.linspace(70, s0(o1), 30)]); ink(c, col, 0)
    for o in (3.0, 6.4):
        strip(o, o + 2.0, "#3B2531"); strip(o + 1.15, o + 2.0, "#6E4A3C")
        if o == 3.0:
            w = .05 * math.sin(t * 1.6)
            strip(o + .3, o + 1.35, "#5E7796"); strip(o + .5 + w, o + .62 + w * .5, "#C9A7A0"); strip(o + .86 - w, o + .92 - w * .6, "#A9A3B4")
    strip(1.9, 0, "#75714A", 0, 2.0); strip(1.9, 1.0, "#5F5C3E", 0, 1.0)
    rnd = random.Random(21)
    for _ in range(34):
        o = rnd.choice((.6, 1.4, 2.4, 5.7, 9.5, 11, 13))
        s, oo = rnd.uniform(-2, 16), o + rnd.uniform(-.25, .25)
        if cam.z(s, oo) < 1.5:
            continue
        x, y, m = cam(s, oo, 2 * max(0, 1 - o / 1.9))
        for e in (-1, 0, 1):
            line(c, [(x + e * m * .03, y), (x + e * m * .09 + m * .025 * math.sin(t * 2.6 + x * .01), y - m * (.2 - .05 * abs(e)))], "#3F422C", m * .035)

    it, ds = [], .42
    it += [(cam.z(-3 + i * ds, 0), "stake", i) for i in range(155)]
    it += [(cam.z(s, -1.1), "roman", s) for s in (2.5, 11.6, 13.8, 16.0, 18.4, 26.8, 29.3, 31.5, 34, 36.5, 46, 49, 52)]
    it += ([(cam.z(4.4, -1.0), "caesar", 0)] if caesar else []) + ([(cam.z(8.6, 5.7), "horn", 0)] if horn else [])
    it += [(cam.z(s, 1.3), "ladder", s) for s in (13.4, 25)]
    it += [(cam.z(s, -.2), "tower", s) for s in (7.0, 21.5, 39.5, 56)]
    for g in WALL_GAULS:
        k, s, o, s0, o0, ta, cyc, sd, w = g
        L = math.hypot(s - s0, o - o0)
        v = 1.55                                          # metres per second, eased to a stop
        rem = max(0, ta - t)
        q = min(1.25, v * (rem if rem > .5 else rem * rem / 1.0 + rem * .5) / L)
        it.append((cam.z(s + (s0 - s) * q, o + (o0 - o) * q), "gaul", (k, s + (s0 - s) * q, o + (o0 - o) * q, -q * L / 2.35, ta, cyc, sd, w)))
    for r, s0, s1, o1 in FLIGHTS:
        if t >= r:
            u = min((t - r) / .95, 1)
            it.append((cam.z(s0 + (s1 - s0) * u, -.75 + (o1 + .75) * u), "pilum", (r, s0, s1, o1)))
    for z, k, v in sorted(it, key=lambda q: -q[0]):
        if z < 1.2:
            continue
        if k == "stake":
            rnd = random.Random(v * 7 + 1)
            s = -3 + v * ds
            wall_stake(c, cam, s, ds, 1.9, 3.75, mix(mix("#A8703E", "ink", rnd.uniform(0, .2)), "#D98A5A", _wall_tint(z + d)[1]), rnd)
            if v % 3 == 0 and z < 34:
                A, B = cam(s, .1, 2.0), cam(s - .1, 1.25, 2.5)
                C1, C2 = cam(s + .02, .6, 2.22), cam(s + .35, 1.0, 2.75)
                for col, w in (("ink", .15), ("wood_l", .075)):
                    line(c, [A[:2], B[:2]], col, A[2] * w); line(c, [C1[:2], C2[:2]], col, A[2] * w * .9)
        elif k == "pilum":
            _pilum(cv, cam, t, *v, None)
        elif k == "ladder":
            m = cam(v, 1.2)[2]
            at = lambda q, u: tuple(cam(v + q, 2.3, 0)[i] * (1 - u) + cam(v + q, -.1, 3.95)[i] * u for i in (0, 1))
            for q in (0, .9):
                tube(c, [at(q, 0), at(q, 1)], "wood_l", m * .09, m * .035, False)
            for u in np.linspace(.08, .94, 9):
                tube(c, [at(0, u), at(.9, u)], "wood_l", m * .06, m * .03, False)
            n = (t + (.35 if v > 20 else 0)) / .8                       # one rung per step, with a pause
            step = int(n) + ease((n % 1) / .6)
            lift = math.sin(math.pi * clamp((n % 1) / .6))
            left = int(n) % 2
            x, y = at(.45, min(.13 + step * .04, .5))
            p = idle({**get_pose("raise"), "foot_f": (20, -34 - (14 * lift if left else 0)), "foot_b": (-16, -(14 * lift if not left else 0)), "lean": 12 + 4 * lift,
                      "hand_b": (-104, -270 - 14 * lift), "bob": -4 * lift, "tilt": 3 * lift}, t, v)
            draw_live(cv, "gaul_young" if v < 20 else "gaul", x, y, m * 2.3, -1, p, expr("fierce"), tint=_wall_tint(z + d), weapon="longsword", t=t)
        elif k == "roman":
            x, y, m = cam(v, -1.1, 2.35)
            p, armed = throw_pose(t, THROWS.get(v, ()))
            near = z < 15
            draw_live(cv, "legionary" if int(v * 10) % 2 else "legionary2", x, y, m * 2.45, 1, {**idle(p, t, v), **(dict(turn=math.cos(t * 1.5 + v), look=(.9 * math.cos(t * 1.5 + v), 0)) if look_both and armed else {})}, expr("fierce" if not look_both else "worried"), tint=_wall_tint(z + d),
                      weapon="pilum" if armed else None, shield=None, lw=7 if near else 8)
        elif k == "caesar":
            x, y, m = cam(4.4, -1.0, 3.3)
            rest, cmd = get_pose({"hand_f": (62, -140), "hand_b": (-46, -140)}), {**get_pose("command"), "lean": 4}
            p = track(t, (.55, rest), (.95, {**rest, "hand_f": (44, -208), "lean": -11, "tilt": -6, "bob": 4}), (1.14, {**cmd, "hand_f": (136, -266), "lean": 14, "tilt": 5}, out), (1.5, cmd),
                      (3.4, cmd), (3.75, {**cmd, "hand_f": (86, -318), "lean": -8, "tilt": -5, "bob": 3}), (3.95, {**cmd, "hand_f": (134, -226), "lean": 15, "tilt": 6}, out), (4.35, {**cmd, "hand_f": (130, -242)}))
            p = idle(p, t, .5); p["wind"] = -56 + 15 * math.sin(t * 2.1) + 6 * math.sin(t * 4.7); p["flutter"] = 13; p["blink"] = blink_at(t, .5, 2.9, 5.1)
            talk = max(seg(t, 1.0, 1.12) * (1 - seg(t, 2.3, 2.5)), seg(t, 3.8, 3.92) * (1 - seg(t, 4.9, 5.1)))
            e = expr("shout", open_mouth=.1 + talk * (.35 + .75 * abs(math.sin(t * 11))), brow=9)
            draw_live(cv, "caesar", x, y, m * 2.75, 1, p, e, rim=("#FFE3A8", 3), t=t)
        elif k == "tower":
            def crew(P, m, v=v, z=z):
                for a in (.75, .25):
                    x, y, q = cam(v + a * 2.6, -1.2, 6.3)
                    p, armed = throw_pose(t, (1.8 + v * .03, 4.7 + v * .01)) if a > .5 else (get_pose("guard"), True)
                    draw_live(cv, "legionary", x, y, q * 2.3, 1, idle(p, t, v + a), expr("shout", open_mouth=.5 + .5 * abs(math.sin(t * 7 + v + a))), tint=_wall_tint(z + d), shield=None,
                              weapon=("pilum" if armed else None) if a > .5 else "vexillum", t=t * 1.25 + v)
            tower3(c, cam, v, crew=crew)
            m = cam(v, 0)[2]
            for a in (1,):                  # torch on the front corner
                x, y = cam(v + a * 2.6, .25, 7.1)[:2]
                fl = 1 + .12 * math.sin(t * 13 + v + a * 2) + .07 * math.sin(t * 21 + a)
                glow(c, x, y - m * .55, m * 1.5 * fl, "#FFB347", .5); flames.append((x, y, m, t + v + a * 1.7, fl))
                c.save(); c.translate(x, y); c.scale(m * .0062, m * .0062); draw_weapon(c, "torch", 0, -46, 0, 6, t + v + a * 1.7); c.restore()
        elif k == "horn":
            x, y, m = cam(8.6, 5.7)
            _shadow(c, x, y, m)
            b = track(t % 2.4, (0, 0), (.3, -1), (.7, 1, back), (1.7, .8), (2.4, 0))         # breath in, blow
            p = idle({**get_pose("guard"), "lean": -5 * b, "tilt": -5 * b, "hand_b": (-106, -176 - 20 * max(0, b)), "weapon": -6 * b, "bob": -2 * b, "hand_f": (70, -140 - 12 * b)}, t, 2)
            draw_live(cv, "gaul_teal", x, y, m * 2.35, -1, p, expr("shout", open_mouth=.35 + .65 * max(0, b)), weapon="carnyx", shield=None, t=t)
        else:
            kind, s, o, dist, ta, cyc, sd, w = v
            x, y, m = cam(s, o)
            if -250 < x < W + 250:
                _shadow(c, x, y, m)
                soldier(cv, kind, x, y, m * 2.35, t, dist, ta, cyc, sd, -1, live=z < 15 or w == "torch" and z < 24, tint=_wall_tint(z + d), weapon=w)
    if light == "night":             # moonlight over everything, then the fires again
        c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.rectangle(0, 0, W, H); src(c, "#7283CC"); c.fill(); c.restore()
        for x, y, m, tt, fl in flames:
            glow(c, x, y - m * .55, m * 3.2 * fl, "#FFA63C", .6)
            c.save(); c.translate(x, y); c.scale(m * .0062, m * .0062); draw_weapon(c, "torch", 0, -46, 0, 6, tt); c.restore()
    vignette(cv, .35)


def _shadow(c, x, y, m):
    c.new_path(); ell(c, x, y, m * .7, m * .11); src(c, "#2A1030", .3); c.fill()


# ================================================================== shot 3: Caesar realises
def _close_bg(cv):
    sky(cv, "dusk", 900)
    glow(cv.ctx, 130, 560, 640, "accent", .6); glow(cv.ctx, 1790, 560, 640, "accent", .6)
    hills(cv, 700, 20, "#5B3550", 5, 300)


def _close_cast():
    rnd = random.Random(3)
    cast, n = [], 0
    for row, (y, h, amt) in enumerate(((800, 300, .62), (900, 380, .42), (1040, 480, .2))):
        for sgn in (-1, 1):
            for i in range(4 - (row > 1)):
                x = 960 + sgn * (890 - i * (128 + row * 24) + rnd.uniform(-18, 18) + row * 20)
                w = "torch" if row == 0 and i % 2 else ("spear", "longsword")[(i + row) % 2]
                cast.append((ALL_GAULS[(n * 4 + row) % 9], x, y + rnd.uniform(-12, 12), h, -sgn, ("taunt", "shake", "bang")[(i + 2 * row) % 3], rnd.random(), rnd.uniform(.85, 1.15), w, amt))
                n += 1
    return cast


CLOSE_CAST = _close_cast()


def shot_closeup(cv, t):
    c = cv.ctx
    k = 1 + .035 * ease(t / 5.8) + .05 * track(t, (3.05, 0), (3.5, 1, out))
    push(cv, 960, 560, k)
    put(cv, _close_bg)
    fl = 1 + .07 * math.sin(t * 11) + .05 * math.sin(t * 17.3)
    for x in (130, 1790):
        glow(c, x, 620, 420 * fl, "#FFB14A", .28 * fl)
    for kind, x, y, h, f, cyc, ph, sp, w, amt in CLOSE_CAST:
        u = (t * sp / CYCLES[cyc][1] + ph) % 1
        draw_live(cv, kind, x, y, h, f, cycle_pose(cyc, u), expr("shout", open_mouth=CYCLES[cyc][3](u)), tint=("#4A2547", amt), weapon=w, t=t + ph * 9)
    glow(c, 960, 480, 560, "#FFB35C", .5 * fl)
    # eyes lead, head follows about 0.1 s later
    look = track(t, (.72, (.1, .1)), (.84, (-1.0, 0), out), (1.88, (-1.0, 0)), (2.02, (1.0, 0), out), (2.98, (1.0, 0)), (3.14, (0, 0)))
    gaze = lambda q: track(q, (.72, 0), (.8, .12), (1.14, -1, back), (1.88, -1), (1.96, -1.12), (2.34, 1, back), (2.98, 1), (3.3, 0))
    turn, lag = gaze(t - .09), gaze(t - .2)
    jolt = track(t, (2.98, 0), (3.14, -1), (3.36, 1, back), (4.2, .8))             # dip, then the realisation
    shake = .9 * seg(t, 3.3, 3.5) * math.sin(t * 47) * (1 - .5 * seg(t, 4, 5))
    p = get_pose({"hand_f": (62, -128), "hand_b": (-62, -128)})
    p.update(turn=.26 * turn, look=(look[0], look[1]), tilt=-2 + 3.5 * turn + .8 * math.sin(t * 1.7), hx=6 * turn + shake, lean=1.6 * lag, hy=-3.5 * jolt + .8 * math.sin(t * 3 - .6), bob=1.2 * math.sin(t * 3) - 1.5 * jolt,
             blink=blink_at(t, .42, 1.9, 2.96, 4.72))
    calm, alert = expr("gasp" if "gasp" in EXPR else "shock", brow=5, lift=2, open=.86, pupil=1, open_mouth=.07), None
    alert = {**calm, "brow": 0, "lift": 0, "open": 1.0, "pupil": .86, "open_mouth": .14}
    alarm = {**calm, "brow": -4, "lift": -3, "open": 1.08, "pupil": .78, "open_mouth": .3}
    dip = {**alarm, "brow": 2, "lift": 3, "open": .9, "pupil": .8, "open_mouth": .08}
    shock = {**calm, "brow": -8, "lift": -6, "open": 1.3, "pupil": .5, "open_mouth": 1.0}
    e = track(t, (.7, calm), (.95, alert), (1.95, alert), (2.3, alarm), (2.95, alarm), (3.13, dip), (3.38, {**shock, "lift": -7, "open_mouth": 1.18}, out), (3.7, shock), (4.9, shock), (5.5, {**shock, "open_mouth": .85}))

    def drop(a, x0, y0, x1, y1, size):
        """A bead swells, hangs, then slides down and fades off the jaw."""
        g = back(seg(t, a, a + .45))
        q = track(t, (a + .75, 0), (a + 1.0, .06), (a + 1.9, 1, lambda u: clamp(u) ** 1.7))
        return (x0 + (x1 - x0) * q - 4 * math.sin(math.pi * q), y0 + (y1 - y0) * q, size * g * (1 - seg(q, .86, 1)))
    drops = [q for q in (drop(2.2, -47, -14, -37, 48, 1.0), drop(3.55, 50, 12, 38, 50, .8)) if q[2] > .22]
    draw_live(cv, "caesar", 960, 1930, 1800, 1, p, e, lw=4.4, detail=True, sweat=drops, firelight=clamp(.95 * fl, 0, 1.3), nose_dir=clamp(1 + 2 * min(0, turn + .1), -1, 1) if t < 3 else 1, t=0)
    vignette(cv, .5)


SHOTS = [(shot_map, 8.4), (shot_wall, 6.2), (shot_closeup, 5.4)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--crf", type=int, default=19)
    ap.add_argument("--still", help="comma-separated times: write PNG(s) instead of video")
    a = ap.parse_args()
    global _SHOTS
    _SHOTS = SHOTS
    if a.still:
        ts = [float(q) for q in a.still.split(",")]
        for q in ts:
            t0 = time.time()
            b = frame(round(q * FPS))
            p = Path(a.out) if len(ts) == 1 else Path(a.out).with_stem(f"{Path(a.out).stem}-{q:05.2f}")
            Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 4)[..., 2::-1]).save(p)
            print(f"{p} {time.time() - t0:.2f}s")
        return
    n, dt = render_video(SHOTS, a.out, a.workers, a.crf)
    v = n / FPS
    print(f"{a.out}: {v:.1f}s, {n} frames, rendered in {dt:.0f}s = {dt / v:.1f}s per second of video, {Path(a.out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
