#!/usr/bin/env python3
"""Ep17 animation: 8 shots on the scene3d.py assets, timed to work/timing.json.

  PY=~/.cache/blender-venv/bin/python
  pipeline/heavy.sh $PY -W ignore EP/anim3d.py --scene all                    # full render (resumable)
  pipeline/heavy.sh $PY -W ignore EP/anim3d.py --scene p004                   # one scene
  ... --res 270x480 --samples 4                                               # animatic quality
  ... --range 3.2 5.8 --out test.mp4                                          # part of a scene
  ... --count                                                                 # how many 3D renders are needed

How a frame is made: pose(t) sets the 3D scene. If exactly that 3D state was rendered before, the picture is
reused (held poses and loops cost nothing). draw(c, t) then adds the slow 2D camera drift, the orange star,
glows and text at 1080x1920. So a "held" 3D picture still has drift, star sway and overlays moving.
Files: work/frames3d/<res>s<samples>/<scene>/raw/<state>.png and /f0000.png. Finished files are skipped, so a
killed render continues where it stopped. After code changes use --fresh (or --keep to accept old frames).
Output: work/renders/scenes/pNNN.mp4, 1080x1920, 24 fps, H.264 yuv420p, all with the same settings."""
import argparse, hashlib, json, math, os, shutil, subprocess, sys, time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP))
import scene3d as S
from scene3d import ACCENT, FONT, H, STAR_PX, W, View, smooth

FPS = 24
FINAL = ("720x1280", 16)
TIMING = {s["id"]: s for s in json.loads((EP / "work/timing.json").read_text())["segments"]}
SCRIPT = json.loads((EP / "script.json").read_text())
SPRITES = EP / "work/frames3d/sprites"


# ---------------------------------------------------------------- time helpers
def _lines(o):
    if isinstance(o, dict):
        if str(o.get("id", "")).startswith("p0"): yield o
        for v in o.values(): yield from _lines(v)
    elif isinstance(o, list):
        for v in o: yield from _lines(v)


TEXT = {p["id"]: (p.get("tts_text") or p["text"]).split() for p in _lines(SCRIPT)}


def word(pid, w, nth=1):
    """Scene time (s) at which a spoken word starts."""
    g = TIMING[pid]; hits = [i for i, x in enumerate(TEXT[pid]) if x.lower().strip(".,?!:;") == w.lower()]
    return g["speech_start"] - g["start"] + g["words"][hits[nth - 1]]


def frames_of(pid):
    g = TIMING[pid]                       # rounding the scene edges keeps the total exact
    return round(g["end"] * FPS) - round(g["start"] * FPS)


def ease(t, a, b):
    return float(smooth(a, b, t))


def back(t, a, dur, s=1.4):
    """0 -> 1 with a small overshoot."""
    x = min(max((t - a) / dur, 0), 1) - 1
    return 1 + (s + 1) * x**3 + s * x * x


def pop(t, a, out=None, dur=.32):
    """Scale of something that pops in at a and (optionally) shrinks away at out."""
    k = max(0, back(t, a, dur, 2.0)) if t >= a else 0
    return k * (1 - ease(t, out, out + .22)) if out is not None else k


def blink(t, *times):
    return max([0] + [1 - abs(t - x - .09) / .09 for x in times if abs(t - x - .09) < .09])


def slow(t, rate=12):
    """Idle motion is stepped at 12 fps: invisible at this size, and halves the 3D renders."""
    return math.floor(t * rate + 1e-6) / rate


def blend(t, start, *moves):
    """Pose at time t. moves = (time, duration, {fields that change})."""
    p = {**S.Kid.REST, **start}
    for a, dur, new in moves:
        k = back(t, a, dur, 1.1) if t > a else 0
        for f, v in new.items():
            old = p[f]
            p[f] = tuple(x + (y - x) * k for x, y in zip(old, v)) if isinstance(v, tuple) else old + (v - old) * k
    for f in ("smile", "point_L", "point_R"): p[f] = min(max(p[f], 0), 1)
    return p


def idle(p, t, amount=1):
    """Breathing and a little sway on top of a pose."""
    q = slow(t)
    p["breathe"] = amount * math.sin(q * 2 * math.pi / 2.5)
    p["roll"] += 1.6 * amount * math.sin(q * 2 * math.pi / 3.1 + 1)
    p["side"] += 1.2 * amount * math.sin(q * 2 * math.pi / 4.3)
    return p


# ---------------------------------------------------------------- 2D layer
def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


_cache = {}
def cached(fn):
    def f(*a):
        if (fn, a) not in _cache: _cache[fn, a] = fn(*a)
        return _cache[fn, a]
    return f


@cached
def label_art(s, size, fill, edge, tag, ink):
    """Bold text with a short solid edge (tag = None), or on a rounded plate (tag = plate colour)."""
    f = ImageFont.truetype(FONT, size); d = ImageDraw.Draw(Image.new("L", (4, 4)))
    x0, y0, x1, y1 = d.textbbox((0, 0), s, font=f, anchor="ls"); cap = -d.textbbox((0, 0), "H", font=f, anchor="ls")[1]
    dep = round(size * .075); px, py = (round(size * .48), round(size * .36)) if tag else (4, 4)
    w, h = x1 - x0 + 2 * px, cap + 2 * py + dep
    im = Image.new("RGBA", (w + 4, h + round(size * .3) + 4), (0,) * 4); d = ImageDraw.Draw(im); by = 2 + py + cap
    if tag:
        d.rounded_rectangle((2, 2 + dep, w, h), size * .3, fill=edge); d.rounded_rectangle((2, 2, w, h - dep), size * .3, fill=tag)
    else:
        for i in range(dep, 0, -1): d.text((2 + px - x0, by + i), s, font=f, fill=edge, anchor="ls")
    d.text((2 + px - x0, by), s, font=f, fill=ink if tag else fill, anchor="ls")
    return im, (w / 2 + 2, by - cap / 2)      # picture, optical centre


@cached
def pill_art(s, color, edge, w, h, icon):
    k = 2; im = Image.new("RGBA", ((w + 8) * k, (h + 20) * k), (0,) * 4); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * k, 14 * k, (w + 4) * k, (h + 14) * k), h * k // 2, fill=edge)
    d.rounded_rectangle((4 * k, 4 * k, (w + 4) * k, (h + 4) * k), h * k // 2, fill=color)
    hi = Image.new("L", im.size, 0); ImageDraw.Draw(hi).rounded_rectangle((h * .4 * k, 12 * k, (w + 8 - h * .4) * k, 26 * k), 7 * k, fill=70)
    im.paste("white", (0, 0), Image.composite(hi, Image.new("L", im.size, 0), im.getchannel("A")))
    f = ImageFont.truetype(FONT, 50 * k); tw = d.textlength(s, font=f); iw = 62 * k; cx = (w + 8) * k / 2; cy = (h / 2 + 4) * k
    x = cx - (tw + iw) / 2; d = ImageDraw.Draw(im)
    d.text((x + iw, cy), s, font=f, fill="white", anchor="lm")
    i = lambda *p: [(x + a * k, cy + b * k) for a, b in p]
    if icon == "heart":
        t = np.linspace(0, 2 * math.pi, 60)
        d.polygon(i(*zip(20 + 1.3 * 16 * np.sin(t)**3, -1.3 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)))), fill="white")
    elif icon == "speech":
        d.rounded_rectangle([*i((-1, -20))[0], *i((43, 12))[0]], 10 * k, fill="white"); d.polygon(i((8, 8), (24, 8), (8, 24)), fill="white")
        for a in (10, 21, 32): d.ellipse([*i((a - 3.4, -7.4))[0], *i((a + 3.4, -.6))[0]], fill=color)
    else:
        d.pieslice([*i((4, -22))[0], *i((38, 24))[0]], 180, 360, fill="white"); d.rectangle([*i((4, 0))[0], *i((38, 11))[0]], fill="white")
        d.rounded_rectangle([*i((-1, 9))[0], *i((43, 16))[0]], 3 * k, fill="white"); d.ellipse([*i((15, 14))[0], *i((27, 25))[0]], fill="white")
    return im


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
GRAIN = np.random.default_rng(0).uniform(-.5, .5, (H, W, 1)).astype(np.float32) / 255


class Canvas:
    """The finished frame (float RGB, 1080x1920) and the slow camera drift."""
    def __init__(self, zoom=1.0, dx=0, dy=0, cx=W / 2, cy=H / 2):
        self.z, self.dx, self.dy, self.cx, self.cy = zoom, dx, dy, cx, cy
        self.a = np.zeros((H, W, 3), np.float32)

    def p(self, x, y, depth=1):
        """Screen position after the drift. depth < 1 = far away, moves less (parallax)."""
        z = 1 + (self.z - 1) * depth
        return self.cx + (x - self.cx) * z + self.dx * depth, self.cy + (y - self.cy) * z + self.dy * depth

    def raw(self, im, over=False):
        kx, ky = im.width / W, im.height / H
        x0, y0 = self.cx - (self.cx + self.dx) / self.z, self.cy - (self.cy + self.dy) / self.z
        x0, y0 = min(max(x0, 0), W - W / self.z), min(max(y0, 0), H - H / self.z)
        b = np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0 * kx, y0 * ky, (x0 + W / self.z) * kx, (y0 + H / self.z) * ky)), np.float32) / 255
        if over: self.a = self.a * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:]
        else: self.a = b[..., :3].copy()

    def _box(self, x, y, rx, ry):
        x0, x1, y0, y1 = max(0, int(x - rx)), min(W, int(x + rx) + 2), max(0, int(y - ry)), min(H, int(y + ry) + 2)
        return (slice(y0, y1), slice(x0, x1)) if x1 > x0 and y1 > y0 else None

    def glow(self, x, y, r, color, k, ry=None, power=2.2):
        ry = ry or r; b = self._box(x, y, r, ry)
        if k <= 0 or not b: return
        d = np.sqrt(((XX[b] - x) / r) ** 2 + ((YY[b] - y) / ry) ** 2)
        self.a[b] = 1 - (1 - self.a[b]) * (1 - np.clip(k * np.clip(1 - d, 0, 1) ** power, 0, 1)[..., None] * rgb(color))

    def dot(self, x, y, r, color, k=1):
        """Small round light with smooth edge."""
        b = self._box(x, y, r + 1, r + 1)
        if k <= 0 or r <= 0 or not b: return
        m = (np.clip(r + .5 - np.hypot(XX[b] - x, YY[b] - y), 0, 1) * k)[..., None]
        self.a[b] = self.a[b] * (1 - m) + rgb(color) * m

    def paste(self, im, x, y, scale=1, rot=0, alpha=1, anchor=None, light=1):
        if scale <= .02 or alpha <= 0: return
        ax, ay = anchor or (im.width / 2, im.height / 2)
        w, h = im.width * scale, im.height * scale; c, s = math.cos(rot), math.sin(rot)
        rx = (abs(w * c) + abs(h * s)); ry = (abs(w * s) + abs(h * c)); b = self._box(x, y, rx, ry)
        if not b: return
        ox, oy = b[1].start, b[0].start; n = (b[1].stop - ox, b[0].stop - oy)
        src = im
        if scale < .6:                                  # shrink first, for clean edges
            src = im.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS)
        fx, fy = src.width / w, src.height / h; ax, ay = ax * scale * fx, ay * scale * fy
        m = (c * fx, s * fx, ax - ((x - ox) * c + (y - oy) * s) * fx, -s * fy, c * fy, ay - (-(x - ox) * s + (y - oy) * c) * fy)
        t = np.asarray(src.convert("RGBa").transform(n, Image.AFFINE, m, Image.BICUBIC), np.float32) / 255
        self.a[b] = self.a[b] * (1 - t[..., 3:] * alpha) + t[..., :3] * alpha * light

    def text(self, s, x, y, size, k=1, rot=0, alpha=1, tag=None, ink="#1B2130", edge="#6F7F9C"):
        im, anchor = label_art(s, size, "white", edge, tag, ink)
        self.paste(im, x, y, k, rot, alpha, anchor)

    def quad(self, im, corners):
        """Paste a picture into four screen corners (TL, TR, BR, BL)."""
        w, h = im.size; A, y = [], []
        for (X, Y), (u, v) in zip(corners, ((0, 0), (w, 0), (w, h), (0, h))):
            A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]; y += [u, v]
        t = np.asarray(im.convert("RGBa").transform((W, H), Image.PERSPECTIVE, tuple(np.linalg.solve(np.array(A), y)), Image.BICUBIC), np.float32) / 255
        self.a = self.a * (1 - t[..., 3:]) + t[..., :3]

    def finish(self, dim=0):
        a = self.a
        if dim: a = a * (1 - dim * smooth(1130, 1920, YY))[..., None]        # calmer subtitle area
        small = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX), np.float32) / 255
        hot = Image.fromarray((np.clip(small - .72, 0, 1) / .28 * small * 255).astype(np.uint8))
        for r, k in ((3.5, .16), (15, .14)):                                  # soft bloom
            a = 1 - (1 - a) * (1 - k * np.asarray(hot.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32) / 255)
        a = a + GRAIN * (a > .004)
        return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


# ---- the orange star, its outline and its light (2D on top, so they never need a new 3D render)
_star = [Image.open(f) for f in sorted(SPRITES.glob("star_*.png"))] if SPRITES.exists() else []


def star(c, t, k=1, light=1, x=STAR_PX[0], y=STAR_PX[1], depth=.4, size=178, pulse=0, glow=1):
    if k <= 0: return
    x, y = c.p(x, y, depth); r = size * k
    c.glow(x, y, r * (1.12 + .12 * pulse + .05 * math.sin(t * 2.6)), ACCENT, (.52 + .3 * pulse) * light * glow)
    im = _star[int(t * FPS) % len(_star)]
    c.paste(im, x, y, r / im.width / .8 * (1 + .08 * pulse), 0, light)


OUTLINE = None
def outline(c, t, start=-9, k=1, x=STAR_PX[0], y=STAR_PX[1], depth=.4, size=107, pulse=0, r=6.6, alpha=1):
    """Dotted outline of the missing star; dots appear one after another from `start`."""
    global OUTLINE
    if OUTLINE is None:
        a = np.linspace(0, 2 * math.pi, 2001) + math.pi / 2; q = S.star_radius(a, 1); P = np.stack([q * np.cos(a), -q * np.sin(a)], 1)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d = np.arange(30) / 30 * L[-1]
        OUTLINE = np.stack([np.interp(d, L, P[:, 0]), np.interp(d, L, P[:, 1])], 1)
    x, y = c.p(x, y, depth); s = size * k * (1 + .10 * pulse)
    c.glow(x, y, s * 1.6, ACCENT, (.20 + .35 * pulse) * alpha * min(1, max(0, (t - start) / .8)))
    for i, (a, b) in enumerate(OUTLINE):
        g = pop(t, start + i * .022, dur=.22)
        tw = 1 + .22 * math.sin(t * 5 - i * 2 * math.pi / 15)                 # light runs round the dots
        c.glow(x + a * s, y + b * s, r * 3.2, ACCENT, .35 * g * alpha * tw)
        c.dot(x + a * s, y + b * s, r * g * (.9 + .1 * tw) * (1 + .25 * pulse), ACCENT, alpha)


def trickle(c, t, a, b, start, reach=.62, n=9, gap=.19, grow=.7, r=11, depth=.7, alpha=1):
    """Starlight: drops leave the star, get smaller and die out before the lens."""
    (ax, ay), (bx, by) = c.p(*a, .4), c.p(*b, depth)
    head = ease(t, start, start + grow)
    if t < start: return
    for i in range(n):
        u = (i + (t * 1.3) % 1) / n
        if u > head: continue
        x, y = ax + (bx - ax) * (gap + (reach - gap) * u), ay + (by - ay) * (gap + (reach - gap) * u)
        s = (r * (1 - u) ** .7 + 1.5) * min(1, u * n * 1.5)
        c.glow(x, y, s * 2.6, ACCENT, .4 * alpha); c.dot(x, y, s, ACCENT, alpha)


def motes(c, t, a, ra, b, rb, k, n=26, seed=2):
    """Specks of light streaming along the beam."""
    if k <= 0: return
    rng = np.random.default_rng(seed); (ax, ay), (bx, by) = c.p(*a), c.p(*b); L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L, (bx - ax) / L
    for _ in range(n):
        ph, lat, s = rng.uniform(), rng.uniform(-.8, .8), rng.uniform(2.2, 4.6); u = (ph + t * .75) % 1
        x0 = .5 if ra > L * .5 else .3
        u2 = x0 + (1 - x0) * u; w = ra + (rb - ra) * u2
        c.glow(ax + (bx - ax) * u2 + nx * lat * w, ay + (by - ay) * u2 + ny * lat * w, s * 2.4, "#FFFFFF", .8 * k * math.sin(math.pi * u), power=1.5)


def cross(c, t, start, x, y, size, k=1):
    """Thick black cross with a white rim, drawn stroke by stroke."""
    if t < start: return
    im = Image.new("RGBA", (size * 2 + 80,) * 2, (0,) * 4); d = ImageDraw.Draw(im); m = im.width / 2; r = size
    for w, col in ((size * .40, "#FFFFFF"), (size * .27, "#1B1B1F")):
        for i, s in enumerate((1, -1)):
            g = ease(t, start + i * .13, start + .14 + i * .13)
            if g <= 0: continue
            p, q = (m - r * .7 * s, m - r * .7), (m - r * .7 * s + 1.4 * r * s * g, m - r * .7 + 1.4 * r * g)
            d.line((p, q), fill=col, width=round(w))
            for e in (p, q): d.ellipse((e[0] - w / 2, e[1] - w / 2, e[0] + w / 2, e[1] + w / 2), fill=col)
    c.paste(im, x, y, .5 * k)


# ---------------------------------------------------------------- pre-rendered pieces
def sprites():
    """Star turning through one sway, a bright and a dark Moon, and the 'photo' of the kid on the Moon."""
    SPRITES.mkdir(parents=True, exist_ok=True)
    def shoot(name, res, samples, transparent=True):
        s = bpy.context.scene; s.render.film_transparent = transparent
        s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = samples
        s.render.filepath = str(SPRITES / ("tmp_" + name)); bpy.ops.render.render(write_still=True)
        os.replace(SPRITES / ("tmp_" + name), SPRITES / name)
    n = 72
    if not (SPRITES / f"star_{n - 1:02d}.png").exists():
        S.stage((400, 400), 32); View(lens=100); ob = S.orange_star((0, 0, 0), 1.44)
        for i in range(n):
            if (SPRITES / f"star_{i:02d}.png").exists(): continue
            a = 2 * math.pi * i / n
            ob.rotation_euler = (math.radians(-8 + 6 * math.sin(a + 1)), math.radians(5 * math.sin(a)), math.radians(-6 + 24 * math.sin(a)))
            shoot(f"star_{i:02d}.png", (400, 400), 32)
    for name, relief, amb, sun, tint in (("moon_bright", 1, .05, 2.1, "#FFFFFF"), ("moon_dark", 0, .010, .05, "#C4CFE6")):
        if (SPRITES / f"{name}.png").exists(): continue
        S.stage((900, 900), 64); S.set_ambient(amb); View(lens=200)
        m = S.moon((0, 0, 0), .8, relief=relief); m.rotation_euler = (.3, .2, 1.1)
        S.sun((-.62, .68, -.42) if relief else (.9, .45, -.2), sun, tint, only=[m])
        shoot(f"{name}.png", (900, 900), 64)
        im = Image.open(SPRITES / f"{name}.png"); im.crop(im.getchannel("A").getbbox()).save(SPRITES / f"{name}.png")
    if not (SPRITES / "photo_kid.png").exists():
        S.stage((640, 640), 48); v = View(eye=.95, horizon=1105); S.lunar_ground(keep_flat=(0, 0, .55), shade=.36, seed=12, spots=190)
        k = S.Kid(v.at(540, 1357), 2.75); k.pose(turn=8, R=(.80, -.2, .98), L=(.62, -.1, .05)); lunar_light(k)
        c = bpy.context.scene.camera.data; c.lens *= 1.35; c.shift_y = (1105 - 960) / H * 1.35 - .02
        shoot("photo_kid.png", (640, 640), 48, False)
    _star[:] = [Image.open(f) for f in sorted(SPRITES.glob("star_*.png"))]


def load(name):
    return Image.open(SPRITES / name)


# ---------------------------------------------------------------- shared sets
def lunar_light(kid):
    key = S.sun((.84, .36, -.42), 4.4, "#FFF8F0", 3)
    x = kid.loc.x
    S.area((x + 3.7, 4.2, 4.0), (x, 0, 1.5), 800, 2.5, "#9CC4FF", [kid.root])       # cool rim, on the kid only
    fill = S.area((x - .7, -8, 3.5), (x, 0, 1.3), 170, 5, "#EAF0FF")
    return key, fill


def lunar_set(px, height=2.75, py=1357, seed=12):
    v = View(eye=.95, horizon=1105)
    at = v.at(px, py)
    g = S.lunar_ground(keep_flat=(at.x, 0, .55), shade=.36, seed=seed, spots=190)
    k = S.Kid(at, height)
    return v, k, g, lunar_light(k)


class Toy:
    """The toy camera on its mini tripod, with shutter and turning head."""
    def __init__(self, v, px, py, scale, foot_py, target, legs=.55, y=0):
        self.pos = v.at(px, py, y); self.scale = scale
        c = self.c = S.photo_camera(self.pos, target, scale, opening=0)
        self.foot = v.at(px, foot_py, y).z
        S.tripod(self.pos + Vector((0, 0, -.82 * scale)), self.foot, legs, scale * .95)
        self.target = Vector(target)

    def look(self, target):
        S.aim(self.c["root"], Vector(target) - self.pos)

    def shutter(self, k, glow=1.6):
        S.set_shutter(self.c["blades"], k); self.c["glow"].default_value = glow; return [round(k, 4), round(glow, 3)]

    def front(self):
        bpy.context.view_layer.update()
        return self.c["lens"].matrix_world @ Vector((0, 0, .74))


def screen(v, p):
    u = v.unit(p.y); return W / 2 + p.x * u, v.hz - (p.z - v.eye) * u


# ---------------------------------------------------------------- the shots: each returns (pose, draw)
def p001():
    """Kid on the Moon looks up: why no stars?"""
    w = lambda x, n=1: word("p001", x, n)
    v, k, _, _ = lunar_set(440)
    q = S.question_mark(v.at(775, 960, -.2), 1.25)
    ask, no = w("wondered"), w("no")
    chin = (.40, -.52, .50)

    def pose(t):
        p = blend(t, dict(turn=4, smile=1, L=(.78, -.1, .30), R=(.78, -.1, .30)),
                  (.42, .35, dict(L=(.60, -.14, .02), R=(.60, -.14, .02))),
                  (w("space") - .1, .5, dict(turn=24, up=20, side=6)),                        # looks up at the sky
                  (w("life") - .2, .5, dict(turn=-14, side=-12, up=14)),                      # searches the other side
                  (w("have"), .5, dict(turn=24, side=8, up=8, smile=0)),
                  (ask - .1, .4, dict(R=chin, roll=9)),                                       # hand to the chin
                  (w("their"), .5, dict(up=27, side=10, roll=0)),
                  (no - .15, .35, dict(R=(.76, -.22, .36), L=(.80, -.26, .40))))              # "none?"
        hop = max(0, .55 * (1 - (t / .42) ** 2)) if t < .42 else 0                            # soft low-gravity landing
        idle(p, t); p["blink"] = blink(t, .95, 2.35, 4.9, 6.9)
        p["hop"] = hop + .09 * math.sin(math.pi * ease(t, no, no + .34))
        p["squash"] = -.04 * (hop > 0) + .10 * (ease(t, .40, .50) - ease(t, .50, .80)) + .05 * (ease(t, no - .16, no - .02) - ease(t, no - .02, no + .12))
        k.pose(**p)
        s = pop(t, ask, no - .30, .38); q.scale = (max(s, .001),) * 3; q.hide_render = s <= .01
        q.rotation_euler = (math.pi / 2, 0, .28 * math.sin(slow(t) * 2.4)); q.location.z = v.at(0, 960).z + .05 * math.sin(slow(t) * 3.2)
        return k.state

    def draw(c, t):
        outline(c, t, no)
        star_pulse = max(0, 1 - abs(t - no - .9) / .3)
        if star_pulse: c.glow(*c.p(*STAR_PX, .4), 210, ACCENT, .25 * star_pulse)
        c.text("NO STARS?", 540, 285, 138, pop(t, no))
    return pose, draw, lambda t: dict(zoom=1.0 + .075 * ease(t, -2, 10), cy=1150, cx=500), .55


def p002():
    """Is it fake? No."""
    w = lambda x, n=1: word("p002", x, n)
    v, k, _, _ = lunar_set(285, 2.6, seed=21)
    pic = np.asarray(load("photo_kid.png").convert("RGB"), np.float32) / 255
    card = S.photo_card(v.at(715, 985, -1.0), pic, 1.22)
    st, ph, fake, real, diff = w("stars"), w("photos"), w("fake"), w("reality"), w("different")
    up = (.86, -.32, .98)

    def pose(t):
        p = blend(t, dict(turn=24, up=24, side=8, smile=0, L=(.76, -.2, .32), R=(.72, -.2, .30)),
                  (st - .3, .38, dict(L=up, point_L=1, smile=1, R=(.62, -.1, .02))),
                  (w("there") + .1, .4, dict(turn=8, up=6, side=0)),                          # to us: "right there!"
                  (w("some"), .4, dict(L=(.60, -.14, .02), point_L=0, smile=.0, turn=20)),
                  (ph, .4, dict(turn=34, side=14, up=0, R=(.40, -.50, .48), roll=6)),         # studies the photo
                  (real - .1, .35, dict(turn=10, side=0, roll=0, R=(.60, -.14, .02), up=4)),
                  (diff - .15, .4, dict(turn=24, up=24, side=8, smile=1, L=up, point_L=1)))   # points at the spot again
        idle(p, t)
        p["side"] += 13 * math.sin((t - real) * 2 * math.pi / .5) * (ease(t, real, real + .1) - ease(t, real + .85, real + 1.05))   # "no no"
        p["L"] = tuple(np.array(p["L"]) + np.array([0, 0, .05]) * p["point_L"] * math.sin(slow(t) * 7) * (1 if t < real else .6))
        p["blink"] = blink(t, .2, 2.1, 3.7, 5.2, 6.75)
        k.pose(**p)
        a, b = back(t, ph - .15, .5, 1.3), ease(t, diff - .25, diff + .2)
        show = t > ph - .15 and b < 1; card.hide_render = not show
        for o in card.children_recursive: o.hide_render = not show
        wob = slow(t)
        card.location = v.at(715 + 700 * (1 - a) + 760 * b**1.6, 985 - 40 * math.sin(math.pi * a) + 14 * math.sin(wob * 2.2) - 130 * b, -1.0)
        card.rotation_euler = (0, math.radians(-7 + 40 * (1 - a) + 45 * b + 2 * math.sin(wob * 1.7)), math.radians(-10 + 60 * (1 - a) + 5 * math.sin(wob * 2.1)))
        return k.state

    def draw(c, t):
        pu = max(0, math.sin(min(max((t - st) / .9, 0), 1) * math.pi)) + .8 * max(0, math.sin(min(max((t - diff) / .8, 0), 1) * math.pi))
        outline(c, t, pulse=pu)
        out = diff - .25; kk = pop(t, fake, out)
        x, y = c.p(712, 1130); shake = 7 * math.sin(t * 60) * max(0, 1 - (t - real) / .3) if t > real else 0
        c.text("FAKE?", x + shake, y, 92, kk, -.06, tag="#FFFFFF", edge="#A9B2C4")
        cross(c, t, real, x + shake, y, 290, 1 - ease(t, out, out + .22))
    return pose, draw, lambda t: dict(zoom=1.03 + .05 * ease(t, -1, 10), cx=620, cy=1000, dx=10 * math.sin(t * .5)), .55


def space_set(moon_px, moon_r, moon_y, toy_px, scale, foot_py, start_target=None, curve=5):
    """Black space: bright Moon, toy camera on a small rock."""
    v = View(); r = moon_r / v.unit(moon_y)
    m = S.moon(v.at(*moon_px, moon_y), r); m.rotation_euler = (.3, .2, 1.1)
    S.sun((-.62, .68, -.42), 2.05, only=[m])
    toy = Toy(v, *toy_px, scale, foot_py, start_target or m.location, legs=.62 * scale / .8)
    S.lunar_ground(z=toy.foot - .05, curve=curve, seed=8, keep_flat=(toy.pos.x, 0, .9), shade=.30, near=-7.6, far=9, wide=7, spots=90, rocks=14)
    S.area((toy.pos.x + 3, 3, 3), toy.pos, 420, 2.5, "#9CC4FF"); S.area((toy.pos.x + 1.2, -7, 1.0), toy.pos, 330, 4, "#EEF3FF")
    return v, m, toy, r


def beams(m_loc, r, toy, target):
    toy.look(target); f = toy.front()
    b = [S.light_beam(m_loc, r * .97 * q, f, toy.c["mouth"] * q, strength=.24, soft=2.6, fade=(.7, 1, .6)) for q in (1, .82, .64, .46)]
    return f, [S.beam_strength(x) for x in b]


def p003():
    """One star, then the sunlit Moon: its light is tiny."""
    w = lambda x: word("p003", x)
    at, r_px, y = (305, 830), 232, -.6
    v, m, toy, r = space_set(at, r_px, y, (775, 1105), .54, 1345)
    home = m.location.copy(); starpt = v.at(*STAR_PX, -2.5)
    f, dims = beams(home, r, toy, home); fpx = screen(v, f)
    glow = S.area(f.lerp(home, .6), toy.pos, 0, .8)
    st, sun, mo, li, tiny = w("star"), w("sunlit"), w("moon"), w("light"), w("tiny")

    def pose(t):
        a = back(t, sun - .15, .85, .8)
        m.location = v.at(at[0] - 560 * (1 - a), at[1] + 420 * (1 - a) + 5 * math.sin(slow(t) * 1.5) * ease(t, mo, mo + 1), y)
        m.rotation_euler = (.3, .2, 1.1 - .9 * (1 - a) + .02 * slow(t))
        g = back(t, sun + .1, .7, 1.2)
        nod = Vector((0, 0, .12 * math.sin(slow(t) * 2.2) * (1 - ease(t, sun - .2, sun))))
        toy.look(starpt.lerp(home, g) + nod)
        k = ease(t, mo + .1, mo + .6)
        for d in dims: d.default_value = .24 * k
        glow.data.energy = 60 * k
        sh = .55 * pop(t, .35, dur=.3) * (1 + .12 * math.sin(slow(t) * 2)) if t < sun else .55
        b = .03 * math.sin(math.pi * ease(t, st, st + .3)); toy.c["root"].scale = (toy.scale * (1 + b),) * 3
        return toy.shutter(sh, .5 + 1.1 * k) + [round(k, 3)]

    def draw(c, t):
        k = ease(t, mo - .3, mo + .5); a = ease(t, sun - .1, sun + .6)
        c.glow(*c.p(at[0], at[1] + 200 * (1 - a)), 560, "#EAF1FF", .40 * a)
        motes(c, t, at, r_px * .9, fpx, 60, ease(t, mo + .3, mo + .8), 20)
        if t < st + .25: outline(c, t, alpha=1 - ease(t, st + .02, st + .22))
        weak = 1 - .28 * ease(t, li - .2, li + .3)                                  # next to the Moon it looks faint
        ring = (t - st) / .55
        if 0 < ring < 1:                                                           # little burst as it lights up
            x, y0 = c.p(*STAR_PX, .4)
            for i in range(10):
                q = i * math.pi / 5 + .3; d = 70 + 95 * (1 - (1 - ring) ** 2); c.dot(x + d * math.cos(q), y0 + d * math.sin(q), 8 * (1 - ring), ACCENT)
        tw = max(0, math.sin((t - w("it's")) * 2 * math.pi / .75)) * (ease(t, w("it's"), w("it's") + .1) - ease(t, w("but"), w("but") + .2))
        star(c, t, pop(t, st, dur=.42) * weak, light=1, pulse=tw + .8 * max(0, 1 - abs(t - st - .2) / .3))
        trickle(c, t, STAR_PX, fpx, li, reach=.80, n=13, r=7, grow=.5)
        c.text("TINY", 905, 800, 60, pop(t, tiny), tag="#FFFFFF", edge="#A9B2C4")
    return pose, draw, lambda t: dict(zoom=1.09 - .07 * ease(t, .3, 5.8), cx=700, cy=900), .3


def p004():
    """BLINK: Moonlight pours in, starlight comes too late."""
    w = lambda x: word("p004", x)
    at, r_px, y = (268, 655), 192, -2.1
    v, m, toy, r = space_set(at, r_px, y, (612, 1055), .80, 1366)
    f, dims = beams(m.location, r, toy, m.location); fpx = screen(v, f)
    glow = S.area(f.lerp(m.location, .75), toy.pos, 0, 1.0)
    b1, b2, br, too, sh = w("blinks"), w("split"), w("bright"), w("too"), w("short")
    pic = Image.new("RGB", (640, 640)); mb = load("moon_bright.png"); s = 330 / mb.width
    c0 = Canvas(); c0.paste(mb, 250, 370, s, light=1.7)
    outline(c0, 5, x=500, y=150, size=96, r=6.5)
    card = S.photo_card(v.at(700, 1100, -2.0), c0.a[:640, :640].clip(0, 1), .98)
    top = toy.pos + Vector((.35, .1, .55))

    def pose(t):
        q = slow(t)
        snap = lambda a, hold: ease(t, a, a + .06) - ease(t, a + hold, a + hold + .06)
        op = .92 * (snap(b1 + .02, .16) + snap(b2 + .02, .16)) + .80 * (ease(t, br - .12, br + .02) - ease(t, too + .10, too + .18))
        k = ease(t, br - .1, br + .3) - ease(t, too + .10, too + .35)
        for d in dims: d.default_value = .24 * (k + .16 * (1 - k))
        glow.data.energy = 75 * k + 12
        kick = sum(max(0, 1 - abs(t - x - .06) / .10) for x in (b1, b2, too + .12))
        toy.c["root"].scale = (toy.scale * (1 + .035 * kick), toy.scale * (1 - .03 * kick), toy.scale * (1 + .035 * kick))
        toy.look(m.location + Vector((.10 * math.sin(q * 1.4), 0, .07 * math.sin(q * 1.9)))) if not kick and k == 0 and t < br else toy.look(m.location)
        m.rotation_euler = (.3, .2, 1.1 + .025 * q)
        a = ease(t, sh, sh + .35); b = back(t, sh + .25, .5, 1.1) if t > sh + .25 else 0
        for o in (card, *card.children_recursive): o.hide_render = t < sh
        start = top + Vector((0, 0, .75 * a)); end = v.at(782, 1115 + 8 * math.sin(q * 2.2), -2.2)
        card.location = start.lerp(end, b) + Vector((0, -.8 * math.sin(math.pi * min(b, 1)), .35 * math.sin(math.pi * min(b, 1))))
        card.scale = (.55 + .45 * b,) * 3
        card.rotation_euler = (math.radians(-12 * (1 - b)), math.radians(6 * b + 2 * math.sin(q * 1.6)), math.radians(-18 * (1 - b) + 6 * math.sin(q * 1.9)))
        return toy.shutter(max(op, 0), .7 + 1.5 * k) + [round(k, 3)]

    def draw(c, t):
        k = ease(t, br - .1, br + .3) - ease(t, too + .10, too + .35)
        c.glow(*c.p(*at), 410 + 60 * k, "#EAF1FF", .34 + .14 * k)
        if k > 0: c.glow(*c.p(*fpx), 230, "#FFFFFF", .30 * k)
        motes(c, t, at, r_px * .9, fpx, 75, k, 30)
        fl = max(0, 1 - abs(t - b1 - .10) / .12) + max(0, 1 - abs(t - b2 - .10) / .12)
        if fl: c.glow(*c.p(*fpx), 300, "#FFFFFF", .55 * fl)
        star(c, t, .96, pulse=.4 * (1 - k) * max(0, math.sin(t * 2.2)), light=1 - .15 * k)
        trickle(c, t, STAR_PX, (fpx[0] + 40, fpx[1]), br + .1, reach=.60, grow=1.1)
        c.text("BLINK", 540, 285, 160, pop(t, b2, br + .7))
    return pose, draw, lambda t: dict(zoom=1.0 + .06 * ease(t, -1, 7.5), cx=560, cy=930), .3


def p005():
    """Phone and street lamp: same thing."""
    w = lambda x: word("p005", x)
    v = View(eye=.95, horizon=1105); S.street()
    k = S.Kid(v.at(330, 1357), 2.75)
    S.set_ambient(.42)
    S.area((-3.5, -7, 4.5), (k.loc.x, 0, 1.4), 780, 4, "#B9CCFF"); S.area((k.loc.x + 3.4, 4.5, 4), (k.loc.x, 0, 1.5), 420, 2.5, "#8FB4FF", [k.root])
    lamp, bulb = S.street_lamp((v.at(120, 1330, .9).x, .9, 0), 3.35, .95)
    l = bpy.data.lights.new("lamp", "SPOT"); l.spot_size, l.spot_blend, l.shadow_soft_size, l.color, l.energy = 1.9, .6, .22, S.lin("#FFF0CC"), 0
    lo = S.link(bpy.data.objects.new("lamp", l)); lo.location = lamp + Vector((.1, -1.5, .1)); S.aim(lo, (-.05, .42, -1), "-Z", "Y")
    cone = S.light_beam(lamp, .28, (lamp.x, lamp.y, .02), 1.45, "#FFF3D6", .16, 2.2, (1, .5, .12)); dim = S.beam_strength(cone)
    ph, corners = S.phone(v.at(725, 850, -.9))
    too, stl, sts, van = w("too"), w("street"), w("stars"), w("vanish")
    rng = np.random.default_rng(3)
    dots = [(x, y, r) for x, y, r in zip(rng.uniform(30, 410, 26), rng.uniform(40, 640, 26), rng.uniform(1.8, 4.6, 26)) if math.hypot(x - 285, y - 215) > 95]

    def on(t):                                                              # lamp flickers on
        return (.55 * (ease(t, stl, stl + .04) - ease(t, stl + .07, stl + .11)) + ease(t, stl + .16, stl + .24))

    def pose(t):
        rise = back(t, .02, .5, 1.2)
        z = 1.0 - .55 * (1 - rise); q = slow(t)
        bob = .03 * math.sin(q * 2.3)
        ph.location = v.at(725, 850 + 95 * (1 - rise), -.9) + Vector((0, 0, bob))
        ph.rotation_euler = (math.radians(-3), math.radians(5 + 16 * (1 - rise) + 1.2 * math.sin(q * 1.7)), math.radians(-7 + 2.5 * math.sin(q * 1.3)))
        bpy.context.view_layer.update()
        p = blend(t, dict(turn=10, side=8, up=4, smile=1),
                  (too - .1, .35, dict(side=-4, up=2)), (stl - .05, .3, dict(side=-26, up=16, smile=0)),     # notices the lamp
                  (sts - .15, .4, dict(side=26, up=2)), (van + .1, .4, dict(side=4, up=2, roll=8, R=(.60, -.36, .34))))
        idle(p, t); p["blink"] = blink(t, .75, stl + .12, 3.3)
        k.pose(**p); bpy.context.view_layer.update()
        grip = ph.matrix_world @ Vector((-.66, .06, -.55)); g = k.body.matrix_world.inverted() @ grip      # hand stays on the phone
        k.pose(**{**p, "L": (g.x - .02, g.y, g.z - .05)})
        o = on(t); bulb.default_value = .05 + 3.2 * o; l.energy = 150 * o; dim.default_value = .16 * o
        return k.state + [round(o, 3)]

    def draw(c, t):
        o = on(t); lx, ly = c.p(*screen(v, lamp))
        c.glow(lx, ly, 330, "#FFF0C8", .60 * o); c.glow(lx, ly, 90, "#FFFFFF", .7 * o)
        s = Canvas(); fade = 1 - ease(t, sts, van + .25); gone = 1 - ease(t, van - .1, van + .45); sw, sh = 440, 850
        s.glow(220, 1000, 620, "#3A5BA8", .35 + .1 * o)
        for x, y, r in dots: s.glow(x, y, r * 3.2, "#FFFFFF", .5 * fade); s.dot(x, y, r, "#FFFFFF", fade * (.75 + .25 * math.sin(t * 5 + x)))
        kk = pop(t, .12, dur=.4)
        if gone < .9: outline(s, t, van + .05, x=285, y=215, size=88, r=6, depth=0)
        star(s, t, kk * (.6 + .4 * gone), gone, x=285, y=215, depth=0, size=150)
        s.glow(20, 560, 420, "#FFF0C8", .85 * o); s.glow(20, 560, 120, "#FFFFFF", .9 * o)
        a = s.a[:sh, :sw]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im); d.ellipse((190, 755, 250, 815), outline="white", width=5); d.ellipse((200, 765, 240, 805), fill="white")
        mask = Image.new("L", (sw * 2, sh * 2), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw * 2 - 1, sh * 2 - 1), 72, fill=255); im.putalpha(mask.resize((sw, sh), Image.LANCZOS))
        c.quad(im, [c.p(*screen(v, ph.matrix_world @ q)) for q in corners])
        c.text("SAME THING", 540, 285, 124, pop(t, too))
    return pose, draw, lambda t: dict(zoom=1.0 + .05 * ease(t, -1, 6), cx=600, cy=1000), .35


SUN_AT, SUN_R, MOON_R = (500, 875), 262, 312


@cached
def corona_art(seed):
    """Sun's outer light around the hidden disc, seen only in totality."""
    rng = np.random.default_rng(seed); r = np.hypot(XX - SUN_AT[0], YY - SUN_AT[1]) / MOON_R; a = np.arctan2(SUN_AT[1] - YY, XX - SUN_AT[0])
    ray = sum(rng.uniform(.4, 1) / k**.6 * np.cos(k * a + rng.uniform(0, 7)) for k in range(2, 15)) / 3
    d = np.maximum(r - .985, 0)
    i = 1.0 * np.exp(-d / .03) + .74 * np.exp(-d / (.21 * (1 + .30 * ray))) + .27 * np.exp(-d / (.62 * (1 + .45 * ray)))
    return (np.clip(i, 0, 1)[..., None] * rgb("#FFFAF4")).astype(np.float32)


@cached
def field(seed, n):
    """White star field; stars near the bright corona are left out."""
    rng = np.random.default_rng(seed); c = Canvas()
    for _ in range(n):
        x, y, b = rng.uniform(12, W - 12), rng.uniform(12, H - 12), min(1, .30 * rng.uniform(.01, 1) ** -.4)
        if math.hypot(x - SUN_AT[0], y - SUN_AT[1]) < MOON_R + 85 or math.hypot(x - STAR_PX[0], y - STAR_PX[1]) < 105 or (abs(y - 285) < 85 and 130 < x < 950): continue
        c.glow(x, y, 4 + 7 * b, "#FFFFFF", .5 * b); c.dot(x, y, .9 + 1.7 * b, "#FFFFFF", .5 + .5 * b)
    return c.a


def p006():
    """Artemis II: the Moon hides the Sun, and stars come out (illustration)."""
    w = lambda x: word("p006", x)
    bpy.context.scene.render.film_transparent = True
    v = View(); S.set_ambient(.012)
    ap, hid, sn, art, st = w("april"), w("hid"), w("sun"), w("artemis"), w("stars")
    ship = S.orion(v.at(620, 1130, -1.5), (.62, -.50, .55), .47, roll=18); spin = ship.children[0]
    back_l = S.area(ship.location + Vector((-1.2, 3.5, 2.6)), ship.location, 330, 2.0, "#F4F6FF", [ship])
    S.area(ship.location + Vector((-3.2, -4.5, 2)), ship.location, 60, 3, "#8FB2FF", [ship])
    S.area(ship.location + Vector((3.2, -3.5, 3.5)), ship.location, 150, 3, "#FFFFFF", [ship])
    dark = load("moon_dark.png")

    def moon_at(t):
        a = ease(t, .15, sn + .22); return SUN_AT[0] - 560 * (1 - a), SUN_AT[1] + 380 * (1 - a)

    def bare(t):                                                            # how much of the Sun still shows
        d = math.hypot(moon_at(t)[0] - SUN_AT[0], moon_at(t)[1] - SUN_AT[1])
        return min(1, max(0, (d - (MOON_R - SUN_R)) / (2 * SUN_R)))

    def pose(t):
        q = slow(t); a = ease(t, -1.5, 8.5)
        ship.location = v.at(760 - 190 * a, 1132 - 26 * a + 6 * math.sin(q * 1.3), -1.5)
        S.aim(ship, (.62, -.50 + .10 * math.sin(q * .8), .55 + .08 * math.sin(q * .6)), "Z", "Y")
        spin.rotation_euler = (0, 0, math.radians(18 + 5 * q))
        b = round(bare(t), 2); back_l.data.energy = 330 + 1500 * b ** .5
        return [b]

    def draw(c, t):
        f = bare(t); tot = 1 - float(smooth(0, .07, f))
        s = ease(t, st - .55, st + .35)
        if s: c.a += field(11, 330) * s * (.93 + .07 * math.sin(t * 6))
        if tot:
            mix = .5 + .5 * math.sin(t * .9); k = tot * (.94 + .04 * math.sin(t * 2.1))
            c.a = 1 - (1 - c.a) * (1 - k * (corona_art(4) * mix + corona_art(9) * (1 - mix)))
        if f > 0:
            g = f ** .45; c.glow(*SUN_AT, 1150, "#FFF6E6", .85 * g, power=3); c.glow(*SUN_AT, 560, "#FFFDF6", .95 * g, power=1.6)
            c.dot(*SUN_AT, SUN_R, "#FFFFFF")
        mx, my = moon_at(t); c.paste(dark, mx, my, 2 * MOON_R / dark.width)
        jewel = max(0, 1 - abs(f - .016) / .016)                             # last bead of Sun: the "diamond ring"
        if jewel and t < sn + .3:
            u = np.array([560, -380]) / math.hypot(560, 380); x, y = np.array(SUN_AT) + u * (SUN_R + 6)
            c.glow(x, y, 260, "#FFFFFF", jewel, power=3); c.glow(x, y, 420, "#FFFFFF", .7 * jewel, ry=16); c.glow(x, y, 16, "#FFFFFF", .7 * jewel, ry=420)
        c.front = True

    def late(c, t):
        star(c, t, pop(t, st, dur=.42), pulse=.8 * max(0, 1 - abs(t - st - .25) / .35), depth=0)
        c.text("APRIL 2026", 540, 285, 124, pop(t, ap, art - .24))
        c.text("ARTEMIS II", 540, 285, 138, pop(t, art))
        c.text("Illustration", 138, 1352, 26, 1, alpha=.8, tag="#232A38", ink="#C9D2E3", edge="#151A24")
    draw.late = late
    return pose, draw, lambda t: dict(zoom=1.0), 0


def p007():
    """The camera was just looking at something brighter."""
    w = lambda x: word("p007", x)
    v, k, ground, (key, fill) = lunar_set(275, seed=33)
    pos = v.at(745, 1110, -.3); spot = Vector((v.at(560, 1300, -2.6).x, -2.6, 0))
    foot = ground(pos.x, pos.y); starpt = v.at(*STAR_PX, 3.0)
    toy = Toy(v, 745, 1110, .52, v.hz + (v.eye - foot) * v.unit(-.3), starpt, legs=.42, y=-.3)
    st, nev, cam, br = w("stars"), w("never"), w("camera"), w("brighter")
    rng = np.random.default_rng(8)
    white = [(x, y, r) for x, y, r in zip(rng.uniform(70, 1010, 40), rng.uniform(410, 1000, 40), rng.uniform(2.2, 5, 40)) if math.hypot(x - 830, y - 510) > 125 and not (100 < x < 480 and y > 660)][:22]

    def pose(t):
        p = blend(t, dict(turn=24, up=24, side=8, smile=1, L=(.86, -.32, .98), point_L=1),
                  (nev, .4, dict(L=(.80, -.22, .50), point_L=0, R=(.60, -.34, .50), up=26)),
                  (cam - .05, .4, dict(turn=28, side=12, up=-2, L=(.80, -.30, .30), point_L=1, R=(.60, -.14, .02), smile=0)),   # "it was the camera"
                  (br - .05, .4, dict(turn=26, side=6, up=-8, smile=1, L=(.62, -.20, .04), point_L=0)))
        idle(p, t); p["blink"] = blink(t, .5, 2.2, 3.55, 4.6); p["hop"] = .10 * math.sin(math.pi * ease(t, nev, nev + .32))
        k.pose(**p)
        g = back(t, cam + .1, .75, 1.0); q = slow(t)
        toy.look(starpt.lerp(spot, g) + Vector((0, 0, .10 * math.sin(q * 2) * (1 - ease(t, cam, cam + .1)))))
        b = ease(t, br - .1, br + .5); key.data.energy = 4.4 + 2.6 * b
        return k.state + toy.shutter(.45 + .4 * ease(t, br, br + .2)) + [round(b, 3)]

    def draw(c, t):
        b = ease(t, br - .1, br + .55); on = ease(t, st - .1, st + .4)
        for i, (x, y, r) in enumerate(white):
            a = ease(t, st + .02 * i, st + .02 * i + .25) * (1 - ease(t, br, br + .5)) * (.8 + .2 * math.sin(t * 4 + i * 2))
            X, Y = c.p(x, y, .3); c.glow(X, Y, r * 3.4, "#FFFFFF", .45 * a); c.dot(X, Y, r, "#FFFFFF", a)
        x, y = c.p(560, 1330); up = 150 * b
        c.glow(x, y - up * .3, 900, "#FFFFFF", .62 * b, ry=430 + up, power=1.8); c.glow(x, y, 480, "#FFFFFF", .45 * b, ry=150)
        if t < st + .25: outline(c, t, alpha=1 - ease(t, st, st + .2))
        star(c, t, pop(t, st, dur=.42) * (1 - .12 * b), light=1 - .62 * b, pulse=.7 * max(0, 1 - abs(t - st - .25) / .3))
        c.text("NEVER MISSING", 540, 285, 112, pop(t, nev))
    return pose, draw, lambda t: dict(zoom=1.0 + .05 * ease(t, -1, 6.5), cx=560, cy=1100), .45


def p008():
    """End card."""
    w = lambda x: word("p008", x)
    v, k, _, _ = lunar_set(300, 2.2, seed=12)
    a, b, d = w("like"), w("comment"), w("subscribe")
    pills = [("LIKE", "#2F74C0", "#1C4A80", "heart", a, 800), ("COMMENT", "#2C8C98", "#195964", "speech", b, 950), ("SUBSCRIBE", "#C4183C", "#7E0E26", "bell", d, 1100)]

    def pose(t):
        p = blend(t, dict(turn=8, up=6, side=4, smile=1), (.05, .4, dict(R=(.77, -.28, .96), tilt=-2)),
                  (a - .1, .35, dict(turn=20, side=10)), (d + .7, .4, dict(turn=8, side=2)))
        idle(p, t); s = math.sin(max(0, t - .3) * 2 * math.pi / .75) * ease(t, .3, .6)
        x, y, z = p["R"]; p["R"] = (x + .10 * s, y, z - .03 * abs(s)); p["roll"] += 2.5 * s
        p["hop"] = sum(.10 * math.sin(math.pi * ease(t, h, h + .30)) for h in (a, b, d)); p["blink"] = blink(t, .9, 2.4, 4.1, 5.2)
        k.pose(**p); return k.state

    def draw(c, t):
        star(c, t, 1 + .10 * max(0, 1 - abs(t - .3) / .3), pulse=.35 + .35 * math.sin(t * 3))
        for s, col, edge, icon, at, y in pills:
            g = pop(t, at, dur=.38) * (1 + (.035 * math.sin((t - d - .5) * 5) if s == "SUBSCRIBE" and t > d + .5 else 0))
            c.paste(pill_art(s, col, edge, 430, 116, icon), 705, y, g / 2)
    return pose, draw, lambda t: dict(zoom=1.0 + .05 * ease(t, -1, 7), cx=540, cy=1100), .45


SHOTS = {f.__name__: f for f in (p001, p002, p003, p004, p005, p006, p007, p008)}


# ---------------------------------------------------------------- rendering
def signature(values):
    """Fingerprint of the 3D state: same fingerprint = same picture."""
    bpy.context.view_layer.update(); h = hashlib.md5(repr(values).encode())
    for o in bpy.context.scene.objects:
        h.update(np.round(np.array(o.matrix_world, np.float64), 4).astype(np.float32).tobytes() + bytes([o.hide_render]))
        if o.type == "LIGHT": h.update(b"%.3f" % o.data.energy)
    return h.hexdigest()[:16]


def code_id():
    return hashlib.md5((EP / "scene3d.py").read_bytes() + (EP / "anim3d.py").read_bytes()).hexdigest()[:10]


def encode(folder, frames, out):
    out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_name("tmp_" + out.name)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-start_number", str(frames[0]), "-i", str(folder / "f%04d.png"),
                    "-frames:v", str(len(frames)), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "16", "-profile:v", "high", "-level", "4.2", "-g", "48", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-video_track_timescale", "12288", "-threads", "4", "-movflags", "+faststart", str(tmp)], check=True)
    os.replace(tmp, out)


def render(pid, a):
    n = frames_of(pid); frames = list(range(n))
    if a.range: frames = [f for f in frames if a.range[0] <= f / FPS < a.range[1]]
    if a.every > 1: frames = frames[::a.every]
    folder = EP / "work/frames3d" / f"{a.res}s{a.samples}" / pid; raw = folder / "raw"
    if a.fresh and folder.exists() and not a.count: shutil.rmtree(folder)
    raw.mkdir(parents=True, exist_ok=True)
    mark = folder / "code.txt"
    if mark.exists() and mark.read_text() != code_id() and not (a.keep or a.count):
        sys.exit(f"[anim3d] {pid}: frames in {folder} come from older code. Use --fresh to redo them or --keep to accept them.")
    if not a.count: mark.write_text(code_id())
    sprites(); t0 = time.time()
    s = S.stage(tuple(map(int, a.res.split("x"))), a.samples); s.cycles.seed = 17
    s.render.image_settings.compression = 15
    pose, draw, drift, dim = SHOTS[pid]()
    plan = {f: signature(pose(f / FPS)) for f in frames}                    # which 3D pictures are needed
    done = {x.stem for x in raw.glob("*.png")}; need = len(set(plan.values()) - done)
    print(f"[anim3d] {pid}: {len(frames)} frames, {len(set(plan.values()))} different 3D pictures, {need} left to render (set-up {time.time() - t0:.0f} s)", flush=True)
    if a.count: return
    clean = lambda p: p.with_name("tmp_" + p.name)
    last, im, spent, made, t1, fin, nfin = None, None, 0, 0, time.time(), 0, 0
    for i, f in enumerate(frames):
        out = folder / f"f{f:04d}.png"
        if out.exists(): continue
        t = f / FPS; vals = pose(t); sig = plan[f]; file = raw / f"{sig}.png"
        if not file.exists():
            q = time.time(); bpy.context.view_layer.update(); s.render.filepath = str(clean(file)); bpy.ops.render.render(write_still=True)
            os.replace(clean(file), file); spent += time.time() - q; made += 1
        q = time.time()
        if sig != last: im = Image.open(file); im.load(); last = sig
        c = Canvas(**drift(t))
        if s.render.film_transparent:
            draw(c, t); c.raw(im.convert("RGBA"), over=True); draw.late(c, t)
        else:
            c.raw(im.convert("RGB")); draw(c, t)
        c.finish(dim).save(clean(out), compress_level=1); os.replace(clean(out), out); fin += time.time() - q; nfin += 1
        if nfin % 24 == 0 or f == frames[-1]:
            left = len({plan[g] for g in frames[i + 1:]} - {x.stem for x in raw.glob("*.png")})
            print(f"[anim3d] {pid} frame {i + 1}/{len(frames)}  3D {spent / max(made, 1):.1f} s x{made}  finish {fin / nfin:.2f} s  ETA {(left * spent / max(made, 1) + (len(frames) - i - 1) * fin / nfin) / 60:.0f} min", flush=True)
    final = (a.res, a.samples) == FINAL and not a.range
    out = Path(a.out) if a.out else EP / "work/renders" / ("scenes" if final else f"draft-{a.res}s{a.samples}") / f"{pid}.mp4"
    if a.every == 1: encode(folder, frames, out)
    else: out = folder
    print(f"[anim3d] {pid} done -> {out}  ({(time.time() - t0) / 60:.1f} min, {made} 3D renders at {spent / max(made, 1):.1f} s)", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scene", required=True, help="p001 ... p008, a comma list, or all")
    ap.add_argument("--res", default=FINAL[0]); ap.add_argument("--samples", type=int, default=FINAL[1])
    ap.add_argument("--range", type=float, nargs=2); ap.add_argument("--out"); ap.add_argument("--every", type=int, default=1, help="only every Nth frame (checks, no video)")
    ap.add_argument("--fresh", action="store_true"); ap.add_argument("--keep", action="store_true"); ap.add_argument("--count", action="store_true")
    a = ap.parse_args(); ids = list(SHOTS) if a.scene == "all" else a.scene.split(",")
    if len(ids) == 1: return render(ids[0], a)
    for pid in ids:                                                         # one process per scene keeps memory low
        args = [x for i, x in enumerate(sys.argv[1:], 1) if x != "--scene" and sys.argv[i - 1] != "--scene"]
        r = subprocess.run([sys.executable, "-W", "ignore", __file__, "--scene", pid, *args])
        if r.returncode: sys.exit(f"[anim3d] {pid} stopped (code {r.returncode}); run the same command again to continue")


if __name__ == "__main__":
    main()
