#!/usr/bin/env python3
"""Cosmic motion-graphics renderer for the vertical (1080x1920) "Beyond Dimensions" shorts.

Separate from the stickman renderer (render_scenes.py), which is untouched.
Near-black space, drifting stars, faint perspective grid, neon cyan/violet lines,
glowing dot, large text. One scene per paragraph id, timed to work/timing.json.

    python3 pipeline/cosmic_short.py EP --check            # sample frames + layout check (light)
    python3 pipeline/cosmic_short.py EP                    # render missing scenes (HEAVY: use heavy.sh)
    python3 pipeline/cosmic_short.py EP --only p001 --force
    python3 pipeline/cosmic_short.py EP --ss 1             # draft (aliased, faster)

Scenes are hand-built functions below (SCENES), keyed by paragraph id, following
the Visual notes in 02-script.md. Layout rules: x 64-1016, nothing below y 1490
(bottom ~22% is for burned captions).
"""
from __future__ import annotations

import argparse
import math
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from common import episode_dir, load_json, log_event

W, H, FPS = 1080, 1920, 30
SAFE_X0, SAFE_X1, SAFE_Y1 = 64, 1016, 1490

CYAN = (0, 225, 255)
VIOLET = (165, 90, 255)
BLUE = (90, 150, 255)
MAGENTA = (255, 70, 200)
WHITE = (255, 255, 255)

FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_MED = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
_fonts = {}


def font(size, bold=True):
    k = (round(size), bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_BOLD if bold else FONT_MED, k[0])
    return _fonts[k]


# ---------------------------------------------------------------- helpers
def clamp01(x):
    return max(0.0, min(1.0, x))


def ramp(t, t0, t1):
    return clamp01((t - t0) / max(1e-6, t1 - t0))


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def lerp2(p, q, k):
    return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))


def mix(c, d, k):
    return tuple(int(c[i] + (d[i] - c[i]) * k) for i in range(3))


def scale(c, a):
    return tuple(int(v * a) for v in c)


def hashf(n):
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def pulse(t, period=1.6, lo=0.55, hi=1.0):
    return lo + (hi - lo) * (0.5 + 0.5 * math.sin(2 * math.pi * t / period))


# ---------------------------------------------------------------- background
class Background:
    def __init__(self):
        rnd = random.Random(7)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        base = np.zeros((H, W, 3), np.float32)
        base[..., 0] = 4 + 10 * np.exp(-((yy - 0.4) / 0.25) ** 2)
        base[..., 1] = 5 + 5 * np.exp(-((yy - 0.4) / 0.25) ** 2)
        base[..., 2] = 14 + 26 * np.exp(-((yy - 0.4) / 0.28) ** 2)
        xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
        vig = 1 - 0.35 * (xx ** 2 + (yy * 2 - 1) ** 2 * 0.5)
        base *= vig[..., None]
        # faint perspective grid (vertical lines converge to a vanishing point)
        self.hor = 780
        g = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(g)
        for k in range(-14, 15):
            d.line([(W / 2, self.hor), (W / 2 + k * 260, H)], fill=255, width=2)
        d.line([(0, self.hor), (W, self.hor)], fill=255, width=2)
        ga = np.asarray(g, np.float32) / 255.0
        fade = np.clip((np.arange(H, dtype=np.float32)[:, None] - self.hor) / 500, 0, 1) ** 0.8
        gcol = np.array([60, 40, 140], np.float32) * 0.30
        self.base = base + ga[..., None] * fade[..., None] * gcol
        self.stars = [(rnd.random() * W, rnd.random() * H, 6 + rnd.random() * 26,
                       rnd.random() * 6.28, 0.5 + rnd.random() * 1.5, rnd.random() < 0.12,
                       rnd.choice([(190, 230, 255), (220, 200, 255), (255, 255, 255)])) for _ in range(170)]
        self.gcol = np.array([70, 50, 170], np.float32) * 0.34

    def frame(self, tg):
        a = self.base.copy()
        # moving horizontal grid lines toward the viewer
        n = 14
        for k in range(n):
            u = (k + (tg * 0.22) % 1.0) / n
            y = int(self.hor + (H - self.hor) * u ** 2.2)
            if y >= H - 1:
                continue
            f = min(1.0, u * 3) * 0.9
            a[y:y + 2, :, :] += self.gcol * f
        for x, y0, sp, ph, tw, big, col in self.stars:
            y = int((y0 + sp * tg) % H)
            b = 0.55 + 0.45 * math.sin(tg * tw + ph)
            c = np.array(col, np.float32) * b * (0.9 if big else 0.55)
            if big:
                a[y:y + 3, int(x):int(x) + 3, :] += c * 0.7
            else:
                a[y:y + 2, int(x):int(x) + 2, :] += c
        return a


# ---------------------------------------------------------------- canvas
class Cv:
    """Draw with 1080x1920 coordinates. Everything is additive on black, then
    composited over the background with a soft bloom."""

    def __init__(self, ss=2):
        self.S = ss
        self.L = Image.new("RGB", (W * ss, H * ss), (0, 0, 0))
        self.dl = ImageDraw.Draw(self.L)
        self.G = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
        self.dg = ImageDraw.Draw(self.G)
        self.glows = []
        self.boxes = []  # (kind, label, bbox, alpha) for the layout check

    # --- primitives
    def _note(self, kind, label, bb, a, check=True):
        if check:
            self.boxes.append((kind, label, bb, a))

    def line(self, p, q, col, w=5, a=1.0, check=True):
        if a <= 0.01:
            return
        S = self.S
        self.dl.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=scale(mix(col, WHITE, 0.55), a), width=max(1, int(w * S * 0.6)))
        self.dg.line([(p[0] / 2, p[1] / 2), (q[0] / 2, q[1] / 2)], fill=scale(col, a), width=max(1, int(w * 0.9)))
        self._note("line", "", (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])), a, check)

    def poly(self, pts, col, w=5, a=1.0, check=True):
        for p, q in zip(pts, pts[1:]):
            self.line(p, q, col, w, a, check)

    def dashed(self, p, q, col, w=3, a=1.0, n=14):
        for i in range(n):
            self.line(lerp2(p, q, i / n), lerp2(p, q, (i + 0.55) / n), col, w, a)

    def ring(self, c, r, col, w=4, a=1.0, check=True):
        if a <= 0.01 or r <= 0.5:
            return
        S = self.S
        self.dl.ellipse([(c[0] - r) * S, (c[1] - r) * S, (c[0] + r) * S, (c[1] + r) * S],
                        outline=scale(mix(col, WHITE, 0.55), a), width=max(1, int(w * S * 0.6)))
        self.dg.ellipse([(c[0] - r) / 2, (c[1] - r) / 2, (c[0] + r) / 2, (c[1] + r) / 2],
                        outline=scale(col, a), width=max(1, int(w * 0.9)))
        self._note("ring", "", (c[0] - r, c[1] - r, c[0] + r, c[1] + r), a, check)

    def disc(self, c, r, col, a=1.0):
        if a <= 0.01:
            return
        S = self.S
        self.dl.ellipse([(c[0] - r) * S, (c[1] - r) * S, (c[0] + r) * S, (c[1] + r) * S], fill=scale(col, a))
        self.dg.ellipse([(c[0] - r) / 2, (c[1] - r) / 2, (c[0] + r) / 2, (c[1] + r) / 2], fill=scale(col, a * 0.8))

    def dot(self, c, r=18, col=CYAN, a=1.0, halo=1.0):
        """The glowing dot: soft halo + white core."""
        if a <= 0.01:
            return
        self.glows.append((c[0], c[1], r * 3.2 * halo, col, 0.95 * a))
        self.disc(c, r, mix(col, WHITE, 0.8), a)
        self._note("dot", "", (c[0] - r, c[1] - r, c[0] + r, c[1] + r), a)

    # --- text
    def _mask(self, txt, size, bold=True):
        S = self.S
        f = font(size * S, bold)
        tmp = ImageDraw.Draw(Image.new("L", (4, 4)))
        sp = int(size * S * 0.18)
        bb = tmp.multiline_textbbox((0, 0), txt, font=f, anchor="mm", align="center", spacing=sp)
        pad = 8 * S
        im = Image.new("L", (int(bb[2] - bb[0] + 2 * pad), int(bb[3] - bb[1] + 2 * pad)), 0)
        ImageDraw.Draw(im).multiline_text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255, anchor="mm",
                                          align="center", spacing=sp)
        return im, (bb[0] - pad) / S, (bb[1] - pad) / S, (bb[2] - bb[0]) / S, (bb[3] - bb[1]) / S

    def blit(self, mask, ox, oy, col, a, core=0.8):
        S = self.S
        m = mask.point(lambda v: int(v * a))
        self.L.paste(mix(col, WHITE, core), (int(ox * S), int(oy * S)), m)
        g = m.filter(ImageFilter.MaxFilter(5 * S // 2 * 2 + 1)).resize((max(1, m.width // S // 2), max(1, m.height // S // 2)))
        self.G.paste(col, (int(ox / 2), int(oy / 2)), g)

    def text(self, txt, c, size=80, col=WHITE, a=1.0, bold=True, check=True, core=0.8):
        if a <= 0.01:
            return
        m, x0, y0, tw, th = self._mask(txt, size, bold)
        self.blit(m, c[0] + x0, c[1] + y0, col, a, core)
        self._note("text", txt.replace("\n", " "), (c[0] - tw / 2, c[1] - th / 2, c[0] + tw / 2, c[1] + th / 2), a, check)

    def text_split(self, txt, c, size, col, a, pts, off_up, off_dn, core=0.8):
        """Text cut along a jagged line (pts, relative to centre); halves shifted apart."""
        m, x0, y0, tw, th = self._mask(txt, size)
        S = self.S
        poly = Image.new("L", m.size, 0)
        loc = [((p[0] - x0) * S, (p[1] - y0) * S) for p in pts]
        ImageDraw.Draw(poly).polygon([(loc[0][0], -10)] + loc + [(loc[-1][0], -10)], fill=255)
        up = ImageChops.multiply(m, poly)
        dn = ImageChops.subtract(m, up)
        self.blit(up, c[0] + x0 + off_up[0], c[1] + y0 + off_up[1], col, a, core)
        self.blit(dn, c[0] + x0 + off_dn[0], c[1] + y0 + off_dn[1], col, a, core)
        self._note("text", txt.replace("\n", " "), (c[0] - tw / 2 - 30, c[1] - th / 2 - 30, c[0] + tw / 2 + 30, c[1] + th / 2 + 30), a)

    # --- composite
    def finish(self, bg):
        S = self.S
        L = self.L.reduce(S) if S > 1 else self.L
        a = bg + np.asarray(L, np.float32)
        g1 = self.G.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        g2 = self.G.filter(ImageFilter.GaussianBlur(11)).resize((W, H), Image.BILINEAR)
        a += np.asarray(g1, np.float32) * 0.85 + np.asarray(g2, np.float32) * 0.9
        for x, y, r, col, k in self.glows:
            R = int(r * 3)
            x0, x1, y0, y1 = max(0, int(x) - R), min(W, int(x) + R), max(0, int(y) - R), min(H, int(y) + R)
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            d2 = ((xx - x) ** 2 + (yy - y) ** 2) / (r * r)
            a[y0:y1, x0:x1] += (k * 1.0 / (1 + 2.0 * d2) ** 2)[..., None] * np.array(col, np.float32)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- 3D axes shared by scenes 2-5
O = (380.0, 1060.0)
EX = (520.0, 0.0)       # "Main" street axis
EY = (0.0, -540.0)      # height axis
EZ = (-250.0, 230.0)    # depth axis
E4 = (430.0, -470.0)    # time axis
C_X, C_Y, C_Z, C_T = CYAN, VIOLET, BLUE, MAGENTA


def P3(a, b, c):
    return (O[0] + a * EX[0] + b * EY[0] + c * EZ[0], O[1] + a * EX[1] + b * EY[1] + c * EZ[1])


def axis(cv, vec, col, prog, a=1.0, w=5, head=True):
    if prog <= 0:
        return
    tip = (O[0] + vec[0] * prog, O[1] + vec[1] * prog)
    cv.line(O, tip, col, w, a)
    if head and prog >= 0.999:
        ang = math.atan2(vec[1], vec[0])
        for s in (-1, 1):
            q = (tip[0] - 26 * math.cos(ang + s * 0.42), tip[1] - 26 * math.sin(ang + s * 0.42))
            cv.line(tip, q, col, w, a)


def plane_grid(cv, a):
    """flat 'map' grid on the x-y plane."""
    for i in range(1, 5):
        k = i / 4
        cv.line(P3(k, 0, 0), P3(k, 1, 0), C_X, 2, a * 0.35)
        cv.line(P3(0, k, 0), P3(1, k, 0), C_Y, 2, a * 0.35)


def counter_row(cv, t, times, words, y=230, size=100, cols=(C_X, C_Y, C_Z)):
    xs = (200, 540, 880)
    for x, t0, wd, col in zip(xs, times, words, cols):
        k = ease(ramp(t, t0, t0 + 0.35))
        cv.text(wd, (x, y), size, col, 0.16 + 0.84 * k)


def clock(cv, c, r, t, col=MAGENTA, a=1.0, tick=False, rate=1.0):
    cv.ring(c, r, col, 5, a, check=a >= 0.999)
    for i in range(12):
        ang = i * math.pi / 6
        r0 = r * (0.82 if i % 3 == 0 else 0.9)
        cv.line((c[0] + r0 * math.sin(ang), c[1] - r0 * math.cos(ang)),
                (c[0] + r * 0.97 * math.sin(ang), c[1] - r * 0.97 * math.cos(ang)), col, 3, a, check=False)
    ang = (math.floor(t * 2 * rate) / 2 if tick else t * rate) * 2 * math.pi / 6
    cv.line(c, (c[0] + r * 0.72 * math.sin(ang), c[1] - r * 0.72 * math.cos(ang)), WHITE, 5, a, check=False)
    ang2 = ang / 12
    cv.line(c, (c[0] + r * 0.45 * math.sin(ang2), c[1] - r * 0.45 * math.cos(ang2)), col, 6, a, check=False)
    cv.disc(c, 6, WHITE, a)


# ---------------------------------------------------------------- scenes
def scene_p001(cv, t, seg):
    # dot fades in on the starfield grid
    dot_c = (540, 860)
    k = ease(ramp(t, 0.1, 1.6))
    cv.dot(dot_c, 20, CYAN, k * pulse(t, 2.2, 0.8, 1.0), 1.0 + 0.25 * math.sin(t * 2.5))
    cv.ring(dot_c, 70 * ease(ramp(t, 0.6, 2.2)), VIOLET, 3, 0.5 * (1 - ease(ramp(t, 2.0, 3.0))) + 0.15 * k)
    # "4th dimension?" in the first 3 s, stays
    k = ease(ramp(t, 0.5, 1.2))
    dim = 1 - 0.35 * ease(ramp(t, 7.0, 7.6))
    cv.text("4th\ndimension?", (540, 400 + (1 - k) * 30), 124, CYAN, k * dim)
    # "hidden parallel world?" flickers, then cracks
    t0, tc = 7.2, 9.3
    if t >= t0:
        c = (540, 1230)
        n = int(t * 24)
        fl = 1.0 if hashf(n) > 0.35 else 0.25
        fl = fl * (1.0 if t < tc else 1.0)
        a_in = ease(ramp(t, t0, t0 + 0.2))
        if t < tc:
            cv.text("hidden parallel\nworld?", c, 84, VIOLET, a_in * fl)
        else:
            crack = ease(ramp(t, tc, tc + 0.6))
            split = ease(ramp(t, tc + 0.5, tc + 2.2))
            rnd = random.Random(3)
            xs = [-470 + i * 47 for i in range(21)]
            pts = [(x, rnd.uniform(-22, 22)) for x in xs]
            if split <= 0:
                cv.text("hidden parallel\nworld?", c, 84, VIOLET, a_in * (1.0 if hashf(n + 99) > 0.2 else 0.5))
            else:
                a = 1 - ease(ramp(t, tc + 1.3, tc + 2.6))
                cv.text_split("hidden parallel\nworld?", c, 84, VIOLET, a * (1.0 if hashf(n) > 0.2 else 0.6), pts,
                              (-34 * split, -40 * split), (34 * split, 46 * split))
            # the crack itself: grows from the centre outwards, then glows out
            m = int(len(pts) * crack)
            if m > 1:
                mid = len(pts) // 2
                lo, hi = max(0, mid - m // 2), min(len(pts), mid + m // 2 + 1)
                seg_pts = [(c[0] + p[0], c[1] + p[1]) for p in pts[lo:hi]]
                cv.poly(seg_pts, WHITE, 4, 1 - ease(ramp(t, tc + 1.6, tc + 2.8)), check=False)
            for i in range(10):
                ang = hashf(i + 1) * 6.283
                r = 40 + 330 * split * (0.4 + hashf(i + 7))
                cv.disc((c[0] + r * math.cos(ang) * 1.2, c[1] + r * math.sin(ang) * 0.5), 3, VIOLET, (1 - split) * 0.9)


def axes_dim(cv, a, which=(1, 1, 1)):
    for on, vec, col in zip(which, (EX, EY, EZ), (C_X, C_Y, C_Z)):
        if on:
            axis(cv, vec, col, 1.0, a)


def scene_p002(cv, t, seg):
    # words ~0.3 s each: "One"~1.7, "two"~3.8, "three"~5.6
    t1, t2, t3 = 1.5, 3.7, 5.5
    counter_row(cv, t, (t1 + 0.2, t2 + 0.2, t3 + 0.2), ("one", "two", "three"))
    axis(cv, EX, C_X, ease(ramp(t, t1, t1 + 1.0)))
    ya = ease(ramp(t, t2, t2 + 0.9))
    axis(cv, EY, C_Y, ya)
    plane_grid(cv, ease(ramp(t, t2 + 0.5, t2 + 1.4)))
    za = ease(ramp(t, t3, t3 + 0.9))
    axis(cv, EZ, C_Z, za)
    # the dot rides along: on the line -> on the map -> in space
    b = ease(ramp(t, t2 + 0.6, t2 + 1.6)) * 0.5
    c = ease(ramp(t, t3 + 0.5, t3 + 1.5)) * 0.6
    a = 0.6
    pos = P3(a, b, c)
    if t < t1:
        pos = P3(a, 0, 0)
    d_in = ease(ramp(t, 0.1, 1.0))
    cv.dot(pos, 20, WHITE if False else CYAN, d_in * pulse(t, 2.0, 0.85, 1.0))
    if b > 0.01:
        cv.dashed(pos, P3(a, 0, c), C_Y, 3, 0.7 * ease(ramp(t, t2 + 1.2, t2 + 1.8)) * (1 if c < 0.01 else 0.6), 10)
        cv.dashed(P3(a, 0, c), P3(a, 0, 0), C_X, 3, 0.7 * (1 if c > 0.01 else 0), 8) if c > 0.01 else None
    if c > 0.01:
        cv.dashed(pos, P3(a, b, 0), C_Z, 3, 0.7 * ease(ramp(t, t3 + 1.2, t3 + 1.8)), 10)
        cv.dashed(P3(a, b, 0), P3(a, 0, 0), C_Y, 3, 0.5, 8)
    if t < t1:
        pass


def scene_p003(cv, t, seg):
    axes_dim(cv, 0.6)
    pos = P3(0.6, 0.5, 0.6)
    # labels as they are said
    for txt, p, t0, col in (("fifth", (140, 1352), 2.2, C_Z), ("Main", (850, 1118), 2.9, C_X), ("floor", (380, 470), 3.6, C_Y)):
        cv.text(txt, p, 50, col, ease(ramp(t, t0, t0 + 0.4)) * 0.95, bold=False)
    # marker pins the dot
    k = ease(ramp(t, 0.3, 1.1))
    cv.dashed(pos, P3(0.6, 0.5, 0), C_Z, 3, 0.6 * k, 8)
    cv.dashed(P3(0.6, 0.5, 0), P3(0.6, 0, 0), C_Y, 3, 0.6 * k, 8)
    cv.dashed(P3(0.6, 0, 0), P3(0.6, 0, 0.0), C_X, 3, 0.0)
    cv.ring(pos, lerp(90, 34, k), WHITE, 4, k)
    for ang in (0, 90, 180, 270):
        r = math.radians(ang)
        cv.line((pos[0] + 44 * math.cos(r), pos[1] + 44 * math.sin(r)), (pos[0] + 66 * math.cos(r), pos[1] + 66 * math.sin(r)), WHITE, 4, k)
    # the dot blinks out ("nobody there"), flickers, ends empty
    da = 1.0
    if t > 3.9:
        seq = [1, 0, 1, 0, 0, 1, 0, 0, 0, 0]
        i = min(len(seq) - 1, int((t - 3.9) / 0.22))
        da = 0.9 * seq[i]
    cv.dot(pos, 20, CYAN, da * k * pulse(t, 2.0, 0.85, 1.0))
    # big pulsing question mark for the missing number
    q0 = 5.1
    qk = ease(ramp(t, q0, q0 + 0.5))
    sc = pulse(t, 1.3, 0.92, 1.08)
    cv.text("?", (780, 590), 420 * sc, MAGENTA, qk * pulse(t, 1.3, 0.7, 1.0))
    cv.text("when", (780, 820), 84, MAGENTA, ease(ramp(t, 6.7, 7.2)))


def scene_p004(cv, t, seg):
    axes_dim(cv, 0.7)
    tip = (O[0] + E4[0], O[1] + E4[1])
    # clock slides in and fuses as the fourth axis
    k = ease(ramp(t, 0.2, 1.5))
    cc = (tip[0] + (1 - k) * 360, tip[1])
    fuse = ease(ramp(t, 1.4, 2.4))
    axis(cv, E4, C_T, fuse, 1.0, 5, head=False)
    clock(cv, cc, 92, t - 0.2, C_T, k if k >= 1 else k, tick=True, rate=1.0 + 1.5 * ease(ramp(t, 4.5, 8)))
    if 1.4 < t < 2.2:
        cv.glows.append((tip[0], tip[1], 140, C_T, 0.5 * (1 - ramp(t, 1.4, 2.2))))
    cv.text("four", (540, 230), 130, C_T, 0.16 + 0.84 * ease(ramp(t, 1.9, 2.3)))
    # dot drifts along time even though it is "standing still"
    drift = ease(ramp(t, 2.6, 9.5)) * 0.4
    base = P3(0.6, 0.5, 0.6)
    pos = (base[0] + E4[0] * drift, base[1] + E4[1] * drift)
    if drift > 0.01:
        cv.line(base, pos, C_T, 3, 0.6)
    cv.dot(pos, 20, CYAN, pulse(t, 2.0, 0.85, 1.0))
    # satellite on an orbit with a ticking clock
    s0 = 5.0
    sk = ease(ramp(t, s0, s0 + 0.8))
    oc, rx, ry = (700, 1290), 190, 62
    cv.ring((0, 0), 0, CYAN)  # no-op
    for i in range(48):
        a0 = i / 48 * 6.283
        a1 = (i + 0.6) / 48 * 6.283
        cv.line((oc[0] + rx * math.cos(a0), oc[1] + ry * math.sin(a0)), (oc[0] + rx * math.cos(a1), oc[1] + ry * math.sin(a1)), CYAN, 2, 0.55 * sk)
    ang = (t - s0) * 1.1 + 1.0
    sp = (oc[0] + rx * math.cos(ang), oc[1] + ry * math.sin(ang))
    cv.rect = None
    for dx in (-1, 1):
        cv.line((sp[0] + dx * 12, sp[1]), (sp[0] + dx * 38, sp[1]), WHITE, 5, sk)
        cv.line((sp[0] + dx * 38, sp[1] - 9), (sp[0] + dx * 38, sp[1] + 9), CYAN, 5, sk)
    cv.disc(sp, 11, WHITE, sk)
    clock(cv, (sp[0], sp[1] - 52), 24, t, C_T, sk, tick=True, rate=2.0)
    cv.text("GPS", (700, 1415), 52, CYAN, ease(ramp(t, 7.0, 7.5)) * 0.9, bold=False)
    # soft pulse labelled "spacetime"
    p0 = 8.4
    if t > p0:
        for j in range(3):
            u = ((t - p0) / 2.4 + j / 3) % 1.0
            cv.ring((540, 900), 40 + 520 * u, VIOLET, 4, 0.55 * (1 - u) * ease(ramp(t, p0, p0 + 0.6)), check=False)
        cv.text("spacetime", (540, 372), 96, VIOLET, ease(ramp(t, p0 + 0.2, p0 + 0.8)) * pulse(t, 2.4, 0.8, 1.0))


def scene_p005(cv, t, seg):
    dot_c = (540, 930)
    xs = (195, 425, 655, 885)
    vals = ("5", "12", "3", "9:41")
    cols = (C_X, C_Y, C_Z, C_T)
    for i, (x, v, col) in enumerate(zip(xs, vals, cols)):
        t0 = 0.5 + i * 0.7
        k = ease(ramp(t, t0, t0 + 0.5))
        c = (x, 560 + (1 - k) * 25)
        cv.ring(c, 88, col, 5, k * pulse(t + i * 0.4, 2.4, 0.75, 1.0))
        cv.text(v, c, 70, col, k, core=0.9)
        cv.line((x, 560 + 88), lerp2((x, 648), dot_c, 0.9 * k), col, 3, 0.55 * k, check=False)
    cv.dot(dot_c, 24, CYAN, pulse(t, 1.6, 0.85, 1.0), 1.0 + 0.3 * math.sin(t * 3.9))
    for j in range(2):
        u = ((t / 2.2) + j / 2) % 1.0
        cv.ring(dot_c, 30 + 150 * u, CYAN, 3, 0.5 * (1 - u), check=False)
    k = ease(ramp(t, 3.3, 4.1))
    cv.text("Four numbers\npin down any moment\nin the universe.", (540, 1290 + (1 - k) * 14), 78, (110, 190, 255), k, core=0.85)


SCENES = {"p001": scene_p001, "p002": scene_p002, "p003": scene_p003, "p004": scene_p004, "p005": scene_p005}


# ---------------------------------------------------------------- driver
def draw(pid, seg, t, bg, ss):
    cv = Cv(ss)
    SCENES[pid](cv, t, seg)
    return cv, cv.finish(bg.frame(seg["start"] + t))


def layout_issues(pid, seg):
    issues, seen = [], set()
    bgd = None
    t = 0.0
    while t < seg["duration"]:
        cv = Cv(1)
        SCENES[pid](cv, t, seg)
        texts = []
        for kind, label, bb, a in cv.boxes:
            if a < 0.25:
                continue
            bad = bb[0] < SAFE_X0 - 1 or bb[2] > SAFE_X1 + 1 or bb[1] < 64 or bb[3] > SAFE_Y1
            if bad and (kind, label, tuple(round(v / 20) for v in bb)) not in seen:
                seen.add((kind, label, tuple(round(v / 20) for v in bb)))
                issues.append(f"{pid} t={t:.2f}: {kind} {label!r} outside safe area {tuple(round(v) for v in bb)}")
            if kind == "text":
                texts.append((label, bb, a))
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                p, q = texts[i][1], texts[j][1]
                if not (p[2] + 12 <= q[0] or q[2] + 12 <= p[0] or p[3] + 8 <= q[1] or q[3] + 8 <= p[1]):
                    key = (texts[i][0], texts[j][0])
                    if key not in seen:
                        seen.add(key)
                        issues.append(f"{pid} t={t:.2f}: text overlap {texts[i][0]!r} x {texts[j][0]!r}")
        t += 0.25
    return issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--check", action="store_true", help="layout check + sample frames only")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--ss", type=int, default=2)
    ap.add_argument("--fracs", type=float, nargs="*", default=[0.08, 0.25, 0.42, 0.6, 0.78, 0.97])
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing - run build_timing.py first")
    bg = Background()
    segs = [s for s in timing["segments"] if not a.only or s["id"] in a.only]

    if a.check:
        out = ep / "work" / "frames" / "cosmic"
        out.mkdir(parents=True, exist_ok=True)
        allissues = []
        for seg in segs:
            allissues += layout_issues(seg["id"], seg)
            ims = []
            for f in a.fracs:
                t = seg["duration"] * f
                _, im = draw(seg["id"], seg, t, bg, 1)
                im.save(out / f"{seg['id']}-{int(f * 100):02d}.png")
                ims.append(im.resize((360, 640)))
            sheet = Image.new("RGB", (360 * len(ims), 640))
            for i, im in enumerate(ims):
                sheet.paste(im, (i * 360, 0))
            sheet.save(out / f"{seg['id']}-sheet.png")
        for i in allissues:
            print("ISSUE", i)
        print(f"{len(allissues)} layout issues; frames in {out}")
        sys.exit(1 if allissues else 0)

    out_dir = ep / "work" / "renders" / "scenes"
    out_dir.mkdir(parents=True, exist_ok=True)
    for seg in segs:
        pid = seg["id"]
        out = out_dir / f"{pid}.mp4"
        if out.exists() and not a.force:
            continue
        n = max(1, round(seg["duration"] * FPS))
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                               "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
        for f in range(n):
            _, im = draw(pid, seg, f / FPS, bg, a.ss)
            ff.stdin.write(im.tobytes())
        ff.stdin.close()
        if ff.wait() != 0:
            sys.exit(f"ffmpeg failed on {pid}")
        print(f"rendered {pid} ({seg['duration']:.2f}s, {n} frames)", flush=True)
    log_event(ep, "cosmic_short: scenes rendered")


if __name__ == "__main__":
    main()
