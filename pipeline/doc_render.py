#!/usr/bin/env python3
"""Documentary scene renderer for the Fault Line channel (photos, maps, diagrams,
timelines, title cards, animated text). Separate from the stickman renderer
(render_scenes.py + stickman.py) and does not change it.

Same output contract as render_scenes.py, so assemble.py works unchanged:
    EP/work/renders/scenes/<pid>.mp4 - 1920x1080, 30 fps, H.264 yuv420p, CRF 18,
    one clip per paragraph, exactly the segment duration from work/timing.json.

Element reference and look rules: .claude/skills/documentary-visuals/SKILL.md

    python3 pipeline/doc_render.py EP --check                    # layout check + sample frames
    pipeline/heavy.sh python3 pipeline/doc_render.py EP          # render missing scenes
    pipeline/heavy.sh python3 pipeline/doc_render.py EP --only p003 --force
    # test without voice/timing: every scene has its own "duration"
    pipeline/heavy.sh python3 pipeline/doc_render.py EP --scenes EP/work/test-scenes.json --standalone --preview

HEAVY JOB (rendering): run through pipeline/heavy.sh.
"""
from __future__ import annotations

import argparse
import itertools
import math
import re
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from common import REPO, VIDEO, episode_dir, load_json, log_event, save_json

W, H, FPS = VIDEO["width"], VIDEO["height"], VIDEO["fps"]
SAFE_BOTTOM = H - 140          # style guide: nothing in the bottom 140 px (subtitles)
EDGE = 40                      # text must stay this far from the frame edges
MAX_BEAT_GAP = 8.0             # style guide: new visual beat every 5-8 s
INF = float("inf")

PALETTE = {
    "bg": "#0E1114", "bg2": "#151A1F", "panel": "#181D22", "black": "#000000", "white": "#FFFFFF",
    "ink": "#E8E3D9", "muted": "#9AA0A6", "dim": "#5C646C", "line": "#3E474F", "grid": "#1F252B",
    "land": "#1B2126", "land2": "#242B31",
    "water": "#4A7896", "water_light": "#7FA6BF", "water_dark": "#1F3646",
    "earth": "#5A4C3E", "earth_dark": "#3F362D", "core": "#6E5C49", "rock": "#2C2A27", "rock2": "#36332F",
    "concrete": "#77766F",
    "accent": "#E8A33D", "amber": "#E8A33D", "accent_light": "#F6CD85",
}
FONT_DIR = Path("/usr/share/fonts/opentype/inter")
WEIGHTS = {"thin": "Thin", "light": "Light", "regular": "Regular", "medium": "Medium", "semibold": "SemiBold",
           "bold": "Bold", "extrabold": "ExtraBold", "black": "Black", "italic": "Italic",
           "medium-italic": "MediumItalic", "light-italic": "LightItalic", "semibold-italic": "SemiBoldItalic"}


# ---------------------------------------------------------------- basics
@lru_cache(maxsize=512)
def font(size, weight="semibold", display=False):
    name = ("InterDisplay-" if display else "Inter-") + WEIGHTS.get(weight, weight)
    return ImageFont.truetype(str(FONT_DIR / f"{name}.otf"), max(1, int(round(size))))


def rgb(c):
    if isinstance(c, (list, tuple)):
        return tuple(int(v) for v in c[:3])
    c = PALETTE.get(c, c)
    if not (isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c)):
        raise ValueError(f"unknown colour {c!r} (use a palette name or #rrggbb)")
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def rgba(c, a=1.0):
    return (*rgb(c), max(0, min(255, int(round(255 * a)))))


def mix(c1, c2, m):
    a, b = rgb(c1), rgb(c2)
    return tuple(round(x + (y - x) * clamp(m)) for x, y in zip(a, b))


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def ease(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)


def ease_out(p):
    p = clamp(p)
    return 1 - (1 - p) ** 3


# ---------------------------------------------------------------- geometry
def catmull(pts, n=10):
    pts = [tuple(p) for p in pts]
    if len(pts) < 3:
        return pts
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def cumlen(pts):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    return L


def point_at(pts, L, s):
    """(x, y, angle) at arc length s."""
    s = clamp(s, 0, L[-1])
    for i in range(1, len(pts)):
        if L[i] >= s:
            seg = L[i] - L[i - 1] or 1e-9
            f = (s - L[i - 1]) / seg
            (x0, y0), (x1, y1) = pts[i - 1], pts[i]
            return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, math.atan2(y1 - y0, x1 - x0)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    return x1, y1, math.atan2(y1 - y0, x1 - x0)


def partial(pts, frac, L=None):
    if frac >= 1:
        return list(pts)
    L = L or cumlen(pts)
    target = L[-1] * max(frac, 0)
    out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] >= target:
            x, y, _ = point_at(pts, L, target)
            out.append((x, y))
            return out
        out.append(pts[i])
    return out


def dash_runs(pts, on, off):
    L = cumlen(pts)
    s, runs = 0.0, []
    while s < L[-1]:
        e = min(s + on, L[-1])
        seg = [point_at(pts, L, s)[:2]] + [p for p, l in zip(pts, L) if s < l < e] + [point_at(pts, L, e)[:2]]
        runs.append(seg)
        s = e + off
    return runs


def clip_half(pts, axis, val, keep_ge):
    """Sutherland-Hodgman clip of a polygon against x/y >= val (keep_ge) or <= val."""
    def inside(p):
        return p[axis] >= val if keep_ge else p[axis] <= val

    def cut(a, b):
        f = (val - a[axis]) / ((b[axis] - a[axis]) or 1e-9)
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    out = []
    for i in range(len(pts)):
        a, b = pts[i - 1], pts[i]
        if inside(b):
            if not inside(a):
                out.append(cut(a, b))
            out.append(b)
        elif inside(a):
            out.append(cut(a, b))
    return out


def bbox_of(pts, pad=0.0):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def union(boxes):
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def intersect(a, b):
    return (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))


def overlap(a, b, pad=4):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


# ---------------------------------------------------------------- text
def text_width(s, f, track=0.0):
    if not track:
        return f.getlength(s)
    return sum(f.getlength(c) for c in s) + track * max(0, len(s) - 1)


def wrap(s, size, weight="semibold", max_w=1500, display=False, track=0.0):
    f = font(size, weight, display)
    lines = []
    for para in str(s).split("\n"):
        cur = ""
        for w in para.split():
            cand = (cur + " " + w).strip()
            if cur and text_width(cand, f, track) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        lines.append(cur)
    return lines


def block_box(lines, size, weight, display, track, x, top, lh, align="center"):
    f = font(size, weight, display)
    w = max(text_width(l, f, track) for l in lines) if lines else 0
    left = x - w / 2 if align == "center" else x - w if align == "right" else x
    return (left - 8, top - 8, left + w + 8, top + lh * len(lines) + 8)


def is_display(size):
    return size >= 72


# ---------------------------------------------------------------- drawing layer
class Layer:
    """Transparent RGBA drawing surface covering `rect` (screen px), supersampled by ss."""

    def __init__(self, rect, ss=1, texts=None):
        x0, y0 = max(0, int(math.floor(rect[0]))), max(0, int(math.floor(rect[1])))
        x1, y1 = min(W, int(math.ceil(rect[2]))), min(H, int(math.ceil(rect[3])))
        x0, y0 = min(x0, W - 1), min(y0, H - 1)
        x1, y1 = max(x1, x0 + 1), max(y1, y0 + 1)
        self.ox, self.oy, self.ss = x0, y0, ss
        self.im = Image.new("RGBA", ((x1 - x0) * ss, (y1 - y0) * ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.texts = [] if texts is None else texts   # [(bbox, text)] for the layout check

    def P(self, x, y):
        return ((x - self.ox) * self.ss, (y - self.oy) * self.ss)

    def line(self, pts, color, width, alpha=1.0, cap=True):
        if len(pts) < 2 or alpha <= 0:
            return
        q = [self.P(*p[:2]) for p in pts]
        w = max(1, int(round(width * self.ss)))
        c = rgba(color, alpha)
        self.d.line(q, fill=c, width=w, joint="curve" if len(q) > 2 else None)
        if cap and w > 2:
            r = w / 2
            for x, y in (q[0], q[-1]):
                self.d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    def poly(self, pts, fill=None, outline=None, width=2, alpha=1.0):
        if len(pts) < 3 or alpha <= 0:
            return
        if fill:
            self.d.polygon([self.P(*p) for p in pts], fill=rgba(fill, alpha))
        if outline:
            self.line(list(pts) + [pts[0]], outline, width, alpha, cap=False)

    def circle(self, x, y, r, fill=None, outline=None, width=2, alpha=1.0):
        if r <= 0 or alpha <= 0:
            return
        X, Y = self.P(x, y)
        R = r * self.ss
        self.d.ellipse((X - R, Y - R, X + R, Y + R), fill=rgba(fill, alpha) if fill else None,
                       outline=rgba(outline, alpha) if outline else None,
                       width=max(1, int(round(width * self.ss))) if outline else 0)

    def rect(self, box, fill, alpha=1.0, radius=0):
        if alpha <= 0:
            return
        a, b = self.P(box[0], box[1]), self.P(box[2], box[3])
        self.d.rounded_rectangle((*a, *b), radius=radius * self.ss, fill=rgba(fill, alpha))

    def text(self, x, y, s, size, weight="semibold", color="ink", align="center", track=0.0, alpha=1.0, display=None,
             halo=None):
        """Draw one line; y = vertical middle of the line. Returns its bbox."""
        display = is_display(size) if display is None else display
        f = font(size * self.ss, weight, display)
        w = text_width(s, f, track * self.ss) / self.ss
        asc, desc = f.getmetrics()
        h = (asc + desc) / self.ss
        left = x - w / 2 if align == "center" else x - w if align == "right" else x
        box = (left, y - h / 2, left + w, y + h / 2)
        if s.strip():   # layout check uses the real ink extents, not the line box
            ib = f.getbbox(s, anchor="lm")
            self.texts.append(((left + min(0, ib[0]) / self.ss, y + ib[1] / self.ss,
                                left + max(w, ib[2] / self.ss), y + ib[3] / self.ss), s))
        if alpha <= 0 or not s:
            return box
        c = rgba(color, alpha)
        X, Y = self.P(left, y)
        kw = {}
        if halo:     # dark outline so labels stay readable over lines/water
            kw = {"stroke_width": max(1, int(round(size * 0.1 * self.ss))), "stroke_fill": rgba(halo, alpha)}
        if not track:
            self.d.text((X, Y), s, font=f, fill=c, anchor="lm", **kw)
        else:
            for ch in s:
                self.d.text((X, Y), ch, font=f, fill=c, anchor="lm", **kw)
                X += f.getlength(ch) + track * self.ss
        return box

    def sub(self, rect):
        return Layer(rect, self.ss, self.texts)

    def merge(self, other, frac_x=1.0):
        """Composite another (same-ss) layer onto this one, revealing its left frac_x."""
        im = other.im
        if frac_x < 1:
            im = im.crop((0, 0, max(1, int(im.width * clamp(frac_x))), im.height))
        dx, dy = (other.ox - self.ox) * self.ss, (other.oy - self.oy) * self.ss
        safe_composite(self.im, im, dx, dy)

    def finish(self):
        im = self.im.reduce(self.ss) if self.ss > 1 else self.im
        return im, (self.ox, self.oy)


def safe_composite(dst, src, dx, dy):
    dx, dy = int(round(dx)), int(round(dy))
    sx, sy = max(0, -dx), max(0, -dy)
    if sx or sy:
        src = src.crop((sx, sy, src.width, src.height))
        dx, dy = dx + sx, dy + sy
    if src.width <= 0 or src.height <= 0 or dx >= dst.width or dy >= dst.height:
        return
    dst.alpha_composite(src, (dx, dy))


def with_opacity(im, op):
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * op)))
    return im


# ---------------------------------------------------------------- timing
class Ctx:
    """Per-scene context: time resolution, durations, asset paths."""

    def __init__(self, seg, words, ep, pid):
        self.off = seg["speech_start"] - seg["start"]
        self.speech = seg["speech"]
        self.dur = seg["duration"]
        self.words = words
        self.ep = ep
        self.pid = pid

    def time(self, v, default=None):
        """Scene-relative seconds. Numbers = seconds after this paragraph's speech starts;
        "40%" of the spoken line; "word:N"; "scene:1.2" (from scene start); "end" / "end-1.5"."""
        if v is None:
            return self.off if default is None else default
        if isinstance(v, (int, float)):
            return self.off + float(v)
        v = str(v).strip()
        if v.endswith("%"):
            return self.off + self.speech * float(v[:-1]) / 100
        if v.startswith("word:"):
            if not self.words:
                raise ValueError(f"{v}: word timing needs script.json (not available in --standalone)")
            return self.off + self.speech * min(int(v[5:]), self.words) / self.words
        if v.startswith("scene:"):
            return float(v[6:])
        if v == "end":
            return self.dur
        if v.startswith("end-"):
            return self.dur - float(v[4:])
        return self.off + float(v)

    def path(self, p):
        for base in (self.ep, REPO):
            q = (base / p).resolve()
            if q.exists():
                return q
        raise FileNotFoundError(f"image not found: {p} (looked in {self.ep} and {REPO})")


# ---------------------------------------------------------------- parts and elements
class Part:
    """One animated piece of an element. draw(layer, t, p) with p = 0..1 draw-in progress."""

    def __init__(self, draw, at, dur=0.6, until=INF, live=None, bbox=None, extra=None, bleed=False, fixed=False):
        self.draw, self.a0, self.dur, self.a1 = draw, at, max(dur, 1e-3), until
        self.fixed = fixed       # not moved by the element's drift (e.g. an inset map's frame)
        self.live = at + self.dur if live is None else live   # re-drawn every frame while t < live
        self.bbox, self.extra, self.bleed = bbox, extra, bleed

    def p(self, t):
        return clamp((t - self.a0) / self.dur)

    def visible(self, t):
        return self.a0 <= t < self.a1

    def state(self, t):
        """-> (dynamic, key)"""
        if t < self.live:
            return True, None
        if self.extra:
            return self.extra(t)
        return False, 0


class Element:
    """A scene element made of timed parts. Finished parts are cached as one layer;
    only animating parts are re-drawn (inside their own small bbox)."""

    def __init__(self, spec, ctx):
        self.spec, self.ctx = spec, ctx
        self.type = spec.get("type")
        self.a0 = ctx.time(spec.get("at"))
        self.a1 = ctx.time(spec["until"]) if "until" in spec else INF
        self.fade_out = float(spec.get("fade_out", 0.5 if "until" in spec else 0))
        self.drift = spec.get("drift")
        self.clip = None
        self.parts: list[Part] = []
        self._cache: dict = {}

    def T(self, v, default):
        return default if v is None else self.ctx.time(v)

    def add(self, draw, at, dur=0.6, until=None, **kw):
        u = INF if until is None else self.ctx.time(until)
        p = Part(draw, at, dur, until=min(u, self.a1), **kw)
        self.parts.append(p)
        return p

    def opacity(self, t):
        if t < self.a0 or t >= self.a1:
            return 0.0
        if self.fade_out and self.a1 < INF:
            return clamp((self.a1 - t) / self.fade_out)
        return 1.0

    def drift_z(self, t):
        z0, z1 = self.drift.get("zoom", [1.0, 1.05])
        end = min(self.a1, self.ctx.dur)
        p = ease((t - self.a0) / max(end - self.a0, 1e-3))
        return z0 * (z1 / z0) ** p

    def key(self, t):
        op = self.opacity(t)
        if op <= 0:
            return "off"
        if op < 1 or self.drift:
            return None
        ks = []
        for i, p in enumerate(self.parts):
            if p.visible(t):
                dyn, k = p.state(t)
                if dyn:
                    return None
                ks.append((i, k))
        return (id(self), tuple(ks))

    def layers(self, t, ss, fixed=None):
        runs = []
        for i, p in enumerate(self.parts):
            if not p.visible(t) or (fixed is not None and p.fixed != fixed):
                continue
            dyn, k = p.state(t)
            if runs and runs[-1][0] == dyn:
                runs[-1][1].append((i, p, k))
            else:
                runs.append([dyn, [(i, p, k)]])
        out = []
        full = self.clip or (0, 0, W, H)
        for dyn, items in runs:
            if dyn:
                boxes = [p.bbox for _, p, _ in items]
                rect = union(boxes) if all(boxes) else full
                rect = intersect(rect, full)
                if rect[2] <= rect[0] or rect[3] <= rect[1]:
                    continue
                L = Layer(rect, ss)
                for _, p, _ in items:
                    p.draw(L, t, p.p(t))
                out.append(L.finish())
            else:
                k = (ss, tuple((i, key) for i, _, key in items))
                if k not in self._cache:
                    L = Layer(full, ss)
                    for _, p, _ in items:
                        p.draw(L, t, 1.0)
                    im, off = L.finish()
                    bb = im.getbbox()
                    self._cache[k] = (im.crop(bb), (off[0] + bb[0], off[1] + bb[1])) if bb else None
                    if len(self._cache) > 24:
                        self._cache.pop(next(iter(self._cache)))
                if self._cache[k]:
                    out.append(self._cache[k])
        return out

    def render(self, frame, t, ss):
        op = self.opacity(t)
        if op <= 0:
            return
        if not self.drift:
            out = self.layers(t, ss)
        else:
            out = self.layers(t, ss, fixed=False)
            if out:
                # zoom only inside the clip rect (inset maps): the frame itself stays put and it is cheaper
                c = tuple(int(round(v)) for v in (self.clip or (0, 0, W, H)))
                cw, ch = c[2] - c[0], c[3] - c[1]
                canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
                for im, off in out:
                    safe_composite(canvas, im, off[0] - c[0], off[1] - c[1])
                z = self.drift_z(t)
                fx, fy = self.drift.get("focus", [W / 2, H / 2])
                fx, fy = fx - c[0], fy - c[1]
                z = max(z, 1.0)     # drift zooms in only (zoom values >= 1)
                box = (max(0.0, fx - fx / z), max(0.0, fy - fy / z), min(cw, fx + (cw - fx) / z),
                       min(ch, fy + (ch - fy) / z))
                out = [(canvas.resize((cw, ch), Image.BILINEAR, box=box), c[:2])]
            out += self.layers(t, ss, fixed=True)
        for im, off in out:
            if op < 1:
                im = with_opacity(im, op)
            frame.paste(im, off, im)


# ---------------------------------------------------------------- part factories (shared by elements)
def text_part(e, lines, x, top, size, at, dur=0.7, weight="semibold", color="ink", align="center", lh=None,
              track=0.0, anim="rise", display=None, until=None, live=None, extra=None, text_fn=None, color_fn=None,
              halo=None):
    display = is_display(size) if display is None else display
    lh = lh or size * 1.25
    box = block_box(lines, size, weight, display, track, x, top, lh, align)
    rise = 18 if anim == "rise" else 0
    box = (box[0], box[1], box[2], box[3] + rise)
    total = sum(len(l) for l in lines)

    def draw(L, t, p):
        e_ = ease(p)
        ls = text_fn(t) if text_fn else lines
        col = color_fn(t) if color_fn else color
        alpha, dy = 1.0, 0.0
        if anim in ("rise", "fade"):
            alpha, dy = e_, rise * (1 - e_)
        if anim == "type":
            n = int(round(total * p))
            out = []
            for l in ls:
                out.append(l[:max(0, n)])
                n -= len(l)
            ls = out
        target = L
        if anim == "wipe":
            target = L.sub(box)
        for i, l in enumerate(ls):
            target.text(x, top + dy + lh * (i + 0.5), l, size, weight, col, align, track, alpha, display, halo)
        if anim == "type":       # record full text for the layout check
            for i, l in enumerate(lines):
                if len(ls[i]) < len(l):
                    target.text(x, top + lh * (i + 0.5), l, size, weight, col, align, track, 0.0, display)
        if anim == "wipe":
            L.merge(target, ease_out(p))
    return e.add(draw, at, dur, until=until, bbox=box, live=live, extra=extra)


def line_part(e, pts, at, dur=1.2, color="line", width=3, anim="grow", dash=None, alpha=1.0, head=False,
              until=None, bleed=False):
    L_ = cumlen(pts)
    box = bbox_of(pts, width + 16)

    def draw(L, t, p):
        q = partial(pts, ease(p), L_) if anim == "grow" else pts
        a = alpha * (ease(p) if anim == "fade" else 1.0)
        if dash:
            for run in dash_runs(q, *dash):
                L.line(run, color, width, a)
        else:
            L.line(q, color, width, a)
        if head and anim == "grow" and p < 1:
            x, y = q[-1]
            L.circle(x, y, width * 1.3, fill=color, alpha=a)
    return e.add(draw, at, dur if anim != "none" else 0.001, until=until, bbox=box, bleed=bleed)


def arrow_part(e, pts, at, dur=0.7, color="muted", width=4, head=18, until=None):
    L_ = cumlen(pts)
    box = bbox_of(pts, head + width + 8)

    def draw(L, t, p):
        q = partial(pts, ease(p), L_)
        if len(q) < 2:
            return
        x, y, ang = point_at(q, cumlen(q), INF)
        back = [(x - head * math.cos(ang), y - head * math.sin(ang))]
        L.line(q[:-1] + back, color, width)
        hx, hy = math.cos(ang), math.sin(ang)
        tri = [(x, y), (x - head * hx - head * 0.55 * hy, y - head * hy + head * 0.55 * hx),
               (x - head * hx + head * 0.55 * hy, y - head * hy - head * 0.55 * hx)]
        L.poly(tri, fill=color)
    return e.add(draw, at, dur, until=until, bbox=box)


def poly_part(e, pts, at, dur=0.8, fill="land", outline=None, width=2, anim="fade", alpha=1.0, until=None,
              bleed=False, fixed=False):
    box = bbox_of(pts, width + 4)
    ys, xs = [p[1] for p in pts], [p[0] for p in pts]

    def draw(L, t, p):
        e_ = ease(p)
        q, a = pts, alpha
        if anim == "fade":
            a = alpha * e_
        elif anim == "rise":
            q = clip_half(pts, 1, max(ys) - (max(ys) - min(ys)) * e_, True)
        elif anim == "wipe":
            q = clip_half(pts, 0, min(xs) + (max(xs) - min(xs)) * e_, False)
        L.poly(q, fill, outline, width, a)
    return e.add(draw, at, dur if anim != "none" else 0.001, until=until, bbox=box, bleed=bleed, fixed=fixed)


def label_part(e, x, y, text, at, size=30, color="muted", weight="medium", align="center", track=0.0, to=None,
               dur=0.6, until=None, anim="fade", leader=None, halo="bg"):
    lines = str(text).split("\n")
    lh = size * 1.25
    top = y - lh * len(lines) / 2
    if to:
        line_part(e, [(x, y + (lh * len(lines) / 2 + 6) * (1 if to[1] > y else -1)), tuple(to)], at, dur,
                  color=leader or color, width=2, alpha=0.7, until=until)
    return text_part(e, lines, x, top, size, at, dur, weight, color, align, lh, track, anim, until=until, halo=halo)


def marker_part(e, x, y, at, r=11, color="accent", pulse_for=3.0, dur=0.6, until=None):
    live = INF if pulse_for in ("forever", None, -1) else at + max(dur, float(pulse_for))
    box = (x - r * 5, y - r * 5, x + r * 5, y + r * 5)

    def draw(L, t, p):
        k = ease_out(p)
        if t < live:
            for j in range(2):
                ph = ((t - at) / 1.6 + j * 0.5) % 1.0
                L.circle(x, y, r + ph * r * 3.4, outline=color, width=2, alpha=(1 - ph) * 0.7 * k)
        L.circle(x, y, r * 2.0 * k, outline=color, width=2, alpha=0.45)
        L.circle(x, y, r * k, fill=color)
    return e.add(draw, at, dur, until=until, live=live, bbox=box)


def flow_part(e, pts, at, dur=2.0, color="accent", width=6, particles=True, speed=90, spacing=46, glow=True,
              until=None):
    """The amber 'fault' element: grows along a path, then flows (moving particles); width can grow."""
    L_ = cumlen(pts)
    w0, w1 = (width, width) if isinstance(width, (int, float)) else width
    end_t = min(e.ctx.time(until) if until is not None else INF, e.a1, e.ctx.dur)
    live = INF if (particles or w0 != w1) else at + dur
    box = bbox_of(pts, max(w0, w1) * 2 + 10)

    def draw(L, t, p):
        g = ease(p)
        w = w0 + (w1 - w0) * ease((t - at) / max(end_t - at, 1e-3))
        q = partial(pts, g, L_)
        if glow:
            L.line(q, color, w * 2.4, 0.18)
        L.line(q, color, w)
        if particles and len(q) > 1:
            grown = L_[-1] * g
            n = int(L_[-1] // spacing) + 1
            for i in range(n):
                s = ((t - at) * speed + i * spacing) % (n * spacing)
                if s <= grown:
                    px, py, _ = point_at(pts, L_, s)
                    L.circle(px, py, max(1.5, w * 0.42), fill="accent_light", alpha=0.95)
    return e.add(draw, at, dur, until=until, live=live, bbox=box)


# ---------------------------------------------------------------- elements
def build_title(spec, ctx, chapter=False):
    e = Element(spec, ctx)
    a, d = e.a0, float(spec.get("dur", 1.4))
    x, y = spec.get("x", W / 2), spec.get("y", 440)
    align = spec.get("align", "center")
    size = spec.get("size", 104 if chapter else 132)
    text = spec["text"]
    track = spec.get("tracking", size * 0.08 if text.isupper() else 0)
    kicker = spec.get("kicker", f"CHAPTER {spec['number']}" if chapter and "number" in spec else None)
    lines = wrap(text, size, "bold", spec.get("max_w", 1560), True, track)
    lh = size * 1.12
    top = y - lh * len(lines) / 2
    if spec.get("scrim"):
        s = float(spec["scrim"]) if not isinstance(spec["scrim"], bool) else 0.55
        e.add(lambda L, t, p: L.rect((0, 0, W, H), "black", s * ease(p)), a, 0.6, bleed=True)
    if kicker:
        text_part(e, [kicker], x, top - 70, spec.get("kicker_size", 30), a, d * 0.5, "semibold", "accent", align,
                  track=8, anim="fade")
    text_part(e, lines, x, top, size, a + (0.15 if kicker else 0), d * 0.6, "bold", spec.get("color", "ink"),
              align, lh, track, display=True)
    ly = top + lh * len(lines) + 34
    lw = spec.get("line_w", 200)
    lx0 = x - lw / 2 if align == "center" else x if align == "left" else x - lw

    def line(L, t, p):
        w = lw * ease(p)
        c0 = lx0 + (lw - w) / 2 if align == "center" else lx0 if align == "left" else lx0 + lw - w
        L.rect((c0, ly - 2, c0 + w, ly + 2), "accent")
    e.add(line, a + d * 0.35, 0.8, bbox=(lx0 - 4, ly - 6, lx0 + lw + 4, ly + 6))
    if spec.get("sub"):
        ssize = spec.get("sub_size", 40)
        sl = wrap(spec["sub"], ssize, "medium", spec.get("max_w", 1400))
        text_part(e, sl, x, ly + 34, ssize, a + d * 0.6, 0.8, "medium", spec.get("sub_color", "muted"), align)
    return e


def build_text(spec, ctx):
    e = Element(spec, ctx)
    size = spec.get("size", 56)
    weight = spec.get("weight", "semibold")
    align = spec.get("align", "center")
    track = spec.get("tracking", 0)
    x = spec.get("x", W / 2)
    lines = wrap(spec["text"], size, weight, spec.get("max_w", 1500), is_display(size), track)
    lh = size * spec.get("line_h", 1.25)
    top = spec.get("y", 460) - lh * len(lines) / 2
    anim = spec.get("anim", "rise")
    dur = spec.get("dur", len(spec["text"]) / spec.get("cps", 30) if anim == "type" else 0.8)
    if spec.get("plate"):
        bx = block_box(lines, size, weight, is_display(size), track, x, top, lh, align)
        pb = (bx[0] - 24, bx[1] - 14, bx[2] + 24, bx[3] + 14)
        e.add(lambda L, t, p: L.rect(pb, "black", 0.55 * ease(p), radius=6), e.a0, 0.5, bbox=pb)
    text_part(e, lines, x, top, size, e.a0, dur, weight, spec.get("color", "ink"), align, lh, track, anim)
    return e


def build_lower_third(spec, ctx):
    e = Element(spec, ctx)
    a = e.a0
    x, bottom = spec.get("x", 120), spec.get("y", 900)
    size, ssize = spec.get("size", 46), spec.get("sub_size", 30)
    sub = spec.get("sub")
    h = size * 1.3 + (ssize * 1.45 if sub else 0)
    top = bottom - h
    tw = max(text_width(spec["text"], font(size, "semibold")),
             text_width(sub, font(ssize, "medium"), 2) if sub else 0)
    pw = tw + 260
    plate = (x - 60, top - 22, x - 60 + pw, bottom + 18)

    grad_cache = {}

    def draw_plate(L, t, p):
        key = L.ss
        if key not in grad_cache:
            gw, gh = int((plate[2] - plate[0]) * L.ss), int((plate[3] - plate[1]) * L.ss)
            ramp = np.clip(1.15 - np.linspace(0, 1, gw) ** 1.4 * 1.15, 0, 1) * 0.62
            arr = np.zeros((gh, gw, 4), np.uint8)
            arr[..., 3] = (ramp[None, :] * 255).astype(np.uint8)
            grad_cache[key] = Image.fromarray(arr, "RGBA")
        g = grad_cache[key] if p >= 1 else with_opacity(grad_cache[key], ease(p))
        X, Y = L.P(plate[0], plate[1])
        safe_composite(L.im, g, X, Y)
    e.add(draw_plate, a, 0.5, bbox=plate)

    def bar(L, t, p):
        L.rect((x - 26, bottom - (bottom - top) * ease_out(p), x - 20, bottom), "accent")
    e.add(bar, a + 0.1, 0.45, bbox=(x - 30, top - 4, x - 16, bottom + 4))
    text_part(e, [spec["text"]], x, top, size, a + 0.3, 0.7, "semibold", spec.get("color", "ink"), "left",
              size * 1.3, anim="wipe")
    if sub:
        text_part(e, [sub], x, top + size * 1.3, ssize, a + 0.5, 0.7, "medium", spec.get("sub_color", "muted"),
                  "left", ssize * 1.45, track=2, anim="wipe")
    return e


def build_callout(spec, ctx, style=None):
    e = Element(spec, ctx)
    a = e.a0
    style = style or spec.get("style", "quote")
    x, y = spec.get("x", W / 2), spec.get("y", 440)
    text = str(spec["text"])
    if style == "number":
        size = spec.get("size", 220)
        lh = size * 1.05
        top = y - lh / 2
        text_fn, live = None, None
        m = re.fullmatch(r"(\D*?)([\d][\d,]*(?:\.\d+)?)(.*)", text)
        if spec.get("count") and m:
            pre, num, post = m.groups()
            val = float(num.replace(",", ""))
            dec = len(num.split(".")[1]) if "." in num else 0
            cdur = float(spec.get("count_dur", 1.6))

            def text_fn(t, pre=pre, post=post):
                v = val * ease_out((t - a) / cdur)
                s = f"{v:,.{dec}f}" if "," in num else f"{v:.{dec}f}"
                return [pre + s + post]
            live = a + cdur
        text_part(e, [text], x, top, size, a, 0.8, "black", spec.get("color", "accent"), "center", lh,
                  display=True, text_fn=text_fn, live=live)
        if spec.get("sub"):
            ssize = spec.get("sub_size", 42)
            sl = wrap(spec["sub"], ssize, "medium", spec.get("max_w", 1300))
            text_part(e, sl, x, top + lh + 20, ssize, a + 0.5, 0.8, "medium", spec.get("sub_color", "ink"))
        return e
    size = spec.get("size", 60)
    lines = wrap(text, size, "medium-italic", spec.get("max_w", 1300))
    lh = size * 1.3
    top = y - lh * len(lines) / 2
    text_part(e, ["\u201C"], x, top - 142, 170, a, 0.6, "black", "accent", "center", 136, anim="fade",
              display=True)
    text_part(e, lines, x, top, size, a + 0.2, 1.0, "medium-italic", spec.get("color", "ink"), "center", lh)
    if spec.get("sub"):
        text_part(e, [spec["sub"]], x, top + lh * len(lines) + 34, spec.get("sub_size", 32), a + 0.8, 0.8,
                  "medium", "muted", "center", track=1)
    return e


def build_credit(spec, ctx):
    e = Element(spec, ctx)
    size = spec.get("size", 22)
    f = font(size, "regular")
    tw = text_width(spec["text"], f)
    asc, desc = f.getmetrics()
    th = asc + desc
    corner = spec.get("corner", "br")
    pad = 10
    right = corner.endswith("r")
    bottom = corner.startswith("b")
    x1 = W - EDGE if right else EDGE + tw + 2 * pad
    x0 = x1 - tw - 2 * pad
    y1 = SAFE_BOTTOM - 10 if bottom else EDGE + th + 2 * pad
    y0 = y1 - th - 2 * pad
    box = (x0, y0, x1, y1)
    e.add(lambda L, t, p: L.rect(box, "black", 0.5 * ease(p), radius=4), e.a0, 0.5, bbox=box)
    text_part(e, [spec["text"]], x0 + pad, y0 + pad, size, e.a0, 0.5, "regular", spec.get("color", "muted"),
              "left", th, anim="fade")
    return e


def build_map(spec, ctx):
    e = Element(spec, ctx)
    a = e.a0
    area = spec.get("area", [160, 80, 1760, 900])
    if "bounds" in spec:
        lon0, lat0, lon1, lat1 = spec["bounds"]
        k = math.cos(math.radians((lat0 + lat1) / 2))
        s = min((area[2] - area[0]) / ((lon1 - lon0) * k), (area[3] - area[1]) / (lat1 - lat0))
        cx, cy = (area[0] + area[2]) / 2, (area[1] + area[3]) / 2
        mlon, mlat = (lon0 + lon1) / 2, (lat0 + lat1) / 2

        def P(pt):
            return (cx + (pt[0] - mlon) * k * s, cy - (pt[1] - mlat) * s)
    else:
        def P(pt):
            return (float(pt[0]), float(pt[1]))
    framed = spec.get("frame", False)
    if framed or spec.get("clip"):
        e.clip = tuple(area)
    if framed:
        poly_part(e, [(area[0], area[1]), (area[2], area[1]), (area[2], area[3]), (area[0], area[3])], a, 0.6,
                  fill=spec.get("panel", "bg2"))
    if spec.get("base_image"):
        src = Image.open(ctx.path(spec["base_image"])).convert("RGB")
        src = grade(src, {"desaturate": spec.get("base_desaturate", 0.6), "grade": "dark",
                          "brightness": spec.get("base_brightness", 0.5)})
        aw, ah = int(area[2] - area[0]), int(area[3] - area[1])
        base_cache = {}

        def base(L, t, p):
            if L.ss not in base_cache:
                im = cover(src, (aw * L.ss, ah * L.ss)).convert("RGBA")
                base_cache[L.ss] = im
            im = base_cache[L.ss] if p >= 1 else with_opacity(base_cache[L.ss], ease(p))
            X, Y = L.P(area[0], area[1])
            safe_composite(L.im, im, X, Y)
        e.add(base, a, 0.8, bbox=tuple(area))
    if spec.get("grid") and "bounds" in spec:
        step = float(spec["grid"]) if not isinstance(spec["grid"], bool) else 1.0
        lon = math.ceil(lon0 / step) * step
        while lon <= lon1:
            line_part(e, [P((lon, lat0)), P((lon, lat1))], a, 0.8, "grid", 1, anim="fade")
            lon += step
        lat = math.ceil(lat0 / step) * step
        while lat <= lat1:
            line_part(e, [P((lon0, lat)), P((lon1, lat))], a, 0.8, "grid", 1, anim="fade")
            lat += step
    for f in spec.get("features", []):
        kind = f.get("kind")
        at = e.T(f.get("at"), a)
        until = f.get("until")
        if kind == "region":
            pts = [P(p) for p in f["points"]]
            poly_part(e, pts, at, f.get("dur", 0.8), f.get("fill", "land"), f.get("outline", "line"),
                      f.get("width", 2), f.get("anim", "fade"), until=until)
            if f.get("label"):
                lx, ly = P(f["label_point"]) if "label_point" in f else ((min(p[0] for p in pts) + max(p[0] for p in pts)) / 2,
                                                                        (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2)
                label_part(e, lx, ly, f["label"], at + 0.3, f.get("label_size", 44), f.get("label_color", "dim"),
                           "semibold", "center", f.get("tracking", 14), until=until, halo=None)
        elif kind in ("line", "route"):
            pts = [P(p) for p in f["points"]]
            if f.get("smooth", True):
                pts = catmull(pts)
            route = kind == "route"
            line_part(e, pts, at, f.get("dur", 1.6), f.get("color", "accent" if route else "water"),
                      f.get("width", 6 if route else 4), f.get("anim", "grow"), f.get("dash"), head=route,
                      until=until)
            if f.get("label"):
                lp = P(f["label_point"]) if "label_point" in f else pts[len(pts) // 2]
                dx, dy = f.get("label_offset", [0, -30])
                label_part(e, lp[0] + dx, lp[1] + dy, f["label"], at + f.get("dur", 1.6) * 0.7,
                           f.get("label_size", 30), f.get("label_color", "water_light" if not route else "accent"),
                           "medium", f.get("align", "center"), until=until)
        elif kind == "marker":
            x, y = P(f["point"])
            marker_part(e, x, y, at, f.get("r", 11), f.get("color", "accent"), f.get("pulse_for", 3.0),
                        until=until)
            if f.get("label"):
                dx, dy = f.get("label_offset", [26, 0])
                label_part(e, x + dx, y + dy, f["label"], at + 0.3, f.get("label_size", 34),
                           f.get("label_color", "ink"), "semibold", f.get("align", "left" if dx > 0 else "right"
                                                                         if dx < 0 else "center"), until=until)
        elif kind == "label":
            x, y = P(f["point"])
            label_part(e, x, y, f["text"], at, f.get("size", 30), f.get("color", "muted"), f.get("weight", "medium"),
                       f.get("align", "center"), f.get("tracking", 0), until=until)
        elif kind == "box":
            b = f["rect"]
            (x0, y0), (x1, y1) = P((b[0], b[3])), P((b[2], b[1]))
            col = f.get("color", "muted")
            poly_part(e, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], at, 0.6, None, col, f.get("width", 2), "fade",
                      until=until)
            if f.get("to"):
                t0, t1 = f["to"][:2], f["to"][2:]
                if t0[0] >= x1:
                    pairs = [((x1, y0), (t0[0], t0[1])), ((x1, y1), (t0[0], t1[1]))]
                elif t1[0] <= x0:
                    pairs = [((x0, y0), (t1[0], t0[1])), ((x0, y1), (t1[0], t1[1]))]
                else:
                    pairs = [((x0, y0), tuple(t0)), ((x1, y1), tuple(t1))]
                for p0, p1 in pairs:
                    line_part(e, [p0, p1], at + 0.2, 0.8, col, 1.5, "grow", dash=f.get("dash", [8, 6]),
                              until=until)
        else:
            raise ValueError(f"map feature kind {kind!r} unknown (region line route marker label box)")
    if framed:
        poly_part(e, [(area[0], area[1]), (area[2], area[1]), (area[2], area[3]), (area[0], area[3])], a, 0.6,
                  fill=None, outline=spec.get("frame_color", "line"), width=2, fixed=True)
    return e


def build_diagram(spec, ctx):
    e = Element(spec, ctx)
    a = e.a0
    ox, oy = spec.get("origin", [0, 0])
    sc = spec.get("scale", 1.0)

    def P(pt):
        return (ox + sc * pt[0], oy + sc * pt[1])
    for s in spec.get("shapes", []):
        kind = s.get("kind")
        at = e.T(s.get("at"), a)
        until = s.get("until")
        if kind in ("polygon", "rect"):
            if kind == "rect":
                x0, y0, x1, y1 = s["xy"]
                pts = [P((x0, y0)), P((x1, y0)), P((x1, y1)), P((x0, y1))]
            else:
                pts = [P(p) for p in s["points"]]
            poly_part(e, pts, at, s.get("dur", 0.8), s.get("fill", "earth"), s.get("outline"), s.get("width", 2),
                      s.get("anim", "fade"), s.get("alpha", 1.0), until=until, bleed=s.get("bleed", False))
        elif kind == "line":
            pts = [P(p) for p in s["points"]]
            if s.get("smooth"):
                pts = catmull(pts)
            line_part(e, pts, at, s.get("dur", 1.0), s.get("color", "line"), s.get("width", 3), s.get("anim", "grow"),
                      s.get("dash"), s.get("alpha", 1.0), until=until, bleed=s.get("bleed", False))
        elif kind == "arrow":
            pts = [P(p) for p in (s["points"] if "points" in s else [s["from"], s["to"]])]
            arrow_part(e, pts, at, s.get("dur", 0.7), s.get("color", "muted"), s.get("width", 4), s.get("head", 18),
                       until=until)
        elif kind == "circle":
            x, y = P((s["x"], s["y"]))
            r = s["r"] * sc
            e.add(lambda L, t, p, x=x, y=y, r=r, s=s: L.circle(x, y, r, s.get("fill"), s.get("outline"),
                                                              s.get("width", 2), ease(p)),
                  at, s.get("dur", 0.6), until=until, bbox=(x - r - 4, y - r - 4, x + r + 4, y + r + 4))
        elif kind == "label":
            x, y = P((s["x"], s["y"]))
            label_part(e, x, y, s["text"], at, s.get("size", 32), s.get("color", "muted"), s.get("weight", "medium"),
                       s.get("align", "center"), s.get("tracking", 0), P(s["to"]) if s.get("to") else None,
                       until=until)
        elif kind == "flow":
            pts = [P(p) for p in s["points"]]
            if s.get("smooth", True):
                pts = catmull(pts)
            flow_part(e, pts, at, s.get("dur", 2.0), s.get("color", "accent"), s.get("width", 6),
                      s.get("particles", True), s.get("speed", 90), s.get("spacing", 46), s.get("glow", True),
                      until=until)
        else:
            raise ValueError(f"diagram shape kind {kind!r} unknown (polygon rect line arrow circle label flow)")
    return e


def build_timeline(spec, ctx):
    e = Element(spec, ctx)
    a = e.a0
    x0, x1, y = spec.get("x0", 200), spec.get("x1", 1720), spec.get("y", 520)
    evs = spec["events"]
    n = len(evs)
    adur = float(spec.get("axis_dur", 1.0))
    line_part(e, [(x0, y), (x1, y)], a, adur, spec.get("axis_color", "line"), 3)
    for xx in (x0, x1):
        line_part(e, [(xx, y - 10), (xx, y + 10)], a, adur, spec.get("axis_color", "line"), 3, anim="fade")
    times = [e.T(ev.get("at"), a + adur + i * 1.5) for i, ev in enumerate(evs)]
    order = sorted(range(n), key=lambda i: times[i])
    xs = [x0 + (x1 - x0) * ev.get("pos", (i + 0.5) / n) for i, ev in enumerate(evs)]
    spacing = (x1 - x0) / max(n, 1)
    fixed = spec.get("current")      # index to highlight; default = latest revealed
    tr = 0.5

    def next_time(i):
        later = [times[j] for j in order if times[j] > times[i]]
        return min(later) if later else INF

    def role(i, t):
        """(m) 0 = current (amber), 1 = past (muted)."""
        if fixed is not None:
            return 0.0 if i == fixed else 1.0
        return clamp((t - next_time(i)) / tr)

    for i, ev in enumerate(evs):
        at, x = times[i], xs[i]
        dsize, lsize = spec.get("date_size", 40), spec.get("label_size", 30)
        lab = wrap(ev.get("label", ""), lsize, "medium", spacing * 0.88) if ev.get("label") else []
        top = y - 60 - dsize * 1.25 / 2
        box = (x - spacing / 2, top - 30, x + spacing / 2, y + 44 + lsize * 1.3 * len(lab) + 30)
        nt = next_time(i)

        def extra(t, i=i, nt=nt):
            m = role(i, t)
            if fixed is None and nt <= t < nt + tr:
                return True, None
            return False, round(m, 3)

        def draw(L, t, p, i=i, x=x, lab=lab, dsize=dsize, lsize=lsize, ev=ev, top=top):
            k = ease(p)
            m = role(i, t)
            dy = 14 * (1 - k)
            r = 9 + 4 * (1 - m)
            if m < 1:
                L.circle(x, y, (r + 11) * k, outline="accent", width=2, alpha=0.45 * (1 - m))
            L.circle(x, y, r * ease_out(p), fill=mix("accent", "muted", m))
            L.text(x, top + dsize * 1.25 / 2 + dy, ev["date"], dsize, "semibold", mix("accent", "muted", m), "center",
                   0, k)
            for j, l in enumerate(lab):
                L.text(x, y + 44 + lsize * 1.3 * (j + 0.5) + dy, l, lsize, "medium", mix("ink", "dim", m * 0.6),
                       "center", 0, k)
        e.add(draw, at, 0.7, bbox=box, extra=extra)
    return e


# ---------------------------------------------------------------- image (Ken Burns)
def grade(im, spec):
    arr = np.asarray(im).astype(np.float32) / 255.0
    desat = float(spec.get("desaturate", 0.35))
    if desat:
        lum = arr @ np.array([0.299, 0.587, 0.114], np.float32)
        arr = arr * (1 - desat) + lum[..., None] * desat
    g = spec.get("grade", "dark")
    if g == "dark":
        c = float(spec.get("contrast", 1.08))
        arr = (arr - 0.5) * c + 0.5
        arr = arr * float(spec.get("brightness", 0.74)) * np.array([0.97, 1.0, 1.04], np.float32)
    elif isinstance(g, (int, float)):
        arr = arr * float(g)
    return Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def cover(im, size):
    tw, th = size
    s = max(tw / im.width, th / im.height)
    r = im.resize((max(tw, round(im.width * s)), max(th, round(im.height * s))), Image.LANCZOS)
    x, y = (r.width - tw) // 2, (r.height - th) // 2
    return r.crop((x, y, x + tw, y + th))


@lru_cache(maxsize=8)
def vignette_mask(strength):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx - W / 2) / (W / 2)
    y = (yy - H / 2) / (H / 2)
    r = np.sqrt(x * x + y * y)
    a = np.clip((r - 0.55) / 0.85, 0, 1) ** 1.6 * strength
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L")


class ImageEl:
    """Full-frame photo with slow Ken Burns zoom/pan, grade and vignette."""
    type = "image"

    def __init__(self, spec, ctx):
        self.spec, self.ctx = spec, ctx
        self.parts = []
        im = grade(Image.open(ctx.path(spec["path"])).convert("RGB"), spec)
        A = W / H
        if spec.get("fit", "cover") == "contain":
            iw, ih = im.size
            vw, vh = (round(ih * A), ih) if iw / ih < A else (iw, round(iw / A))
            fill = spec.get("fill", "blur")
            if fill == "blur":
                small = cover(im, (max(64, vw // 8), max(36, vh // 8))).filter(ImageFilter.GaussianBlur(6))
                bg = ImageEnhance.Brightness(small.resize((vw, vh), Image.BILINEAR)).enhance(0.35)
            else:
                bg = Image.new("RGB", (vw, vh), rgb(fill))
            bg.paste(im, ((vw - iw) // 2, (vh - ih) // 2))
            im = bg
        cw, ch = im.size

        def fix(r):
            x, y, w, h = r[0] * cw, r[1] * ch, r[2] * cw, r[3] * ch
            cx, cy = x + w / 2, y + h / 2
            if w / h > A:
                h = w / A
            else:
                w = h * A
            if w > cw:
                w, h = cw, cw / A
            if h > ch:
                h, w = ch, ch * A
            return [clamp(cx, w / 2, cw - w / 2), clamp(cy, h / 2, ch - h / 2), w]

        def zoomed(z, focus):
            full = fix([0, 0, 1, 1])
            w = full[2] / z
            return fix([focus[0] - w / cw / 2, focus[1] - w / A / ch / 2, w / cw, w / A / ch])
        if "start" in spec or "end" in spec:
            r0 = fix(spec.get("start", [0, 0, 1, 1]))
            r1 = fix(spec["end"]) if "end" in spec else zoomed(fix([0, 0, 1, 1])[2] / r0[2] * 1.08,
                                                               [r0[0] / cw, r0[1] / ch])
        else:
            z0, z1 = spec.get("zoom", [1.0, 1.08])
            focus = spec.get("focus", [0.5, 0.5])
            r0, r1 = zoomed(z0, focus), zoomed(z1, focus)
        f = clamp(W / min(r0[2], r1[2]), 0.25, 4.0)
        if abs(f - 1) > 0.01:
            im = im.resize((round(cw * f), round(ch * f)), Image.LANCZOS)
            r0, r1 = [v * f for v in r0], [v * f for v in r1]
        self.src, self.r0, self.r1 = im, r0, r1
        self.a0 = ctx.time(spec.get("at"), 0.0)
        self.a1 = ctx.time(spec["until"]) if "until" in spec else INF
        self.end = min(self.a1, ctx.dur)
        self.fade_in = float(spec.get("dur", 0.8))
        self.fade_out = float(spec.get("fade_out", 0.5 if "until" in spec else 0))
        self.moving = r0 != r1
        v = float(spec.get("vignette", 0.55))
        self.vig = vignette_mask(round(v, 3)) if v > 0 else None
        self.grain = float(spec.get("grain", 8))

    def opacity(self, t):
        if t < self.a0 or t >= self.a1:
            return 0.0
        op = ease((t - self.a0) / self.fade_in) if self.fade_in > 0 else 1.0
        if self.fade_out and self.a1 < INF:
            op = min(op, clamp((self.a1 - t) / self.fade_out))
        return op

    def key(self, t):
        op = self.opacity(t)
        if op <= 0:
            return "off"
        if op < 1 or (self.moving and t < self.end):
            return None
        return (id(self),)

    def render(self, frame, t, ss):
        op = self.opacity(t)
        if op <= 0:
            return
        p = ease((t - self.a0) / max(self.end - self.a0, 1e-3))
        (cx0, cy0, w0), (cx1, cy1, w1) = self.r0, self.r1
        cx, cy = cx0 + (cx1 - cx0) * p, cy0 + (cy1 - cy0) * p
        w = w0 * (w1 / w0) ** p
        h = w * H / W
        # resize with a float box = sub-pixel crop + scale (2.5x faster than an affine transform)
        sw, sh = self.src.size
        box = (max(0.0, cx - w / 2), max(0.0, cy - h / 2), min(sw, cx + w / 2), min(sh, cy + h / 2))
        im = self.src.resize((W, H), Image.BILINEAR, box=box)
        if self.vig is not None:
            im.paste((0, 0, 0), (0, 0, W, H), self.vig)
        if op < 1:
            im = Image.blend(frame, im, op)
        frame.paste(im)


# ---------------------------------------------------------------- scenes
BUILDERS = {
    "image": ImageEl,
    "title": build_title,
    "chapter": lambda s, c: build_title(s, c, chapter=True),
    "text": build_text,
    "lower_third": build_lower_third,
    "callout": build_callout,
    "quote": lambda s, c: build_callout(s, c, "quote"),
    "number": lambda s, c: build_callout(s, c, "number"),
    "credit": build_credit,
    "map": build_map,
    "diagram": build_diagram,
    "timeline": build_timeline,
}


def build_scene(scene, ctx):
    els, credits = [], []
    for spec in scene["elements"]:
        t = spec.get("type")
        if t not in BUILDERS:
            raise ValueError(f"element type {t!r} unknown ({' '.join(BUILDERS)})")
        el = BUILDERS[t](spec, ctx)
        (credits if t == "credit" else els).append(el)
        if t == "image" and spec.get("credit"):
            cs = {"type": "credit", "text": spec["credit"], "corner": spec.get("credit_corner", "br")}
            for k in ("at", "until"):
                if k in spec:
                    cs[k] = spec[k]
            credits.append(build_credit(cs, ctx))
    return els + credits


@lru_cache(maxsize=8)
def background(kind):
    if kind in (None, "dark"):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.75)) ** 2)
        c0, c1 = np.array(rgb("bg2"), np.float32), np.array(rgb("bg"), np.float32) * 0.8
        m = np.clip(r, 0, 1)[..., None]
        dither = np.random.default_rng(7).uniform(-1.5, 1.5, (H, W, 1)).astype(np.float32)  # no banding
        return Image.fromarray(np.clip(c0 * (1 - m) + c1 * m + dither, 0, 255).astype(np.uint8), "RGB")
    return Image.new("RGB", (W, H), rgb(kind))


def draw_frame(els, bg, t, ss):
    frame = bg.copy()
    for e in els:
        e.render(frame, t, ss)
    return frame


def scene_filters(scene, els, dur):
    vf = []
    imgs = [e for e in els if isinstance(e, ImageEl)]
    g = scene.get("grain", max((e.grain for e in imgs), default=3))
    if g:
        vf.append(f"noise=c0s={g:g}:c0f=t+u")
    fi, fo = float(scene.get("fade_in", 0)), float(scene.get("fade_out", 0))
    if fi:
        vf.append(f"fade=t=in:st=0:d={fi:g}")
    if fo:
        vf.append(f"fade=t=out:st={max(0, dur - fo):.3f}:d={fo:g}")
    return ",".join(vf)


def render_scene(scene, ctx, ss, out: Path):
    els = build_scene(scene, ctx)
    bg = background(scene.get("bg"))
    n = max(1, round(ctx.dur * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part.mp4")
    vf = scene_filters(scene, els, n / FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-"] + (["-vf", vf] if vf else []) + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                                       "-pix_fmt", "yuv420p", "-threads", "4", str(tmp)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last_keys, last = None, None
    drawn = 0
    for f in range(n):
        t = f / FPS
        keys = [e.key(t) for e in els]
        if last is not None and None not in keys and keys == last_keys:
            ff.stdin.write(last)
            continue
        last = draw_frame(els, bg, t, ss).tobytes()
        drawn += 1
        ff.stdin.write(last)
        last_keys = keys
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit(f"ffmpeg failed on {out.name}")
    tmp.replace(out)
    return n, drawn


# ---------------------------------------------------------------- layout check
def check_scene(pid, scene, ctx):
    issues, warns = [], []
    try:
        els = build_scene(scene, ctx)
    except Exception as ex:          # noqa: BLE001 - report spec errors as issues
        return [f"{pid}: {ex}"], []
    texts, beats = [], [0.0]
    for ei, e in enumerate(els):
        if isinstance(e, ImageEl):
            beats.append(e.a0)
            if e.a0 >= ctx.dur:
                issues.append(f"{pid}: image appears after the scene ends")
            continue
        for spec_c in _hex_colours(e.spec):
            warns.append(f"{pid}: {e.type} uses off-palette colour {spec_c} (one accent only: amber)")
        if e.a0 >= ctx.dur:
            issues.append(f"{pid}: {e.type} appears after the scene ends ({e.a0:.1f}s >= {ctx.dur:.1f}s)")
            continue
        for pi, p in enumerate(e.parts):
            end = min(p.a1, e.a1, ctx.dur)
            if p.a0 >= ctx.dur - 0.05:
                issues.append(f"{pid}: part of {e.type} appears after the scene ends ({p.a0:.1f}s)")
                continue
            beats.append(p.a0)
            L = Layer((0, 0, W, H), 1)
            p.draw(L, max(p.a0, end - 1e-3), 1.0)
            bb = L.im.getbbox()
            if e.clip and bb:
                bb = intersect(bb, e.clip)
            if bb and not p.bleed and bb[3] > SAFE_BOTTOM + 1 and bb[1] < bb[3]:
                issues.append(f"{pid}: {e.type} reaches into the subtitle zone (bottom 140 px): bbox {bb}")
            for box, s in L.texts:
                if e.clip and not overlap(box, e.clip, 0):
                    continue
                if box[0] < EDGE or box[1] < EDGE or box[2] > W - EDGE:
                    issues.append(f"{pid}: {e.type} text {s!r} touches the frame edge {tuple(round(v) for v in box)}")
                if box[3] > SAFE_BOTTOM:
                    issues.append(f"{pid}: {e.type} text {s!r} is in the subtitle zone {tuple(round(v) for v in box)}")
                texts.append((box, p.a0, end, s, (ei, pi), e.spec.get("allow_overlap")))
    for (b1, s1, e1, t1, k1, ok1), (b2, s2, e2, t2, k2, ok2) in itertools.combinations(texts, 2):
        if k1 == k2 or s1 >= e2 or s2 >= e1 or ok1 or ok2:
            continue
        if overlap(b1, b2):
            issues.append(f"{pid}: text overlap {t1!r} x {t2!r}")
    beats = sorted(set(round(b, 2) for b in beats)) + [ctx.dur]
    gap = max(b - a for a, b in zip(beats, beats[1:]))
    if gap > MAX_BEAT_GAP:
        warns.append(f"{pid}: no new visual beat for {gap:.1f}s (style: every 5-8 s)")
    return issues, warns


def _hex_colours(spec):
    found = []
    allowed = {v.upper() for v in PALETTE.values()}

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", o) and o.upper() not in allowed:
            found.append(o)
    walk(spec)
    return found


# ---------------------------------------------------------------- main
def load_segments(a, ep, scenes):
    if a.standalone:
        segs = []
        for pid, sc in scenes.items():
            if pid.startswith("_"):
                continue
            if "duration" not in sc:
                sys.exit(f"--standalone: scene {pid} needs a \"duration\" (seconds)")
            d = float(sc["duration"])
            segs.append({"id": pid, "start": 0.0, "speech_start": 0.0, "speech": d, "duration": d})
        return segs, {}
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing - build it from the FINAL voice first (build_timing.py)")
    script = load_json(ep / "script.json")
    if script is None:
        sys.exit("script.json missing: run pipeline/prep_script.py first")
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}
    return timing["segments"], words


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", help="episode folder (path) or slug under episodes/")
    ap.add_argument("--check", action="store_true", help="layout check + sample frames only (fast)")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--ss", type=int, default=2, help="supersampling for shapes/text (1 = fast draft)")
    ap.add_argument("--scenes", help="scenes file (default EP/scenes.json)")
    ap.add_argument("--standalone", action="store_true",
                    help="no voice/timing: use each scene's \"duration\" (tests, previews)")
    ap.add_argument("--out", help="output folder (default EP/work/renders/scenes, or EP/work/renders/<scenes stem>)")
    ap.add_argument("--frames", help="sample-frame folder for --check (default EP/work/frames)")
    ap.add_argument("--preview", action="store_true", help="also join the rendered scenes into preview.mp4")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    spath = Path(a.scenes).resolve() if a.scenes else ep / "scenes.json"
    scenes = load_json(spath)
    if not scenes:
        sys.exit(f"{spath} missing")
    segs, words = load_segments(a, ep, scenes)

    issues, warns = [], []
    for seg in segs:
        if seg["id"] not in scenes:
            issues.append(f"{seg['id']}: no scene in {spath.name}")
            continue
        if a.only and seg["id"] not in a.only:
            continue
        i, w = check_scene(seg["id"], scenes[seg["id"]], Ctx(seg, words.get(seg["id"], 0), ep, seg["id"]))
        issues += i
        warns += w

    if a.check:
        frames = Path(a.frames).resolve() if a.frames else ep / "work" / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for seg in segs:
            if seg["id"] not in scenes or (a.only and seg["id"] not in a.only):
                continue
            ctx = Ctx(seg, words.get(seg["id"], 0), ep, seg["id"])
            try:
                els = build_scene(scenes[seg["id"]], ctx)
            except Exception:      # noqa: BLE001 - already reported as an issue
                continue
            bg = background(scenes[seg["id"]].get("bg"))
            for tag, t in (("mid", seg["duration"] / 2), ("end", seg["duration"] - 0.05)):
                im = draw_frame(els, bg, t, 1)
                im.save(frames / f"{seg['id']}-{tag}.png")
                if tag == "end":
                    thumbs.append(im.resize((480, 270)))
        if thumbs:
            cols = 4
            for page, start in enumerate(range(0, len(thumbs), 24)):
                chunk = thumbs[start:start + 24]
                rows = (len(chunk) + cols - 1) // cols
                sheet = Image.new("RGB", (cols * 480, rows * 270), "black")
                for i, th in enumerate(chunk):
                    sheet.paste(th, ((i % cols) * 480, (i // cols) * 270))
                sheet.save(frames / f"doc-contact-sheet-{page + 1}.png")
        save_json(frames / "doc-layout-issues.json", {"issues": issues, "warnings": warns})
        for w in warns:
            print("WARN ", w)
        for i in issues:
            print("ISSUE", i)
        print(f"{len(issues)} layout issues, {len(warns)} warnings; sample frames in {frames}")
        sys.exit(1 if issues else 0)

    for w in warns:
        print("WARN ", w)
    if issues:
        for i in issues:
            print("ISSUE", i)
        sys.exit("fix layout issues first (run with --check)")

    default_out = "scenes" if not a.standalone else spath.stem
    out_dir = Path(a.out).resolve() if a.out else ep / "work" / "renders" / default_out
    done, video_s, t_start = 0, 0.0, time.time()
    for seg in segs:
        pid = seg["id"]
        if a.only and pid not in a.only:
            continue
        out = out_dir / f"{pid}.mp4"
        if out.exists() and not a.force:
            continue
        t0 = time.time()
        n, drawn = render_scene(scenes[pid], Ctx(seg, words.get(pid, 0), ep, pid), a.ss, out)
        dt = time.time() - t0
        done += 1
        video_s += seg["duration"]
        print(f"rendered {pid} ({seg['duration']:.1f}s video, {drawn}/{n} frames drawn) in {dt:.1f}s", flush=True)
    if done:
        el = time.time() - t_start
        print(f"{done} scenes, {video_s:.1f}s of video in {el:.1f}s = {el / video_s:.2f} min render "
              f"per minute of video", flush=True)
    if a.preview:
        lst = out_dir / "preview-list.txt"
        lst.write_text("".join(f"file '{out_dir / (s['id'] + '.mp4')}'\n" for s in segs
                               if (out_dir / (s["id"] + ".mp4")).exists()))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        str(out_dir / "preview.mp4")], check=True)
        lst.unlink()
        print("preview:", out_dir / "preview.mp4")
    if not a.standalone and (ep / "state.json").exists():
        log_event(ep, f"doc_render: {done} scenes rendered")


if __name__ == "__main__":
    main()
