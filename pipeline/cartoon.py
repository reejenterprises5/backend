"""Cartoon / Shorts look (owner reference, 2026-12-18).

Flat colourful drawings with thick dark outlines (#222) over a full-bleed,
slightly darkened real photo, big outlined headlines, rounded panels, credit
pill and Like/Comment/Subscribe buttons. Works in either frame format, but is
designed for the vertical 1080x1920 Shorts format.

Importing this module registers the new element types in stickman.DRAW, so
render_scenes.py can mix them with the stickman elements. Coordinates are frame
pixels (stickman.W x stickman.H, read at draw time).

Most elements are drawn on their own small transparent layer (cached when the
element does not change over time) and composited with a simple animation:
    anim: pop (default) | scale | fade | slide_up | slide_down | slide_left | slide_right | none
          (credit: fade in 16:9, none in vertical Shorts - a fading pill blinks at every cut)
    out: true  -> play the entrance backwards just before `until` (0.35 s, or out: <seconds>)
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import stickman as sm
from common import REPO, STYLE
from stickman import color, ease, font

INK = "#222222"
PAL = {
    "ink": INK, "accent": STYLE["accent"], "orange": STYLE["accent"], "white": "#FFFFFF",
    "teal": "#2A9BA8", "red": "#D9412B", "darkred": "#A92E1E", "blue": "#3B7DD8", "navy": "#2B3550",
    "skin": "#F4C9A0", "water": "#5EC8F2", "ocean": "#2E78C7", "grey": "#5B6573", "light": "#E8EEF3",
    "yellow": "#FFD23F", "purple": "#8E6CDF", "green": "#4CB86B", "pink": "#F27BA4", "sand": "#F2D16B",
    "xred": "#E53935",
}
BOLD_FONTS = ["/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
              "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def col(c, default="ink") -> str:
    c = c or default
    return PAL.get(c, color(c))


def rgba(c, a=1.0):
    c = col(c)
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (int(round(255 * max(0.0, min(1.0, a)))),)


@lru_cache(maxsize=64)
def bold(size: int):
    for p in BOLD_FONTS:
        if Path(p).exists():
            return ImageFont.truetype(p, max(1, int(size)))
    return font(int(size))


def back(p: float) -> float:
    """ease-out with a small overshoot (pop)."""
    p = max(0.0, min(1.0, p))
    c1 = 1.70158
    return 1 + (c1 + 1) * (p - 1) ** 3 + c1 * (p - 1) ** 2


def text_size(txt, size, stroke=0):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    l, t, r, b = d.multiline_textbbox((0, 0), txt, font=bold(size), anchor="mm", align="center",
                                      spacing=int(size * 0.12), stroke_width=int(stroke))
    return r - l, b - t


# ---------------------------------------------------------------- pen
class Pen:
    """Draws on an RGBA layer whose top-left corner sits at frame point (ox, oy)."""

    def __init__(self, img, ox, oy, ss):
        self.img, self.ox, self.oy, self.ss = img, ox, oy, ss
        self.d = ImageDraw.Draw(img)

    def P(self, x, y):
        return ((x - self.ox) * self.ss, (y - self.oy) * self.ss)

    def w(self, v):
        return max(1, int(round(v * self.ss)))

    def box(self, x0, y0, x1, y1):
        a, b = self.P(x0, y0)
        c, d = self.P(x1, y1)
        return [min(a, c), min(b, d), max(a, c), max(b, d)]

    def poly(self, pts, fill, ow=0, outline=INK, alpha=1.0):
        self.d.polygon([self.P(*q) for q in pts], fill=rgba(fill, alpha) if fill else None,
                       outline=rgba(outline) if ow else None, width=self.w(ow) if ow else 1)

    def ellipse(self, cx, cy, rx, ry, fill, ow=0, outline=INK, alpha=1.0):
        self.d.ellipse(self.box(cx - rx, cy - ry, cx + rx, cy + ry), fill=rgba(fill, alpha) if fill else None,
                       outline=rgba(outline) if ow else None, width=self.w(ow) if ow else 1)

    def rrect(self, x0, y0, x1, y1, r, fill, ow=0, outline=INK, alpha=1.0):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=self.w(r), fill=rgba(fill, alpha) if fill else None,
                                 outline=rgba(outline) if ow else None, width=self.w(ow) if ow else 1)

    def line(self, pts, c=INK, width=6, alpha=1.0):
        q = [self.P(*p) for p in pts]
        w = self.w(width)
        self.d.line(q, fill=rgba(c, alpha), width=w, joint="curve")
        r = w / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(c, alpha))

    def oline(self, pts, c, width, ow=3):
        """Coloured stroke with a dark outline (cartoon limb)."""
        self.line(pts, INK, width + 2 * ow)
        self.line(pts, c, width)

    def arc(self, cx, cy, rx, ry, a0, a1, c=INK, width=4):
        self.d.arc(self.box(cx - rx, cy - ry, cx + rx, cy + ry), a0, a1, fill=rgba(c), width=self.w(width))

    def text(self, txt, x, y, size, fill="white", stroke=0, stroke_fill=INK, alpha=1.0, anchor="mm"):
        self.d.multiline_text(self.P(x, y), txt, font=bold(size * self.ss), fill=rgba(fill, alpha), anchor=anchor,
                              align="center", spacing=int(size * 0.12 * self.ss),
                              stroke_width=int(round(stroke * self.ss)), stroke_fill=rgba(stroke_fill, alpha))

    def overlay(self):
        """Blank pen over the same area: draw translucent parts there, then merge() them (ImageDraw alone replaces
        pixels, so a translucent fill would punch a hole into what is underneath)."""
        return Pen(Image.new("RGBA", self.img.size, (0, 0, 0, 0)), self.ox, self.oy, self.ss)

    def merge(self, other, alpha=1.0):
        im = other.img
        if alpha < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        self.img.alpha_composite(im)

    def paste(self, im, x, y):
        """Paste an RGBA image with its top-left at frame point (x, y)."""
        px, py = (int(round(v)) for v in self.P(x, y))
        sx0, sy0 = max(0, -px), max(0, -py)
        sx1, sy1 = min(im.width, self.img.width - px), min(im.height, self.img.height - py)
        if sx1 > sx0 and sy1 > sy0:
            self.img.alpha_composite(im.crop((sx0, sy0, sx1, sy1)), (px + sx0, py + sy0))


def sub_layer(w, h, ss):
    """Scratch layer for parts that get rotated: returns (img, pen) with frame-unit origin at the centre."""
    img = Image.new("RGBA", (max(1, int(w * ss)), max(1, int(h * ss))), (0, 0, 0, 0))
    return img, Pen(img, -w / 2, -h / 2, ss)


def paste_rotated(pen, img, cx, cy, deg):
    if deg:
        img = img.rotate(-deg, resample=Image.BICUBIC, expand=True)
    w, h = img.width / pen.ss, img.height / pen.ss
    pen.paste(img, cx - w / 2, cy - h / 2)


def rot(px, py, ox, oy, deg):
    a = math.radians(deg)
    dx, dy = px - ox, py - oy
    return ox + dx * math.cos(a) - dy * math.sin(a), oy + dx * math.sin(a) + dy * math.cos(a)


def ellipse_pts(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def keyed(v, ts, default=0.0):
    """A number, or keyframes [[seconds_after_speech_start, value], ...] interpolated linearly (held at the ends)."""
    if v is None:
        return default
    if not isinstance(v, list):
        return v
    if ts <= v[0][0]:
        return v[0][1]
    for (t0, v0), (t1, v1) in zip(v, v[1:]):
        if ts < t1:
            return v0 + (v1 - v0) * (ts - t0) / max(t1 - t0, 1e-6)
    return v[-1][1]


def is_keyed(v):
    return isinstance(v, list) and len(v) > 1 and len({k[1] for k in v}) > 1


# ---------------------------------------------------------------- photo background
@lru_cache(maxsize=6)
def _prepared(path, need_h, darken, desat, blur, bright):
    p = Path(path)
    if not p.is_absolute():
        p = REPO / p
    im = Image.open(p).convert("RGB")
    if im.height > need_h * 1.05:
        im = im.resize((round(im.width * need_h / im.height), need_h), Image.LANCZOS)
    if desat:
        im = ImageEnhance.Color(im).enhance(1 - desat)
    if darken or bright:
        im = ImageEnhance.Brightness(im).enhance(1 - darken + bright)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return im


PREP_STEP = 256   # px; prepared-photo heights are rounded up to this step so the cache key is stable


def photo_view(el, out_w, out_h, ss, zoom, focus, defaults, max_zoom=None):
    """Cover-fit crop of the (adjusted) photo for an out_w x out_h frame-pixel box.

    The photo is prepared (resized + darkened) once for the element's LARGEST zoom and cached;
    each frame only crops and resizes it. (Ep15 lesson: keying the cache on the per-frame zoom
    reloaded the full photo on every frame of a Ken Burns zoom - about 11-23 s per video second.)"""
    darken = el.get("darken", defaults[0])
    desat = el.get("desat", defaults[1])
    need_h = out_h * ss * max(1.0, zoom, max_zoom or 0) * 1.1
    need_h = int(math.ceil(need_h / PREP_STEP) * PREP_STEP)
    src = _prepared(str(el.get("photo") or el["path"]), need_h,
                    darken, desat, el.get("blur", 0) * ss, el.get("brighten", 0))
    aspect = out_w / out_h
    vw = min(src.width, src.height * aspect)
    vh = vw / aspect
    vw, vh = vw / zoom, vh / zoom
    cx = min(max(focus[0] * src.width, vw / 2), src.width - vw / 2)
    cy = min(max(focus[1] * src.height, vh / 2), src.height - vh / 2)
    return src.resize((max(1, int(round(out_w * ss))), max(1, int(round(out_h * ss)))), Image.BILINEAR,
                      box=(cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2))


def _lerp(a, b, u):
    return a + (b - a) * u


def draw_photo(cv, el, p, t):
    zoom = el.get("zoom", [1.0, 1.08])
    if isinstance(zoom, (int, float)):
        zoom = [zoom, zoom]
    pan = el.get("pan") or [el.get("focus", [0.5, 0.5])] * 2
    seg, total = getattr(cv, "seg", None), getattr(cv, "total", None)
    if el.get("continuous") and seg and total:
        u = (seg["start"] + t) / total
    elif seg:
        u = t / max(seg["duration"], 0.01)
    else:
        u = 0.5
    u = max(0.0, min(1.0, u))
    z = _lerp(zoom[0], zoom[1], u)
    f = (_lerp(pan[0][0], pan[1][0], u), _lerp(pan[0][1], pan[1][1], u))
    im = photo_view(el, sm.W, sm.H, cv.ss, z, f, (0.3, 0.25), max_zoom=max(zoom))
    a = ease(p) if el.get("anim") == "fade" else 1.0
    if a >= 1:
        cv.img.paste(im, (0, 0))
    elif a > 0:
        cv.img.paste(Image.blend(cv.img, im, a), (0, 0))


def photo_live(el):
    z = el.get("zoom", [1.0, 1.08])
    return (isinstance(z, list) and z[0] != z[1]) or bool(el.get("pan"))


# ---------------------------------------------------------------- elements: (bbox, draw)
def credit_geom(el):
    size = el.get("size", 26)
    tw, th = text_size(el.get("text", "Image: NASA"), size)
    pw, ph = tw + size * 1.0, size * 1.55
    x1 = el.get("x", sm.W - 22)
    y0 = el.get("y", 22)
    return (x1 - pw, y0, x1, y0 + ph)


def draw_credit(pen, el, p, t):
    x0, y0, x1, y1 = credit_geom(el)
    pen.rrect(x0, y0, x1, y1, (y1 - y0) * 0.3, "#FFFFFF", alpha=0.88)
    pen.text(el.get("text", "Image: NASA"), (x0 + x1) / 2, (y0 + y1) / 2, el.get("size", 26), "#333333")


def headline_geom(el):
    size = el.get("size", 96)
    max_w = el.get("max_w", sm.W - 120)
    while size > 30 and text_size(el["text"], size, size * 0.09)[0] > max_w:
        size -= 4
    tw, th = text_size(el["text"], size, size * 0.09)
    x, y = el.get("x", sm.W / 2), el.get("y", round(sm.H * 0.13))
    return size, (x - tw / 2, y - th / 2, x + tw / 2, y + th / 2)


def draw_headline(pen, el, p, t):
    size, (x0, y0, x1, y1) = headline_geom(el)
    st = max(4, size * 0.09)
    sh = el.get("shadow", True)
    if sh:
        pen.text(el["text"], (x0 + x1) / 2 + size * 0.04, (y0 + y1) / 2 + size * 0.06, size, "#000000", st, "#000000",
                 alpha=0.35)
    pen.text(el["text"], (x0 + x1) / 2, (y0 + y1) / 2, size, el.get("color", "white"), st, INK)


def tag_geom(el):
    size = el.get("size", 40)
    tw, th = text_size(el["text"], size)
    x, y = el["x"], el["y"]
    w, h = tw + size * 1.1, th + size * 0.7
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def tag_bbox(el):
    b = tag_geom(el)
    if el.get("to"):
        tx, ty = el["to"]
        b = (min(b[0], tx - 12), min(b[1], ty - 12), max(b[2], tx + 12), max(b[3], ty + 12))
    return b


def draw_tag(pen, el, p, t):
    x0, y0, x1, y1 = tag_geom(el)
    fill = col(el.get("fill"), "white")
    txt = col(el.get("color"), "white" if fill in (PAL["accent"], INK) else "ink")
    if el.get("to"):
        tx, ty = el["to"]
        sx = min(max(tx, x0 + 20), x1 - 20)
        sy = y1 if ty > y1 else (y0 if ty < y0 else (y0 + y1) / 2)
        pen.oline([(sx, sy), (tx, ty)], "white", 4, 3)
        pen.ellipse(tx, ty, 8, 8, "white", 3)
    pen.rrect(x0, y0, x1, y1, (y1 - y0) / 2, fill, 4)
    pen.text(el["text"], (x0 + x1) / 2, (y0 + y1) / 2, el.get("size", 40), txt)


def draw_panel(pen, el, p, t):
    x0, y0, x1, y1 = el["xy"]
    r = el.get("r", 32)
    bw = el.get("border", 8)
    if el.get("shadow", True):
        pen.rrect(x0 + 6, y0 + 12, x1 + 6, y1 + 12, r, "#000000", alpha=0.35)
    w, h = x1 - x0, y1 - y0
    mask = Image.new("L", (int(round(w * pen.ss)), int(round(h * pen.ss))), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, mask.width - 1, mask.height - 1], radius=int(r * pen.ss), fill=255)
    inner = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    if el.get("photo"):
        ph = photo_view(el, w, h, pen.ss, el.get("photo_zoom", 1.0), el.get("focus", [0.5, 0.5]), (0.1, 0.15))
        inner.paste(ph.convert("RGBA"), (0, 0))
    elif el.get("fill"):
        inner.paste(Image.new("RGBA", mask.size, rgba(el["fill"], el.get("fill_alpha", 1.0))), (0, 0))
    gh = el.get("ground", 0)
    if gh:
        ip = Pen(inner, x0, y0, pen.ss)
        ip.d.rectangle(ip.box(x0, y1 - gh, x1, y1), fill=rgba(el.get("ground_color", "grey")))
        ip.d.rectangle(ip.box(x0, y1 - gh, x1, y1 - gh + 14), fill=rgba(el.get("ground_line", "#F4F6F8")))
    inner.putalpha(Image.composite(inner.getchannel("A"), Image.new("L", mask.size, 0), mask))
    pen.paste(inner, x0, y0)
    pen.rrect(x0, y0, x1, y1, r, None, bw, el.get("border_color", "ink"))


def draw_ground(pen, el, p, t):
    x0, y0, x1, y1 = el["xy"]
    if el.get("style", "strip") == "hill":
        c = el.get("color", "#1F2B3E")
        pts = ellipse_pts((x0 + x1) / 2, y1, (x1 - x0) / 2, (y1 - y0), 180, 360, 60)
        pen.poly(pts + [(x1, y1 + 4), (x0, y1 + 4)], c, 6)
        pen.d.rectangle(pen.box(x0 + 3, y1 - 3, x1 - 3, y1 + 8), fill=rgba(c))
    else:
        pen.d.rectangle(pen.box(x0, y0, x1, y1), fill=rgba(el.get("color", "grey")))
        pen.d.rectangle(pen.box(x0, y0, x1, y0 + 14), fill=rgba(el.get("line", "#F4F6F8")))


# ---- kid (beanie character). Units: h/100, origin at the feet, y up = negative.
KID_POSES = {  # (upper, lower) angle per arm; 0 = down, + = towards viewer's right
    "stand": ((-12, -6), (12, 6)), "look_up": ((-12, -6), (12, 6)),
    "point": ((-12, -6), (95, 100)), "point_up": ((-12, -6), (155, 170)),
    "hold_up": ((-160, -175), (160, 175)), "wave": ((-12, -6), (140, 160)),
    "hold": ((-40, 0), (40, 0)),  # holding something in front at waist height, hands ~(x +-0.25h, y-0.36h)
    "shrug": ((-60, -140), (60, 140)), "cheer": ((-150, -165), (150, 165)),
}


def kid_bbox(el):
    h = el.get("h", 420)
    f = el.get("float")
    b = (12 if f is True else f) if f else 0
    return (el["x"] - 0.5 * h, el["y"] - 1.12 * h - b, el["x"] + 0.5 * h, el["y"] + 0.06 * h + b)


def kid_hand(el, side="right", t=0.0):
    """Frame position of a hand (useful for placing a held object)."""
    h, x, y = el.get("h", 420), el["x"], el["y"]
    u = h / 100
    fx = -1 if el.get("flip") else 1
    pose = KID_POSES.get(el.get("pose", "stand"), KID_POSES["stand"])
    (lu, ll), (ru, rl) = pose
    if el.get("pose") == "wave":
        rl = 160 + 28 * math.sin(t * 7)
    up, low, sx = ((ru, rl, 16) if side == "right" else (lu, ll, -16))
    ex, ey = sx + math.sin(math.radians(up)) * 14, -60 + math.cos(math.radians(up)) * 14
    hx, hy = ex + math.sin(math.radians(low)) * 13, ey + math.cos(math.radians(low)) * 13
    return (x + fx * (sx * u), y - 60 * u), (x + fx * ex * u, y + ey * u), (x + fx * hx * u, y + hy * u)


def kid_bob(el, t):
    """Vertical offset of a floating kid (`float`: amplitude in px, true = 12)."""
    f = el.get("float")
    if not f:
        return 0.0
    amp = 12 if f is True else f
    return amp * math.sin(t * 1.7 + el.get("phase", 0))


def draw_kid(pen, el, p, t):
    ts = getattr(pen, "ts", t)
    h, x, y = el.get("h", 420), el["x"], el["y"] + kid_bob(el, getattr(pen, "tg", t))
    if el.get("shiver"):   # cold: fast small side-to-side jitter (px amplitude, true = 3)
        amp = 3 if el["shiver"] is True else el["shiver"]
        tg = getattr(pen, "tg", t)
        x += amp * (math.sin(tg * 47) + 0.5 * math.sin(tg * 83))
    el = dict(el, x=x, y=y)
    u = h / 100
    suit = bool(el.get("suit"))
    puff = keyed(el.get("puff"), ts, 0.0)          # 0 = normal, 1 = puffed up (cheeks, hands, body)
    eyes = keyed(el.get("eyes"), ts, 1.0)          # 1 = open, 0 = closed (gentle sleepy arcs)
    fx = -1 if el.get("flip") else 1
    X = lambda v: x + fx * v * u
    Y = lambda v: y + v * u
    ow = el.get("outline", 2.2) * u
    suit_c = "#F4F6F8"
    jacket = col(el.get("jacket"), "blue") if not suit else suit_c
    hat, skin = col(el.get("hat"), "red"), col(el.get("skin"), "skin")
    legs, shoes = ("navy", "#333333") if not suit else (suit_c, "#8E99A6")
    if el.get("shadow", not el.get("float")):
        pen.ellipse(X(0), Y(1), 30 * u, 4.5 * u, "#000000", alpha=0.35)
    if suit:  # life-support backpack peeking out behind the body
        pen.rrect(min(X(-23), X(23)), Y(-68), max(X(-23), X(23)), Y(-30), 5 * u, "#C9D3DC", ow)
    for sx in (-1, 1):  # legs + shoes
        lw = 13 if suit else 12
        pen.rrect(min(X(sx * 2), X(sx * lw)), Y(-30), max(X(sx * 2), X(sx * lw)), Y(-3), 2 * u, legs, ow)
        pen.ellipse(X(sx * 8.5), Y(-2.5), 8.5 * u, 4.2 * u, shoes, ow * 0.8)
    bw = 18 + 3 * puff + (2 if suit else 0)
    pen.rrect(X(-bw) if fx > 0 else X(bw), Y(-64), X(bw) if fx > 0 else X(-bw), Y(-26), 8 * u, jacket, ow)
    if suit:  # chest control box
        pen.rrect(X(-8), Y(-56), X(8), Y(-44), 2 * u, "#C9D3DC", ow * 0.7)
        for i, c in enumerate(("teal", "red", "blue")):
            pen.ellipse(X(-4.5 + 4.5 * i), Y(-50), 1.5 * u, 1.5 * u, c)
    else:
        pen.line([(X(0), Y(-59)), (X(0), Y(-28))], INK, 1.3 * u)
    hr = 4.4 + 2.6 * puff + (1.2 if suit else 0)
    for side in ("left", "right"):
        sh, el_, hand = kid_hand(el, side, t)
        pen.oline([sh, el_, hand], jacket, (8.5 if suit else 7.5) * u + 2 * puff * u, ow)
        pen.ellipse(hand[0], hand[1], hr * u, hr * u, "#C9D3DC" if suit else skin, ow * 0.8)
    hd = 16 + 1.8 * puff
    pen.ellipse(X(0), Y(-80), hd * u, hd * u, skin, ow)  # head
    if suit:   # neck ring instead of the scarf
        pen.rrect(X(-16) if fx > 0 else X(16), Y(-67), X(16) if fx > 0 else X(-16), Y(-59), 4 * u, "#C9D3DC", ow)
    elif el.get("scarf", True):
        pen.rrect(X(-15) if fx > 0 else X(15), Y(-67), X(15) if fx > 0 else X(-15), Y(-59), 4 * u, "red", ow)  # scarf
    if el.get("hat") == "none":   # no beanie (summer): short brown hair
        hair = col(el.get("hair"), "#5A3A22")
        cap = ellipse_pts(X(0), Y(-83), 16.6 * u, 14 * u, 180, 360, 30)
        pen.poly(cap + [(X(10), Y(-85)), (X(3), Y(-88)), (X(-5), Y(-85)), (X(-12), Y(-86))], hair, ow)
    else:
        dome = ellipse_pts(X(0), Y(-88), 17 * u, 14 * u, 180, 360, 30)
        pen.poly(dome, hat, ow)
        pen.rrect(X(-18) if fx > 0 else X(18), Y(-92), X(18) if fx > 0 else X(-18), Y(-84), 4 * u, "darkred", ow)
        pen.ellipse(X(0), Y(-103), 5.5 * u, 5.5 * u, hat, ow * 0.9)
    # face
    look_up = el.get("pose") == "look_up" or el.get("look") == "up"
    ey = -79.5 if look_up else -77
    for sx in (-5.5, 5.5):
        if eyes >= 0.95:
            pen.ellipse(X(sx), Y(ey), 1.9 * u, 2.2 * u, INK)
        elif eyes > 0.12:   # drooping: shrinking eye under a heavy lid
            pen.ellipse(X(sx), Y(ey + 1.1 * (1 - eyes)), 1.9 * u, max(0.5, 2.2 * eyes) * u, INK)
            pen.line([(X(sx - 2.6), Y(ey - 2.2 * eyes + 1.1 * (1 - eyes))),
                      (X(sx + 2.6), Y(ey - 2.2 * eyes + 1.1 * (1 - eyes)))], INK, 1.1 * u)
        else:               # closed: soft sleepy arc
            pen.arc(X(sx), Y(ey - 0.6), 2.6 * u, 1.8 * u, 20, 160, INK, 1.2 * u)
        ck = 2.6 + 3.2 * puff
        blush = pen.overlay()
        blush.ellipse(X(sx * (1.6 + 0.25 * puff)), Y(-71.5), ck * u, (1.8 + 2.6 * puff) * u, "pink")
        pen.merge(blush, 0.55 + 0.25 * puff)
    if el.get("shades"):   # sunglasses over the eyes
        for sx in (-5.5, 5.5):
            pen.rrect(X(sx) - 4.6 * u, Y(ey - 3.2), X(sx) + 4.6 * u, Y(ey + 2.8), 2.2 * u, INK)
            pen.line([(X(sx) - 2.4 * u, Y(ey - 1.6)), (X(sx) - 0.6 * u, Y(ey - 1.6))], "white", 0.9 * u, alpha=0.8)
        pen.line([(X(-1.2), Y(ey - 1.5)), (X(1.2), Y(ey - 1.5))], INK, 1.4 * u)
    mood = el.get("mood", "wow" if look_up else "smile")
    if puff > 0.5 and mood != "smile":   # puffed cheeks: small round closed mouth
        mood = "puff"
    if mood == "smile":
        pen.arc(X(0), Y(-71.5), 5 * u, 3.5 * u, 20, 160, INK, 1.4 * u)
    elif mood == "wow":
        pen.ellipse(X(0), Y(-70.5), 2.4 * u, 2.9 * u, INK)
    elif mood == "worried":
        pen.line([(X(-4), Y(-70)), (X(-1.5), Y(-71.5)), (X(1.5), Y(-70)), (X(4), Y(-71.5))], INK, 1.3 * u)
    elif mood == "calm":
        pen.line([(X(-2.5), Y(-70.5)), (X(2.5), Y(-70.5))], INK, 1.3 * u)
    elif mood == "puff":
        pen.ellipse(X(0), Y(-70.5), 1.6 * u, 1.6 * u, INK)
    if suit:  # glass helmet over the head (beanie stays visible inside)
        glass = pen.overlay()
        glass.ellipse(X(0), Y(-84), 25 * u, 25 * u, "#BFE6FF")
        pen.merge(glass, 0.22)
        pen.ellipse(X(0), Y(-84), 25 * u, 25 * u, None, ow)
        pen.arc(X(0), Y(-84), 20 * u, 20 * u, 200, 250, "white", 2.6 * u)
        pen.ellipse(X(13), Y(-98), 2 * u, 2 * u, "white", alpha=0.9)


def dish_bbox(el):
    h = el.get("h", 260)
    return (el["x"] - 0.62 * h, el["y"] - 1.2 * h, el["x"] + 0.62 * h, el["y"] + 0.04 * h)


def dish_feed(el):
    """Frame position of the dish's feed (where a beam should start)."""
    h, x, y = el.get("h", 260), el["x"], el["y"]
    u = h / 100
    return rot(x, y - 88 * u, x, y - 50 * u, el.get("tilt", 0))


def draw_dish(pen, el, p, t):
    h, x, y = el.get("h", 260), el["x"], el["y"]
    u = h / 100
    ow = 2.2 * u
    tilt = el.get("tilt", 0)
    pv = (x, y - 50 * u)
    R = lambda px, py: rot(x + px * u, y + py * u, pv[0], pv[1], tilt)
    pen.poly([(x - 20 * u, y), (x + 20 * u, y), (x + 8 * u, y - 22 * u), (x - 8 * u, y - 22 * u)], "#9AA5B1", ow)
    pen.rrect(x - 4 * u, y - 52 * u, x + 4 * u, y - 20 * u, 2 * u, "#9AA5B1", ow)
    bowl = [R(px / u, py / u) for px, py in ellipse_pts(0, -58 * u, 44 * u, 20 * u, 0, 180, 40)]
    pen.poly(bowl, "light", ow)
    rim = [R(px / u, py / u) for px, py in ellipse_pts(0, -58 * u, 44 * u, 7 * u, 0, 360, 48)]
    pen.poly(rim, "#C9D3DC", ow)
    feed = R(0, -88)
    for sx in (-28, 28):
        pen.line([R(sx, -59), feed], INK, 2.4 * u)
    pen.line([R(0, -56), feed], INK, 2.4 * u)
    pen.ellipse(feed[0], feed[1], 4.5 * u, 4.5 * u, "accent" if el.get("glow") else "#9AA5B1", ow * 0.8)


def _beam_angles(el, t):
    a = el.get("angle", 0)
    if el.get("sweep"):
        a += el["sweep"] * math.sin(2 * math.pi * t / el.get("sweep_period", 4))
    return a


def beam_bbox(el):
    x, y, L = el["x"], el["y"], el.get("length", 900)
    a, sw, sp = el.get("angle", 0), el.get("sweep", 0), el.get("spread", 10) / 2 + 2
    xs, ys = [x], [y]
    for i in range(13):
        ang = math.radians(a - sw - sp + (2 * sw + 2 * sp) * i / 12)
        xs.append(x + math.sin(ang) * L)
        ys.append(y - math.cos(ang) * L)
    pad = 30
    return (max(min(xs) - pad, -50), max(min(ys) - pad, -50), min(max(xs) + pad, sm.W + 50),
            min(max(ys) + pad, sm.H + 50))


def draw_beam(pen, el, p, t):
    x, y = el["x"], el["y"]
    L = el.get("length", 900) * ease(p)
    if L < 2:
        return
    a = _beam_angles(el, t)
    sp = el.get("spread", 10) / 2
    c = el.get("color", "accent")
    tip = lambda da, ll=L: (x + math.sin(math.radians(a + da)) * ll, y - math.cos(math.radians(a + da)) * ll)
    pen.poly([(x, y), tip(-sp), tip(sp)], c, alpha=0.55)
    pen.poly([(x, y), tip(-sp * 0.5), tip(sp * 0.5)], c, alpha=0.9)
    pen.line([(x, y), tip(0)], "#FFD2A8", el.get("core", 7))
    if el.get("waves", True):  # radio-wave arcs travelling outwards (merged with max -> never darken)
        arcs = Image.new("RGBA", pen.img.size, (0, 0, 0, 0))
        ad = ImageDraw.Draw(arcs)
        for i in range(4):
            f = ((t * 0.5 + i / 4) % 1.0)
            rr = f * L
            if rr < 40:
                continue
            ad.arc(pen.box(x - rr, y - rr, x + rr, y + rr), -90 + a - sp * 0.95, -90 + a + sp * 0.95,
                   fill=rgba("#FFE6C7", 1 - f), width=pen.w(7))
        pen.img.paste(ImageChops.lighter(pen.img, arcs), (0, 0))


def hottub_bbox(el):
    w = el.get("w", 300)
    u = w / 100
    top = 62 + (40 if el.get("steam") else 12)
    return (el["x"] - 58 * u, el["y"] - top * u, el["x"] + 58 * u, el["y"] + 6 * u)


def draw_hottub(pen, el, p, t):
    w, x, y = el.get("w", 300), el["x"], el["y"]
    u = w / 100
    ow = 2.4 * u
    if el.get("shadow", True):
        pen.ellipse(x, y + 1 * u, 56 * u, 5 * u, "#000000", alpha=0.35)
    pen.poly([(x - 54 * u, y - 47 * u), (x + 54 * u, y - 47 * u), (x + 50 * u, y), (x - 50 * u, y)], "accent", ow)
    for sx in (-26, 0, 26):
        pen.line([(x + sx * u, y - 38 * u), (x + sx * u, y - 6 * u)], "#C85A0C", 2 * u)
    pen.ellipse(x, y - 48 * u, 56 * u, 12 * u, "#FFA35C", ow)
    pen.ellipse(x, y - 49 * u, 46 * u, 8 * u, col(el.get("water"), "water"), ow * 0.7)
    if el.get("bubbles", True):
        for i in range(5):
            f = (t * 0.8 + i * 0.37) % 1.0
            bx = x + (-30 + i * 15) * u
            pen.ellipse(bx, y - (50 + f * 10) * u, (1.6 + i % 2) * u, (1.6 + i % 2) * u, "white", alpha=1 - f)
    if el.get("steam"):
        for i, sx in enumerate((-20, 0, 20)):
            pts = [(x + (sx + 4 * math.sin(k * 0.9 + t * 2 + i)) * u, y - (60 + k * 4.5) * u) for k in range(8)]
            pen.line(pts, "white", 2.6 * u, alpha=0.7)


def ocean_bbox(el):
    x0, y0, x1, y1 = el["xy"]
    return (x0, y0 - el.get("amp", 14) - 10, x1, y1)


def draw_ocean(pen, el, p, t):
    x0, y0, x1, y1 = el["xy"]
    amp, wl = el.get("amp", 14), el.get("wavelength", 170)
    ph = 0 if el.get("calm") else t * 1.6
    xs = [x0 + (x1 - x0) * i / 80 for i in range(81)]
    top = [(xx, y0 + amp * math.sin(2 * math.pi * xx / wl + ph)) for xx in xs]
    c = col(el.get("color"), "ocean")
    pen.poly(top + [(x1, y1), (x0, y1)], c)
    deep = [(xx, yy + (y1 - y0) * 0.45) for xx, yy in top]
    pen.poly(deep + [(x1, y1), (x0, y1)], el.get("deep", "#245FA0"))
    pen.line(top, INK, el.get("outline", 7))
    pen.line([(xx, yy + 10) for xx, yy in top], "#9FD8F5", 4, alpha=0.8)


PLANET_COLORS = ["teal", "pink", "yellow", "purple", "green", "orange", "blue"]


def planet_bbox(el):
    r = el.get("r", 90)
    k = 1.95 if el.get("ring") else 1.05
    return (el["x"] - r * k, el["y"] - r * k, el["x"] + r * k, el["y"] + r * k)


def draw_planet(pen, el, p, t):
    r = el.get("r", 90)
    c = col(el.get("color"), "teal")
    ow = el.get("outline", max(4, r * 0.06))
    ring = el.get("ring", False)
    span = r * (4 if ring else 2.2)
    img, lp = sub_layer(span, span, pen.ss)
    rc = col(el.get("ring_color"), "sand")
    rx, ry, rw = r * 1.8, r * 0.42, max(6, r * 0.16)
    if ring:
        lp.arc(0, 0, rx, ry, 180, 360, INK, rw + 2 * ow)
        lp.arc(0, 0, rx, ry, 180, 360, rc, rw)
    disc, dp = sub_layer(2 * r, 2 * r, pen.ss)
    dp.ellipse(0, 0, r, r, c)
    if el.get("bands", True):
        dark = tuple(int(v * 0.8) for v in rgba(c)[:3])
        for by in (-0.35, 0.25):
            dp.d.rectangle(dp.box(-r, by * r, r, (by + 0.16) * r), fill=dark + (255,))
    m = Image.new("L", disc.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, disc.width - 1, disc.height - 1], fill=255)
    disc.putalpha(Image.composite(disc.getchannel("A"), Image.new("L", disc.size, 0), m))
    lp.paste(disc, -r, -r)
    lp.ellipse(0, 0, r, r, None, ow)
    lp.ellipse(-r * 0.35, -r * 0.4, r * 0.18, r * 0.12, "white", alpha=0.45)
    if ring:
        lp.arc(0, 0, rx, ry, 0, 180, INK, rw + 2 * ow)
        lp.arc(0, 0, rx, ry, 0, 180, rc, rw)
    paste_rotated(pen, img, el["x"], el["y"], el.get("tilt", -18) if ring else 0)


def qmark_bbox(el):
    s = el.get("size", 200)
    return (el["x"] - s * 0.55, el["y"] - s * 0.7, el["x"] + s * 0.55, el["y"] + s * 0.7)


def draw_qmark(pen, el, p, t):
    s = el.get("size", 200)
    img, lp = sub_layer(s * 1.1, s * 1.4, pen.ss)
    a = el.get("alpha", 1.0)
    lp.text("?", 0, 0, s, el.get("color", "accent"), max(4, s * 0.06), INK, alpha=a)
    deg = 7 * math.sin(t * 4) if el.get("wobble", True) else 0
    paste_rotated(pen, img, el["x"], el["y"], deg + el.get("tilt", 0))


def bubble_geom(el):
    size = el.get("size", 44)
    tw, th = text_size(el["text"], size)
    w, h = el.get("w", tw + size * 1.4), el.get("h", th + size * 1.1)
    return (el["x"] - w / 2, el["y"] - h / 2, el["x"] + w / 2, el["y"] + h / 2)


def bubble_bbox(el):
    b = bubble_geom(el)
    if el.get("tail"):
        tx, ty = el["tail"]
        b = (min(b[0], tx), min(b[1], ty), max(b[2], tx), max(b[3], ty))
    return (b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8)


def draw_bubble(pen, el, p, t):
    x0, y0, x1, y1 = bubble_geom(el)
    ow = 5
    r = min(40, (y1 - y0) / 2)
    tail = None
    if el.get("tail"):
        tx, ty = el["tail"]
        cx, cy = min(max(tx, x0 + r + 30), x1 - r - 30), (y0 + y1) / 2
        tail = [(cx - 34, cy), (cx + 34, cy), (tx, ty)]
    pen.rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, INK)
    if tail:
        pen.poly(tail, INK, ow * 2, INK)
    pen.rrect(x0, y0, x1, y1, r, el.get("fill", "white"))
    if tail:
        pen.poly(tail, el.get("fill", "white"))
    pen.text(el["text"], (x0 + x1) / 2, (y0 + y1) / 2, el.get("size", 44), el.get("color", "ink"))


def cross_bbox(el):
    w = el.get("width", el.get("size", 260) * 0.12)
    s = el.get("size", 260) / 2 + w / 2 + (13 if el.get("outline_color") else 6)
    return (el["x"] - s, el["y"] - s, el["x"] + s, el["y"] + s)


def draw_cross(pen, el, p, t):
    x, y, s = el["x"], el["y"], el.get("size", 260) / 2
    w = el.get("width", el.get("size", 260) * 0.12)
    c = col(el.get("color"), "xred")
    k1, k2 = ease(min(1, p * 2)), ease(max(0, p * 2 - 1))
    oc = el.get("outline_color")
    for k, (sx, ex) in ((k1, (x - s, 1)), (k2, (x + s, -1))):
        if k <= 0:
            continue
        pts = [(sx, y - s), (sx + ex * 2 * s * k, y - s + 2 * s * k)]
        if oc:   # e.g. a black cross with a white rim, readable on a dark photo
            pen.line(pts, oc, w + 16)
        pen.oline(pts, c, w, 5)


BUTTON_TEXT = {"like": "LIKE", "comment": "COMMENT", "subscribe": "SUBSCRIBE"}


def button_geom(el):
    w, h = el.get("w", 540), el.get("h", 118)
    return (el["x"] - w / 2, el["y"] - h / 2, el["x"] + w / 2, el["y"] + h / 2)


def _thumb(pen, cx, cy, s):
    pen.oline([(cx - 0.05 * s, cy - 0.02 * s), (cx + 0.04 * s, cy - 0.42 * s)], "white", 0.2 * s, 0.05 * s)
    pen.rrect(cx - 0.16 * s, cy - 0.12 * s, cx + 0.42 * s, cy + 0.46 * s, 0.1 * s, "white", 0.05 * s)
    for fy in (0.05, 0.2, 0.33):
        pen.line([(cx + 0.24 * s, cy + fy * s), (cx + 0.42 * s, cy + fy * s)], INK, 0.04 * s)
    pen.rrect(cx - 0.42 * s, cy - 0.08 * s, cx - 0.2 * s, cy + 0.48 * s, 0.05 * s, INK)


def _comment(pen, cx, cy, s):
    pen.poly([(cx - 0.25 * s, cy + 0.2 * s), (cx - 0.35 * s, cy + 0.48 * s), (cx + 0.02 * s, cy + 0.28 * s)], "white",
             0.05 * s)
    pen.ellipse(cx, cy, 0.46 * s, 0.36 * s, "white", 0.05 * s)
    pen.poly([(cx - 0.22 * s, cy + 0.22 * s), (cx - 0.28 * s, cy + 0.38 * s), (cx - 0.02 * s, cy + 0.26 * s)], "white")
    for dx in (-0.2, 0, 0.2):
        pen.ellipse(cx + dx * s, cy, 0.05 * s, 0.05 * s, INK)


def draw_button(pen, el, p, t):
    x0, y0, x1, y1 = button_geom(el)
    kind = el.get("kind", "like")
    h = y1 - y0
    sub = kind == "subscribe"
    pen.rrect(x0 + 4, y0 + 8, x1 + 4, y1 + 8, h / 2, "#000000", alpha=0.3)
    pen.rrect(x0, y0, x1, y1, h / 2, el.get("fill", "accent" if sub else "white"), 6)
    txt = el.get("text", BUTTON_TEXT.get(kind, kind.upper()))
    size = el.get("size", round(h * 0.4))
    tw, _ = text_size(txt, size)
    icon = 0 if sub else h * 0.62
    gap = 0 if sub else h * 0.2
    sx = (x0 + x1) / 2 - (tw + icon + gap) / 2
    cy = (y0 + y1) / 2
    if kind == "like":
        _thumb(pen, sx + icon / 2, cy - h * 0.04, icon)
    elif kind == "comment":
        _comment(pen, sx + icon / 2, cy, icon)
    pen.text(txt, sx + icon + gap + tw / 2, cy, size, "white" if sub else "ink", 2 if sub else 0, INK)


# ---- Ep14 survival-in-space props: stopwatch, air puffs, tongue close-up, airlock door, badge icons,
# heat shimmer, vacuum chamber. Keyframed values ([[s, v], ...]) use seconds after the line's speech start.
def _mix(c0, c1, u):
    a, b = rgba(c0), rgba(c1)
    u = max(0.0, min(1.0, u))
    return "#%02X%02X%02X" % tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


def _clock_text(v):
    v = max(0, int(v))
    return f"{v // 60}:{v % 60:02d}"


def stopwatch_geom(el):
    r = el.get("r", 90)
    size = el.get("size", round(r * 0.5))
    tw, _ = text_size(el.get("text") or "0:00", size)
    pw = max(1.5 * r, tw + size * 1.0)
    return r, size, pw


def stopwatch_bbox(el):
    r, size, pw = stopwatch_geom(el)
    x, y = el["x"], el["y"]
    return (x - max(1.06 * r, pw / 2) - 4, y - 1.34 * r, x + max(1.06 * r, pw / 2) + 4,
            y + 1.0 * r + size * 1.45 + 10)


def draw_stopwatch(pen, el, p, t):
    """Orange stopwatch (the thing we follow). count: keyed seconds shown (mm:ss) - or text: "8 HRS".
    hot: speech-time when it turns red-orange (blends over 0.5 s). hand: fixed hand angle (deg)."""
    ts = getattr(pen, "ts", t)
    x, y = el["x"], el["y"]
    r, size, pw = stopwatch_geom(el)
    v = keyed(el.get("count"), ts, 0)
    hot = el.get("hot")   # time it turns red-orange (blends 0.5 s), or keyed [[s, 0..1], ...] (0 orange, 1 red)
    u = 0.0 if hot is None else (keyed(hot, ts) if isinstance(hot, list) else (ts - hot) / 0.5)
    body = _mix(col(el.get("color"), "accent"), col(el.get("hot_color"), "#E5391C"), u)
    ow = max(4, r * 0.07)
    pen.rrect(x - 0.17 * r, y - 1.3 * r, x + 0.17 * r, y - 1.08 * r, 0.06 * r, body, ow)   # top button
    pen.rrect(x - 0.07 * r, y - 1.1 * r, x + 0.07 * r, y - 0.95 * r, 0.02 * r, "#9AA5B1", ow * 0.8)
    bx, by = x + 0.78 * r, y - 0.78 * r                                                      # side button
    pen.poly([rot(bx + dx, by + dy, bx, by, 45) for dx, dy in ((-0.1 * r, -0.12 * r), (0.1 * r, -0.12 * r),
                                                                (0.1 * r, 0.1 * r), (-0.1 * r, 0.1 * r))], body, ow * 0.8)
    pen.ellipse(x + 0.05 * r, y + 0.08 * r, r, r, "#000000", alpha=0.3)
    pen.ellipse(x, y, r, r, body, ow)
    pen.ellipse(x, y, 0.76 * r, 0.76 * r, "white", ow * 0.7)
    for i in range(12):
        a = math.radians(i * 30)
        r0 = 0.6 if i % 3 == 0 else 0.66
        pen.line([(x + math.sin(a) * r0 * r, y - math.cos(a) * r0 * r),
                  (x + math.sin(a) * 0.7 * r, y - math.cos(a) * 0.7 * r)], INK, max(2, r * (0.05 if i % 3 == 0 else 0.03)))
    ang = math.radians(el["hand"] if "hand" in el else v / 60 * 360)
    pen.line([(x, y), (x + math.sin(ang) * 0.56 * r, y - math.cos(ang) * 0.56 * r)], body, max(3, r * 0.07))
    pen.ellipse(x, y, 0.08 * r, 0.08 * r, INK)
    txt = el.get("text") or _clock_text(v)
    ph = size * 1.35
    py0 = y + 0.98 * r
    pen.rrect(x - pw / 2, py0, x + pw / 2, py0 + ph, ph / 2, INK, 0)
    pen.rrect(x - pw / 2 + 4, py0 + 4, x + pw / 2 - 4, py0 + ph - 4, ph / 2 - 4, "white", 0)
    pen.text(txt, x, py0 + ph / 2, size, "ink")


def stopwatch_live(el):
    hot = el.get("hot")
    return is_keyed(el.get("count")) or is_keyed(hot) or (hot is not None and not isinstance(hot, list))


def puffs_bbox(el):
    x, y, L, s = el["x"], el["y"], el.get("length", 320), el.get("size", 30)
    a = math.radians(el.get("angle", 0))
    ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
    pad = s * 2.2 + el.get("spread", 50)
    return (min(x, ex) - pad, min(y, ey) - pad, max(x, ex) + pad, max(y, ey) + pad)


def draw_puffs(pen, el, p, t):
    """Little white air clouds streaming out from (x, y) along `angle` (0 = right, 90 = down)."""
    x, y, L, s = el["x"], el["y"], el.get("length", 320), el.get("size", 30)
    a = math.radians(el.get("angle", 0))
    n, per, spread = el.get("n", 5), el.get("period", 1.4), el.get("spread", 50)
    c = el.get("color", "white")
    for i in range(n):
        f = ((t / per) + i / n) % 1.0
        d = f * L
        wob = math.sin(f * 7 + i * 2.1) * spread * f
        cx = x + math.cos(a) * d - math.sin(a) * wob
        cy = y + math.sin(a) * d + math.cos(a) * wob
        k = (0.45 + 0.9 * f) * s
        al = min(1.0, f * 6) * (1 - f) ** 0.7
        if al < 0.02:
            continue
        cloud = pen.overlay()
        for dx, dy, rr in ((-0.6, 0.15, 0.7), (0.6, 0.15, 0.7), (0, -0.25, 0.9)):
            cloud.ellipse(cx + dx * k, cy + dy * k, rr * k + 4, rr * k + 4, INK)
        for dx, dy, rr in ((-0.6, 0.15, 0.7), (0.6, 0.15, 0.7), (0, -0.25, 0.9)):
            cloud.ellipse(cx + dx * k, cy + dy * k, rr * k, rr * k, c)
        pen.merge(cloud, al)


def tongue_bbox(el):
    r = el.get("r", 190)
    return (el["x"] - r - 10, el["y"] - r - 10, el["x"] + r + 16, el["y"] + r + 18)


def draw_tongue(pen, el, p, t):
    """Friendly close-up: round window with an open cartoon mouth, pink tongue and tiny rising bubbles."""
    x, y, r = el["x"], el["y"], el.get("r", 190)
    ow = max(5, r * 0.045)
    pen.ellipse(x + 6, y + 12, r, r, "#000000", alpha=0.35)
    pen.ellipse(x, y, r, r, "#FBE3CF", ow)                         # skin-coloured close-up disc
    mw, mh = 0.68 * r, 0.42 * r
    pen.ellipse(x, y + 0.05 * r, mw, mh, "#7A2730", ow)            # open mouth
    pen.poly([(x - 0.5 * r, y - 0.28 * r), (x + 0.5 * r, y - 0.28 * r), (x + 0.44 * r, y - 0.17 * r),
              (x - 0.44 * r, y - 0.17 * r)], "white", ow * 0.6)    # top teeth
    tongue = ellipse_pts(x, y + 0.2 * r, 0.5 * r, 0.3 * r, 180, 360, 30) + [(x + 0.5 * r, y + 0.36 * r),
                                                                         (x - 0.5 * r, y + 0.36 * r)]
    pen.poly(tongue, "#F27B8C", ow * 0.7)
    pen.line([(x, y + 0.02 * r), (x, y + 0.25 * r)], "#D85C70", max(3, r * 0.025))
    for i in range(7):   # tiny bubbles fizzing on the tongue: grow, then pop and start again
        f = (t * 0.7 + i * 0.37) % 1.0
        if f > 0.85:
            continue
        bx = x + (-0.33 + 0.11 * i) * r
        by = y + (0.1 + 0.07 * ((i * 5) % 3) - 0.05 * f) * r
        br = (0.04 + 0.025 * ((i * 7) % 3)) * r * (0.55 + 0.6 * f)
        pen.ellipse(bx, by, br, br, "white", max(2, ow * 0.35), "#6FB7DA")
    pen.ellipse(x, y, r, r, None, ow * 1.6)


def airlock_bbox(el):
    x0, y0, x1, y1 = el["xy"]
    return (x0 - 30, y0 - 30, x1 + 30, y1 + 30)


def draw_airlock(pen, el, p, t):
    """Airlock hatch: two heavy doors slide in from the sides and slam shut over `dur` (p)."""
    x0, y0, x1, y1 = el["xy"]
    fw = 26
    pen.rrect(x0 - fw, y0 - fw, x1 + fw, y1 + fw, 36, "#6B7684", 7)          # frame
    pen.rrect(x0, y0, x1, y1, 24, "#1C2330", 5)                               # dark opening
    k = 0.0 if el.get("open") else min(1.0, p) ** 2      # accelerating = slam; open: true = frame only
    half = (x1 - x0) / 2
    cx = (x0 + x1) / 2
    for side in (-1, 1):
        edge = cx + side * half * (1 - k)
        a, b = (x0, edge) if side < 0 else (edge, x1)
        if abs(b - a) < 2:
            continue
        pen.rrect(a, y0, b, y1, 18, "#C9D3DC", 6)
        for yy in (y0 + 0.2 * (y1 - y0), y0 + 0.8 * (y1 - y0)):
            pen.line([(a + 16, yy), (b - 16, yy)], "#9AA5B1", 6)
        for i in range(3):   # yellow / black hazard band at the closing edge
            yy = y0 + (y1 - y0) * (0.35 + 0.1 * i)
            ex = edge + side * 18
            pen.poly([(ex - 14, yy), (ex + 14, yy), (ex + 14, yy + (y1 - y0) * 0.05), (ex - 14, yy + (y1 - y0) * 0.05)],
                     "yellow", 3)
    if k >= 1:
        pen.line([(cx, y0 + 8), (cx, y1 - 8)], INK, 6)
        wy = (y0 + y1) / 2
        pen.ellipse(cx, wy, 46, 46, "#9AA5B1", 6)                               # hand wheel
        for a in (0, 60, 120):
            pen.line([rot(cx - 40, wy, cx, wy, a), rot(cx + 40, wy, cx, wy, a)], INK, 6)
        pen.ellipse(cx, wy, 12, 12, INK)


ICON_KINDS = ("tank", "filter", "snow")


def icon_bbox(el):
    s = el.get("size", 120)
    return (el["x"] - s / 2 - 6, el["y"] - s / 2 - 6, el["x"] + s / 2 + 10, el["y"] + s / 2 + 14)


def draw_icon(pen, el, p, t):
    """Round white badge with a small icon: tank (oxygen), filter (clean air), snow (cooling)."""
    x, y, s = el["x"], el["y"], el.get("size", 120)
    r = s / 2
    ow = max(4, s * 0.05)
    pen.ellipse(x + 4, y + 8, r, r, "#000000", alpha=0.3)
    pen.ellipse(x, y, r, r, el.get("fill", "white"), ow)
    k = el.get("kind", "tank")
    if k == "tank":
        pen.rrect(x - 0.26 * r, y - 0.48 * r, x + 0.26 * r, y + 0.6 * r, 0.22 * r, "teal", ow * 0.8)
        pen.rrect(x - 0.1 * r, y - 0.68 * r, x + 0.1 * r, y - 0.46 * r, 0.04 * r, "#9AA5B1", ow * 0.7)
        pen.text("O2", x, y + 0.08 * r, round(0.3 * r), "white")
    elif k == "filter":
        pen.rrect(x - 0.5 * r, y - 0.5 * r, x + 0.5 * r, y + 0.5 * r, 0.1 * r, "#C9D3DC", ow * 0.8)
        for i in range(-2, 3):
            pen.line([(x + i * 0.18 * r, y - 0.42 * r), (x + i * 0.18 * r, y + 0.42 * r)], "#6B7684", max(2, 0.05 * r))
        for i in range(-2, 3):
            pen.line([(x - 0.42 * r, y + i * 0.18 * r), (x + 0.42 * r, y + i * 0.18 * r)], "#6B7684", max(2, 0.05 * r))
        pen.ellipse(x + 0.42 * r, y - 0.42 * r, 0.2 * r, 0.2 * r, "green", ow * 0.6)
        pen.line([(x + 0.34 * r, y - 0.42 * r), (x + 0.41 * r, y - 0.34 * r), (x + 0.52 * r, y - 0.52 * r)], "white",
                 max(2, 0.06 * r))
    elif k == "snow":
        c = "blue"
        for a in range(0, 180, 60):
            q0, q1 = rot(x, y - 0.62 * r, x, y, a), rot(x, y + 0.62 * r, x, y, a)
            pen.oline([q0, q1], c, max(3, 0.1 * r), max(2, 0.03 * r))
        for a in range(0, 360, 60):
            for side in (-1, 1):
                b0 = rot(x, y - 0.38 * r, x, y, a)
                b1 = rot(x + side * 0.18 * r, y - 0.55 * r, x, y, a)
                pen.line([b0, b1], c, max(3, 0.08 * r))
        pen.ellipse(x, y, 0.1 * r, 0.1 * r, "white", max(2, 0.03 * r))


def heat_bbox(el):
    w, h = el.get("w", 420), el.get("h", 520)
    return (el["x"] - w / 2 - 20, el["y"] - h / 2 - 40, el["x"] + w / 2 + 20, el["y"] + h / 2 + 20)


def draw_heat(pen, el, p, t):
    """Orange heat shimmer: wavy lines rising on both sides of (x, y) in a w x h area."""
    x, y, w, h = el["x"], el["y"], el.get("w", 420), el.get("h", 520)
    c = col(el.get("color"), "accent")
    for i, fx in enumerate((-0.48, -0.36, 0.36, 0.48)):
        f = (t * 0.6 + i * 0.27) % 1.0
        y0 = y + h / 2 - f * h * 0.35
        pts = [(x + fx * w + 14 * math.sin(k * 0.9 + t * 5 + i), y0 - k * h * 0.065) for k in range(10)]
        al = 0.95 * min(1.0, (1 - f) * 2, f * 6)
        if al < 0.02:
            continue
        wave = pen.overlay()
        wave.line(pts, INK, 17)
        wave.line(pts, c, 10)
        pen.merge(wave, al)


def chamber_bbox(el):
    w, h = el.get("w", 560), el.get("h", 600)
    return (el["x"] - w / 2 - 10, el["y"] - h - 60, el["x"] + w / 2 + 10, el["y"] + 14)


def chamber_window(el):
    """Centre and radius of the chamber's round door window (place a small figure there)."""
    w, h = el.get("w", 560), el.get("h", 600)
    return el["x"], el["y"] - h * 0.5, min(w, h) * 0.3


def draw_chamber(pen, el, p, t):
    """Cartoon vacuum chamber: steel tank with a big round door and window, gauge and pipe."""
    x, y, w, h = el["x"], el["y"], el.get("w", 560), el.get("h", 600)
    ow = 7
    pen.ellipse(x, y + 4, w * 0.5, 14, "#000000", alpha=0.35)
    pen.rrect(x - 0.16 * w, y - h - 56, x - 0.06 * w, y - h + 10, 8, "#6B7684", ow)    # pipe
    pen.rrect(x - w / 2, y - h, x + w / 2, y, 70, "#9AA5B1", ow)
    for yy in (y - h + 40, y - 40):
        for i in range(7):
            pen.ellipse(x - w / 2 + 50 + i * (w - 100) / 6, yy, 7, 7, "#6B7684")
    cx, cy, r = chamber_window(el)
    pen.ellipse(cx, cy, r * 1.32, r * 1.32, "#C9D3DC", ow)                              # door
    pen.ellipse(cx, cy, r, r, el.get("glass", "#1C2A40"), ow)                           # window
    pen.arc(cx, cy, r * 0.82, r * 0.82, 200, 250, "white", 7)
    gx, gy = x + 0.36 * w, y - h + 0.16 * h                                             # gauge
    pen.ellipse(gx, gy, 34, 34, "white", 5)
    pen.line([(gx, gy), (gx - 20, gy + 12)], "red", 5)


# ---- Ep15: orange arrow ("which way is down"). The stickman `arrow` (from/to) still works: elements with
# `from` are handed to stickman.draw_arrow.
ARROW_PIVOTS = ("tail", "center", "tip")


def _arrow_dims(el, ts):
    """(length, scale, shaft width, head width, head length) at ts seconds after speech start."""
    L = max(1.0, keyed(el.get("length", 240), ts, 240))
    s = max(0.01, keyed(el.get("scale", 1.0), ts, 1.0))
    sw = el.get("width", 44)
    hw, hl = sw * 2.5, min(L * 0.55, sw * 2.1)
    return L, s, sw, hw, hl


def arrow_angle(el, ts):
    """Pointing direction in degrees: 0 = down, clockwise on screen (90 = left, 180 = up, -90 = right)."""
    return keyed(el.get("angle", 0), ts, 0.0) + el.get("spin", 0) * ts


def _arrow_reach(el, ts):
    """Distance from the pivot to the far end (tail/tip) and the half-width, in frame px."""
    L, s, sw, hw, hl = _arrow_dims(el, ts)
    piv = el.get("pivot", "tail")
    far = L if piv in ("tail", "tip") else L / 2
    m = el.get("outline", 7) + 4
    return far * s + m, hw / 2 * s + m


def arrow_bbox(el):
    if "from" in el:   # stickman arrow: not size-checked (as before)
        return None
    x, y = el["x"], el["y"]
    keys = [k[0] for v in (el.get("angle"), el.get("scale"), el.get("length")) if isinstance(v, list) for k in v] or [0.0]
    ts_all = sorted(set(keys))
    far = max(_arrow_reach(el, ts)[0] for ts in ts_all)
    half = max(_arrow_reach(el, ts)[1] for ts in ts_all)
    if el.get("spin"):
        r = far
        return (x - r, y - r, x + r, y + r)
    angs = [arrow_angle(el, ts) for ts in ts_all]
    a0, a1 = min(angs), max(angs)
    samples = [a0 + (a1 - a0) * i / 24 for i in range(25)] if a1 > a0 else [a0]
    piv = el.get("pivot", "tail")
    xs, ys = [], []
    for a in samples:
        # local frame: arrow along +y from the pivot (tail) / centred / ending at the pivot (tip)
        m = el.get("outline", 7) + 4
        y0, y1 = {"tail": (-m, far), "center": (-far, far), "tip": (-far, m)}[piv]
        for lx, ly in ((-half, y0), (half, y0), (-half, y1), (half, y1)):
            px, py = rot(lx, ly, 0, 0, a)
            xs.append(x + px); ys.append(y + py)
    return (min(xs), min(ys), max(xs), max(ys))


def draw_arrow(pen, el, p, t):
    """Thick orange arrow with a dark outline. (x, y) = pivot (`pivot`: tail (default) | center | tip);
    angle 0 = pointing down, clockwise (90 = left, 180 = up, -90 = right); angle/scale/length may be keyframes
    [[s, v], ...]; spin = extra degrees per second (seconds after the line's speech start)."""
    ts = getattr(pen, "ts", t)
    L, s, sw, hw, hl = _arrow_dims(el, ts)
    ow = el.get("outline", 7)
    piv = el.get("pivot", "tail")
    off = {"tail": 0.0, "center": -L / 2, "tip": -L}[piv]      # where the tail sits relative to the pivot
    size = 2 * (max(abs(off), abs(off + L)) + hw / 2 + 2 * ow + 8)
    img, lp = sub_layer(size, size, pen.ss)
    y0, yb, y1 = off, off + L - hl, off + L
    shape = [(-sw / 2, y0), (sw / 2, y0), (sw / 2, yb), (hw / 2, yb), (0, y1), (-hw / 2, yb), (-sw / 2, yb)]
    # dark outline: the shape filled + stroked with round joins (cheap; no per-frame image filters)
    q = [lp.P(*v) for v in shape]
    oc = rgba(el.get("outline_color", "ink"))
    lp.d.polygon(q, fill=oc)
    lp.d.line(q + [q[0]], fill=oc, width=lp.w(2 * ow), joint="curve")
    r = ow * lp.ss
    for vx, vy in q:
        lp.d.ellipse([vx - r, vy - r, vx + r, vy + r], fill=oc)
    lp.poly(shape, el.get("color", "accent"))
    if L - hl > sw * 0.6:   # lighter stripe on the shaft
        lp.poly([(-sw / 2 + sw * 0.16, y0 + sw * 0.22), (-sw / 2 + sw * 0.34, y0 + sw * 0.22),
                 (-sw / 2 + sw * 0.34, yb - sw * 0.12), (-sw / 2 + sw * 0.16, yb - sw * 0.12)],
                _mix(el.get("color", "accent"), "white", 0.38))
    if abs(s - 1) > 1e-3:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    paste_rotated(pen, img, el["x"], el["y"], arrow_angle(el, ts))


def arrow_live(el):
    return bool(el.get("spin")) or any(is_keyed(el.get(k)) for k in ("angle", "scale", "length"))



# ---- Ep16 seasons props: parallel sunbeam with its lit patch, orbit ellipse, torch-on-paper, falling snow.
def _sunbeam_geom(el, ts):
    """(angle deg, footprint width, intensity 0..1) at ts. Footprint = width / cos(angle): a slanted beam
    spreads the same light over more ground, so the patch gets longer and paler (the episode's key idea)."""
    a = keyed(el.get("angle", 12), ts, 12)
    c = max(0.12, math.cos(math.radians(a)))
    return a, el.get("width", 220) / c, el.get("intensity", 1.0) * c


def sunbeam_bbox(el):
    """Checked box = the lit patch on the ground only (the beam itself is translucent light that runs off-frame
    towards the Sun, like the radio `beam`). Widest patch over the angle keyframes."""
    angs = [k[1] for k in el["angle"]] if isinstance(el.get("angle"), list) else [el.get("angle", 12)]
    fw = max(el.get("width", 220) / max(0.12, math.cos(math.radians(a))) for a in angs)
    x, y, d = el["x"], el["y"], el.get("depth", 44)
    return (x - fw / 2 - 6, y - d / 2 - 6, x + fw / 2 + 6, y + d / 2 + 6)


def sunbeam_draw_bbox(el):
    """Drawing layer: the beam over all its angles, clipped to the frame."""
    angs = [k[1] for k in el["angle"]] if isinstance(el.get("angle"), list) else [el.get("angle", 12)]
    x, y, L = el["x"], el["y"], el.get("length", 1700)
    xs, ys = [], []
    for a in angs:
        fw = el.get("width", 220) / max(0.12, math.cos(math.radians(a)))
        dx, dy = math.sin(math.radians(a)), -math.cos(math.radians(a))
        for px in (x - fw / 2, x + fw / 2):
            xs += [px, px + dx * L]
            ys += [y, y + dy * L]
    b = sunbeam_bbox(el)
    return (max(0, min(xs + [b[0]])), max(0, min(ys + [b[1]])), min(sm.W, max(xs + [b[2]])), min(sm.H, max(ys + [b[3]])))


def draw_sunbeam(pen, el, p, t):
    """Parallel orange sunbeam coming down onto a patch of ground. x, y = patch centre on the ground line;
    angle = degrees from straight down (+ = light comes from the upper right; keyframes allowed); width = beam
    cross-section; length; intensity; patch (0..1 or keyframes) = how strongly the lit patch shows; pulse
    (speech time at which the patch flashes brighter once)."""
    ts = getattr(pen, "ts", t)
    a, fw, inten = _sunbeam_geom(el, ts)
    x, y = el["x"], el["y"]
    L = el.get("length", 1700)
    dx, dy = math.sin(math.radians(a)), -math.cos(math.radians(a))
    k = ease(p)
    top = lambda px: (px + dx * L, y + dy * L)
    reach = lambda px: (px + dx * L * (1 - k), y + dy * L * (1 - k))   # grows from the Sun down to the ground
    c = el.get("color", "accent")
    l0, r0 = x - fw / 2, x + fw / 2
    band = pen.overlay()
    band.poly([top(l0), top(r0), reach(r0), reach(l0)], c)
    pen.merge(band, 0.35 + 0.45 * inten)
    core = pen.overlay()
    q0, q1 = x - fw * 0.22, x + fw * 0.22
    core.poly([top(q0), top(q1), reach(q1), reach(q0)], "#FFB273")
    pen.merge(core, 0.25 + 0.45 * inten)
    if k < 0.97:
        return
    pa = keyed(el.get("patch", 1.0), ts, 1.0)
    pt = el.get("pulse")
    if pt is not None:
        pa *= 1 + 0.6 * max(0.0, 1 - abs(ts - pt - 0.25) / 0.35)
    if pa <= 0:
        return
    d = el.get("depth", 44)
    lit = pen.overlay()
    lit.rrect(l0, y - d / 2, r0, y + d / 2, 10, c)
    pen.merge(lit, min(1.0, (0.25 + 0.75 * inten) * pa))
    hot = pen.overlay()
    hot.rrect(l0 + fw * 0.1, y - d * 0.3, r0 - fw * 0.1, y + d * 0.3, 8, "#FFE7C8")
    pen.merge(hot, min(1.0, max(0.0, inten - 0.35) * 1.4 * pa))
    pen.rrect(l0, y - d / 2, r0, y + d / 2, 10, None, 3, "ink")


def orbit_bbox(el):
    w = el.get("width", 6) + 8
    return (el["x"] - el["rx"] - w, el["y"] - el["ry"] - w, el["x"] + el["rx"] + w, el["y"] + el["ry"] + w)


def draw_orbit(pen, el, p, t):
    """Orbit ellipse: x, y centre, rx, ry, color white, width 6, dash (bool), start (deg, 0 = right, 90 = down).
    trace true (default) = drawn around progressively over `dur`; false = whole (use anim fade)."""
    k = ease(p) if el.get("trace", True) else 1.0
    if k <= 0.01:
        return
    a0 = el.get("start", -90)
    n = max(8, int(160 * k))
    pts = ellipse_pts(el["x"], el["y"], el["rx"], el["ry"], a0, a0 + 360 * k, n)
    c, w = el.get("color", "white"), el.get("width", 6)
    if el.get("dash"):
        for i in range(0, len(pts) - 1, 2):
            pen.oline(pts[i:i + 2], c, w, 2)
    else:
        pen.oline(pts, c, w, 2.5)


TORCH_BODY, TORCH_DIST = 110, 165


def _torch_pts(el, ts):
    a = keyed(el.get("tilt", 0), ts, 0.0)
    s = el.get("size", 1.0)
    dx, dy = math.sin(math.radians(a)), -math.cos(math.radians(a))
    x, y = el["x"], el["y"]
    lens = (x + dx * TORCH_DIST * s, y + dy * TORCH_DIST * s)
    back = (lens[0] + dx * TORCH_BODY * s, lens[1] + dy * TORCH_BODY * s)
    return a, s, lens, back


def torch_bbox(el):
    s = el.get("size", 1.0)
    angs = [k[1] for k in el["tilt"]] if isinstance(el.get("tilt"), list) else [el.get("tilt", 0)]
    xs, ys = [el["x"] - 190 * s, el["x"] + 190 * s], [el["y"] + 45 * s]
    for a in (min(angs), max(angs), (min(angs) + max(angs)) / 2):
        _, _, lens, back = _torch_pts(dict(el, tilt=a), 0)
        for px, py in (lens, back):
            xs += [px - 34 * s, px + 34 * s]
            ys += [py - 34 * s, py + 34 * s]
    return (min(xs), min(ys), max(xs), max(ys))


def draw_torch(pen, el, p, t):
    """Torch (flashlight) shining on a sheet of paper (seen from the side, slightly above). x, y = spot centre on
    the paper; tilt = degrees from straight down (+ = torch leans to the right; keyframes allowed); size scale.
    Upright = small bright circle, tilted = long dim oval (same light spread over more paper)."""
    ts = getattr(pen, "ts", t)
    a, s, lens, back = _torch_pts(el, ts)
    x, y = el["x"], el["y"]
    c = max(0.15, math.cos(math.radians(a)))
    pw, pd = 180 * s, 34 * s
    pen.poly([(x - pw, y - pd * 0.6), (x + pw, y - pd * 0.6), (x + pw * 0.9, y + pd), (x - pw * 0.9, y + pd)],
             "#FFFFFF", 4)                                                   # paper
    r = 50 * s
    rx, ry = min(r / c, pw * 0.95), r * 0.42
    cone = pen.overlay()
    perp = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    lw = 30 * s
    cone.poly([(lens[0] - perp[0] * lw, lens[1] - perp[1] * lw), (lens[0] + perp[0] * lw, lens[1] + perp[1] * lw),
               (x + rx, y), (x - rx, y)], "#FFD9B0")
    pen.merge(cone, 0.35 * c + 0.1)
    spot = pen.overlay()
    spot.ellipse(x, y, rx, ry, el.get("color", "accent"))
    pen.merge(spot, 0.25 + 0.75 * c)
    hot = pen.overlay()
    hot.ellipse(x, y, rx * 0.55, ry * 0.55, "#FFE3C4")
    pen.merge(hot, max(0.0, c - 0.4) * 1.4)
    img, lp = sub_layer((TORCH_BODY + 40) * s * 2, (TORCH_BODY + 40) * s * 2, pen.ss)
    # torch drawn pointing down from its lens (local 0,0), body going up; then rotated by the tilt
    lp.rrect(-22 * s, -TORCH_BODY * s, 22 * s, -26 * s, 8 * s, "#5B6573", 4)
    lp.poly([(-22 * s, -30 * s), (22 * s, -30 * s), (32 * s, 0), (-32 * s, 0)], "#9AA5B1", 4)
    lp.rrect(-32 * s, -5 * s, 32 * s, 5 * s, 3 * s, "#FFE9A8", 3)
    lp.rrect(-8 * s, -86 * s, 8 * s, -64 * s, 3 * s, "accent", 3)            # switch
    paste_rotated(pen, img, lens[0], lens[1], a)


def snowfall_bbox(el):
    return tuple(el["xy"])


def draw_snowfall(pen, el, p, t):
    """Falling snowflakes inside xy [x0, y0, x1, y1]; n flakes (40), size (9), speed px/s (110). Uses episode time,
    so the snow does not jump at a cut."""
    x0, y0, x1, y1 = el["xy"]
    tg = getattr(pen, "tg", t)
    n, sz, sp = el.get("n", 40), el.get("size", 9), el.get("speed", 110)
    h = y1 - y0
    for i in range(n):
        u = (i * 0.618034 + 0.13) % 1.0
        ph = (i * 0.414214 + 0.37) % 1.0
        r = sz * (0.55 + 0.45 * ((i * 0.7548) % 1.0))
        yy = y0 + ((ph + tg * sp * (0.7 + 0.3 * r / sz) / h) % 1.0) * h
        xx = x0 + r + u * (x1 - x0 - 2 * r) + 14 * math.sin(tg * 1.3 + i)
        xx = min(max(xx, x0 + r), x1 - r)
        f = min(1.0, (yy - y0) / 60, (y1 - yy) / 60)
        if f > 0:
            pen.ellipse(xx, yy, r, r, "white", alpha=0.9 * f)


# type: (bbox, draw, default anim, live(el) -> bool, draw uses p itself, anchor for scaling)
_c = lambda el: ((lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))(SPECS[el["type"]]["bbox"](el)))
_feet = lambda el: (el["x"], el["y"])
SPECS = {
    "credit":   dict(bbox=credit_geom, draw=draw_credit, anim="fade"),
    "headline": dict(bbox=lambda el: (lambda b: (b[0] - 10, b[1] - 10, b[2] + 14, b[3] + 16))(headline_geom(el)[1]),
                     draw=draw_headline, anim="pop"),
    "tag":      dict(bbox=tag_bbox, draw=draw_tag, anim="pop", anchor=lambda el: (el["x"], el["y"])),
    "panel":    dict(bbox=lambda el: (el["xy"][0] - 4, el["xy"][1] - 4, el["xy"][2] + 12, el["xy"][3] + 16),
                     draw=draw_panel, anim="fade"),
    "ground":   dict(bbox=lambda el: (el["xy"][0] - 4, el["xy"][1] - 4, el["xy"][2] + 4, el["xy"][3] + 10),
                     draw=draw_ground, anim="fade"),
    "kid":      dict(bbox=kid_bbox, draw=draw_kid, anim="pop",
                     live=lambda el: el.get("pose") == "wave" or bool(el.get("float")) or bool(el.get("shiver"))
                     or is_keyed(el.get("puff"))
                     or is_keyed(el.get("eyes")),
                     anchor=_feet),
    "dish":     dict(bbox=dish_bbox, draw=draw_dish, anim="pop", live=lambda el: bool(el.get("glow")),
                     anchor=_feet),
    "beam":     dict(bbox=beam_bbox, draw=draw_beam, anim="none", uses_p=True, anchor=_feet, blend="screen",
                     live=lambda el: bool(el.get("sweep")) or el.get("waves", True)),
    "hottub":   dict(bbox=hottub_bbox, draw=draw_hottub, anim="pop", anchor=_feet,
                     live=lambda el: el.get("bubbles", True) or bool(el.get("steam"))),
    "ocean":    dict(bbox=ocean_bbox, draw=draw_ocean, anim="slide_up", live=lambda el: not el.get("calm")),
    "planet":   dict(bbox=planet_bbox, draw=draw_planet, anim="pop", anchor=lambda el: (el["x"], el["y"])),
    "qmark":    dict(bbox=qmark_bbox, draw=draw_qmark, anim="pop", live=lambda el: el.get("wobble", True),
                     anchor=lambda el: (el["x"], el["y"])),
    "bubble":   dict(bbox=bubble_bbox, draw=draw_bubble, anim="pop",
                     anchor=lambda el: tuple(el["tail"]) if el.get("tail") else (el["x"], el["y"])),
    "cross":    dict(bbox=cross_bbox, draw=draw_cross, anim="none", uses_p=True),
    "button":   dict(bbox=lambda el: (lambda b: (b[0] - 4, b[1] - 4, b[2] + 8, b[3] + 12))(button_geom(el)),
                     draw=draw_button, anim="pop", anchor=lambda el: (el["x"], el["y"])),
    "stopwatch": dict(bbox=stopwatch_bbox, draw=draw_stopwatch, anim="pop", live=stopwatch_live,
                      anchor=lambda el: (el["x"], el["y"])),
    "puffs":    dict(bbox=puffs_bbox, draw=draw_puffs, anim="fade", live=lambda el: True),
    "tongue":   dict(bbox=tongue_bbox, draw=draw_tongue, anim="pop", live=lambda el: True,
                     anchor=lambda el: (el["x"], el["y"])),
    "airlock":  dict(bbox=airlock_bbox, draw=draw_airlock, anim="none", uses_p=True),
    "icon":     dict(bbox=icon_bbox, draw=draw_icon, anim="pop", anchor=lambda el: (el["x"], el["y"])),
    "heat":     dict(bbox=heat_bbox, draw=draw_heat, anim="fade", live=lambda el: True),
    "chamber":  dict(bbox=chamber_bbox, draw=draw_chamber, anim="pop", anchor=_feet),
    "arrow":    dict(bbox=arrow_bbox, draw=draw_arrow, anim="pop", live=arrow_live, anchor=_feet),
    "sunbeam":  dict(bbox=sunbeam_bbox, draw_bbox=sunbeam_draw_bbox, draw=draw_sunbeam, anim="none", uses_p=True,
                     live=lambda el: is_keyed(el.get("angle")) or is_keyed(el.get("patch"))
                     or el.get("pulse") is not None),
    "orbit":    dict(bbox=orbit_bbox, draw=draw_orbit, anim="none", uses_p=True, anchor=lambda el: (el["x"], el["y"])),
    "torch":    dict(bbox=torch_bbox, draw=draw_torch, anim="pop", live=lambda el: is_keyed(el.get("tilt")),
                     anchor=lambda el: (el["x"], el["y"])),
    "snowfall": dict(bbox=snowfall_bbox, draw=draw_snowfall, anim="fade", live=lambda el: True),
}
BACKDROP = {"photo", "panel", "ground", "ocean"}   # no overlap / safe-area checks
TEXTY = {"headline", "tag", "bubble", "button", "credit"}
_CACHE: dict = {}


def screen_onto(base, rgb, px, py):
    """Additive-looking light: screen-blend an RGB image (black = no light) onto base at pixel (px, py)."""
    sx0, sy0 = max(0, -px), max(0, -py)
    sx1, sy1 = min(rgb.width, base.width - px), min(rgb.height, base.height - py)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    box = (px + sx0, py + sy0, px + sx1, py + sy1)
    base.paste(ImageChops.screen(base.crop(box), rgb.crop((sx0, sy0, sx1, sy1))), box[:2])


@lru_cache(maxsize=16)
def glow_sprite(r_px: int, c: str = "accent"):
    g = Image.radial_gradient("L").resize((2 * r_px, 2 * r_px), Image.BILINEAR)   # 0 centre -> 255 edge
    a = g.point(lambda v: int(255 * max(0.0, 1 - v / 180) ** 1.6))
    return Image.composite(Image.new("RGB", a.size, col(c)), Image.new("RGB", a.size, (0, 0, 0)), a)


def draw_glow(cv, x, y, r, strength=1.0, c="accent"):
    r_px = max(4, int(r * cv.ss))
    spr = glow_sprite(r_px, c)
    if strength < 1:
        spr = Image.eval(spr, lambda v: int(v * strength))
    screen_onto(cv.img, spr, int(x * cv.ss) - r_px, int(y * cv.ss) - r_px)


def bbox(el):
    if el["type"] == "photo":
        return None
    return SPECS[el["type"]]["bbox"](el)


def is_live(el) -> bool:
    """True if the element changes every frame (disables the static-frame cache)."""
    t = el.get("type")
    if t == "photo":
        return photo_live(el)
    spec = SPECS.get(t)
    return bool(spec and spec.get("live", lambda e: False)(el))


def draw_element(cv, el, p, t):
    spec = SPECS[el["type"]]
    anim = el.get("anim", spec["anim"])
    if el["type"] == "credit" and "anim" not in el and sm.H > sm.W:
        anim = "none"   # Shorts: the credit pill must not fade in at every cut (ep15 final QA)
    x0, y0, x1, y1 = spec.get("draw_bbox", spec["bbox"])(el)
    ss = cv.ss
    inner = p if spec.get("uses_p") else 1.0
    key = None if (inner < 1 or is_live(el)) else (json.dumps(el, sort_keys=True), ss, sm.W, sm.H)
    layer = _CACHE.get(key) if key else None
    if layer is None:
        layer = Image.new("RGBA", (max(1, math.ceil((x1 - x0) * ss)), max(1, math.ceil((y1 - y0) * ss))), (0, 0, 0, 0))
        pen = Pen(layer, x0, y0, ss)
        seg = getattr(cv, "seg", None)
        pen.ts = t - ((seg["speech_start"] - seg["start"]) if seg else 0.0)   # seconds after speech start
        pen.tg = t + (seg["start"] if seg else 0.0)                          # episode time (smooth across cuts)
        spec["draw"](pen, el, inner, t)
        if key:
            if len(_CACHE) > 40:
                _CACHE.clear()
            _CACHE[key] = layer
    scale, alpha, dx, dy = 1.0, 1.0, 0.0, 0.0
    if p < 1:
        k = ease(p)
        if anim == "pop":
            scale, alpha = back(p), min(1.0, p * 4)
        elif anim == "scale":
            scale, alpha = 0.2 + 0.8 * k, k
        elif anim == "fade":
            alpha = k
        elif anim.startswith("slide"):
            d = (1 - k) * el.get("slide", 160)
            dx, dy = {"slide_up": (0, d), "slide_down": (0, -d), "slide_left": (d, 0), "slide_right": (-d, 0)}[anim]
            alpha = k if el.get("slide_fade", True) else 1.0   # slide_fade: false = move in fully visible
    if alpha <= 0.01 or scale <= 0.02:
        return
    if el["type"] == "dish" and el.get("glow"):
        fx, fy = dish_feed(el)
        draw_glow(cv, fx, fy, el.get("h", 260) * 0.32 * (1 + 0.12 * math.sin(t * 4)), alpha * min(1, scale))
    img, lx, ly = layer, x0, y0
    if abs(scale - 1) > 1e-3:
        ax, ay = (spec.get("anchor") or _c)(el)
        img = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
        lx, ly = ax + (x0 - ax) * scale, ay + (y0 - ay) * scale
    if alpha < 1:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
    pos = (int(round((lx + dx) * ss)), int(round((ly + dy) * ss)))
    if spec.get("blend") == "screen":   # light: premultiply, then screen
        rgb = Image.composite(img.convert("RGB"), Image.new("RGB", img.size, (0, 0, 0)), img.getchannel("A"))
        screen_onto(cv.img, rgb, *pos)
    else:
        cv.img.paste(img, pos, img)


sm.DRAW.update({t: draw_element for t in SPECS})
sm.DRAW["photo"] = draw_photo
_stick_arrow = sm.draw_arrow
sm.DRAW["arrow"] = lambda cv, el, p, t: (_stick_arrow if "from" in el else draw_element)(cv, el, p, t)
