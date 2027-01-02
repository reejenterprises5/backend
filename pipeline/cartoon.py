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
    pen.rrect(x0, y0, x1, y1, el.get("r", (y1 - y0) / 2), fill, 4)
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
    "marble": ((-12, -6), (150, 160)),          # ep19: one hand raised, `marble` centre at (x + 0.274h, y - 0.952h)
    "marble_wave": ((-150, -160), (140, 160)),  # ep19: marble in one hand, the other waves
    "slam_up": ((-12, -6), (150, 165)), "slam": ((-12, -6), (60, 40)),   # ep20: hits a button at (x + 0.365h, y - 0.43h)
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
    if el.get("pose") in ("wave", "marble_wave", "rim_wave"):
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
        if el.get("toss") and side == "right":     # ep19: the throwing hand gives a little (same `toss` as the marble)
            dy = _toss(el["toss"], ts)[1]
            el_, hand = (el_[0], el_[1] + dy * 0.5), (hand[0], hand[1] + dy)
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
    ey = -79.5 if look_up else (-74 if el.get("look") == "down" else -77)      # look: "down" (ep21)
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
                     live=lambda el: el.get("pose") in ("wave", "marble_wave") or bool(el.get("float")) or bool(el.get("shiver"))
                     or is_keyed(el.get("puff")) or bool(el.get("toss"))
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
    if el.get("drift"):
        return True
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
    key = None if (inner < 1 or is_live({k: v for k, v in el.items() if k != "drift"})) else (json.dumps(el, sort_keys=True), ss, sm.W, sm.H)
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
    if el.get("drift"):   # [[s, dx, dy], ...]: rides along with something that moves (ep19: arrow + tag on the pile)
        ts = t - ((cv.seg["speech_start"] - cv.seg["start"]) if getattr(cv, "seg", None) else 0.0)
        dx += smooth([[k[0], k[1]] for k in el["drift"]], ts)
        dy += smooth([[k[0], k[2]] for k in el["drift"]], ts)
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


# ---- Ep18 ocean props (whirlpool, bath plug, sea cutaway, rock walls, vents, sinking slab, hair + lens, loop arrow).
# These are drawn DIRECTLY on the frame (no full-frame layer, no image filters), so big moving shapes stay cheap.
# Every number marked (k) may be keyframes [[s, v], ...] in seconds after the line's speech start.
class FramePen(Pen):
    """Pen on the frame itself, with an optional zoom `s` about (ax, ay). Translucent fills blend."""

    def __init__(self, cv, s=1.0, ax=0.0, ay=0.0):
        self.img, self.ss, self.s, self.ax, self.ay, self.ox, self.oy = cv.img, cv.ss, s, ax, ay, 0, 0
        self.d = ImageDraw.Draw(cv.img, "RGBA")
        seg = getattr(cv, "seg", None)
        self.off = (seg["speech_start"] - seg["start"]) if seg else 0.0
        self.start = seg["start"] if seg else 0.0

    def P(self, x, y):
        return ((self.ax + (x - self.ax) * self.s) * self.ss, (self.ay + (y - self.ay) * self.s) * self.ss)

    def w(self, v):
        return max(1, int(round(v * self.ss * self.s)))


def smooth(v, ts, default=0.0):
    """keyed(), but eased in and out between the keyframes (no jerky starts and stops)."""
    if not isinstance(v, list):
        return default if v is None else v
    if ts <= v[0][0]:
        return v[0][1]
    for (t0, v0), (t1, v1) in zip(v, v[1:]):
        if ts < t1:
            u = (ts - t0) / max(t1 - t0, 1e-6)
            return v0 + (v1 - v0) * u * u * (3 - 2 * u)
    return v[-1][1]


def _kvals(v, default=0.0):
    return [k[1] for k in v] if isinstance(v, list) else [default if v is None else v]


def _moving_box(el, box_at, size_key):
    """Union of box_at(x, y, size) over every keyframe time of a moving element. `"check": false` = no layout check
    (only for something that deliberately passes through or leaves the frame - look at the frames instead)."""
    if el.get("check") is False:
        return None
    times = sorted({k[0] for key in ("x", "y", size_key) if isinstance(el.get(key), list) for k in el[key]} or {0.0})
    bs = [box_at(smooth(el["x"], q), smooth(el["y"], q), smooth(el.get(size_key), q)) for q in times]
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))


def _frame_box(el):
    return (0, 0, sm.W, sm.H)


@lru_cache(maxsize=64)
def _rnd(seed, n):
    import random
    r = random.Random(seed)
    return [r.random() for _ in range(n)]


def _pool_pt(x, y, rx, ry, depth, f, a):
    """Point on the funnel wall: f = 1 rim .. 0 hole, a = angle (rad)."""
    return x + rx * f * math.cos(a), y + depth * max(0.0, 1 - f) ** 1.6 + ry * f * math.sin(a)


def draw_whirlpool(pen, el, p, t, ts, tg):
    """Giant draining whirlpool. x, y centre of the rim, rx, ry, depth (keep < 0.8 ry), period (s per turn),
    grow (k) size factor. Turning from the first frame."""
    x, y, g = el["x"], el["y"], smooth(el.get("grow", 1.0), ts, 1.0)
    rx, ry = el.get("rx", 480) * g, el.get("ry", 250) * g
    dep = el.get("depth", 170) * g
    w = 2 * math.pi / el.get("period", 3.0) * tg
    n = 72
    for i in range(3, 0, -1):          # ripples running in from the open sea
        k = 1.0 + 0.10 * (i - (tg * 0.7) % 1.0)
        pen.line([_pool_pt(x, y, rx, ry, 0, k + 0.012 * math.sin(5 * a + w), a) for a in
                  (2 * math.pi * j / n for j in range(n + 1))], "#E9FCFF", 7, alpha=0.55)
    rings = 9
    for i in range(rings):
        f = 1 - i / rings * 0.9
        wob = 0.018 * f
        pts = [_pool_pt(x, y, rx, ry, dep, f + wob * math.sin(5 * a + w + i), a) for a in
               (2 * math.pi * j / n for j in range(n))]
        pen.poly(pts, _mix("#4FD0DE", "#0B3E78", (i / (rings - 1)) ** 0.9))
        if i == 0:
            rim = pts + pts[:1]
    for arm in range(6):                # tapering foam arms spiralling down the drain
        a0 = arm * math.pi / 3 + w
        prev = None
        for j in range(34):
            f = 0.97 - 0.86 * j / 33
            q = _pool_pt(x, y, rx, ry, dep, f, a0 + 2.6 * (1 - f) ** 0.8 * (1 + 0.6 * (1 - f)))
            if prev:
                pen.line([prev, q], "#FFFFFF" if arm % 2 == 0 else "#A5ECF4", (30 if arm % 2 == 0 else 20) * f ** 1.1 * g + 2)
            prev = q
    hx, hy = _pool_pt(x, y, rx, ry, dep, 0, 0)
    pen.ellipse(hx, hy, rx * 0.115, ry * 0.13, "#06224A", 6)
    pen.line(rim, INK, 9)
    pen.line([(a, b - 7) for a, b in rim], "#FFFFFF", 8)


def draw_plug(pen, el, p, t, ts, tg):
    """Giant bath plug hanging on a chain from above the frame. x, y (k) = bottom of the plug, size 1,
    clip_y = it is hidden below this line (rising out of the drain), swing deg."""
    s = el.get("size", 1.0)
    x, y = smooth(el["x"], ts), smooth(el["y"], ts)
    clip = el.get("clip_y", 99999)
    sw = el.get("swing", 5) * math.sin(tg * 2.6)
    piv = (x, y - 1300 * s)
    R = lambda px, py: rot(x + px * s, y + py * s, piv[0], piv[1], sw)
    top = y - 190 * s
    for i in range(int(max(0, top + 60) / (46 * s)) + 2):         # chain links
        cy = -205 - i * 46
        a, b = R(0, cy - 16), R(0, cy + 16)
        if b[1] > clip:
            continue
        pen.line([a, b], INK, (30 if i % 2 else 18) * s)
        pen.line([a, b], "#D9E2EA", (18 if i % 2 else 8) * s)
    if y - 60 * s > clip:
        return
    flat = lambda pts: [(a, min(b, clip)) for a, b in pts]
    ring = [R(*q) for q in ellipse_pts(0, -160, 30, 34, 0, 360, 24)]
    pen.line(flat(ring), INK, 26 * s)
    pen.line(flat(ring), "#D9E2EA", 13 * s)
    body = [R(*q) for q in [(-128, -112), (128, -112)] + ellipse_pts(0, -22, 100, 22, 0, 180, 20)]
    pen.poly(flat(body), "#4A5868", 8 * s)
    cap = [R(*q) for q in ellipse_pts(0, -112, 150, 36, 0, 360, 40)]
    pen.poly(flat(cap), "#6D7E90", 8 * s)
    pen.line(flat([R(*q) for q in ellipse_pts(0, -114, 118, 22, 195, 300, 16)]), "#B9C7D3", 8 * s)
    for i in range(5):                                             # drips falling off it
        f = (tg * 1.3 + i * 0.23) % 1.0
        q = R(-90 + 45 * i, 10)
        yy = q[1] + f * 170
        if yy < clip:
            pen.ellipse(q[0], yy, 8 * s, 12 * s, "#6FE0EE", 3)


def _actor_at(el, ts, tg):
    """(x, y, h, tilt) of an actor. orbit: {x, y, rx, ry, depth, f, period, phase} = rides a whirlpool."""
    h = smooth(el.get("h", 420), ts)
    tilt = smooth(el.get("tilt", 0), ts)
    if el.get("orbit"):
        o = el["orbit"]
        a = 2 * math.pi * tg / o.get("period", 3.0) + o.get("phase", 0)
        x, y = _pool_pt(o["x"], o["y"], o["rx"], o["ry"], o.get("depth", 170), o.get("f", 0.72), a)
        k = 0.92 + 0.16 * math.sin(a)
        return x, y + 0.03 * h, h * k, 9 * math.cos(a) + tilt
    bob = el.get("bob", 0)
    x, y = smooth(el["x"], ts), smooth(el["y"], ts) + bob * math.sin(tg * el.get("bob_speed", 2.4))
    return x, y, h, tilt + el.get("rock", 0) * math.sin(tg * el.get("bob_speed", 2.4) + 0.8)


@lru_cache(maxsize=48)
def _actor_sprite(spec, ss, wave_t):
    """Kid with extras on a layer. Origin (anchor) = the layer centre: waist for ring kids, body middle for divers."""
    el = json.loads(spec)
    h = el["h"]
    u = h / 100
    img, lp = sub_layer(1.7 * h, 2.3 * h, ss)
    ring = el.get("ring")
    ay = 26 * u if ring else 52 * u                  # feet position so that the anchor is at (0, 0)
    kid = dict(el, x=0, y=ay, h=h, shadow=False, float=False)
    if ring:
        bands = [ellipse_pts(0, -3 * u, 44 * u, 16 * u, a0, a0 + 27, 8) +       # white stripes, all the way round
                 ellipse_pts(0, -7 * u, 27 * u, 6 * u, a0 + 27, a0, 8) for a0 in range(18, 360, 54)]
        lp.ellipse(0, -3 * u, 46 * u, 18 * u, "#F04A3E", 2.2 * u)                # whole rubber ring
        for band in bands:
            lp.poly(band, "white")
        lp.ellipse(0, -7 * u, 27 * u, 6.5 * u, "#1E86B8", 2 * u)
    body, bp = sub_layer(1.7 * h, 2.3 * h, ss)
    draw_kid(bp, kid, 1.0, wave_t)
    if ring:                                         # legs are under water
        ImageDraw.Draw(body).rectangle(bp.box(-h, 0, h, h), fill=(0, 0, 0, 0))
    lp.img.alpha_composite(body)
    if el.get("mask"):                               # diving mask + snorkel
        fx = -1 if el.get("flip") else 1
        X, Y = (lambda v: fx * v * u), (lambda v: ay + v * u)
        lp.oline([(X(12), Y(-70)), (X(24), Y(-72)), (X(25), Y(-108))], "#FFD23F", 4.5 * u, 2 * u)
        lp.rrect(-14.5 * u, Y(-85.5), 14.5 * u, Y(-69.5), 6 * u, "#FFD23F", 2 * u)
        lp.rrect(-11.5 * u, Y(-83), 11.5 * u, Y(-72), 4 * u, "#C9F3FF", 1.4 * u)
        for sx in (-5, 5):
            lp.ellipse(sx * u, Y(-77), 2 * u, 2.4 * u, INK)
        lp.line([(-8 * u, Y(-81)), (-5 * u, Y(-81))], "white", 1.6 * u)
    if ring:                                         # near side: red ring with white bands
        lp.poly(ellipse_pts(0, -3 * u, 45 * u, 17 * u, 0, 180, 30) + ellipse_pts(0, -7 * u, 26 * u, 6 * u, 180, 0, 30),
                "#F04A3E")
        for band in bands[:3]:
            lp.poly(band, "white")
        lp.line(ellipse_pts(0, -3 * u, 45 * u, 17 * u, 0, 180, 30), INK, 2.2 * u)
        lp.line(ellipse_pts(0, -7 * u, 26 * u, 6 * u, 180, 0, 30), INK, 2.0 * u)
    if el.get("glass"):                              # big magnifying glass held in the raised hand
        fx = -1 if el.get("flip") else 1
        _, _, hand = kid_hand(kid, "right", 0)
        gx, gy = hand[0] + fx * 21 * u, hand[1] - 15 * u
        lp.oline([(hand[0] - fx * 4 * u, hand[1] + 5 * u), (gx - fx * 11 * u, gy + 9 * u)], "#8A5A2B", 5 * u, 1.8 * u)
        lens = lp.overlay()
        lens.ellipse(gx, gy, 16 * u, 16 * u, "#CFF4FF")
        lp.merge(lens, 0.55)
        lp.ellipse(gx, gy, 17.5 * u, 17.5 * u, None, 5.6 * u)
        lp.ellipse(gx, gy, 16.6 * u, 16.6 * u, None, 3 * u, "#D9E2EA")
        lp.ellipse(hand[0], hand[1], 4.4 * u, 4.4 * u, col(el.get("skin"), "skin"), 1.8 * u)
    return img


ACTOR_KEYS = ("pose", "mood", "flip", "ring", "mask", "glass", "hat", "hair", "jacket", "skin", "shades", "scarf", "look")


def draw_actor(pen, el, p, t, ts, tg):
    """The beanie kid with props and free movement. x, y, h, tilt (k). ring: in a rubber ring (x, y = waist at the
    waterline); otherwise x, y = body middle. mask: diving mask; glass: magnifying glass in the hand; orbit (see
    _actor_at) with half "back"/"front" to list it once behind and once in front of something; bob, rock = px / deg."""
    x, y, h, tilt = _actor_at(el, ts, tg)
    if el.get("half") and el.get("orbit"):
        o = el["orbit"]
        front = math.sin(2 * math.pi * tg / o.get("period", 3.0) + o.get("phase", 0)) >= 0
        if front != (el["half"] == "front"):
            return
    hq = max(8, round(h / 4) * 4)
    spec = json.dumps({k: el[k] for k in ACTOR_KEYS if k in el} | {"h": hq}, sort_keys=True)
    # waving arm: 24 steps per wave, so its sprites are cached
    wt = round((tg * 7 / (2 * math.pi) % 1.0) * 24) / 24 * 2 * math.pi / 7 if el.get("pose") == "wave" else 0.0
    img = _actor_sprite(spec, pen.ss, wt)
    if abs(tilt) > 0.2:
        img = img.rotate(-tilt, resample=Image.BILINEAR)
    k = pen.s * (back(p) if p < 1 and el.get("anim") != "none" else 1.0) * (h / hq)
    if k < 0.03:
        return
    if abs(k - 1) > 0.004:
        img = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.BILINEAR)
    cx, cy = pen.P(x, y)
    pen.img.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)), img)


def actor_bbox(el):
    up, dn = (0.88 + (0.1 if el.get("glass") else 0), 0.17) if el.get("ring") else (0.62, 0.56)
    side = 0.46 if el.get("ring") else 0.42
    if el.get("orbit"):
        if el.get("check") is False:
            return None
        o, h = el["orbit"], max(_kvals(el.get("h", 420)))
        f = o.get("f", 0.72)
        cy = o["y"] + o.get("depth", 170) * (1 - f) ** 1.6
        return (o["x"] - o["rx"] * f - side * h, cy - o["ry"] * f - up * h,
                o["x"] + o["rx"] * f + side * h, cy + o["ry"] * f + dn * h * 1.1)
    b = el.get("bob", 0)
    return _moving_box(dict(el, h=el.get("h", 420)), lambda x, y, h: (x - side * h, y - up * h - b, x + side * h, y + dn * h + b), "h")


def draw_bigwave(pen, el, p, t, ts, tg):
    """One big rolling cartoon wave layer, full width. y (k) = mean crest line, amp 34, wavelength 420, speed px/s,
    color, bottom. Stack several (back to front) and put actors between them."""
    y, amp, wl = smooth(el["y"], ts), el.get("amp", 34), el.get("wavelength", 420)
    if y > sm.H + 60:
        return
    v, ph = el.get("speed", 150), el.get("phase", 0.0)
    yy = lambda xx: y + amp * (math.sin(2 * math.pi * (xx - v * tg) / wl + ph)
                               + 0.35 * math.sin(4 * math.pi * (xx - v * tg) / wl + 2 * ph + 0.9)) \
        + amp * 0.35 * math.sin(tg * 1.9 + ph)
    top = [(-20 + (sm.W + 40) * i / 90, yy(-20 + (sm.W + 40) * i / 90)) for i in range(91)]
    c = col(el.get("color"), "#27B3CF")
    b = el.get("bottom", sm.H + 10)
    pen.poly(top + [(sm.W + 20, b), (-20, b)], c)
    lo = _mix(c, "#0E4C86", 0.28)
    pen.poly([(a, q + 95) for a, q in top] + [(sm.W + 20, b), (-20, b)], lo)
    pen.line([(a, q + 15) for a, q in top], "#FFFFFF", 14, alpha=0.92)
    pen.line(top, INK, 8)


def _tub(x, floor):
    """Seafloor line, shaped like the bottom of a bathtub (rises at both sides)."""
    return floor - 230 * abs(2 * x / 1080 - 1) ** 5


@lru_cache(maxsize=4)
def _cracks(seed, drop_x):
    """Seafloor cracks: [(start 0..0.6, points [(x, dy, half width), ...], mouth x, seep delay)], left to right.
    One wide, deep crack runs under drop_x."""
    r = _rnd(seed, 900)
    k, out = 0, []
    xs = [140, 270, 415, drop_x, 745, 850, 945]
    for i, x0 in enumerate(xs):
        main = i == 3
        L = 1500 if main else 420 + 330 * r[k]
        w0 = 33 if main else 17 + 9 * r[k + 1]
        k += 2
        n = int(L / 62)
        x, pts = x0, []
        for j in range(n + 1):
            pts.append((x, j * L / n, w0 * (1 - (0.35 if main else 0.85) * j / n)))
            x += (r[k] - 0.5) * (46 if main else 74)
            k += 1
        out.append((0.6 * i / (len(xs) - 1), pts, x0, 0.0))
        for b in ((3, 7) if not main else (4, 9, 15)):
            if b >= n:
                continue
            bx, by, bw = pts[b]
            sd = 1 if r[k] > 0.5 else -1
            k += 1
            br = [(bx, by, bw * 0.6)]
            for j in range(1, 5):
                br.append((bx + sd * j * (34 + 16 * r[k]), by + j * (34 + 26 * r[k + 1]), bw * 0.6 * (1 - j / 4.4)))
                k += 2
            out.append((0.6 * i / (len(xs) - 1) + 0.18, br, x0, b / n))
    return out


def crack_x(seed, drop_x, dy):
    """x of the drop's crack at depth dy below the floor (to steer a drop down it)."""
    pts = max(_cracks(seed, drop_x), key=lambda c: len(c[1]))[1]
    for (x0, y0, _), (x1, y1, _) in zip(pts, pts[1:]):
        if dy <= y1:
            return x0 + (x1 - x0) * max(0, dy - y0) / (y1 - y0)
    return pts[-1][0]


def _cut_poly(pts, k):
    """Partial tapered crack polygon (k = 0..1 of its length)."""
    m = k * (len(pts) - 1)
    q = list(pts[:int(m) + 1])
    if int(m) < len(pts) - 1:
        a, b, u = pts[int(m)], pts[int(m) + 1], m - int(m)
        q.append(tuple(a[i] + (b[i] - a[i]) * u for i in range(3)))
    return q


ROCKS = ("#C98A5B", "#B87548", "#A9643C", "#985433", "#8A4A2E")


def draw_seacut(pen, el, p, t, ts, tg):
    """Bright cutaway: sea above, warm rock below with a bathtub-shaped floor. top (k) = y of the water surface
    (everything moves with it), depth = water depth (sea floor at top + depth), crack (k) 0..1 = cracks race from
    left to right, seep (k) 0..1 = blue water creeps down the cracks, drop_x = where the wide crack is, rim true =
    smooth pale tub lining. surface false = no wavy surface line (camera already under water)."""
    top = smooth(el["top"], ts)
    fl = top + el.get("depth", 700)
    W, H = sm.W, sm.H
    c0, c1 = "#5FDCE8", "#1D7FBE"
    wave = lambda xx: top + 20 * math.sin(xx / 95 - tg * 2.2) + 9 * math.sin(xx / 41 + tg * 1.7)
    surf = [(W * i / 60, wave(W * i / 60)) for i in range(61)]
    if fl > 0:
        pen.poly(surf + [(W, H), (0, H)], c0)
        for i in range(1, 7):
            yy = top + (fl - top) * i / 7
            if yy < H:
                pen.poly([(a, max(yy + 0.6 * (b - top), b)) for a, b in surf] + [(W, H), (0, H)], _mix(c0, c1, i / 6))
        for i in range(4):                      # sun rays swaying through the water
            rx = 130 + 270 * i + 60 * math.sin(tg * 0.8 + i)
            pen.poly([(rx, top + 34), (rx + 95, top + 34), (rx + 10 + 60 * math.sin(tg * 0.6 + i), fl - 60),
                      (rx - 190 + 60 * math.sin(tg * 0.6 + i), fl - 60)], "#FFFFFF", alpha=0.13)
        for i in range(12):                     # rising bubbles
            f = (tg * 0.22 + i * 0.382) % 1.0
            r = 7 + 9 * ((i * 0.618) % 1)
            pen.ellipse(60 + (i * 0.618 % 1) * 960 + 14 * math.sin(tg * 2 + i), fl - 80 - f * (fl - top - 130), r, r,
                        "#FFFFFF", 3, "#E8FDFF", alpha=0.35)
        if el.get("surface", True):
            pen.line([(a, b + 14) for a, b in surf], "#FFFFFF", 12)
            pen.line(surf, INK, 8)
    fpts = [(W * i / 60, _tub(W * i / 60, fl)) for i in range(61)]
    if fl - 260 < H:
        pen.poly(fpts + [(W, H), (0, H)], ROCKS[0])
    off = -fl                                    # strata and stones are fixed in the rock
    for i in range(14):
        yy = fl + 130 + i * 190
        if yy > H + 60 or yy < -260:
            continue
        band = [(W * j / 30, yy + 26 * math.sin(j * 0.42 + i * 1.9) + 10 * math.sin(j * 1.1 + i)) for j in range(31)]
        pen.poly(band + [(W, H + 5), (0, H + 5)], ROCKS[(i + 1) % 5])
        pen.line(band, _mix(ROCKS[(i + 1) % 5], "#FFFFFF", 0.22), 6)
    r = _rnd(5, 260)
    for i in range(80):
        yy = fl + 70 + i * 34
        if not -60 < yy < H + 60:
            continue
        xx, s = r[3 * i] * W, 13 + 24 * r[3 * i + 1]
        pen.poly([(xx - s, yy), (xx - 0.4 * s, yy - 0.6 * s), (xx + 0.6 * s, yy - 0.5 * s), (xx + s, yy + 0.1 * s),
                  (xx + 0.3 * s, yy + 0.6 * s), (xx - 0.6 * s, yy + 0.5 * s)],
                 "#E0AE82" if r[3 * i + 2] > 0.5 else "#77402A", 4)
    k = smooth(el.get("crack", 0), ts)
    if el.get("rim", True) and fl - 300 < H:
        pen.line(fpts, INK, 52)
        pen.line(fpts, "#FFF3DC", 36)
        pen.line([(a, b - 8) for a, b in fpts], "#FFFFFF", 9)
    if k <= 0:
        return
    sp = smooth(el.get("seep", 0), ts)
    dx = el.get("drop_x", 600)
    todo = []
    for st, pts, mx, wait in _cracks(el.get("seed", 3), dx):
        g = max(0.0, min(1.0, (k - st) / 0.22))
        if g > 0:
            my = _tub(mx, fl) - 14
            q = [(a, my + b, w) for a, b, w in _cut_poly(pts, g)]
            if q[0][1] < H + 50:
                todo.append((q, pts, my, wait))
    outline = lambda q, m=0: [(a - w - m, b) for a, b, w in q] + [(a + w + m, b) for a, b, w in reversed(q)]
    for q, *_ in todo:
        pen.poly(outline(q, 8), INK)
        pen.line([(a, b) for a, b, _ in q], INK, 9)
    for q, *_ in todo:
        pen.poly(outline(q), "#5E3020")
    if sp > 0:
        for q, pts, my, wait in todo:
            g = max(0.0, min(1.0, (sp - wait) / (1.001 - wait)))
            if g <= 0:
                continue
            wq = [(a, my + b, w * 0.86) for a, b, w in _cut_poly(pts, g)]
            pen.poly(outline(wq), "#2FA8E0")
            m = len(wq)
            for j in range(m - 1):                # slow light ripples creeping down
                if (j - int(tg * 2.2)) % 4 == 0:
                    pen.line([(wq[j][0], wq[j][1]), (wq[j + 1][0], wq[j + 1][1])], "#BDEEFF", max(3, wq[j][2] * 0.5))
            pen.ellipse(wq[-1][0], wq[-1][1], wq[-1][2] + 2, wq[-1][2] * 1.3 + 2, "#2FA8E0")


def _drop_pts(x, y, s, deg=0, sq=0.0):
    body = ellipse_pts(0, 0, s * (1 + sq), s * (1 - sq), -38, 218, 30)
    tip = [(-s * 0.36, -s * 1.18), (0, -s * 1.75 * (1 - 0.4 * sq)), (s * 0.36, -s * 1.18)]
    return [rot(x + a, y + b, x, y, deg) for a, b in body + tip]


def draw_drop(pen, el, p, t, ts, tg):
    """THE drop we follow. x, y, size (k); tilt; eyes true; color; squash (k); solid (time) = from then on it is a
    small angular speck (water locked in minerals, no longer liquid); trail true = little bubbles behind it."""
    x, y, s = smooth(el["x"], ts), smooth(el["y"], ts), smooth(el.get("size", 40), ts)
    s *= back(p) if p < 1 and el.get("anim") != "none" else 1
    if s < 2:
        return
    c = col(el.get("color"), "accent")
    ow = max(4, s * 0.13)
    if el.get("solid") is not None and ts >= el["solid"]:
        k = min(1.0, (ts - el["solid"]) / 0.35)
        halo = s * (1.75 + 1.5 * (1 - ease(k)))
        pen.ellipse(x, y, halo, halo, None, 6, "#FFFFFF")
        g = [(-1, -0.25), (-0.35, -1), (0.6, -0.85), (1, 0.05), (0.45, 0.9), (-0.6, 0.8)]
        pen.poly([(x + a * s, y + b * s) for a, b in g], c)
        pen.poly([(x + a * s, y + b * s) for a, b in (g[0], g[1], g[2], (0, -0.1))], _mix(c, "white", 0.4))
        pen.poly([(x + a * s, y + b * s) for a, b in (g[3], g[4], g[5], (0, -0.1))], _mix(c, INK, 0.18))
        q = [(x + a * s, y + b * s) for a, b in g]
        pen.line(q + q[:1], INK, ow)
        return
    if el.get("trail"):
        for i in range(4):
            f = (tg * 1.6 + i / 4) % 1.0
            pen.ellipse(x + 0.7 * s * math.sin(i * 2.4 + tg), y - s * (1.6 + 2.4 * f), s * 0.16, s * 0.16, "#FFFFFF",
                        3, "#E8FDFF", alpha=0.4)
    sq = smooth(el.get("squash", 0), ts) + 0.05 * math.sin(tg * 6)
    d = smooth(el.get("tilt", 0), ts)
    q = _drop_pts(x, y, s, d, sq)
    pen.line(q + q[:1], INK, ow * 2)
    pen.poly(q, c)
    hl = rot(x - 0.45 * s, y - 0.4 * s, x, y, d)
    pen.ellipse(*hl, s * 0.17, s * 0.24, "#FFE3C4")
    if el.get("eyes", True):
        for sx in (-0.3, 0.3):
            e = rot(x + sx * s, y - 0.05 * s, x, y, d)
            pen.ellipse(*e, s * 0.12, s * 0.19, INK)
            pen.ellipse(e[0] + s * 0.03, e[1] - s * 0.07, s * 0.045, s * 0.055, "white")
        if el.get("mood") == "wow":
            pen.ellipse(x, y + 0.48 * s, s * 0.2, s * 0.22, INK)
            pen.ellipse(x, y + 0.56 * s, s * 0.12, s * 0.09, "#E8564A")
        else:
            pen.line([(x - 0.18 * s, y + 0.42 * s), (x, y + 0.5 * s), (x + 0.18 * s, y + 0.42 * s)], INK, s * 0.08)


def drop_bbox(el):
    return _moving_box(dict(el, size=el.get("size", 40)), lambda x, y, s: (x - 1.2 * s, y - 1.9 * s, x + 1.2 * s, y + 1.2 * s), "size")


def _pocket(cx, cy, rx, ry, seed):
    r = _rnd(seed, 12)
    return [(cx + rx * (0.86 + 0.28 * r[i]) * math.cos(math.pi * i / 6),
             cy + ry * (0.86 + 0.28 * r[i]) * math.sin(math.pi * i / 6)) for i in range(12)]


def draw_rockwalls(pen0, el, p, t, ts, tg):
    """Two huge rock walls that close in. gap (k) = px between them (0 = squeezed shut: only the pocket for the drop
    at x, y stays open), zoom (k) about the pocket, full (time) = the blue drops in all the small separate
    pockets jump. The pockets never join up: this is damp rock, not a pool. shake (k) px."""
    x, y = el["x"], el["y"]
    z = smooth(el.get("zoom", 1.0), ts, 1.0)
    pen = FramePen.__new__(FramePen)
    pen.__dict__.update(pen0.__dict__)
    pen.s, pen.ax, pen.ay = z, x, y
    gap = max(0.0, smooth(el.get("gap", 0), ts))
    sh = smooth(el.get("shake", 0), ts) * math.sin(tg * 47)
    W, H = sm.W, sm.H
    pen0.d.rectangle(pen0.box(0, 0, W, H), fill=rgba("#7A4129"))
    flow = (tg * 60) % 120                       # a hint of the crack running on down behind the walls
    for i in range(-1, 18):
        pen.line([(x - 260, i * 120 + flow), (x, i * 120 + 50 + flow), (x + 260, i * 120 + flow)], "#8C5034", 14)
    r = _rnd(21, 400)
    seam = [(x + (r[j] - 0.5) * 95, -60 + j * 78) for j in range(28)]
    seam = [(a, b) for a, b in seam if abs(b - y) > 120]
    pr = 84
    for side in (-1, 1):
        edge = []
        for a, b in seam:
            edge.append((a + side * gap / 2 + sh, b))
        arc = [(x + side * (gap / 2 + pr * math.sin(math.pi * i / 10)) + sh, y - 118 + 23.6 * i) for i in range(11)]
        edge = sorted(edge + arc, key=lambda q: q[1])
        far = x + side * 1300
        c = "#C4683F" if side < 0 else "#B95C38"
        pen.poly(edge + [(far, edge[-1][1]), (far, edge[0][1])], c)
        for i in range(12):                      # strata inside the wall
            yy = 40 + i * 165 + 40 * r[i + 40]
            base = x + side * (gap / 2 + 70) + sh
            pts = [(base + side * j * 60, yy + 20 * math.sin(j * 0.8 + i * 1.3) + (30 * j if i % 2 else -14 * j) * 0.4)
                   for j in range(14)]
            pen.line(pts, "#8E4329" if i % 2 else "#E08A5C", 12 if i % 2 else 9)
        pen.line(edge, INK, 13)
        pen.line([(a + side * 15, b) for a, b in edge], "#F0A477", 8)
        jump = el.get("full")
        for i in range(17):                      # small, separate, already full gaps
            row, colu = i // 2, i % 2
            px = x + side * (gap / 2 + 165 + 185 * colu + 50 * r[60 + i + (30 if side > 0 else 0)]) + sh
            py = 130 + row * 205 + 95 * colu + 40 * r[100 + i + (30 if side > 0 else 0)]
            rr = 34 + 11 * r[140 + i]
            pen.poly(_pocket(px, py, rr * 1.3, rr * 1.5, 300 + i + (50 if side > 0 else 0)), "#54281B", 8)
            d = 0.0
            if jump is not None:
                dt = ts - jump - 0.03 * (abs(py - y) / 100)
                d = math.exp(-3.2 * dt) * abs(math.sin(dt * 9)) if dt > 0 else 0.0
            s = rr * (0.80 + 0.35 * d)
            q = _drop_pts(px, py + rr * 0.32, s, 4 * math.sin(tg * 3 + i), 0.05 * math.sin(tg * 5 + i))
            pen.line(q + q[:1], INK, 9)
            pen.poly(q, "#38B6EE")
            pen.ellipse(px - 0.4 * s, py + rr * 0.32 - 0.35 * s, 0.16 * s, 0.24 * s, "#E6FAFF")


def draw_billow(pen, el, p, t, ts, tg):
    """Big cartoon plume of rolling clouds rising from (x, y). height (k) px, width (k) = cloud radius at the top,
    lean px to the right at the top, n, speed (climbs/s), color, shade, curl. Shrinks away at the very top."""
    x, y, h, w = el["x"], smooth(el["y"], ts), smooth(el["height"], ts), smooth(el.get("width", 130), ts)
    if h < 20:
        return
    n, sp, lean = el.get("n", 22), el.get("speed", 0.55), el.get("lean", 0)
    c = col(el.get("color"), "white")
    shade = col(el.get("shade"), "#C3D3DE")
    blobs = []
    for i in range(n):
        f = (tg * sp + i / n) % 1.0
        side = 1 if i % 2 else -1
        k = 0.30 + 0.70 * f ** 0.75
        end = min(1.0, (1 - f) / 0.14) if el.get("taper", True) else 1.0
        rr = w * k * (0.8 + 0.3 * ((i * 0.618) % 1)) * end * min(1.0, f / 0.04 + 0.3) * min(1.0, h / 300)
        cx = x + lean * f ** 1.3 + side * w * k * 0.55 + 16 * math.sin(tg * 2 + i)
        blobs.append((cx, y - f * h, rr, i))
    spine = [(f, x + lean * f ** 1.3, y - f * h, w * (0.30 + 0.70 * f ** 0.75) * 0.6 * min(1.0, h / 300))
             for f in (j / 12 * (0.84 if el.get("taper", True) else 1.0) for j in range(1, 13))]
    for cx, cy, rr, _ in blobs:
        pen.ellipse(cx, cy, rr + 8, rr + 8, INK)
    pen.poly([(a - q, b) for _, a, b, q in spine] + [(a + q, b) for _, a, b, q in reversed(spine)], c)   # no holes
    for cx, cy, rr, _ in blobs:
        pen.ellipse(cx, cy, rr, rr, shade)
    for cx, cy, rr, _ in blobs:
        pen.ellipse(cx - rr * 0.10, cy - rr * 0.14, rr * 0.80, rr * 0.80, c)


def draw_hotrock(pen, el, p, t, ts, tg):
    """Seafloor mound with a vent chimney at x; its cracks glow red and pulse. y (k) = chimney mouth, heat (k) 0..1,
    shake (k) px."""
    sh = smooth(el.get("shake", 0), ts) * math.sin(tg * 53)
    x, y, hot = el["x"] + sh, smooth(el["y"], ts), smooth(el.get("heat", 1.0), ts)
    W, H = sm.W, sm.H
    pul = hot * (0.72 + 0.28 * math.sin(tg * 5.5))
    base = y + 270
    ground = [(W * i / 24, base + 38 * math.sin(i * 0.9) + 22 * math.sin(i * 2.3) - 70 * math.exp(-((W * i / 24 - x) / 260) ** 2))
              for i in range(25)]
    pen.poly(ground + [(W + 20, H + 20), (-20, H + 20)], _mix("#7D5A50", "#A8503C", pul))
    for k, a in ((3, 0.12), (2, 0.16), (1, 0.22)):                    # red glow around the vent
        pen.ellipse(x, y + 170, 150 + 105 * k, 120 + 75 * k, "#FF3B24", alpha=a * pul)
    pen.line(ground, INK, 9)
    chim = [(x - 180, base + 10), (x - 128, y + 150), (x - 96, y + 96), (x - 82, y), (x + 82, y), (x + 100, y + 84),
            (x + 126, y + 160), (x + 185, base + 10)]
    pen.poly(chim, _mix("#6B4A42", "#C4442E", pul))
    pen.line(chim, INK, 9)
    glow = _mix("#8A3A2A", "#FFE04A", pul)
    rim = _mix("#5A2C22", "#E5261C", pul)
    veins = [[(x - 40, y + 40), (x - 10, y + 100), (x - 46, y + 160), (x - 14, y + 235)],
             [(x + 46, y + 30), (x + 30, y + 110), (x + 74, y + 180), (x + 60, y + 250)]]
    r = _rnd(9, 80)
    for i in range(7):
        px, py = 60 + i * 160, base + 70 + 60 * r[i]
        veins.append([(px, py), (px + 60, py + 34 * (r[i + 10] - 0.3)), (px + 105, py + 60 * r[i + 20]),
                      (px + 170, py + 40 * r[i + 30])])
        veins.append([(px + 60, py + 20), (px + 40, py + 90), (px + 95, py + 170 + 80 * r[i + 40])])
    for v in veins:
        pen.line(v, rim, 26)
    for v in veins:
        pen.line(v, glow, 11)
    pen.ellipse(x, y, 84, 24, _mix("#3A1C16", "#FF5A2C", pul), 8)


SLAB_T = 215


def slab_pt(el, s, d=0.0):
    """Point on the sinking plate: s = distance along its top from the left frame edge, d = depth inside it."""
    x0, y0, R, A = el.get("bend_x", 270), el.get("floor", 640), 330, math.radians(el.get("dip", 47))
    if s <= x0:
        return s, y0 + d
    a = min((s - x0) / R, A)
    px, py = x0 + R * math.sin(a), y0 + R * (1 - math.cos(a))
    rest = s - x0 - R * a
    if rest > 0:
        px, py = px + rest * math.cos(A), py + rest * math.sin(A)
    return px - d * math.sin(a), py + d * math.cos(a)


def draw_subduct(pen, el, p, t, ts, tg):
    """Sinking seafloor plate: sea on top, warm solid rock below (no water down there), a giant slab that slides
    down at a slant. slide (k) = px it has moved, tip = length at slide 0. Points on it: slab_pt()."""
    W, H = sm.W, sm.H
    y0, sl = el.get("floor", 640), smooth(el.get("slide", 0), ts)
    for i in range(8):
        pen.d.rectangle(pen.box(0, y0 * i / 8 - 1, W, H), fill=rgba(_mix("#6FE3EC", "#1D7FBE", i / 7)))
    for i in range(4):
        rx = 100 + 290 * i + 70 * math.sin(tg * 0.8 + i)
        pen.poly([(rx, -10), (rx + 110, -10), (rx - 30 + 60 * math.sin(tg * 0.6 + i), y0), (rx - 230 + 60 * math.sin(tg * 0.6 + i), y0)],
                 "#FFFFFF", alpha=0.14)
    pen.d.rectangle(pen.box(0, y0 + 30, W, H), fill=rgba("#C9593A"))      # solid mantle rock
    for i in range(9):
        yy = y0 + 190 + i * 150
        band = [(W * j / 24, yy + 34 * math.sin(j * 0.45 + i * 1.7 + tg * 0.25)) for j in range(25)]
        pen.poly(band + [(W, H), (0, H)], ("#BE4F34", "#D16543", "#B4472F")[i % 3])
        pen.line(band, "#E58A62", 6)
    tip = el.get("tip", 620) + sl
    ss_ = [-60 + (tip + 60) * i / 60 for i in range(61)]
    up = [slab_pt(el, s) for s in ss_]
    lo = [slab_pt(el, s, SLAB_T) for s in ss_]
    r = _rnd(33, 60)
    nose = [slab_pt(el, tip + 26 * r[i] + 18 * math.sin(math.pi * i / 6), SLAB_T * i / 6) for i in range(1, 6)]
    pen.poly(up + nose + lo[::-1], "#8C6A5C")
    mid = [slab_pt(el, s, SLAB_T * 0.36) for s in ss_]
    pen.poly(up + mid[::-1], "#B08D74")
    pen.line(mid, "#6B4C41", 7)
    k0 = int((-200 - sl) / 118) - 1
    for k in range(k0, k0 + 30):                                           # joints and stones that ride along
        s = k * 118 + sl + 60
        if -80 < s < tip - 10:
            j = 34 * r[k % 40]
            pen.line([slab_pt(el, s, 8), slab_pt(el, s - 20 + j, SLAB_T * 0.34)], "#6B4C41", 7)
            pen.line([slab_pt(el, s + 50, SLAB_T * 0.42), slab_pt(el, s + 30 + j, SLAB_T * 0.7)], "#70524A", 7)
            q = slab_pt(el, s + 8, SLAB_T * (0.62 + 0.2 * r[k % 37]))
            pen.ellipse(*q, 15, 11, "#A98474", 4)
    pen.line(up + nose + lo[::-1], INK, 11)
    pen.line([slab_pt(el, s, 14) for s in ss_ if s < tip - 8], "#E9CFB4", 9)
    s0 = el.get("bend_x", 270) + 120                                        # overriding plate, wedge on the right
    wedge = [slab_pt(el, s0 + i * 24, -3) for i in range(14)]
    crest = [(W + 20, y0 - 70), (W - 150, y0 - 88), (W - 300, y0 - 60), (W - 440, y0 - 66), (wedge[0][0] + 50, y0 - 14)]
    shape = wedge + [(wedge[-1][0] + 160, wedge[-1][1] + 34), (W + 20, wedge[-1][1] - 6)] + crest
    pen.poly(shape, "#D99A62")
    pen.poly([(wedge[5][0] + 30, wedge[5][1] - 28), (W + 20, y0 + 40), (W + 20, y0 + 110), (wedge[8][0] + 60, wedge[8][1] - 20)], "#C98450")
    pen.line(shape + shape[:1], INK, 10)
    pen.line([(a, b + 16) for a, b in crest], "#FFE0B0", 9)


def draw_hair(pen, el, p, t, ts, tg):
    """One giant human hair standing upright. x, y0 (tip), y1 (root end), w; sway px."""
    x, y0, y1, w = el["x"], smooth(el["y0"], ts), smooth(el["y1"], ts), el.get("w", 74)
    n = 30
    c = [(x + (el.get("sway", 14) * math.sin(tg * 1.8) * (1 - i / n) ** 1.5) + 34 * math.sin(i / n * 5.2), y0 + (y1 - y0) * i / n)
         for i in range(n + 1)]
    hw = [w / 2 for i in range(n + 1)]
    L = [(a - q, b) for (a, b), q in zip(c, hw)]
    R = [(a + q, b) for (a, b), q in zip(c, hw)]
    pen.poly(L + R[::-1], "#6B4226")
    pen.poly([(a - 0.55 * q, b) for (a, b), q in zip(c, hw)] + [(a - 0.05 * q, b) for (a, b), q in reversed(list(zip(c, hw)))], "#A9713F")
    for i in range(2, n, 3):                        # overlapping scales, like under a microscope
        a, b = c[i]
        q = hw[i]
        pen.line([(a - q, b), (a - 0.2 * q, b + 11), (a + q, b - 9)], "#5A3620", 3)
    pen.line(L + R[::-1] + L[:1], INK, 9)


def draw_lens(pen, el, p, t, ts, tg):
    """Big magnifying glass close-up: a thick hair next to two waterlines with a sliver between them. x, y, r (k)."""
    x, y, r = smooth(el["x"], ts), smooth(el["y"], ts), smooth(el["r"], ts)
    if r < 8:
        return
    u = r / 100
    a = math.radians(el.get("handle", 128))
    dx, dy = math.cos(a), math.sin(a)
    pen.oline([(x + dx * r * 1.02, y + dy * r * 1.02), (x + dx * r * el.get("handle_len", 1.55), y + dy * r * el.get("handle_len", 1.55))],
              "#8A5A2B", 20 * u, 4 * u)
    img, lp = sub_layer(2 * r, 2 * r, pen.ss)
    lp.d.rectangle([0, 0, img.width, img.height], fill=rgba("#DDF7FF"))
    g = el.get("gap", 7) * u                         # hair is 58 units wide: the gap is about 1/8 of it
    wl = 8 * u
    wob = lambda xx, s: 1.6 * u * math.sin(xx / (17 * u) + tg * 2.5 + s)
    xs = [-110 * u + i * 5.5 * u for i in range(41)]
    lp.poly([(q, wl + g + wob(q, 0)) for q in xs] + [(110 * u, 110 * u), (-110 * u, 110 * u)], "#2FA8D8")
    lp.poly([(q, wl + g + 26 * u + wob(q, 1)) for q in xs] + [(110 * u, 110 * u), (-110 * u, 110 * u)], "#1F86BE")
    lp.poly([(q, wl + wob(q, 0)) for q in xs] + [(q, wl + g + wob(q, 0)) for q in reversed(xs)], "#FFE04A")
    lp.line([(q, wl + g + wob(q, 0)) for q in xs], INK, 2.2 * u)
    for i in range(0, 40, 2):
        lp.line([(xs[i], wl + wob(xs[i], 0)), (xs[i + 1], wl + wob(xs[i + 1], 0))], INK, 2.2 * u)
    hx = -34 * u
    lp.poly([(hx - 29 * u, -110 * u), (hx + 29 * u, -110 * u), (hx + 29 * u, 110 * u), (hx - 29 * u, 110 * u)], "#7A4A28", 3.4 * u)
    lp.poly([(hx - 19 * u, -110 * u), (hx - 6 * u, -110 * u), (hx - 6 * u, 110 * u), (hx - 19 * u, 110 * u)], "#A9713F")
    for i in range(-5, 6):
        yy = i * 20 * u
        lp.line([(hx - 27 * u, yy), (hx, yy + 8 * u), (hx + 27 * u, yy - 2 * u)], "#52301A", 2.4 * u)
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, img.width - 1, img.height - 1], fill=255)
    cx, cy = pen.P(x, y)
    pen.img.paste(img.convert("RGB"), (int(cx - img.width / 2), int(cy - img.height / 2)), m)
    pen.ellipse(x, y, r * 1.09, r * 1.09, None, 13 * u)
    pen.ellipse(x, y, r * 1.06, r * 1.06, None, 7 * u, "#D9E2EA")
    pen.arc(x, y, r * 0.86, r * 0.86, 195, 240, "white", 5 * u)


def lens_bbox(el):
    return _moving_box(el, lambda x, y, r: (x - 1.1 * r, y - 1.1 * r, x + 1.1 * r, y + 1.1 * r), "r")


def draw_looparrow(pen, el, p, t, ts, tg):
    """Big orange loop arrow around (x, y): rx, ry, width, start deg (0 = right, clockwise). Sweeps round over `dur`
    until it closes, then keeps turning from spin_from (speech time) at spin deg/s."""
    k = 1 - (1 - p) ** 1.6
    x, y, rx, ry, w = el["x"], el["y"], el["rx"], el["ry"], el.get("width", 54)
    a0 = el.get("start", -200) + el.get("spin", 60) * max(0.0, ts - el.get("spin_from", 1e9))
    head = 24                                       # degrees taken by the arrow head
    a1 = a0 + max(4.0, (360 - head - 5) * k)
    c = col(el.get("color"), "accent")
    pts = ellipse_pts(x, y, rx, ry, a0, a1, max(6, int(90 * k)))
    q = lambda a, f=1.0: (x + rx * f * math.cos(math.radians(a)), y + ry * f * math.sin(math.radians(a)))
    m, tip = q(a1), q(a1 + head)
    dx, dy = tip[0] - m[0], tip[1] - m[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w * 1.25, dx / L * w * 1.25
    tri = [(m[0] + nx, m[1] + ny), tip, (m[0] - nx, m[1] - ny)]
    pen.line(pts, INK, w + 18)
    pen.line(tri + tri[:1], INK, 20)
    pen.line(pts, c, w)
    pen.poly(tri, c)
    pen.line(ellipse_pts(x, y, rx + w * 0.22, ry + w * 0.22, a0 + 3, a1 - 2, max(6, int(90 * k))), "#FFB273", w * 0.14)


def draw_rain(pen, el, p, t, ts, tg):
    """Big blue raindrops falling inside xy; n, size, speed px/s."""
    x0, y0, x1, y1 = el["xy"]
    n, s, sp = el.get("n", 16), el.get("size", 15), el.get("speed", 620)
    for i in range(n):
        f = ((tg * sp / (y1 - y0)) + i * 0.618) % 1.0
        xx = x0 + _rnd(12, 80)[i % 80] * (x1 - x0)
        k = s * min(1.0, f * 8, (1 - f) * 10) * (p if p < 1 else 1)
        if k < 3:
            continue
        q = _drop_pts(xx, y0 + f * (y1 - y0), k)
        pen.line(q + q[:1], INK, 7)
        pen.poly(q, "#38B6EE")


def draw_volcano(pen, el, p, t, ts, tg):
    """Cartoon volcano: x, y (base centre), w, h; crater at (x, y - h). shake (k)."""
    x, y, w, h = el["x"] + smooth(el.get("shake", 0), ts) * math.sin(tg * 50), el["y"], el.get("w", 700), el.get("h", 460)
    L = [(x - w / 2, y), (x - w * 0.31, y - h * 0.38), (x - w * 0.17, y - h * 0.76), (x - w * 0.11, y - h)]
    R = [(x + w * 0.11, y - h), (x + w * 0.18, y - h * 0.74), (x + w * 0.33, y - h * 0.36), (x + w / 2, y)]
    pen.poly(L + R, "#8B6B5C")
    pen.poly([R[0], R[1], R[2], R[3], (x + w * 0.2, y), (x + w * 0.08, y - h * 0.5)], "#725548")
    pen.line([(x - w * 0.05, y - h * 0.7), (x - w * 0.1, y - h * 0.4), (x - w * 0.04, y - h * 0.12)], "#A88877", 12)
    pen.line(L + R, INK, 10)
    pen.ellipse(x, y - h, w * 0.112, h * 0.05, "#4A2A22", 8)


def draw_skysea(pen, el, p, t, ts, tg):
    """Drawn stand-in for a bright sea photo: sunny sky with drifting clouds and a turquoise sea with moving glints.
    horizon (y, 360), clouds 4. No photo, so no credit pill is needed."""
    W, H, hz = sm.W, sm.H, el.get("horizon", 360)
    n = 24
    for i in range(n):
        pen.d.rectangle(pen.box(0, hz * i / n - 1, W, hz * (i + 1) / n + 2), fill=rgba(_mix("#3FA9F0", "#CDEFFF", i / (n - 1))))
    sx, sy = el.get("sun", [170, 210])
    for i in range(12):                                   # slowly turning sun rays
        a = math.radians(i * 30 + tg * 14)
        pen.line([(sx + 100 * math.cos(a), sy + 100 * math.sin(a)), (sx + 134 * math.cos(a), sy + 134 * math.sin(a))], "#FFE27A", 13)
    pen.ellipse(sx, sy, 78, 78, "#FFD84D", 7)
    r = _rnd(41, 60)
    for i in range(el.get("clouds", 4)):
        cx = (r[i] * 1500 + i * 390 + tg * (26 + 12 * r[i + 9])) % (W + 520) - 260
        cy, k = 90 + (hz - 170) * ((i * 0.618) % 1), 0.8 + 0.6 * r[i + 20]
        parts = [(-88, 14, 44), (-32, -14, 60), (38, -8, 52), (90, 16, 40), (0, 20, 50)]
        for c, m in ((INK, 6), ("#FFFFFF", 0)):
            for dx, dy, rr in parts:
                pen.ellipse(cx + dx * k, cy + dy * k, rr * k + m, rr * k * 0.8 + m, c)
    for i in range(n):
        f = i / (n - 1)
        pen.d.rectangle(pen.box(0, hz + (H - hz) * (i / n) ** 1.4, W, hz + (H - hz) * ((i + 1) / n) ** 1.4 + 2), fill=rgba(_mix("#22A6CF", "#5FE0E2", min(1, f * 1.6)) if f < 0.62 else _mix("#5FE0E2", "#2CB7D2", (f - 0.62) / 0.38)))
    pen.line([(-5, hz), (W + 5, hz)], INK, 6)
    for i in range(46):                                   # glints: small far away, long and slow up close
        f = ((i * 0.618) % 1.0) ** 1.5
        yy = hz + 24 + (H - hz - 40) * f
        L = 26 + 150 * f
        xx = (r[i % 60] * 1700 + tg * (18 + 95 * f) * (1 if i % 2 else -0.6)) % (W + 2 * L) - L
        al = 0.45 + 0.4 * math.sin(tg * 2.2 + i * 1.7)
        pen.line([(xx - L / 2, yy), (xx - L / 6, yy - 7 * f - 2), (xx + L / 6, yy + 4 * f), (xx + L / 2, yy - 3 * f)],
                 "#FFFFFF", 4 + 9 * f, alpha=max(0.12, al))


def _direct(fn):
    def draw(cv, el, p, t):
        pen = FramePen(cv)
        return fn(pen, el, p, t, t - pen.off, t + pen.start)
    return draw


OCEAN_PROPS = {   # type: (draw, bbox or None = full-frame backdrop)
    "whirlpool": (draw_whirlpool, None), "seacut": (draw_seacut, None), "bigwave": (draw_bigwave, None),
    "rockwalls": (draw_rockwalls, None), "subduct": (draw_subduct, None), "hotrock": (draw_hotrock, None),
    "billow": (draw_billow, None), "hair": (draw_hair, None), "plug": (draw_plug, None), "rain": (draw_rain, None),
    "volcano": (draw_volcano, None), "skysea": (draw_skysea, None), "looparrow": (draw_looparrow, None),
    "actor": (draw_actor, actor_bbox), "drop": (draw_drop, drop_bbox), "lens": (draw_lens, lens_bbox),
}
for _n, (_f, _b) in OCEAN_PROPS.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)


# ---- Ep19 size-comparison props. Speed rule: every picture (park, map, city, pile, galaxy, bubble) is drawn ONCE
# to a still (`_tex`, about 2 texture px per frame px, fixed random seeds). A frame only crops, slides and scales it
# at 1x and doubles the pixels: the 2x supersampled frame is box-reduced by 2 at the end, so nothing is lost.
MARBLE_R = 42                       # the one orange marble: the same on-screen size in every scene
PITCH, ROW = 2 * MARBLE_R, 2 * MARBLE_R * math.sqrt(3) / 2
PILE_X0, PILE_Y0, PILE_X1, PILE_Y1 = -430, -640, 1510, 2010    # frame area covered by the endless pile still


def _blit(cv, tex, x, y, z=1.0, k=2.0, alpha=1.0):
    """Draw texture `tex` (k texture px per frame px) with its top-left at frame point (x, y), scaled by z.
    See-through textures should be premultiplied ("RGBa", see _pm): resizing RGBA converts the whole texture each time."""
    f = z / k                                            # frame px per texture px
    px0, py0 = max(0, math.floor(x)), max(0, math.floor(y))
    px1, py1 = min(sm.W, math.ceil(x + tex.width * f)), min(sm.H, math.ceil(y + tex.height * f))
    if px1 <= px0 or py1 <= py0 or alpha <= 0.004:
        return
    box = (max(0.0, (px0 - x) / f), max(0.0, (py0 - y) / f),
           min(float(tex.width), (px1 - x) / f), min(float(tex.height), (py1 - y) / f))
    if box[2] - box[0] < 0.01 or box[3] - box[1] < 0.01:
        return
    im = tex.resize((px1 - px0, py1 - py0), Image.BILINEAR, box=box)
    if im.mode == "RGBa":
        im = im.convert("RGBA")
    ss = cv.ss
    if ss != 1:
        im = im.resize((im.width * ss, im.height * ss), Image.NEAREST)
    m = im.getchannel("A") if im.mode == "RGBA" else None
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha)) if m else Image.new("L", im.size, int(255 * alpha))
    cv.img.paste(im, (px0 * ss, py0 * ss), m)


def _pm(im):
    return im.convert("RGBa") if im.mode == "RGBA" else im


def _sheet(w, h, k=2.0, bg=None, ox=0, oy=0):
    """(image, pen) for a still: w x h frame px at k texture px per frame px, top-left at frame point (ox, oy)."""
    im = Image.new("RGBA", (int(w * k), int(h * k)), rgba(bg) if bg else (0, 0, 0, 0))
    return im, Pen(im, ox, oy, k)


def _marble_art(pen, x, y, c, r=MARBLE_R):
    pen.ellipse(x, y, r, r, INK)
    pen.ellipse(x, y, r - 5, r - 5, _mix(c, INK, 0.22))
    pen.ellipse(x - 0.09 * r, y - 0.09 * r, r * 0.76, r * 0.76, c)
    pen.ellipse(x - 0.34 * r, y - 0.38 * r, r * 0.23, r * 0.17, _mix(c, "white", 0.85))


PLAIN = ("#A9BCCB", "#9DB2C4", "#B4C5D2", "#94AABD")          # grey-blue marbles


def _slots(x0, y0, x1, y1, cx, cy):
    """Centres of the marble packing (rows touching) that has one marble exactly at (cx, cy)."""
    out = []
    for j in range(math.ceil((y0 - cy) / ROW), math.floor((y1 - cy) / ROW) + 1):
        off = MARBLE_R if j % 2 else 0
        for i in range(math.ceil((x0 - cx - off) / PITCH), math.floor((x1 - cx - off) / PITCH) + 1):
            out.append((cx + off + i * PITCH, cy + j * ROW, i, j))
    return out


def _pile_sheet(slots, box, k=2.0, others=()):
    """Still of these marbles. `others` = the other slots of the packing: the gap shade is cut out there, so that stills
    laid on top of each other look exactly like one drawing."""
    im, pen = _sheet(box[2] - box[0], box[3] - box[1], k, None, box[0], box[1])
    for x, y, i, j in slots:
        pen.ellipse(x, y + 6, MARBLE_R + 7, MARBLE_R + 5, "#55687A")     # shade that closes the gaps
    for x, y, i, j in others:
        pen.ellipse(x, y, MARBLE_R, MARBLE_R, "#000000", alpha=0)
    for x, y, i, j in slots:
        _marble_art(pen, x, y, PLAIN[(i * 7 + j * 13 + (i * j) % 5) % 4])
    return im


@lru_cache(maxsize=4)
def _heap(count, cx, cy, chunks):
    """(falling chunks, landed stills, rest): each a list of (still, frame x, frame y). landed[i] = chunks 0..i in one still, so
    a frame never has to stack them; rest = the marbles that fill the rest of the frame. Exactly `count` marbles."""
    frame = (-MARBLE_R, -90, sm.W + MARBLE_R, sm.H + 60)       # whole marbles: the bottom row is seen falling
    sl = _slots(-20, -60, sm.W + 20, sm.H + 5, cx, cy)
    r = _rnd(19, len(sl))
    order = sorted(range(len(sl)), key=lambda n: -sl[n][1] + 165 * (abs(sl[n][0] - cx) / 540) ** 2 + 8 * r[n])
    heap, rest = order[:count], order[count:]
    # drop order: from the bottom up, but ragged, so the chunks do not look like straight shelves
    heap = sorted(heap, key=lambda n: -sl[n][1] + 190 * r[(n * 31) % len(r)])
    n = math.ceil(len(heap) / chunks)
    parts = [_pile_sheet([sl[q] for q in heap[i:i + n]], frame, others=sl) for i in range(0, len(heap), n)]

    def cut(im):                                             # crop to what is drawn: small stills are quick to slide
        b = im.getbbox()
        b = (b[0] & ~1, b[1] & ~1, b[2], b[3])
        return _pm(im.crop(b)), frame[0] + b[0] / 2, frame[1] + b[1] / 2
    landed, acc = [], None
    for im in parts:
        acc = im.copy() if acc is None else Image.alpha_composite(acc, im)
        landed.append(cut(acc))
    return [cut(im) for im in parts], landed, cut(_pile_sheet([sl[q] for q in rest], frame, others=sl))


def _paint_park(pen):
    W, H = 1080, 1920
    for i in range(60):
        pen.d.rectangle(pen.box(0, i * 13, W, i * 13 + 14), fill=rgba(_mix("#7CCBF2", "#DDF3FB", i / 59)))
    for cx, cy, s in ((905, 400, 0.9), (120, 250, 0.7), (610, 215, 0.55)):
        for dx, dy, r in ((-70, 8, 40), (-25, -16, 54), (35, -8, 48), (78, 12, 34)):
            pen.ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.8 * s, "white")
        pen.rrect(cx - 105 * s, cy + 6 * s, cx + 108 * s, cy + 42 * s, 18 * s, "white")
    pen.poly(ellipse_pts(140, 760, 480, 170, 180, 360) + [(620, 900), (-340, 900)], "#9AD6A0", 6)
    pen.poly(ellipse_pts(960, 760, 430, 150, 180, 360) + [(1390, 900), (530, 900)], "#8CCB95", 6)
    lawn = [(-10, 700), (200, 692), (540, 688), (860, 692), (1090, 702)]
    pen.poly(lawn + [(1090, 1930), (-10, 1930)], "#86CF72", 0)
    pen.line(lawn, INK, 7)
    pen.poly([(905, 704), (950, 704), (985, 850), (900, 1010), (760, 1180), (800, 1400), (420, 1400), (560, 1130), (800, 960),
              (890, 840)], "#F0DDAE", 5)                      # path that winds towards us (depth)
    r = _rnd(5, 120)
    for i in range(38):
        x, y = r[i] * W, 760 + r[i + 40] * 520
        c = ("#FFFFFF", "#FFD23F", "#F27BA4")[i % 3]
        pen.line([(x, y), (x, y + 10)], "#4C9A45", 3)
        pen.ellipse(x, y, 5, 5, c)
    for x, y, s in ((62, 905, 1.0), (1012, 900, 0.95), (1000, 1190, 1.35), (110, 1230, 1.3)):     # trees
        pen.ellipse(x, y + 2 * s, 60 * s, 10 * s, "#5FA850")
        pen.rrect(x - 12 * s, y - 80 * s, x + 12 * s, y, 5 * s, "#9A6A3F", 5)
        for dx, dy, r in ((-38, -105, 46), (38, -105, 46), (0, -150, 56)):
            pen.ellipse(x + dx * s, y + dy * s, r * s, r * s, "#3FA45B", 5)
        pen.ellipse(x, y - 118 * s, 52 * s, 40 * s, "#3FA45B")
        pen.ellipse(x - 14 * s, y - 165 * s, 18 * s, 12 * s, "#6CC47D")


# rough US East Coast, (lon, lat)
COAST = [(-60, 47), (-61, 45.6), (-63.5, 44.6), (-65.6, 43.5), (-66, 44.6), (-64.6, 45.6), (-67, 44.8), (-69, 44.0),
         (-70.4, 43.4), (-70.8, 42.6), (-70.9, 42.2), (-70.5, 41.8), (-70.0, 42.05), (-70.0, 41.6), (-71.2, 41.5),
         (-72.8, 41.25), (-73.7, 40.95), (-72.0, 41.0), (-73.9, 40.55), (-74.1, 39.8), (-74.9, 38.95), (-75.4, 39.5),
         (-75.1, 38.5), (-75.9, 37.2), (-76.2, 38.6), (-76.3, 37.0), (-75.6, 35.3), (-76.6, 34.6), (-77.9, 33.9),
         (-79.1, 33.2), (-80.8, 32.1), (-81.4, 30.8), (-81.2, 29.6), (-80.55, 28.4), (-80.05, 26.9), (-80.15, 25.75),
         (-80.6, 25.15), (-81.2, 25.2), (-81.8, 26.1), (-82.5, 27.3), (-82.75, 28.2), (-82.8, 29.1), (-83.9, 30.05),
         (-85.3, 29.7), (-86.5, 30.4), (-88.1, 30.35), (-89.4, 30.2), (-89.3, 29.1), (-91.3, 29.4), (-93.8, 29.7),
         (-95.2, 29.0), (-97.2, 27.6), (-97.4, 25.5), (-97.8, 22.3), (-96.2, 19.2), (-94.4, 18.2), (-92, 18.6),
         (-90.6, 19.6), (-90.2, 21.0), (-87.2, 21.5), (-87.6, 19.6), (-88.4, 17.6), (-88.6, 15.8), (-85.8, 15.9),
         (-83.3, 15.0), (-83.7, 11.5), (-82.0, 9.1), (-79.6, 9.5), (-77.2, 8.4), (-75.5, 10.6), (-72, 12), (-70, 11.5),
         (-66, 10.4), (-60, 8), (-60, 0), (-110, 0), (-110, 60), (-60, 60)]
ISLANDS = [[(-84.8, 21.9), (-83, 23.0), (-80.5, 23.0), (-77.2, 21.6), (-74.3, 20.2), (-77.6, 19.9), (-78, 20.7),
            (-81.5, 22.1)],
           [(-74.3, 18.5), (-73, 19.9), (-69.8, 19.7), (-68.4, 18.6), (-71.5, 17.8)], [(-78.2, 18.4), (-76.4, 18.1), (-77.4, 17.8)],
           [(-78.3, 25.1), (-77.8, 25.0), (-77.7, 24.0), (-78.2, 24.4)], [(-77.9, 26.8), (-77.0, 26.4), (-77.3, 26.1)],
           [(-74, 40.6), (-72, 41.05), (-72.4, 40.85)]]
LAKES = [[(-92, 46.7), (-88.5, 48.4), (-84.8, 46.8), (-87.5, 46.5)], [(-87.8, 42), (-86.4, 42.2), (-85.3, 45), (-87.8, 44.8)],
         [(-83.8, 45.8), (-81, 45.8), (-81.8, 43.2), (-83.3, 44)], [(-83.2, 41.7), (-81, 41.6), (-78.9, 42.8), (-81.3, 42.5)],
         [(-79.7, 43.3), (-76.4, 43.5), (-76.6, 44.1), (-79, 43.8)]]
MAP_K = 48.0                                                   # frame px per degree of latitude


def map_pt(lon, lat):
    """Frame position of a place on the `still` kind "map" (New York (890, 350), Miami (642, 1066))."""
    return 890 + (lon + 74.0) * MAP_K * 0.835, 350 - (lat - 40.7) * MAP_K


def _paint_map(pen):
    pen.d.rectangle(pen.box(0, 0, 1080, 1920), fill=rgba("#8FD3EE"))
    for k, c in ((70, "#9FDBF2"), (34, "#B4E5F6")):              # pale shelves along the coast
        q = [map_pt(*v) for v in COAST[:-4]]
        pen.line(q, c, k)
        for isl in ISLANDS[:-1]:
            pen.line([map_pt(*v) for v in isl + isl[:1]], c, k * 0.7)
    r = _rnd(8, 60)
    for i in range(16):                                         # little wave marks
        x, y = 760 + r[i] * 330, 520 + i * 52 + r[i + 20] * 20
        pen.line([(x, y), (x + 13, y - 8), (x + 26, y), (x + 39, y - 8), (x + 52, y)], "white", 5, alpha=0.9)
    for pts in [COAST] + ISLANDS:
        q = [map_pt(*v) for v in pts]
        pen.poly(q, "#F3E3B3")
        pen.line(q + q[:1], INK, 6)
    for lake in LAKES:
        q = [map_pt(*v) for v in lake]
        pen.poly(q, "#8FD3EE")
        pen.line(q + q[:1], INK, 4)
    for lon, lat in ((-84, 35.2), (-82.6, 36.2), (-81.2, 37.4), (-80, 38.6), (-78.6, 39.9), (-85.2, 34.2)):   # mountains
        x, y = map_pt(lon, lat)
        pen.poly([(x - 26, y + 20), (x, y - 24), (x + 26, y + 20)], "#CBB27C", 4)
        pen.poly([(x - 8, y - 10), (x, y - 24), (x + 8, y - 10)], "white")
    for i in range(26):                                         # woods
        lon, lat = -95 + r[i] * 13, 31.5 + r[i + 30] * 15
        if lat > 41 and lon > -93:                              # not in the lakes
            continue
        x, y = map_pt(lon, lat)
        pen.ellipse(x, y, 13, 13, "#8CC97B", 3)


def _tower(pen, x0, y0, x1, y1, c, seed, win="#FFF2B8", roof=0):
    pen.rrect(x0, y0, x1, y1 + 20, 6, c, 6)
    pen.d.rectangle(pen.box(x1 - (x1 - x0) * 0.2, y0 + 6, x1 - 6, y1 + 10), fill=rgba(_mix(c, INK, 0.16)))
    r = _rnd(seed, 60)
    nx = max(2, int((x1 - x0 - 20) // 30))
    step = (x1 - x0 - 20) / nx
    y, n = y0 + 24, 0
    while y < y1 - 40:
        for i in range(nx):
            n += 1
            wx = x0 + 10 + step * i + step * 0.2
            pen.rrect(wx, y, wx + step * 0.6, y + 22, 3, win if r[n % 60] > 0.3 else "#5F7C93", 2)
        y += 40
    m = (x0 + x1) / 2
    if roof == 1:
        pen.poly([(x0, y0 + 3), (m, y0 - 70), (x1, y0 + 3)], _mix(c, "white", 0.3), 6)
        pen.line([(m, y0 - 70), (m, y0 - 125)], INK, 6)
    elif roof == 2:
        pen.rrect(m - 22, y0 - 40, m + 22, y0 + 3, 4, "#9A6A3F", 5)
    elif roof == 3:
        pen.poly(ellipse_pts(m, y0 + 3, (x1 - x0) / 2, 46, 180, 360), _mix(c, "white", 0.4), 6)


def _paint_city(pen):
    """Skyline for zoom 1; the shop corner in the lower middle is what a zoomed-in view (street corner) shows."""
    W = 1080
    for i in range(70):
        pen.d.rectangle(pen.box(0, i * 19, W, i * 19 + 20), fill=rgba(_mix("#6EC3F0", "#FFF0CF", (i / 69) ** 1.3)))
    for cx, cy, s in ((170, 330, 1.0), (900, 420, 0.9), (560, 235, 0.6)):
        for dx, dy, r in ((-70, 8, 40), (-25, -16, 54), (35, -8, 48), (78, 12, 34)):
            pen.ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.8 * s, "white")
        pen.rrect(cx - 105 * s, cy + 6 * s, cx + 108 * s, cy + 42 * s, 18 * s, "white")
    pen.poly(ellipse_pts(540, 1300, 760, 330, 180, 360), "#A9D8C0", 6)                 # hills behind the city
    back_row = [(150, 830, 235, "#9FB7D9", 0), (225, 700, 320, "#C6A7DB", 3), (318, 560, 412, "#88BBD8", 1),
                (418, 640, 498, "#F2B8A0", 2), (500, 455, 600, "#7FA6D6", 1), (606, 600, 690, "#EBCB7A", 3),
                (694, 690, 780, "#9CCBB0", 0), (780, 600, 860, "#D99AA9", 1), (862, 810, 945, "#A8B7E0", 2)]
    for i, (a, y, b, c, rf) in enumerate(back_row):
        _tower(pen, a, y, b, 1290, c, 40 + i, roof=rf)
    mid = [(40, 1000, 140, "#E8A07C", 2), (142, 930, 240, "#7FC3B8", 0), (246, 880, 330, "#F0D084", 2),
           (690, 900, 790, "#7AB0DC", 0), (794, 950, 900, "#E79A8B", 2), (902, 1010, 1010, "#90C78E", 0)]
    for i, (a, y, b, c, rf) in enumerate(mid):
        _tower(pen, a, y, b, 1290, c, 60 + i, roof=rf)
    for a, b, wall, awn, y in ((334, 508, "#E06C5B", "#FFFFFF", 985), (512, 690, "#F6D9A2", "#2A9BA8", 1010)):    # corner shops
        pen.rrect(a, y, b, 1300, 4, wall, 5)
        for wx in (a + 18, (a + b) / 2 - 18, b - 54):
            pen.rrect(wx, y + 26, wx + 36, y + 78, 3, "#BFE6FF", 4)
            pen.line([(wx + 18, y + 28), (wx + 18, y + 76)], INK, 2)
        n = 8
        for i in range(n):
            q0, q1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            pen.poly([(q0, 1130), (q1, 1130), (q1 + (0.5 if i == n - 1 else 0), 1164), (q0, 1164)],
                     awn if i % 2 else "#D9412B", 2)
        pen.rrect(a + 14, 1172, a + 104, 1262, 3, "#CFEFFF", 4)
        pen.rrect(b - 58, 1172, b - 16, 1300, 3, "#8A5A2B", 4)
    pen.oline([(702, 1296), (702, 1060)], "#4E5D6C", 7, 2.5)                              # street lamp
    pen.oline([(702, 1064), (738, 1064)], "#4E5D6C", 6, 2.5)
    pen.ellipse(738, 1076, 14, 12, "#FFE79A", 3)
    for x, s in ((20, 0.8), (1050, 0.9), (285, 0.55), (850, 0.6)):
        pen.rrect(x - 7 * s, 1240, x + 7 * s, 1296, 3, "#9A6A3F", 4)
        pen.ellipse(x, 1215, 46 * s, 50 * s, "#4CB06A", 5)
    pen.d.rectangle(pen.box(0, 1290, W, 1920), fill=rgba("#C9CED4"))


def _paint_pavement(pen):
    """Street corner in front: pavement slabs, kerb, road with a crossing."""
    pen.d.rectangle(pen.box(0, 1290, 1080, 1920), fill=rgba("#D8D4CB"))
    pen.line([(-5, 1290), (1085, 1290)], INK, 7)
    for i in range(-3, 13):
        pen.line([(540 + (i * 120 - 540) * 1.0, 1293), (540 + (i * 120 - 540) * 1.55, 1610)], "#AFAAA0", 4)
    pen.line([(-5, 1420), (1085, 1420)], "#AFAAA0", 4)
    pen.d.rectangle(pen.box(0, 1600, 1080, 1636), fill=rgba("#B9B4A9"))
    pen.line([(-5, 1600), (1085, 1600)], INK, 6)
    pen.d.rectangle(pen.box(0, 1636, 1080, 1920), fill=rgba("#66727E"))
    pen.line([(-5, 1636), (1085, 1636)], INK, 6)
    for i in range(6):
        x = 60 + i * 190
        pen.poly([(x, 1670), (x + 100, 1670), (x + 80, 1925), (x - 50, 1925)], "#F4F6F8")


def _paint_mound(pen):
    """Grassy hill in the foreground that the kid stands on (transparent above it)."""
    top = lambda x: 1268 + 361 * (1 - math.sqrt(max(0.0, 1 - ((x - 540) / 960) ** 2)))
    edge = [(x, top(x)) for x in range(-20, 1101, 20)]
    pen.poly(edge + [(1100, 1930), (-20, 1930)], "#5DB455")
    pen.poly([(x, y + 4) for x, y in edge] + [(x, y + 34) for x, y in reversed(edge)], "#7CCB6C")
    pen.line(edge, INK, 7)
    r = _rnd(11, 200)
    for i in range(46):
        x, f = r[i] * 1080, r[i + 50]
        y = top(x) + 60 + f * (1900 - top(x) - 60)
        s = 0.8 + 0.9 * f
        pen.line([(x - 9 * s, y - 15 * s), (x, y), (x + 1 * s, y - 20 * s)], "#3F9441", 4 * s)
        pen.line([(x, y), (x + 11 * s, y - 13 * s)], "#3F9441", 4 * s)
        if i % 3 == 0:
            for a in range(5):
                pen.ellipse(x + 34 * s + 8 * s * math.cos(a * 1.257), y - 12 * s + 8 * s * math.sin(a * 1.257), 6 * s, 6 * s,
                            ("#FFFFFF", "#FFE27A", "#F9A8C6")[i % 9 // 3])
            pen.ellipse(x + 34 * s, y - 12 * s, 5 * s, 5 * s, "#F2B632")


def _paint_plain(pen):
    """Plain bright backdrop: pale yellow with soft rays."""
    pen.d.rectangle(pen.box(0, 0, 1080, 1920), fill=rgba("#FFF1C9"))
    for i in range(0, 24, 2):
        a0, a1 = math.radians(i * 15), math.radians(i * 15 + 15)
        pen.poly([(540, 822), (540 + 2400 * math.cos(a0), 822 + 2400 * math.sin(a0)),
                  (540 + 2400 * math.cos(a1), 822 + 2400 * math.sin(a1))], "#FFE9AE")


def _tiny_galaxies(pen, n, seed, x0, y0, x1, y1, strength=1.0, big=22):
    r = _rnd(seed, n * 6 + 6)
    tones = ("#FFE3A3", "#BFD8FF", "#F7B8D8", "#C9B6FF", "#A8F0E4", "#FFFFFF")
    base = "#1C2550"
    for i in range(n):
        a, b, c, d, e, f = r[i * 6:i * 6 + 6]
        x, y, s = x0 + a * (x1 - x0), y0 + b * (y1 - y0), 5 + big * c ** 2.5
        tone = _mix(base, tones[int(d * 5.99)], strength)
        if c < 0.45:
            pen.ellipse(x, y, 1.5 + 3 * e, 1.5 + 3 * e, tone)
            continue
        img, lp = sub_layer(s * 4, s * 4, pen.ss)
        sq = 0.35 + 0.6 * e
        lp.ellipse(0, 0, s * 1.4, s * 1.4 * sq, _mix(base, tones[int(d * 5.99)], 0.38 * strength))
        for arm in (0, math.pi):
            lp.line([(s * 1.3 * q / 9 * math.cos(arm + q * 0.42), s * 1.3 * sq * q / 9 * math.sin(arm + q * 0.42))
                     for q in range(1, 10)], tone, max(1.5, s * 0.2))
        lp.ellipse(0, 0, s * 0.36, s * 0.36 * max(sq, 0.6), _mix(tone, "white", 0.6 * strength))
        paste_rotated(pen, img, x, y, f * 180)


def _paint_dim(pen):
    """Space beyond what we can see: the same kind of galaxies, just dim."""
    pen.d.rectangle(pen.box(0, 0, 1080, 1920), fill=rgba("#1A2138"))
    _tiny_galaxies(pen, 230, 77, 0, 0, 1080, 1920, 0.42)


@lru_cache(maxsize=2)
def _bubble_masks(n, fade0=0.80, glow=0.45):
    """(alpha, glow) of the glowing bubble, n x n: full inside, fading softly to nothing from fade0 to the rim (no hard edge)."""
    import numpy as np
    v = (np.arange(n) + 0.5) / n * 2 - 1
    d = np.sqrt(v[None, :] ** 2 + v[:, None] ** 2)
    u = np.clip((d - fade0) / (1 - fade0), 0, 1)
    a = 1 - u * u * (3 - 2 * u)
    g = np.exp(-((d - 0.87) / 0.075) ** 2) * glow
    return Image.fromarray((a * 255).astype("uint8")), Image.fromarray((g * 255).astype("uint8"))


@lru_cache(maxsize=24)
def _tex(kind, path=None):
    """A still, ready for _blit (premultiplied when see-through). Drawn once per run."""
    return _pm(_tex_raw(kind, path))


@lru_cache(maxsize=4)
def _tex_raw(kind, path=None):
    if kind in PAINT:
        im, pen = _sheet(1080, 1920, 2.0)
        PAINT[kind](pen)
        return im if kind in SEE_THROUGH else im.convert("RGB")
    if kind == "endless":
        sl = _slots(PILE_X0, PILE_Y0 + 60, PILE_X1, PILE_Y1 - 10, 540, 822)
        return _pile_sheet(sl, (PILE_X0, PILE_Y0, PILE_X1, PILE_Y1))
    if kind == "photo_disc":                       # cut-out disc of a photo: path|cx|cy|r (fractions of the width)
        f, cx, cy, r = path.split("|")
        im = Image.open(REPO / f).convert("RGB")
        cx, cy, r = (float(v) * im.width for v in (cx, cy, r))
        im = im.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((2200, 2200), Image.LANCZOS)
        im = ImageEnhance.Brightness(im).enhance(1.04)
        m = Image.new("L", (4400, 4400), 0)
        ImageDraw.Draw(m).ellipse([4, 4, 4395, 4395], fill=255)
        im.putalpha(m.reduce(2))
        return im
    if kind in ("cosmos", "cosmos_photo"):
        n = 1500 if kind == "cosmos" else 3000
        if kind == "cosmos":
            im, pen = _sheet(1000, 1000, 1.5, "#1C2550", -500, -500)
            _tiny_galaxies(pen, 330, 12, -490, -490, 490, 490, 1.0, 26)
            im = im.convert("RGB")
        else:
            im = Image.open(REPO / path).convert("RGB").resize((n, n), Image.LANCZOS)
            im = im.point([int(min(255, 16 + 255 * (v / 255) ** 0.72 * 1.12)) for v in range(256)] * 2 +
                          [int(min(255, 28 + 255 * (v / 255) ** 0.72 * 1.12)) for v in range(256)])
        a, g = _bubble_masks(n) if kind == "cosmos" else _bubble_masks(n, 0.70, 0.07)   # photo: hardly any rim
        im = Image.composite(Image.new("RGB", im.size, "#9FE4FF"), im, g)
        im.putalpha(a)
        return im
    im, pen = _sheet(1000, 1000, 1.6, None, -500, -500)        # things that shrink into the marble: radius 490
    if kind == "earth":                                         # cartoon Earth, same view as the Apollo 17 photo
        pen.ellipse(0, 0, 490, 490, "#3F8FDB", 14)
        ov = pen.overlay()
        for pts in ([(-210, -350), (-90, -430), (0, -440), (30, -330), (70, -300), (130, -300), (100, -220), (30, -110), (20, -20),
                     (-20, 50), (-40, 110), (-110, 110), (-150, 20), (-190, -30), (-210, -110), (-320, -120), (-400, -200),
                     (-350, -290)],
                    [(10, -450), (150, -410), (170, -350), (70, -320), (30, -390)], [(75, -30), (100, -90), (110, -40), (85, 20)]):
            ov.poly(pts, "#5BBF6A", 0)
            ov.line(pts + pts[:1], INK, 9)
        ov.poly(ellipse_pts(0, 0, 480, 480, 48, 132, 30) + [(-200, 330), (-60, 350), (60, 320), (190, 345)], "white", 8)
        for x, y, s in ((-230, 170, 1.1), (230, 120, 1.2), (190, -190, 0.9), (-290, -20, 0.7), (50, 240, 0.9)):
            for dx, r in ((-60, 26), (0, 38), (60, 28)):
                ov.ellipse(x + dx * s, y, r * 1.5 * s, r * s, "white", alpha=0.95)
        keep = Image.new("L", im.size, 0)
        ImageDraw.Draw(keep).ellipse(pen.box(-478, -478, 478, 478), fill=255)
        ov.img.putalpha(ImageChops.multiply(ov.img.getchannel("A"), keep))
        pen.merge(ov)
    elif kind == "solar":
        pen.ellipse(0, 0, 490, 490, "#25305C", 14)
        r = _rnd(3, 120)
        for i in range(55):
            a, q = r[i] * 6.283, 470 * math.sqrt(r[i + 60])
            pen.ellipse(q * math.cos(a), q * math.sin(a), 3.5, 3.5, "white", alpha=0.8)
        for q in (120, 185, 250, 320, 390, 450):
            pen.ellipse(0, 0, q, q, None, 6, "#8FA3D9")
        pen.ellipse(0, 0, 66, 66, "#FFD23F", 9)
        for q, deg, s, c in ((120, 210, 17, "#C9B59A"), (185, 320, 25, "#3B7DD8"), (250, 100, 23, "#D9412B"), (320, 235, 48, "#E3A56B"),
                             (390, 20, 40, "#F0D084"), (450, 140, 30, "#5EC8F2")):
            x, y = q * math.cos(math.radians(deg)), q * math.sin(math.radians(deg))
            if q == 390:
                pen.poly(ellipse_pts(x, y, 68, 18, 0, 360), "#C9A45A", 5)
            pen.ellipse(x, y, s, s, c, 7)
            pen.ellipse(x - s * 0.3, y - s * 0.35, s * 0.25, s * 0.18, "white", alpha=0.85)
    elif kind == "galaxy":                                      # drawn spiral seen at a slant, long axis vertical
        big, bp = _sheet(1000, 1000, 1.6, None, -500, -500)
        bp.ellipse(0, 0, 490, 490, "#39347A", 14)
        bp.ellipse(0, 0, 400, 400, "#4A4596")
        for w, c in ((104, "#8E83E0"), (56, "#C6CCFF")):
            for arm in range(4):
                bp.line([((50 + 375 * q / 40) * math.cos(arm * math.pi / 2 + q * 0.085),
                          (50 + 375 * q / 40) * math.sin(arm * math.pi / 2 + q * 0.085)) for q in range(41)], c,
                        w * (0.75 if arm % 2 else 1.0))
        bp.ellipse(0, 0, 135, 135, "#FFE08A", 0)
        bp.ellipse(0, 0, 82, 82, "#FFF6D2")
        r = _rnd(21, 300)
        for i in range(120):
            a, q = r[i] * 6.283, 130 + 330 * r[i + 130]
            bp.ellipse(q * math.cos(a), q * math.sin(a), 4 + 4 * r[(i * 7) % 300], 4 + 4 * r[(i * 7) % 300], "white")
        big = big.resize((int(1600 * 0.5), 1600), Image.LANCZOS)
        im.alpha_composite(big, (400, 0))
        im = im.rotate(-19.1, resample=Image.BICUBIC)           # leans like the line New York - Miami on the map
    return im


SEE_THROUGH = ("pavement", "mound")                         # stills that cover only the lower part of the frame
PAINT = {"mound": _paint_mound, "park": _paint_park, "map": _paint_map, "city": _paint_city, "pavement": _paint_pavement, "plain": _paint_plain,
         "dim": _paint_dim}


class _CV:
    """What _blit needs, taken from a FramePen."""
    def __init__(self, pen):
        self.img, self.ss = pen.img, pen.ss


def draw_still(pen, el, p, t, ts, tg):
    """Full-frame drawn backdrop, painted once and then only slid / zoomed. kind: park | map | city | pavement, mound (lower
    part only: list them after the big things, before the kid) | plain | dim (space beyond the bubble). x, y (k) = slide offset in px, zoom (k) about `about` [540, 1290],
    alpha (k). A slide in x shows a dark edge line. Pins on the map: use cartoon.map_pt(lon, lat)."""
    x, y, z = smooth(el.get("x", 0), ts), smooth(el.get("y", 0), ts), max(1.0, smooth(el.get("zoom", 1.0), ts, 1.0))
    ax, ay = el.get("about", [540, 1290])
    _blit(_CV(pen), _tex(el["kind"]), x + ax - ax * z, y + ay - ay * z, z, 2.0, smooth(el.get("alpha", 1.0), ts, 1.0))
    if abs(x) > 1 and el["kind"] not in SEE_THROUGH:
        ex = x if x > 0 else x + sm.W
        pen.line([(ex, -10), (ex, sm.H + 10)], INK, 10)


SWAP_DUR = 1.0


def _swap_state(el, ts):
    x, y, r = smooth(el["x"], ts), smooth(el["y"], ts), smooth(el["r"], ts)
    if el.get("shrink") is not None:
        u = max(0.0, min(1.0, (ts - el["shrink"]) / SWAP_DUR))
        u = u * u * (3 - 2 * u)
        tx, ty = el.get("to", [540, 822])
        r1 = MARBLE_R * 0.9
        rr = r * (r1 / r) ** u                                  # steady zoom towards one fixed point
        w = (r - rr) / max(r - r1, 1e-6)
        x, y, r = x + (tx - x) * w, y + (ty - y) * w, rr
        if u >= 1:
            return None
    return x, y, r


def draw_swap(pen, el, p, t, ts, tg):
    """The signature move: a huge thing shrinks into the orange marble. kind: earth | solar | galaxy | cosmos (glowing
    bubble with a soft rim). x, y, r (k) = centre and radius; shrink = second it starts (always takes SWAP_DUR = 1 s);
    to = marble centre; add the same landing time as `burst` on the marble. `photo` + `mix` (k, 0-1) cross-fade to a real
    photo: for earth "path|cx|cy|r" (disc in fractions of the photo width), for cosmos a path. List it before the kid."""
    st = _swap_state(el, ts)
    if not st:
        return
    x, y, r = st
    if p < 1 and el.get("anim", "none") == "pop":
        r *= back(p)
    if r < 2:
        return
    kind = el["kind"]
    cos = kind == "cosmos"
    mix = smooth(el.get("mix", 0), ts) if el.get("photo") else 0.0
    layers = []
    if mix < 1:
        layers.append((_tex(kind), 500 if cos else 490, 1.0))
    if mix > 0:
        layers.append((_tex("cosmos_photo" if cos else "photo_disc", el["photo"]), None, mix))
    for tex, unit, a in layers:
        half = tex.width / 2
        z = r / (half if unit is None or cos else 490 * tex.width / 1000)        # frame px per texture px
        _blit(_CV(pen), tex, x - half * z, y - half * z, z, 1.0, a)


def _toss(toss, ts):
    """(marble dy, hand dy) of a throw-and-catch. toss = [[start s, height px, air time s], ...]."""
    m = h = 0.0
    for s, high, air in toss or []:
        u = (ts - s) / air
        if 0 <= u < 1:
            m -= high * 4 * u * (1 - u)
            h -= 16 * math.sin(math.pi * min(1.0, u * 3))              # follow-through of the hand
        elif 0 <= ts - s - air < 0.24:
            d = 20 * math.sin(math.pi * (ts - s - air) / 0.24)         # the catch: hand and marble give a little
            m, h = m + d, h + d
    return m, h


def draw_marble(pen, el, p, t, ts, tg):
    """One marble, always radius 42 on screen (MARBLE_R). x, y (k), color accent, glow (k, 0-1: warm halo that pulses),
    burst = second(s) of the little "pop" strokes when something has shrunk into it. In the kid's hand (pose "marble"):
    x = kid x + 0.274 h, y = kid y - 0.952 h. toss = [[start s, height px, air time s], ...]: thrown up and caught again (give
    the kid the same `toss`)."""
    x, y = smooth(el["x"], ts), smooth(el["y"], ts) + _toss(el.get("toss"), ts)[0]
    g = smooth(el.get("glow", 0), ts)
    if g > 0.01:
        n = 1 + 0.08 * math.sin(tg * 5)
        for r, c, a in ((150, "#FFB347", 0.38), (108, "#FFD98A", 0.55), (72, "#FFF3C4", 0.85)):
            _blit(_CV(pen), _halo(c), x - r * n, y - r * n, r * n / 128, 1.0, a * g)
    _blit(_CV(pen), _marble_tex(el.get("color", "accent")), x - 44, y - 44, 1.0, 4.0)
    bs = el.get("burst", [])
    for b in bs if isinstance(bs, list) else [bs]:
        u = (ts - b) / 0.45
        if 0 <= u < 1:
            r0, r1 = 56 + 50 * ease(u), 66 + 74 * ease(min(1, u * 1.6))
            for i in range(10):
                a = i * math.pi / 5 + 0.3
                q = [(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))]
                pen.oline(q, "accent" if i % 2 else "white", 9 * (1 - u) + 1, 3.5)


@lru_cache(maxsize=4)
def _marble_tex(c):
    im, pen = _sheet(88, 88, 4.0, None, -44, -44)
    _marble_art(pen, 0, 0, col(c))
    return _pm(im)


@lru_cache(maxsize=8)
def _halo(c):
    g = Image.radial_gradient("L")
    im = Image.new("RGBA", g.size, rgba(c))
    im.putalpha(g.point(lambda v: int(255 * max(0.0, 1 - v / 180) ** 1.2)))
    return _pm(im)


def _marble_box(el):
    m, up = MARBLE_R + 2, max([k[1] for k in el.get("toss") or []] or [0])
    return _moving_box(el, lambda x, y, _: (x - m, y - m - up, x + m, y + m), "_")


def draw_pile(pen, el, p, t, ts, tg):
    """Plain grey-blue marbles, same size as the orange one, drawn once to stills. mode "heap": exactly `count` (250)
    marbles fall in as ragged chunks between `drop` = [first, last landing second]; `fill` = second at which the rest of
    the frame fills up from above. mode "endless": the whole frame, slid by x, y (k), darkened by dim (k). (cx, cy) =
    slot of the orange marble (list a `marble` after the pile)."""
    cv = _CV(pen)
    if el.get("mode", "heap") == "endless":
        x, y, dim = smooth(el.get("x", 0), ts), smooth(el.get("y", 0), ts), smooth(el.get("dim", 0), ts)
        _blit(cv, _tex("endless") if dim <= 0 else _dimmed(round(dim * 25)), PILE_X0 + x, PILE_Y0 + y)
        return
    parts, landed, rest = _heap(el.get("count", 250), el.get("cx", 540), el.get("cy", 822), 10)
    d, down, moving = el.get("drop"), -1, []
    for i in range(len(parts)):
        dy = _fall(ts, d[0] + (d[1] - d[0]) * i / (len(parts) - 1)) if d else 0.0
        if dy == 0.0 and down == i - 1:
            down = i
        elif dy is not None:
            moving.append((parts[i], dy))
    if el.get("fill") is not None:
        dy = _fall(ts, el["fill"])
        if dy is not None:
            moving.append((rest, dy))
    for (im, x, y), dy in ([(landed[down], 0.0)] if down >= 0 else []) + moving:
        _blit(cv, im, x, y + dy)


@lru_cache(maxsize=12)
def _dimmed(n):
    im = _tex_raw("endless")
    a = im.getchannel("A")
    im = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, "#22304A"), n / 25)
    im.putalpha(a)
    return _pm(im)


def _fall(ts, land):
    """Height offset of something that falls from above and lands at `land` with one small bounce (None = not yet)."""
    u = ts - land
    if u < -0.45:
        return None
    if u < 0:
        return -2000 * (1 - ((u + 0.45) / 0.45) ** 2)
    return -14 * math.sin(math.pi * u / 0.16) if u < 0.16 else 0.0


def draw_sundisc(pen, el, p, t, ts, tg):
    """Real Sun photo cut out to a disc of diameter d with a warm glow, standing on y (its bottom); drops in from above and
    bounces over `dur` (0.7), `out` shrinks it. photo = "path|cx|cy|r" (disc in fractions of the photo width)."""
    x, y, d = el["x"], el["y"], el["d"]
    z = 1.0
    if p < 1:
        if el.get("out") and ts > el.get("settled", 1e9):
            z = max(0.03, back(p))
        else:                                                    # fall, then two shrinking bounces
            q = p
            y -= (1 - (q / 0.45) ** 2) * (y + 60) if q < 0.45 else (
                90 * math.sin(math.pi * (q - 0.45) / 0.33) if q < 0.78 else 26 * math.sin(math.pi * (q - 0.78) / 0.22))
    r = d / 2 * z
    cy = y - r
    n = 1 + 0.025 * math.sin(tg * 4)
    _blit(_CV(pen), _halo("#FFC23D"), x - 1.45 * r * n, cy - 1.45 * r * n, 1.45 * r * n / 128, 1.0, 0.95)
    _blit(_CV(pen), _sun_small(el["photo"]), x - r, cy - r, r / 450, 1.0)


@lru_cache(maxsize=2)
def _sun_small(photo):
    return _tex("photo_disc", photo).resize((900, 900), Image.LANCZOS)


def draw_grownup(pen, el, p, t):
    """A grown-up, exactly h px tall from sole (y) to hair top. x, y, h 440, level = px to draw a dashed "same height" line
    to the left from the top of the head, flip."""
    h, x, y = el.get("h", 440), el["x"], el["y"]
    u = h / 100
    ow = 1.15 * u
    X, Y = (lambda v: x + (-v if el.get("flip") else v) * u), (lambda v: y + v * u)
    if el.get("level"):
        n = int(el["level"] // 34)
        for i in range(n):
            a = x + 14 * u - i * 34
            pen.oline([(a, Y(-100)), (a - 17, Y(-100))], "white", 8, 3.5)
    pen.ellipse(X(0), Y(-0.5), 15 * u, 1.6 * u, "#000000", alpha=0.3)
    for s in (-1, 1):
        pen.oline([(X(s * 4), Y(-46)), (X(s * 5), Y(-5))], "navy", 7 * u, ow)
        pen.rrect(X(s * 5.5) - 5 * u, Y(-5), X(s * 5.5) + 5 * u, Y(0), 2 * u, "#5A3A22", ow * 0.8)
    pen.oline([(X(-9), Y(-74)), (X(-17), Y(-62)), (X(-10), Y(-51))], "teal", 5 * u, ow)         # hand on hip
    pen.oline([(X(9), Y(-74)), (X(14), Y(-61)), (X(14.5), Y(-49))], "teal", 5 * u, ow)
    pen.ellipse(X(14.5), Y(-47), 2.7 * u, 2.7 * u, "skin", ow * 0.8)
    pen.rrect(x - 10.5 * u, Y(-79), x + 10.5 * u, Y(-43), 4.5 * u, "teal", ow)
    pen.rrect(x - 10.5 * u, Y(-46.5), x + 10.5 * u, Y(-42.5), 1 * u, "#5A3A22", ow * 0.7)
    pen.poly([(X(-4), Y(-79)), (X(4), Y(-79)), (X(0), Y(-73))], "skin", ow * 0.7)
    pen.ellipse(X(0), Y(-88.5), 9.4 * u, 9.8 * u, "skin", ow)
    pen.poly(ellipse_pts(X(0), Y(-90), 9.9 * u, 10 * u, 180, 360, 30) +
             [(x + 6 * u, Y(-92)), (x, Y(-94)), (x - 6 * u, Y(-91.5))], "#5A3A22", ow)
    for s in (-3.2, 3.2):
        pen.ellipse(X(s), Y(-87.5), 1.05 * u, 1.3 * u, INK)
    pen.arc(X(0), Y(-84.6), 3.2 * u, 2.2 * u, 20, 160, INK, 0.9 * u)


def draw_pin(pen, el, p, t):
    """Map pin without text; the tip is exactly at (x, y). size 90 = height, color red."""
    x, y, s = el["x"], el["y"], el.get("size", 90)
    r = s * 0.31
    cy = y - s + r
    pen.ellipse(x, y, s * 0.16, s * 0.06, "#000000", alpha=0.3)
    for g, c in ((6, INK), (0, el.get("color", "red"))):
        rr = r + g
        pen.poly([(x - rr * 0.93, cy + rr * 0.4), (x + rr * 0.93, cy + rr * 0.4), (x, y + g * 0.6)], c)
        pen.ellipse(x, cy, rr, rr, c)
    pen.ellipse(x, cy, r * 0.42, r * 0.42, "white", 4)


def draw_jar(pen, el, p, t):
    """Imagined marble jar: x, y (bottom centre), w 400, h 480. Dashed outline, faint fill, pale marbles, big question mark."""
    x, y, w, h = el["x"], el["y"], el.get("w", 400), el.get("h", 480)
    x0, x1, y0 = x - w / 2, x + w / 2, y - h
    gl = pen.overlay()
    gl.rrect(x0, y0 + 60, x1, y, 60, "#DCE7EE")
    for a, b, i, j in _slots(x0 + 48, y0 + 0.5 * h, x1 - 48, y - 50, x, y - 52):
        gl.ellipse(a, b, MARBLE_R - 3, MARBLE_R - 3, "#C3D1DC", 3, "#9AACBA")
    pen.merge(gl, 0.7)

    def dash(pts, on=26, off=18):
        run, seg_, draw_on = 0.0, [pts[0]], True
        for a, b in zip(pts, pts[1:]):
            run += math.hypot(b[0] - a[0], b[1] - a[1])
            seg_.append(b)
            if run >= (on if draw_on else off):
                if draw_on:
                    pen.line(seg_, "#5B6573", 8)
                run, seg_, draw_on = 0.0, [b], not draw_on

    def fine(pts):
        out = []
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 3))
            out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        return out + [pts[-1]]
    R = 60
    body = (ellipse_pts(x0 + R, y0 + 60 + R, R, R, 270, 180, 12) + ellipse_pts(x0 + R, y - R, R, R, 180, 90, 12) +
            ellipse_pts(x1 - R, y - R, R, R, 90, 0, 12) + ellipse_pts(x1 - R, y0 + 60 + R, R, R, 0, -90, 12))
    dash(fine(body))
    lid = [(x0 + 50, y0 + 56), (x0 + 50, y0 + 6), (x1 - 50, y0 + 6), (x1 - 50, y0 + 56), (x0 + 50, y0 + 56)]
    dash(fine(lid))
    pen.text("?", x, y - h * 0.42, h * 0.52, "white", 13, "#5B6573")


def draw_streaks(pen, el, p, t, ts, tg):
    """Light streaks that fly in to (x, y) from all around: at/until, n 16, r 1100 = start distance, period 0.75."""
    n, R, per = el.get("n", 16), el.get("r", 1100), el.get("period", 0.75)
    q = _rnd(33, n * 2)
    for i in range(n):
        u = (ts - el.get("start", 0)) / per - q[i] * 0.9
        if u < 0:
            continue
        u %= 1.0
        a = 2 * math.pi * (i + 0.6 * q[i + n]) / n
        d0 = 95 + R * (1 - u) ** 1.4
        d1 = d0 + 40 + 190 * (1 - u)
        al = min(1.0, u * 5) * min(1.0, p * 3)
        for w, c, k in ((13, "#FFD98A", 0.4), (5, "#FFFFFF", 0.95)):
            pen.line([(el["x"] + d0 * math.cos(a), el["y"] + d0 * math.sin(a)),
                      (el["x"] + d1 * math.cos(a), el["y"] + d1 * math.sin(a))], c, w, alpha=al * k)


for _n, (_f, _b) in {"still": (draw_still, None), "swap": (draw_swap, None), "pile": (draw_pile, None),
                     "streaks": (draw_streaks, None), "marble": (draw_marble, _marble_box),
                     "sundisc": (draw_sundisc, lambda el: (el["x"] - el["d"] / 2, el["y"] - el["d"], el["x"] + el["d"] / 2,
                                                          el["y"]))}.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)
SPECS["grownup"] = dict(bbox=lambda el: (el["x"] - max(0.21 * el.get("h", 440), el.get("level", 0)), el["y"] - 1.03 * el.get("h", 440),
                                        el["x"] + 0.21 * el.get("h", 440), el["y"] + 0.03 * el.get("h", 440)),
                        draw=draw_grownup, anim="slide_left", anchor=_feet)
SPECS["pin"] = dict(bbox=lambda el: (el["x"] - 0.42 * el.get("size", 90), el["y"] - 1.1 * el.get("size", 90),
                                     el["x"] + 0.42 * el.get("size", 90), el["y"] + 10), draw=draw_pin, anim="slide_down", anchor=_feet)
SPECS["jar"] = dict(bbox=lambda el: (el["x"] - el.get("w", 400) / 2 - 8, el["y"] - el.get("h", 480) - 4,
                                     el["x"] + el.get("w", 400) / 2 + 8, el["y"] + 8), draw=draw_jar, anim="slide_up", anchor=_feet)
sm.DRAW.update({t: draw_element for t in ("grownup", "pin", "jar")})


# ---- Ep20 straight-line-forever props: a rocket with the kid in its window + the ORANGE TRAIL LINE, and space to fly
# through. Same speed rule as Ep19: big art is painted once (`_tex20`) and only moved / scaled / turned; the star field is a
# cached gradient plus a few dozen dots. (k) = number or keyframes [[s, v], ...], played with glide() (no stop at each key).
TRAIL_W = 17                        # the trail line: the same on-screen thickness in every scene, whatever the ship size
SHIP_U = 108.0                      # ship length in its own units (nose -58, nozzle +50)
WINDOW = (0, -3, 24)                # porthole centre x, y and glass radius, ship units


def glide(v, ts, default=0.0):
    """Keyframes [[s, v], ...] as one smooth motion: monotone cubic, never overshoots, eases only at the two ends."""
    if not isinstance(v, list):
        return default if v is None else v
    if len(v) < 3:
        return smooth(v, ts, default)
    if ts <= v[0][0]:
        return v[0][1]
    if ts >= v[-1][0]:
        return v[-1][1]
    h = [b[0] - a[0] for a, b in zip(v, v[1:])]
    d = [(b[1] - a[1]) / max(q, 1e-6) for a, b, q in zip(v, v[1:], h)]
    m = [0.0] * len(v)
    for i in range(1, len(v) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = next(i for i in range(len(h)) if ts < v[i + 1][0])
    u = (ts - v[i][0]) / h[i]
    return ((1 + 2 * u) * (1 - u) ** 2 * v[i][1] + u * (1 - u) ** 2 * h[i] * m[i]
            + u * u * (3 - 2 * u) * v[i + 1][1] + u * u * (u - 1) * h[i] * m[i + 1])


def spline(ctrl, n=160):
    """Catmull-Rom curve through the control points, resampled to n + 1 points at equal distances."""
    c = [tuple(q) for q in ctrl]
    if len(c) == 2:
        return [(_lerp(c[0][0], c[1][0], i / n), _lerp(c[0][1], c[1][1], i / n)) for i in range(n + 1)]
    q = [c[0]] + c + [c[-1]]
    raw = []
    for a, b, d, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(16):
            u = i / 16
            raw.append(tuple(0.5 * (2 * b[k] + (d[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * d[k] - e[k]) * u * u
                                    + (3 * b[k] - a[k] - 3 * d[k] + e[k]) * u ** 3) for k in (0, 1)))
    raw.append(c[-1])
    run = [0.0]
    for a, b in zip(raw, raw[1:]):
        run.append(run[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n + 1):
        s = run[-1] * i / n
        while j < len(raw) - 2 and run[j + 1] < s:
            j += 1
        w = (s - run[j]) / max(run[j + 1] - run[j], 1e-9)
        out.append((_lerp(raw[j][0], raw[j + 1][0], w), _lerp(raw[j][1], raw[j + 1][1], w)))
    return out


@lru_cache(maxsize=16)
def _spline_c(key):
    return spline(json.loads(key))


# -- space backdrop
SKY = {"blue": ("#16286E", "#5B86DA"), "dark": ("#0D1433", "#3B4F92")}      # top, bottom (lighter under the subtitles)


@lru_cache(maxsize=12)
def _sky(mix16, w, h):
    top, bot = (_mix(SKY["blue"][i], SKY["dark"][i], mix16 / 16) for i in (0, 1))
    col1 = Image.new("RGB", (1, 256))
    for i in range(256):
        col1.putpixel((0, i), rgba(_mix(top, bot, min(1.0, i / 255 / 0.8) ** 1.25))[:3])
    return col1.resize((w, h), Image.BILINEAR)


def draw_space(pen, el, p, t, ts, tg):
    """Drawn star field (backdrop). dark (k) 0 = bright deep blue, 1 = dark. sx, sy (k, linear) = how far the near stars have
    slid in px (they wrap, so any distance works); n 70 stars; streak (k) = star streak length in px (light speed);
    zoom (k) > 1 = stars pushed away from the centre (pull-back: 2 -> 1). Stars are faint behind the subtitles."""
    w, h = pen.img.size
    pen.img.paste(_sky(int(round(16 * glide(el.get("dark", 0), ts))), w, h), (0, 0))
    n, z, st = el.get("n", 70), glide(el.get("zoom", 1.0), ts), glide(el.get("streak", 0), ts)
    sx, sy = keyed(el.get("sx", 0), ts), keyed(el.get("sy", 0), ts)
    r = _rnd(el.get("seed", 5), n * 4)
    W, H = sm.W + 120, sm.H + 120
    for i in range(n):
        a, b, c, d = r[i * 4:i * 4 + 4]
        dep = 0.3 + 0.7 * c ** 2
        x = (a * W + sx * dep) % W - 60
        y = (b * H + sy * dep) % H - 60
        x, y = 540 + (x - 540) * z, 860 + (y - 860) * z
        if not (-60 < x < sm.W + 60 and -400 < y < sm.H + 400):
            continue
        q = 2.2 + 4.6 * c ** 2
        al = 0.95 * (0.22 if 1370 < y < 1590 else 1.0)
        tone = ("#FFFFFF", "#FFF1B8", "#CFE4FF")[int(d * 2.99)]
        if st > 6:
            pen.line([(x, y - st * dep / 2), (x, y + st * dep / 2)], tone, q * 1.5, alpha=al * 0.8)
        elif q > 5.4 and al > 0.5:                                    # a few four-pointed ones
            k = q * 2.3
            pen.poly([(x, y - k), (x + q * 0.55, y - q * 0.55), (x + k, y), (x + q * 0.55, y + q * 0.55), (x, y + k),
                      (x - q * 0.55, y + q * 0.55), (x - k, y), (x - q * 0.55, y - q * 0.55)], tone, alpha=al)
        else:
            pen.ellipse(x, y, q, q, tone, alpha=al)


# -- the ship
def _pilot(pen, X, Y, u, face="smile", lean=False, wave=0.0):
    """The beanie kid's head and shoulders; X, Y map ship units to pen points, u = pen px per unit. All fills are opaque."""
    ow = 1.7 * u
    skin, red, jac = col("skin"), col("red"), col("blue")
    pen.rrect(X(-17), Y(17), X(17), Y(44 if not lean else 34), 7 * u, jac, ow)
    if lean:                                                          # one arm on the rim, the other waves
        pen.oline([(X(-15), Y(22)), (X(-25), Y(27)), (X(-21), Y(36))], jac, 7 * u, ow)
        pen.ellipse(X(-20), Y(36), 4.6 * u, 4.6 * u, skin, ow * 0.8)
        a = math.radians(158 + 24 * wave)
        ex, ey = 32, 13
        hx, hy = ex + 17 * math.sin(a), ey + 17 * math.cos(a)
        pen.oline([(X(15), Y(23)), (X(ex), Y(ey)), (X(hx), Y(hy))], jac, 7 * u, ow)
        pen.ellipse(X(hx), Y(hy), 4.8 * u, 4.8 * u, skin, ow * 0.8)
    pen.ellipse(X(0), Y(5), 14 * u, 14 * u, skin, ow)
    pen.rrect(X(-13), Y(15.5), X(13), Y(22), 3 * u, red, ow)
    pen.poly(ellipse_pts(X(0), Y(-2), 14.8 * u, 12 * u, 180, 360, 30), red, ow)
    pen.rrect(X(-15.6), Y(-5.5), X(15.6), Y(1.2), 3.2 * u, "darkred", ow)
    pen.ellipse(X(0), Y(-14.5), 4.4 * u, 4.4 * u, red, ow * 0.9)
    dx, dy = {"up": (0, -1.6), "right": (2.2, 0), "left": (-2.2, 0)}.get(face, (0, 0))
    ey = 7.6 + dy
    for side in (-1, 1):
        ex = side * 4.9 + dx
        pen.ellipse(X(side * 8.4), Y(12), 2.4 * u, 1.6 * u, _mix("skin", "pink", 0.6))
        if face == "brace" or (face == "peek" and side < 0):         # squeezed shut: > <
            pen.line([(X(ex - 2.4 * side), Y(ey)), (X(ex + 2.4 * side), Y(ey - 2.4))], INK, 1.3 * u)
            pen.line([(X(ex - 2.4 * side), Y(ey)), (X(ex + 2.4 * side), Y(ey + 2.2))], INK, 1.3 * u)
        else:
            big = 1.35 if face == "peek" else 1.0
            pen.ellipse(X(ex), Y(ey), 1.8 * u * big, 2.2 * u * big, INK)
            pen.ellipse(X(ex - 0.5), Y(ey - 0.8), 0.6 * u, 0.6 * u, "white")
    if face in ("smile", "right", "left"):
        pen.arc(X(dx * 0.6), Y(11.3), 4.6 * u, 3.6 * u, 20, 160, INK, 1.4 * u)
    elif face in ("wow", "up"):
        pen.ellipse(X(0), Y(13.2 + dy * 0.5), 2.1 * u, 2.4 * u, INK)
    elif face == "brace":
        pen.rrect(X(-4.4), Y(11.6), X(4.4), Y(15), 1.2 * u, "white", 1.1 * u)
        pen.line([(X(0), Y(11.8)), (X(0), Y(14.8))], INK, 0.8 * u)
    else:                                                             # worried, peek
        pen.line([(X(-4), Y(13.8)), (X(-1.4), Y(12.4)), (X(1.4), Y(13.8)), (X(4), Y(12.4))], INK, 1.3 * u)


SHIP_K = 11                                                           # texture px per ship unit
SHIP_BOX = 136


@lru_cache(maxsize=2)
def _ship_body(_=0):
    im, pen = _sheet(SHIP_BOX, SHIP_BOX, SHIP_K, None, -SHIP_BOX / 2, -SHIP_BOX / 2)
    ow = 2.3
    for s in (-1, 1):
        pen.poly([(s * 26, 6), (s * 42, 20), (s * 48, 48), (s * 38, 45), (s * 17, 38)], "teal", ow)
        pen.line([(s * 34, 21), (s * 40, 40)], _mix("teal", "white", 0.45), 3)
    pen.rrect(-12, 36, 12, 49, 3, "#6D7886", ow)
    half = spline([(0, -58), (13, -47), (25, -29), (32, -4), (30, 20), (19, 41)], 60)
    body = half + [(-x, y) for x, y in reversed(half)]
    pen.poly(body, "#F6F8FA")
    pen.poly([q for q in half if q[1] > -44] + [(x * 0.74, y) for x, y in reversed(half) if y > -44], "#D3DDE7")   # shade
    cap = [q for q in half if q[1] < -33]
    pen.poly(cap + [(-x, y) for x, y in reversed(cap)], "teal")
    pen.line([(-cap[-1][0], cap[-1][1]), (cap[-1][0], cap[-1][1])], INK, ow)
    pen.line([(-7, -45), (-3.5, -49)], _mix("teal", "white", 0.6), 3)
    pen.line(body + body[:1], INK, ow)
    pen.rrect(-3.6, 27, 3.6, 50, 3, "teal", ow)
    x, y, r = WINDOW
    pen.ellipse(x, y, r + 4.4, r + 4.4, "#93A1B0", ow)
    pen.ellipse(x, y, r, r, "#BFE6FF", ow * 0.8)
    return im


@lru_cache(maxsize=16)
def _ship_window(face, grip):
    """Glass disc with the kid behind it - pasted upright whatever way the ship points."""
    r = WINDOW[2]
    im, pen = _sheet(2 * r, 2 * r, SHIP_K, "#BFE6FF", -r, -r)
    _pilot(pen, lambda v: v, lambda v: v, 1.0, face)
    if grip:                                                          # both mittens on the control bar
        pen.rrect(-20, 16.2, 20, 20.2, 2, "#5B6573", 1.4)
        for s in (-1, 1):
            pen.ellipse(s * 12.5, 16.6, 4.7, 4.5, "skin", 1.5)
    pen.line(ellipse_pts(0, 0, 19.5, 19.5, 205, 238), "white", 2.4)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([10, 10, im.width - 11, im.height - 11], fill=255)
    im.putalpha(m)
    return im


@lru_cache(maxsize=24)
def _ship_sprite(face, grip, size_px, deg2, lean):
    """Whole ship, `size_px` long, turned deg2 / 2 degrees clockwise (0 = nose up)."""
    k = size_px / SHIP_U
    n = max(4, int(round(SHIP_BOX * k)))
    im = _ship_body().resize((n, n), Image.BOX if n < SHIP_BOX * SHIP_K / 2 else Image.BILINEAR)
    deg = deg2 / 2
    if deg:
        im = im.rotate(-deg, resample=Image.BICUBIC)
    if not lean:
        wx, wy = rot(WINDOW[0], WINDOW[1], 0, 0, deg)
        d = max(2, int(round(2 * WINDOW[2] * k)))
        win = _ship_window(face, grip).resize((d, d), Image.BOX if d < WINDOW[2] * SHIP_K else Image.BILINEAR)
        im.alpha_composite(win, (int(round(n / 2 + wx * k - d / 2)), int(round(n / 2 + wy * k - d / 2))))
    return im


def _step(v, ts, default):
    if not isinstance(v, list):
        return v or default
    cur = v[0][1]
    for s, x in v:
        if ts >= s:
            cur = x
    return cur


def flyer_state(el, ts):
    """(x, y, size, angle, trail points) of a flyer `ts` seconds after the line's speech start."""
    size = glide(el.get("size", 300), ts)
    if el.get("path"):
        pts = _spline_c(json.dumps(el["path"]))
        if el.get("path2"):
            m = glide(el.get("morph", 0), ts)
            if m > 0:
                pts = [(_lerp(a[0], b[0], m), _lerp(a[1], b[1], m)) for a, b in zip(pts, _spline_c(json.dumps(el["path2"])))]
        f = max(0.001, min(1.0, glide(el.get("u", 1.0), ts))) * (len(pts) - 1)
        i = min(int(f), len(pts) - 2)
        tip = (_lerp(pts[i][0], pts[i + 1][0], f - i), _lerp(pts[i][1], pts[i + 1][1], f - i))
        b = pts[max(0, i - 2)]
        ang = math.degrees(math.atan2(tip[0] - b[0], -(tip[1] - b[1])))
        return tip[0], tip[1], size, ang, pts[:i + 1] + [tip]
    x, y, ang = glide(el["x"], ts), glide(el["y"], ts), glide(el.get("angle", 0), ts)
    if el.get("trail_to"):
        end = (glide(el["trail_to"][0], ts), glide(el["trail_to"][1], ts))
    else:
        a = math.radians(ang)
        end = (x - 2600 * math.sin(a), y + 2600 * math.cos(a))
    return x, y, size, ang, [end, (x, y)]


def draw_flyer(pen, el, p, t, ts, tg):
    """The rocket and its ORANGE TRAIL LINE (always TRAIL_W thick). x, y (k) = middle of the ship, size (k) = nose to nozzle in
    px, angle (k) 0 = up, 90 = right. face = smile | wow | up | right | left | worried | brace (eyes shut) | peek, or steps
    [[s, face], ...]; grip = mittens on the controls; shake (k, px); bob (px, along the flight). lean = second from which the
    kid leans out of the window and waves. Trail: straight back out of the frame, or to `trail_to` [x (k), y (k)]; or fly along
    `path` [[x, y], ...] (smooth curve) at u (k, 0-1), and unbend it into `path2` with morph (k, 0-1). List it before the labels."""
    x, y, size, ang, tr = flyer_state(el, ts)
    pen.line(tr, INK, TRAIL_W + 9)
    pen.line(tr, "accent", TRAIL_W)
    a = math.radians(ang)
    if el.get("bob"):
        b = el["bob"] * math.sin(tg * 2.6)
        x, y = x + b * math.sin(a), y - b * math.cos(a)
    if el.get("shake"):
        q = glide(el["shake"], ts)
        x, y = x + q * math.sin(tg * 53), y + q * math.sin(tg * 41 + 1)
    u = size / SHIP_U
    L = lambda px, py: (x + (px * math.cos(a) - py * math.sin(a)) * u, y + (px * math.sin(a) + py * math.cos(a)) * u)
    f = 7 + 3 * math.sin(tg * 31) + 2 * math.sin(tg * 47)             # short blue-white flame around the line
    pen.poly([L(-10, 48), L(-8, 55 + f * 0.6), L(0, 60 + f), L(8, 55 + f * 0.6), L(10, 48)], "#8FE3FF")
    pen.poly([L(-5.5, 48), L(0, 54 + f * 0.7), L(5.5, 48)], "white")
    lean = el.get("lean") is not None and ts >= el["lean"]
    deg = int(round(ang * 2)) % 720
    spr = _ship_sprite("smile" if lean else _step(el.get("face"), ts, "smile"), bool(el.get("grip")), int(round(size * pen.ss)), deg, lean)
    pen.img.paste(spr, (int(round(x * pen.ss - spr.width / 2)), int(round(y * pen.ss - spr.height / 2))), spr)
    if lean:
        g = 0.8 + 0.42 * back(min(1.0, (ts - el["lean"]) / 0.4))
        cx, cy = L(WINDOW[0], WINDOW[1])
        _pilot(pen, lambda v: cx + v * u * g, lambda v: cy + (v - 6) * u * g, u * g, "smile", True, math.sin(tg * 7.5))


def _key_times(*vs):
    return sorted({k[0] for v in vs if isinstance(v, list) for k in v} or {0.0})


def flyer_bbox(el):
    if el.get("check") is False:
        return None
    if el.get("path"):
        st = [flyer_state(el, q) for q in _key_times(el.get("u"), el.get("size"), el.get("morph"))]
    else:
        st = [flyer_state(el, q) for q in _key_times(el["x"], el["y"], el.get("size"), el.get("angle"))]
    return (min(q[0] - 0.46 * q[2] for q in st), min(q[1] - 0.54 * q[2] for q in st),
            max(q[0] + 0.46 * q[2] for q in st), max(q[1] + 0.54 * q[2] for q in st))


# -- things painted once
def _paint_globe(pen):
    """Calm cartoon Earth, radius 490: thin borders, most detail near the top (the part seen when it is huge)."""
    pen.ellipse(0, 0, 490, 490, INK)
    pen.ellipse(0, 0, 480, 480, "#4AA3E8")
    ov = pen.overlay()
    for pts in ([(-330, -330), (-230, -400), (-120, -440), (-20, -430), (20, -370), (-40, -320), (-10, -270), (-70, -200), (-120, -120),
                 (-90, -40), (-130, -10), (-190, -80), (-260, -120), (-330, -210)],
                [(120, -455), (230, -420), (330, -340), (300, -290), (210, -300), (150, -350), (90, -400)],
                [(-60, 20), (20, 10), (80, 70), (70, 150), (10, 240), (-20, 310), (-50, 240), (-80, 130), (-100, 70)],
                [(300, -120), (400, -150), (470, -40), (440, 90), (370, 130), (330, 40), (270, -30)]):
        q = _smooth_loop(pts)
        ov.poly(q, "#6CC76F")
        ov.line(q + q[:1], "#3E9A55", 6)
    for x, y, s in ((-250, 60, 1.0), (230, -210, 1.1), (-10, -390, 0.8), (190, 240, 0.9), (-230, 290, 0.9), (-340, -140, 0.7)):
        for dx, r in ((-62, 26), (-10, 38), (50, 28)):
            ov.ellipse(x + dx * s, y, r * 1.5 * s, r * s, "#F4FAFF")
    keep = Image.new("L", pen.img.size, 0)
    ImageDraw.Draw(keep).ellipse(pen.box(-479, -479, 479, 479), fill=255)
    ov.img.putalpha(ImageChops.multiply(ov.img.getchannel("A"), keep))
    pen.merge(ov)
    pen.line(ellipse_pts(0, 0, 462, 462, 200, 255), "#A9DCFF", 12)


def _smooth_loop(pts, n=8):
    m = len(pts)
    out = []
    for i in range(m):
        a, b, c, d = (pts[(i + j) % m] for j in (-1, 0, 1, 2))
        for q in range(n):
            u = q / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3) for k in (0, 1)))
    return out


def _paint_spiral(pen):
    """Our galaxy, drawn face-on, soft blue and white (never orange), radius 490."""
    pen.ellipse(0, 0, 490, 490, INK)
    pen.ellipse(0, 0, 481, 481, "#2A3C86")
    pen.ellipse(0, 0, 410, 410, "#3750A5")
    pen.ellipse(0, 0, 300, 300, "#4A68C2")
    for w, c in ((96, "#6F93E6"), (52, "#A9C6FA"), (18, "#E3EEFF")):
        for arm in range(4):
            pts = []
            for q in range(61):
                a = arm * math.pi / 2 + q * 0.062                      # arms trail behind an anticlockwise turn
                rr = 70 + 365 * q / 60
                pts.append((rr * math.cos(a), rr * math.sin(a)))
            for i in range(0, 60, 3):
                pen.line(pts[i:i + 4], c, w * (0.8 if arm % 2 else 1.0) * (1 - 0.55 * i / 60))
    for r, c in ((140, "#A9C6FA"), (108, "#DCE9FF"), (72, "#FFFFFF")):
        pen.ellipse(0, 0, r, r, c)
    q = _rnd(21, 400)
    for i in range(150):
        a, rr = q[i] * 6.283, 150 + 315 * q[i + 150]
        s = 2.5 + 3.5 * q[(i * 7) % 400]
        pen.ellipse(rr * math.cos(a), rr * math.sin(a), s, s, "white")


GAL_TONES = ("#8FB8FF", "#F2A9D0", "#C3B1FF", "#9BE8DF", "#FFFFFF", "#FFF0A8")


def _paint_minigal(pen, tone, sq, grey):
    """One small galaxy of radius 48 with a thick outline."""
    c = _mix(tone, "#5A6484", 0.86) if grey else tone
    dark = _mix(c, "#1A2138", 0.62)
    pen.ellipse(0, 0, 49, 49 * sq, INK)
    pen.ellipse(0, 0, 44, 44 * sq, dark)
    for arm in (0, math.pi):
        pen.line([(39 * q / 12 * math.cos(arm + q * 0.34), 39 * sq * q / 12 * math.sin(arm + q * 0.34)) for q in range(2, 13)], c, 8)
    pen.ellipse(0, 0, 13, 13 * max(sq, 0.6), _mix(c, "white", 0.25 if grey else 0.75))


def _paint_wall(pen, w, h, dashed):
    if dashed:                                                        # only an outline with a question mark
        per = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)]
        for a, b in zip(per, per[1:]):
            n = max(3, int(math.dist(a, b) // 52))
            for i in range(n):
                q = [(_lerp(a[0], b[0], (i + v) / n), _lerp(a[1], b[1], (i + v) / n)) for v in (0.18, 0.82)]
                pen.oline(q, "white", 9, 3)
        pen.text("?", 0, 0, h * 0.8, "white", 10)
        return
    pen.rrect(-w / 2, -h / 2, w / 2, h / 2, 8, "#E9D9CF", 9)
    rows = max(2, round(h / 52))
    rh = (h - 18) / rows
    tones = ("#B9525A", "#A8444F", "#C6636A", "#AF4B55")
    r = _rnd(4, 200)
    for i in range(rows):
        x, k = -w / 2 + 9 - (58 if i % 2 else 0), 0
        while x < w / 2 - 12:
            x0, x1 = max(x, -w / 2 + 9), min(x + 116, w / 2 - 9)
            if x1 - x0 > 12:
                pen.rrect(x0 + 3, -h / 2 + 9 + i * rh + 3, x1 - 3, -h / 2 + 9 + (i + 1) * rh - 3, 5, tones[int(r[(i * 17 + k) % 200] * 3.99)], 3)
            x, k = x + 116, k + 1


def _paint_sign(pen):
    """Bus stop sign, 400 x 560, centre of the frame box at 0, 0."""
    pen.rrect(-9, -190, 9, 270, 6, "#AAB6C2", 5)
    pen.rrect(-70, 254, 70, 278, 8, "#6D7886", 5)
    pen.ellipse(0, -190, 82, 82, "white", 7)
    pen.ellipse(0, -190, 68, 68, "blue")
    pen.rrect(-40, -222, 40, -164, 10, "white")                       # bus
    for i in range(3):
        pen.rrect(-33 + i * 23, -213, -13 + i * 23, -193, 3, "blue")
    for s in (-1, 1):
        pen.ellipse(s * 22, -162, 10, 10, "white", 3, col("blue"))
    pen.rrect(-196, -88, 196, 12, 18, "white", 7)
    pen.text("LAST STOP?", 0, -38, 58, "ink")


@lru_cache(maxsize=48)
def _tex20(kind, *a):
    size = {"globe": (1000, 1000, 2.6), "spiral": (1000, 1000, 2.0), "minigal": (104, 104, 3.0), "sign": (420, 580, 2.0)}.get(kind)
    if kind == "wall":
        size = (a[0] + 24, a[1] + 24, 2.0)
    im, pen = _sheet(size[0], size[1], size[2], None, -size[0] / 2, -size[1] / 2)
    {"globe": _paint_globe, "spiral": _paint_spiral, "minigal": _paint_minigal, "sign": _paint_sign, "wall": _paint_wall}[kind](pen, *a)
    return im


def _disc_tex(el):
    if el["kind"] == "photo":
        im = _tex("photo_disc", el["photo"])
        return im, im.width / 2
    im = _pm_c(el["kind"])
    return im, im.width / 2 * 0.98


@lru_cache(maxsize=16)
def _pm_c(kind, *a):
    return _pm(_tex20(kind, *a))


def draw_disc(pen, el, p, t, ts, tg):
    """A round world, painted once. kind: globe (calm cartoon Earth) | spiral (our galaxy, turns `spin` deg/s anticlockwise) |
    photo ("path|cx|cy|r" in fractions of the photo width, cut out with an ink rim; needs a credit while it is in frame).
    x, y, r (k). alpha (k)."""
    x, y, r = (glide(el[k], ts) for k in ("x", "y", "r"))
    if r < 2 or x + r < 0 or x - r > sm.W or y + r < 0 or y - r > sm.H:
        return
    al = glide(el.get("alpha", 1.0), ts) * (ease(p) if el.get("anim") == "fade" else 1.0)
    if el["kind"] == "photo":
        pen.ellipse(x, y, r + 7, r + 7, INK)
    if el.get("spin"):
        n = max(8, int(round(min(2 * r / 0.98, 1000))))                 # 1 texture px per frame px is enough: _blit doubles it
        im = _pm(_spin_base(n if n > 990 or not isinstance(el["r"], list) else (n + 7) // 8 * 8).rotate(el["spin"] * tg, resample=Image.BILINEAR))
        _blit(_CV(pen), im, x - r / 0.98, y - r / 0.98, 1.0, im.width / (2 * r / 0.98), al)
        return
    im, half = _disc_tex(el)
    _blit(_CV(pen), im, x - im.width / 2 * r / half, y - im.height / 2 * r / half, 1.0, half / r, al)


@lru_cache(maxsize=40)
def _spin_base(n):
    return _tex20("spiral").resize((n, n), Image.BOX if n < 900 else Image.BILINEAR)


def disc_bbox(el):
    if el.get("check") is False:
        return None
    return _moving_box(el, lambda x, y, r: (x - r, y - r, x + r, y + r), "r")


def draw_wall(pen, el, p, t, ts, tg):
    """Cartoon brick wall w x h, centre x, y: drops in from above and bounces over `dur` (`out` lifts it away again).
    dashed = only a dashed outline with "?" (not real); puff = second at which it bursts into little clouds."""
    x, y, w, h = el["x"], el["y"], el.get("w", 960), el.get("h", 260)
    im = _pm_c("wall", w, h, bool(el.get("dashed")))
    al = 1.0
    if el.get("puff") is not None and ts > el["puff"]:
        u = (ts - el["puff"]) / 0.55
        al = max(0.0, 1 - u * 2.2)
        if u < 1:
            r = _rnd(15, 40)
            for i in range(20):
                cx, cy = x + (i / 19 - 0.5) * w * (1 + 0.16 * u), y + (r[i] - 0.5) * h * (0.7 + 0.6 * u)
                q = (38 + 40 * r[i + 20]) * math.sin(math.pi * min(1, 0.25 + 0.75 * u))
                if q > 2:
                    pen.ellipse(cx, cy, q, q * 0.82, "#EEF3FB", 5)
    dy = 0.0
    if p < 1 and el.get("anim", "drop") == "drop":
        b = p / 0.6 if p < 0.6 else 0
        dy = -(1 - b * b) * (y + h) if p < 0.6 else -46 * math.sin(math.pi * (p - 0.6) / 0.4)
    _blit(_CV(pen), im, x - w / 2 - 12, y - h / 2 - 12 + dy, 1.0, 2.0, al)


def draw_dashloop(pen, el, p, t, ts, tg):
    """Dashed white line along `path` (smooth curve), drawn up to u (k, 0-1; default: over `dur`). head = arrow head.
    alpha (k)."""
    pts = _spline_c(json.dumps(el["path"]))
    u = glide(el["u"], ts) if "u" in el else ease(p)
    n = int(round((len(pts) - 1) * max(0.0, min(1.0, u))))
    if n < 2:
        return
    w = el.get("width", 11)
    px = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) / (len(pts) - 1)        # dash about 34 px, gap about 32 px
    on, off = max(1, round(34 / px)), max(1, round(32 / px))
    for i in range(0, n, on + off):
        q = pts[i:min(i + on, n) + 1]
        if len(q) > 1:
            pen.oline(q, "white", w, 4)
    if el.get("head", True):
        (x0, y0), (x1, y1) = pts[max(0, n - 3)], pts[n]
        a = math.atan2(y1 - y0, x1 - x0)
        F = lambda f, s: (x1 + f * math.cos(a) - s * math.sin(a), y1 + f * math.sin(a) + s * math.cos(a))
        pen.poly([F(38, 0), F(-8, 30), F(-8, -30)], "white", 6)


def dashloop_bbox(el):
    if el.get("check") is False:
        return None
    pts = _spline_c(json.dumps(el["path"]))
    return min(q[0] for q in pts) - 20, min(q[1] for q in pts) - 20, max(q[0] for q in pts) + 20, max(q[1] for q in pts) + 20


def _count_dims(el):
    size = el.get("size", 170)
    cell = max(text_size(c, size)[0] for c in "0123456789") + size * 0.03
    return size, cell, el.get("unit_size", size * 0.62)


def yearcount_bbox(el):
    size, cell, us = _count_dims(el)
    w = max(len(f"{int(max(_kvals(el['value']))):,}") * cell, text_size(el.get("unit", ""), us)[0]) / 2 + 20
    return el["x"] - w, el["y"] - size * 0.55, el["x"] + w, el["y"] + size * 0.68 + us * 1.0


def draw_yearcount(pen, el, p, t, ts, tg):
    """Big headline counter: value (k) with thousands commas, unit under it ("YEARS"). x, y = centre of the number, size 170.
    Digits sit in equal cells so the number does not wobble; it bumps for a moment when it stops."""
    size, cell, us = _count_dims(el)
    v = int(round(keyed(el["value"], ts)))
    end = el["value"][-1][0] if isinstance(el["value"], list) else -9
    k = 1 + 0.10 * math.sin(math.pi * min(1.0, (ts - end) / 0.3)) if ts > end else 1.0
    k *= max(0.05, back(min(1.0, p)))
    s = f"{v:,}"
    ws = [cell * (0.5 if c == "," else 1.0) for c in s]
    x = -sum(ws) / 2
    for dx, dy, fill, al in ((size * 0.04, size * 0.06, "#000000", 0.35), (0, 0, "white", 1.0)):
        q = x
        for c, w in zip(s, ws):
            pen.text(c, el["x"] + (q + w / 2) * k + dx, el["y"] + size * 0.36 * k + dy, size * k, fill, size * 0.08, INK if al == 1 else "#000000",
                     al, anchor="ms")
            q += w
        pen.text(el.get("unit", ""), el["x"] + dx, el["y"] + (size * 0.68 + us * 0.42) * k + dy, us * k, fill, size * 0.07,
                 INK if al == 1 else "#000000", al)


def draw_sparkle(pen, el, p, t, ts, tg):
    """One twinkling four-pointed star at x, y; size 34 stays the same however long you fly."""
    s = el.get("size", 34) * (1 + 0.16 * math.sin(tg * 6)) * back(p)
    x, y = el["x"], el["y"]
    for k, c, o in ((1.0, el.get("color", "#FFF3B0"), 5), (0.5, "white", 0)):
        q = s * k
        pen.poly([(x, y - q), (x + q * 0.24, y - q * 0.24), (x + q, y), (x + q * 0.24, y + q * 0.24), (x, y + q),
                  (x - q * 0.24, y + q * 0.24), (x - q, y), (x - q * 0.24, y - q * 0.24)], c, o)


@lru_cache(maxsize=4)
def _gal_field(n, seed, cx, cy):
    """Fixed home places (x, y, tone, squash, turn, size) of n galaxies spread around (cx, cy), none on top of another."""
    import random
    r = random.Random(seed)
    out = [(cx - 205, cy - 60, 0, 0.62, 25, 0.95), (cx + 215, cy - 130, 1, 0.8, -20, 1.0), (cx + 190, cy + 190, 3, 0.55, 40, 0.9)]
    for _ in range(6000):
        if len(out) >= n:
            break
        x, y, f = r.uniform(-20, 1100), r.uniform(60, 1330), r.random()
        s = 0.45 + 0.5 * f
        if math.hypot(x - cx, y - cy) < 330 or any(math.hypot(x - o[0], y - o[1]) < 54 * (s + o[5]) for o in out):
            continue
        out.append((x, y, len(out) % len(GAL_TONES), 0.45 + 0.5 * r.random(), r.uniform(0, 180), s))
    return out


def galaxies_at(el, ts):
    """[(x, y, size, near)] of every galaxy in frame - near = still within reach."""
    k = glide(el.get("grow", 1.0), ts)
    cx, cy = el["x"], el["y"]
    out = []
    for i, (x, y, tone, sq, turn, s) in enumerate(_gal_field(el.get("n", 46), el.get("seed", 3), cx, cy)):
        near = i < 3
        px, py = cx + (x - cx) * k, cy + (y - cy) * k
        out.append((px, py, s, near, tone, sq, turn))
    return out


@lru_cache(maxsize=120)
def _gal_sprite(tone, sq, turn, s10, grey):
    im = _tex20("minigal", GAL_TONES[tone], sq, grey).rotate(turn, resample=Image.BICUBIC)
    n = max(4, int(round(104 * s10 / 100)))
    return _pm(im.resize((n, n), Image.BOX))


def draw_galaxies(pen, el, p, t, ts, tg):
    """Space that STRETCHES around the ship at x, y: a faint grid and n drawn galaxies move apart by grow (k, 1 = start) while
    every galaxy keeps its own size (bound things do not stretch). grey (k, 0-1) = all but the 3 nearest fade: out of reach."""
    k, g = glide(el.get("grow", 1.0), ts), glide(el.get("grey", 0), ts)
    cx, cy, a = el["x"], el["y"], ease(p)
    step = 190 * k
    if el.get("grid", 0.3):
        for i in range(-8, 9):
            gx, gy = cx + (i + 0.5) * step, cy + (i + 0.5) * step
            if 0 < gx < sm.W:
                pen.line([(gx, -10), (gx, 1330)], "#8FB4FF", 3, alpha=el.get("grid", 0.3) * a)
            if 0 < gy < 1330:
                pen.line([(-10, gy), (sm.W + 10, gy)], "#8FB4FF", 3, alpha=el.get("grid", 0.3) * a)
    cv = _CV(pen)
    for px, py, s, near, tone, sq, turn in galaxies_at(el, ts):
        if not (-60 < px < sm.W + 60 and -60 < py < 1345):
            continue
        for grey, al in ((False, a if near else a * (1 - g)), (True, 0 if near else a * g * 0.8)):
            if al > 0.02:
                im = _gal_sprite(tone, round(sq, 2), round(turn), int(round(s * 100)), grey)
                _blit(cv, im, px - im.width / 2, py - im.height / 2, 1.0, 1.0, al * max(0.0, min(1.0, (1345 - py) / 60)))


@lru_cache(maxsize=4)
def _shade_mask(w, h, y0, y1, a):
    m = Image.new("L", (1, 480))
    for i in range(480):
        u = max(0.0, min(1.0, (i / 479 * 1920 - y0) / (y1 - y0)))
        m.putpixel((0, i), int(255 * a * u * u * (3 - 2 * u)))
    return m.resize((w, h), Image.BILINEAR)


def draw_shade(pen, el, p, t, ts, tg):
    """Calms the lower part of a busy photo: `color` #35488A fades in from y0 1000 to y1 1380, strength 0.9."""
    w, h = pen.img.size
    top = int(el.get("y0", 1000) * pen.ss)
    m = _shade_mask(w, h, el.get("y0", 1000), el.get("y1", 1380), el.get("strength", 0.9)).crop((0, top, w, h))
    pen.img.paste(rgba(el.get("color", "#35488A"))[:3], (0, top, w, h), m)


def draw_bigbutton(pen, el, p, t, ts, tg):
    """Big red button on a console; x, y = top centre of the raised button, h 200 down to the floor, press = second it is hit."""
    x, y, h = el["x"], el["y"], el.get("h", 200)
    hit = ts - el.get("press", 1e9)
    d = 30 if hit >= 0 else 0
    top = y + 62
    pen.poly([(x - 128, top), (x + 128, top), (x + 150, y + h), (x - 150, y + h)], "#7F8FA3", 7)
    pen.rrect(x - 138, top - 14, x + 138, top + 16, 10, "#A9B6C5", 7)
    pen.rrect(x - 86, y + d, x + 86, top - 4, 24, "#C62F2F", 7)
    pen.ellipse(x, y + d + 8, 86, 24, "#F05050", 7)
    if 0 <= hit < 0.45:
        u = hit / 0.45
        for a in (-160, -130, -50, -20):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            pen.line([(x + c * (110 + 50 * u), y + 14 + s * (70 + 60 * u)), (x + c * (150 + 90 * u), y + 14 + s * (110 + 100 * u))],
                     INK, 10 * (1 - u) + 2)


def draw_stopsign(pen, el, p, t, ts, tg):
    """Bus stop sign "LAST STOP?" (400 x 560); x, y (k) = its middle, angle (k)."""
    x, y, a = glide(el["x"], ts), glide(el["y"], ts), glide(el.get("angle", 0), ts)
    if y < -330 or y > sm.H + 330:
        return
    if abs(a) < 0.2:
        im = _pm_c("sign")
    else:
        im = _pm(_sign_half().rotate(-a, resample=Image.BICUBIC, expand=True))
    k = 2.0 if abs(a) < 0.2 else 1.0
    _blit(_CV(pen), im, x - im.width / k / 2, y - im.height / k / 2, 1.0, k)


@lru_cache(maxsize=1)
def _sign_half():
    return _tex20("sign").reduce(2)


def draw_passer(pen, el, p, t):
    """Something that slides past (move it with `drift`). kind: satellite | comet (short white shooting star). x, y, size 150."""
    x, y, s = el["x"], el["y"], el.get("size", 150) / 150
    if el.get("kind") == "comet":
        pen.poly([(x + 14 * s, y + 10 * s), (x - 70 * s, y - 88 * s), (x - 10 * s, y + 18 * s)], "#BFE0FF", alpha=0.9)
        pen.ellipse(x + 6 * s, y + 18 * s, 17 * s, 17 * s, "white", 4)
        return
    img, lp = sub_layer(190 * s, 190 * s, pen.ss)
    for d in (-1, 1):
        lp.line([(0, 0), (d * 40 * s, 0)], INK, 8 * s)
        lp.rrect(min(d * 30, d * 84) * s, -22 * s, max(d * 30, d * 84) * s, 22 * s, 4, "blue", 5 * s)
        lp.line([(d * 57 * s, -20 * s), (d * 57 * s, 20 * s)], INK, 3 * s)
    lp.rrect(-22 * s, -30 * s, 22 * s, 30 * s, 6, "#E8EEF3", 5 * s)
    lp.line([(0, -30 * s), (0, -52 * s)], INK, 5 * s)
    lp.ellipse(0, -56 * s, 7 * s, 7 * s, "yellow", 4 * s)
    paste_rotated(pen, img, x, y, el.get("tilt", 24))


_SIGN_BOX = lambda el: None if el.get("check") is False else _moving_box(dict(el, _s=1), lambda x, y, s: (x - 205, y - 285, x + 205, y + 285), "_s")
for _n, (_f, _b) in {"space": (draw_space, None), "shade": (draw_shade, None), "galaxies": (draw_galaxies, None),
                     "flyer": (draw_flyer, flyer_bbox), "disc": (draw_disc, disc_bbox),
                     "wall": (draw_wall, lambda el: (el["x"] - el.get("w", 960) / 2, el["y"] - el.get("h", 260) / 2,
                                                     el["x"] + el.get("w", 960) / 2, el["y"] + el.get("h", 260) / 2)),
                     "dashloop": (draw_dashloop, dashloop_bbox), "yearcount": (draw_yearcount, yearcount_bbox),
                     "sparkle": (draw_sparkle, lambda el: (el["x"] - el.get("size", 34), el["y"] - el.get("size", 34),
                                                           el["x"] + el.get("size", 34), el["y"] + el.get("size", 34))),
                     "bigbutton": (draw_bigbutton, lambda el: (el["x"] - 155, el["y"] - 10, el["x"] + 155, el["y"] + el.get("h", 200))),
                     "stopsign": (draw_stopsign, _SIGN_BOX)}.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)
SPECS["passer"] = dict(bbox=lambda el: tuple(el[k] + s * 0.66 * el.get("size", 150) for k, s in (("x", -1), ("y", -1), ("x", 1), ("y", 1))),
                       draw=draw_passer, anim="none", anchor=lambda el: (el["x"], el["y"]))
sm.DRAW["passer"] = draw_element
TEXTY.add("yearcount")


# ---- Ep21 empty-space props: the ORANGE FIELD LINE (one wave through the whole episode), a see-through cube, and what goes
# in and out of it. Same speed rule: art is painted once (`_tex21`) and only moved, scaled or faded; only the line is redrawn.
# (k) = number or keyframes [[s, v], ...]. Defaults share one cube: front face (240, 630)-(670, 1060), depth (+170, -60).
FIELD_Y, FIELD_W = 850, TRAIL_W
CUBE = (240, 630, 430, 170, -60)                    # front left, front top, side, depth dx, depth dy
CUBE_HULL = [(240, 630), (410, 570), (840, 570), (840, 1000), (670, 1060), (240, 1060)]


def field_y(el, x, ts, tg):
    """Height of the field line at x. Phases run on episode time (tg), so the wave does not jump at a cut."""
    y = glide(el.get("amp", 20), ts) * math.sin(2 * math.pi * (x / 540 - 0.45 * tg))
    rough = glide(el.get("rough", 0), ts)
    if rough:
        y += rough * (0.62 * math.sin(2 * math.pi * (x / 235 - 1.15 * tg)) + 0.38 * math.sin(2 * math.pi * (x / 330 + 0.9 * tg)))
    for q in el.get("pulses", ()):
        env, d = _pulse_env(q, x, ts)
        if env > 0.002:
            y += q.get("height", 100) * env * math.cos(2 * math.pi * d / q.get("wave", 190))
    return el.get("y", FIELD_Y) + y


def _pulse_env(q, x, ts):
    """(0-1 strength, distance from the crest) of one travelling ripple. Two-way ripples start at x; one-way ones run right."""
    tau = ts - q["at"]
    if tau < 0:
        return 0.0, 0.0
    d = (abs(x - q["x"]) if q.get("both") else x - q["x"]) - q.get("speed", 460) * tau
    grow = min(1.0, tau / 0.18) if q.get("both") else 1.0
    return grow * math.exp(-(d / q.get("sigma", 95)) ** 2), d


def draw_fieldline(pen, el, p, t, ts, tg):
    """The one orange line, full frame width, always FIELD_W thick. amp (k) = slow gentle wave, rough (k) = hard fast ripples (px).
    pulses = [{at (s), x, both, speed, height, wave, sigma, glow}, ...] = single ripples running along it."""
    for q in el.get("pulses", ()):
        if q.get("glow") and ts >= q["at"]:
            gx = q["x"] + q.get("speed", 460) * (ts - q["at"])
            if -260 < gx < sm.W + 260:
                draw_glow(_CV(pen), gx, el.get("y", FIELD_Y), 250, 0.75, "white")
    pts = [(x, field_y(el, x, ts, tg)) for x in range(-30, sm.W + 31, 6)]
    pen.line(pts, INK, FIELD_W + 9)
    pen.line(pts, "accent", FIELD_W)
    for q in el.get("pulses", ()):
        if q.get("glow") and ts >= q["at"]:                         # bright core on the light ripple
            core = [(x, y, _pulse_env(q, x, ts)[0]) for x, y in pts]
            for (x0, y0, e0), (x1, y1, e1) in zip(core, core[1:]):
                if e0 > 0.25 and e1 > 0.25:
                    pen.line([(x0, y0), (x1, y1)], "#FFF3D6", 7 * min(1.0, (e0 - 0.2) * 1.6))


def _cube_faces():
    x, y, s, dx, dy = CUBE
    f = [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]
    return f, [(a + dx, b + dy) for a, b in f]


def _paint_cube(pen, part):
    f, b = _cube_faces()
    if part == "back":
        pen.poly(CUBE_HULL, "#BFD8FF", alpha=0.10)
        for i in range(4):
            pen.oline([b[i], b[(i + 1) % 4]], "#D5E2F5", 4, 2)
        pen.oline([f[3], b[3]], "#D5E2F5", 4, 2)
    else:
        for i in range(3):
            pen.oline([f[i], b[i]], "white", 5, 2.5)
        for i in range(4):
            pen.oline([f[i], f[(i + 1) % 4]], "white", 6, 2.5)


def _paint_dots(pen, step):
    """A third of the light-particle sheet: pale-yellow dots packed inside the cube outline."""
    r = _rnd(21, 4000)
    mask = Image.new("L", (640, 530), 0)
    cx, cy = 540, 815
    ImageDraw.Draw(mask).polygon([(cx + (a - cx) * 0.955 - 220, cy + (c - cy) * 0.945 - 550) for a, c in CUBE_HULL], fill=255)
    n = 0
    for row in range(26):
        for q in range(32):
            i = row * 32 + q
            x = 232 + q * 20 + (row % 2) * 10 + (r[i * 2] - 0.5) * 8
            y = 562 + row * 20 + (r[i * 2 + 1] - 0.5) * 8
            if 0 <= x - 220 < 640 and 0 <= y - 550 < 530 and mask.getpixel((int(x - 220), int(y - 550))):
                n += 1
                if (i * 7 + row) % 3 == step:
                    pen.ellipse(x, y, 5.6, 5.6, "#FFF4B8", 1.2, "#8C8558")


def _paint_atom(pen):
    pen.ellipse(0, 0, 34, 34, INK)
    pen.ellipse(0, 0, 31, 31, "#8EC2FF")
    pen.ellipse(0, 0, 26, 26, "#1E4488")
    pen.ellipse(0, 0, 15, 15, "#3B8BF0", 4)
    pen.ellipse(-4, -5, 4, 4, "#CFE6FF")
    pen.ellipse(23, -23, 9, 9, "#CFE6FF", 4)


def _paint_plate(pen, side):
    """One upright metal plate, inner edge on x = 0, reaching outwards (side -1 left, 1 right), y 640-1000."""
    s = side
    pen.poly([(0, 654), (s * 52, 654), (s * 74, 640), (s * 22, 640)], "#E2E8EE", 5)
    pen.poly([(s * 52, 654), (s * 74, 640), (s * 74, 984), (s * 52, 998)], "#6F7C8A", 5)
    pen.rrect(min(0, s * 52), 654, max(0, s * 52), 998, 3, "#A7B2BE", 5)
    pen.line([(s * 14, 680), (s * 14, 890)], "#D5DCE3", 7)
    for y in (690, 962):
        pen.ellipse(s * 36, y, 6, 6, "#7B8794", 3)


def _paint_signboard(pen, text, w, h):
    pen.rrect(-w / 2 + 6, -h / 2 + 10, w / 2 + 6, h / 2 + 10, 24, "#000000", alpha=0.35)
    pen.rrect(-w / 2, -h / 2, w / 2, h / 2, 24, "white", 10)
    pen.rrect(-w / 2 + 20, -h / 2 + 20, w / 2 - 20, h / 2 - 20, 12, None, 4, "#B9C3CE")
    size = 200
    while text_size(text, size)[0] > w - 90:
        size -= 4
    pen.text(text, 0, 0, size, "ink")


def _paint_bluegals(pen, seed, n):
    """Small blue-white galaxies in the upper 1300 px, clear of the field line, the headline and the kid at the lower left."""
    import random
    r, out = random.Random(seed), []
    for _ in range(9000):
        if len(out) >= n:
            break
        x, y, s = r.uniform(40, 1040), r.uniform(150, 1255), r.uniform(0.42, 0.95)
        q = 50 * s
        if (x > 900 - q and y > 930 - q) or not 95 < x < 985:
            continue
        if (x < 350 + q and y > 1025 - q) or abs(y - FIELD_Y) < 95 + q or 170 - q < y < 500 + q or y + q > 1290:
            continue
        if any(math.hypot(x - a, y - b) < 62 * (s + c) + 14 for a, b, c in out):
            continue
        out.append((x, y, s))
        im, lp = sub_layer(110, 110, 3.0)
        _paint_minigal(lp, r.choice(("#8FB8FF", "#BFD8FF", "#FFFFFF", "#A9D8FF")), r.uniform(0.45, 0.95), False)
        k = pen.ss * s / 3.0
        im = im.rotate(r.uniform(0, 180), resample=Image.BICUBIC).resize((int(330 * k), int(330 * k)), Image.LANCZOS)
        pen.paste(im, x - 55 * s, y - 55 * s)


@lru_cache(maxsize=32)
def _tex21(kind, *a):
    """(premultiplied texture, left, top) painted once at 2 texture px per frame px."""
    box = {"cube": (220, 550, 860, 1080), "dots": (220, 550, 860, 1080), "atom": (-42, -42, 42, 42), "plate": (-84, 630, 84, 1010),
           "bluegals": (0, 0, 1080, 1320)}.get(kind)
    if kind == "sign":
        box = (-a[1] / 2 - 12, -a[2] / 2 - 12, a[1] / 2 + 18, a[2] / 2 + 22)
    im, pen = _sheet(box[2] - box[0], box[3] - box[1], 2.0, None, box[0], box[1])
    {"cube": _paint_cube, "dots": _paint_dots, "atom": _paint_atom, "plate": _paint_plate, "sign": _paint_signboard,
     "bluegals": _paint_bluegals}[kind](pen, *a)
    return _pm(im), box[0], box[1]


def _stamp(pen, tex, x=0.0, y=0.0, z=1.0, alpha=1.0, about=(0.0, 0.0)):
    """Blit a _tex21 still, scaled by z about `about` (its own coordinates), moved by (x, y)."""
    im, l, tp = tex
    _blit(_CV(pen), im, about[0] + (l - about[0]) * z + x, about[1] + (tp - about[1]) * z + y, z, 2.0, alpha)


def draw_cube(pen, el, p, t, ts, tg):
    """See-through box drawn as a cube. List it twice: part "back" before the field line, "front" after what is inside it.
    anim scale (grows in place) | fade | none. fall = second the walls tip outwards and fade (each within 100 px)."""
    part, k, c = el.get("part", "front"), ease(p), (540, 815)
    u = (ts - el["fall"]) / 0.75 if el.get("fall") is not None else 0.0
    if u >= 1:
        return
    if u <= 0:
        anim = el.get("anim", "none")
        z, al = (max(0.05, back(p)), min(1.0, 4 * p)) if anim == "scale" else (1.0, k if anim == "fade" else 1.0)
        if p > 0:
            _stamp(pen, _tex21("cube", part), z=z, alpha=al, about=c)
        return
    f, b = _cube_faces()
    d, al = 88 * u * u * (3 - 2 * u), (1 - u) ** 1.3
    tip = lambda q, dx, dy: (q[0] + dx * d, q[1] + dy * d)
    walls = ([(f[0], f[1], f[2], f[3], (-0.15, 0.95)),              # front: its top edge tips towards us
              (b[1], f[1], f[2], b[2], (0.95, 0.3))] if part == "front" else
             [(b[0], b[1], b[2], b[3], (0.2, -0.9)), (f[0], b[0], b[3], f[3], (-0.95, 0.3))])
    for a0, a1, b0, b1, (dx, dy) in walls:
        q = [tip(a0, dx, dy), tip(a1, dx, dy), b0, b1]
        pen.poly(q, "#DCE8F8", alpha=0.20 * al)
        pen.line(q + [q[0]], INK, 10, alpha=al * 0.6)
        pen.line(q + [q[0]], "white", 5, alpha=al)


def draw_lightdots(pen, el, p, t, ts, tg):
    """Sheet of pale-yellow dots packed inside the cube. steps = 3 seconds at which a third of them fades in (none = full);
    suck = [start, end, x, y]: the three thirds shrink into that point one after another."""
    st = el.get("steps")
    for i in range(3):
        z, about = 1.0, (540, 815)
        if el.get("suck"):
            s0, s1, ax, ay = el["suck"]
            lag = 0.18 * (s1 - s0) * i
            u = max(0.0, min(1.0, (ts - s0 - lag) / (0.64 * (s1 - s0))))
            z, about = 1 - u ** 1.7, (ax, ay)
        a = 1.0 if not st else max(0.0, min(1.0, (ts - st[i]) / 0.16))
        if a > 0 and z >= 0.02:
            _stamp(pen, _tex21("dots", i), z=z, alpha=a, about=about)


def draw_atom(pen, el, p, t, ts, tg):
    """One small blue atom (radius 36). x, y, size (k, 1 = normal); fades in over `dur`."""
    z = glide(el.get("size", 1.0), ts)
    if z > 0.03:
        _stamp(pen, _tex21("atom"), glide(el["x"], ts), glide(el["y"], ts), z, ease(p) if el.get("anim", "fade") == "fade" else 1.0)


def draw_metalplates(pen, el, p, t, ts, tg):
    """Two upright grey metal plates (y 640-1000) around x, gap (k) px apart; arrows = second a white arrow pops on each outer side.
    List it twice (part "plates" before the cube front, "arrows" after it) so no box edge crosses the arrows."""
    x, g = el.get("x", 540), glide(el.get("gap", 90), ts) / 2
    part = el.get("part")
    for s in (-1, 1):
        if part != "arrows":
            _stamp(pen, _tex21("plate", s), x + s * g, 0, 1.0, ease(p))
        if part != "plates" and el.get("arrows") is not None and ts > el["arrows"]:
            k = back(min(1.0, (ts - el["arrows"]) / 0.3))
            tipx, ay = x + s * (g + 74 + 14), el.get("arrow_y", 740)
            q = [(0, 0), (34, -30), (34, -12), (84, -12), (84, 12), (34, 12), (34, 30)]
            pts = [(tipx + s * 42 + s * (a - 42) * k, ay + b * k) for a, b in q]
            pen.line(pts + [pts[0], pts[1]], INK, 12)
            pen.poly(pts, "white")


def draw_signboard(pen, el, p, t, ts, tg):
    """White sign that drops in from above the frame and bounces to rest at x, y (centre). text, w 640, h 180, land 0.32 s."""
    a = p * el.get("dur", 0.5)
    fall, h = el.get("land", 0.32), el.get("h", 180)
    y = _lerp(-h, el["y"], (a / fall) ** 2) if a < fall else el["y"] - 26 * math.sin(math.pi * min(1.0, (a - fall) / max(el.get("dur", 0.5) - fall, 0.01)))
    _stamp(pen, _tex21("sign", el.get("text", "NOTHING"), el.get("w", 640), h), el["x"], y)


def draw_bluegals(pen, el, p, t, ts, tg):
    """Small drawn blue-white galaxies fade in over `dur`, all above y 1300; zoom (k) about the field line."""
    _stamp(pen, _tex21("bluegals", el.get("seed", 8), el.get("n", 22)), z=glide(el.get("zoom", 1.0), ts), alpha=ease(p), about=(540, FIELD_Y))


def draw_waterdrop(pen, el, p, t, ts, tg):
    """Pale-blue drop: grows at x, y0 and falls onto y1 at second `land`, then it is gone."""
    s0 = el["land"] - 0.36
    if ts >= el["land"]:
        return
    u, k = max(0.0, (ts - s0) / 0.36), max(0.15, back(min(1.0, p)))
    x, y, s = el["x"], _lerp(el["y0"], el["y1"], u * u), el.get("size", 24) * k
    pts = [(x, y - 1.75 * s)] + ellipse_pts(x, y, s, s, -28, 208, 26)
    pen.poly(pts, "#BFE6FF", 5)
    pen.ellipse(x - 0.35 * s, y + 0.1 * s, 0.2 * s, 0.32 * s, "white")


def draw_magnifier(pen, el, p, t, ts, tg):
    """Round magnifier (dark rim, handle down-left), x (k), y, r 150: inside it the field line is seen with taller, trembling waves
    (never more than 0.62 r from the middle) at its normal thickness."""
    x, y, r, ss = glide(el["x"], ts), el.get("y", FIELD_Y), el.get("r", 150), pen.ss
    if x - r > sm.W + 40:
        return
    c, s = math.cos(math.radians(128)), math.sin(math.radians(128))
    pen.line([(x + c * r, y + s * r), (x + c * (r + 120), y + s * (r + 120))], INK, 46)
    pen.line([(x + c * (r + 34), y + s * (r + 34)), (x + c * (r + 118), y + s * (r + 118))], "#8A5A3C", 28)
    img, lp = sub_layer(2 * r, 2 * r, ss)
    lp.d.rectangle((0, 0, *img.size), fill=rgba("#2C4688"))
    amp = 0.44 * r
    pts = []
    for i in range(-r - 12, r + 13, 6):
        v = 0.6 * math.sin(2 * math.pi * (i / 205 - 0.8 * tg)) + 0.25 * math.sin(2 * math.pi * (i / 92 + 1.7 * tg)) + 0.15 * math.sin(2 * math.pi * (i / 61 - 2.9 * tg))
        pts.append((i, amp * v))
    lp.line(pts, INK, FIELD_W + 9)
    lp.line(pts, "accent", FIELD_W)
    lp.arc(0, 0, r - 24, r - 24, 200, 250, "white", 9)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, img.width - 1, img.height - 1), fill=255)
    pen.img.paste(img, (int((x - r) * ss), int((y - r) * ss)), mask)
    pen.ellipse(x, y, r + 14, r + 14, None, 20)
    pen.ellipse(x, y, r + 9, r + 9, None, 6, "#5F6F86")


def draw_vacuum(pen, el, p, t):
    """Small grey vacuum cleaner, x 370-540, y 1230-1365; its hose ends in a nozzle (mouth y 1030) inside the bottom of the cube."""
    pen.ellipse(455, 1041, 48, 12, INK, alpha=0.55)                            # hole in the bottom of the box
    hose = spline([(505, 1262), (532, 1205), (490, 1160), (455, 1120), (455, 1070)], 40)
    pen.line(hose, INK, 36)
    pen.line(hose, "#8C98A6", 24)
    for a, b in hose[2:-2:3]:
        pen.ellipse(a, b, 13, 4, "#6B7785")
    pen.poly([(419, 1032), (491, 1032), (474, 1082), (436, 1082)], "#C3CBD4", 6)
    pen.ellipse(455, 1035, 35, 5, "#2B3340")
    pen.rrect(374, 1256, 536, 1346, 38, "#AEB8C3", 7)
    pen.rrect(392, 1236, 470, 1264, 10, "#7F8B99", 6)
    pen.line([(396, 1304), (514, 1304)], "#7F8B99", 6)
    pen.ellipse(430, 1286, 9, 9, "#5EC8F2", 4)
    for wx in (408, 504):
        pen.ellipse(wx, 1344, 20, 20, "#4A5563", 6)
        pen.ellipse(wx, 1344, 6, 6, "#C3CBD4")


_CUBE_BOX = lambda el: (236, 566, 844, 1064)
for _n, (_f, _b) in {
        "fieldline": (draw_fieldline, lambda el: None),            # runs off both frame edges on purpose; no layout box
        "cube": (draw_cube, _CUBE_BOX), "lightdots": (draw_lightdots, _CUBE_BOX),
        "atom": (draw_atom, lambda el: _moving_box(dict(el, _s=max(_kvals(el.get("size", 1.0)))), lambda x, y, s: (x - 36 * s, y - 36 * s, x + 36 * s, y + 36 * s), "_s")),
        "metalplates": (draw_metalplates, lambda el: (el.get("x", 540) - max(_kvals(el.get("gap", 90))) / 2 - 175, 638,
                                                      el.get("x", 540) + max(_kvals(el.get("gap", 90))) / 2 + 175, 1002)),
        "signboard": (draw_signboard, lambda el: (el["x"] - el.get("w", 640) / 2, el["y"] - el.get("h", 180) / 2,
                                                  el["x"] + el.get("w", 640) / 2, el["y"] + el.get("h", 180) / 2 + 10)),
        "bluegals": (draw_bluegals, None),
        "waterdrop": (draw_waterdrop, lambda el: (el["x"] - 26, el["y0"] - 45, el["x"] + 26, el["y1"] + 26)),
        "magnifier": (draw_magnifier, lambda el: (lambda x, y, r: (x - r - 16, y - r - 16, x + r + 10, y + r + 95))(
            _kvals(el["x"])[-1], el.get("y", FIELD_Y), el.get("r", 150)))}.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)
SPECS["vacuum"] = dict(bbox=lambda el: (366, 1024, 556, 1370), draw=draw_vacuum, anim="none")
sm.DRAW["vacuum"] = draw_element
TEXTY.add("signboard")


# ---- Ep22 hole-through-the-Earth props. Speed rule as in Ep19-21: Earth, tunnel walls, ice, kid and penguin are painted once;
# a frame only slides, scales, rotates or masks them. (k) = number or keyframes [[s, v], ...]. All are drawn straight on the frame.
EARTH22 = (540, 850, 340)                                    # centre x, y and radius of the whole Earth in every wide view
ROCK22 = {"brown": ("#6F4D3E", "#573A2F", "#8A6757", "#C2AA9D", "#AF9587"),      # wall, dark, light, back wall, its marks
          "red": ("#B3283A", "#8C1C2C", "#CC5162", "#E9B7BC", "#DB9EA6"),
          "yellow": ("#F1E294", "#D8C772", "#FCF5C8", "#FCF8E2", "#F0E9C4")}     # pale yellow: must never look orange
SHAFT_X0, SHAFT_W, SHAFT_H = -670, 2420, 1920               # tiles are wider than the frame, so the view can be turned
KID_POSES["rim_wave"] = ((-38, -28), (140, 160))             # ep22: one hand on the rim of a hole, the other waves


def _rows(im, off, h):
    """h rows of a tile that repeats downwards, starting at row `off`."""
    out, y, off = Image.new(im.mode, (im.width, h)), 0, int(off) % im.height
    while y < h:
        n = min(im.height - off, h - y)
        out.paste(im.crop((0, off, im.width, off + n)), (0, y))
        y, off = y + n, 0
    return out


def _put1(pen, im, x=0, y=0, mask=None):
    """Paste a 1x still at whole frame px (pixels doubled for the supersampled frame)."""
    ss = pen.ss
    up = lambda q: q if ss == 1 else q.resize((q.width * ss, q.height * ss), Image.NEAREST)
    pen.img.paste(up(im) if isinstance(im, Image.Image) else im, (x * ss, y * ss), up(mask) if mask else None)


@lru_cache(maxsize=24)
def _rock_tile(c, wide, blur):
    """One repeating tile (1920 px high) of the tunnel: rock walls left and right, light back wall. blur = vertical motion blur, px."""
    if blur or not wide:
        im = _rock_tile(c, True, 0) if not blur else _rock_tile(c, wide, 0)
        if not wide and not blur:
            return im.crop((-SHAFT_X0, 0, -SHAFT_X0 + 1080, SHAFT_H))
        import numpy as np
        a = np.asarray(im).astype(np.float32)
        q = np.concatenate([a, a[:blur]]).cumsum(0)
        soft = (q[blur:blur + SHAFT_H] - q[:SHAFT_H]) / blur
        return Image.fromarray((0.62 * soft + 0.38 * a).clip(0, 255).astype("uint8"))
    wall, dark, light, bk, bk2 = ROCK22[c]
    im, pen = _sheet(SHAFT_W, 3 * SHAFT_H, 1.0, bk, SHAFT_X0, -SHAFT_H)
    r = _rnd(sum(map(ord, c)), 900)
    for i in range(46):                                      # faint marks on the back wall
        a, b, d = r[3 * i:3 * i + 3]
        for k in (-1, 0, 1):
            pen.line([(170 + a * 740, b * SHAFT_H + k * SHAFT_H), (170 + a * 740 + 30 + 60 * d, b * SHAFT_H + k * SHAFT_H + 8 * d)], bk2, 9)
    for side in (0, 1):
        n = 26
        edge = [(118 + 40 * r[200 + 40 * side + j % n], j * SHAFT_H / n) for j in range(-n, 2 * n + 1)]
        far = SHAFT_X0 - 20
        X = (lambda v: v) if side == 0 else (lambda v: 1080 - v)
        pen.poly([(X(far), -SHAFT_H)] + [(X(a), b) for a, b in edge] + [(X(far), 2 * SHAFT_H)], wall)
        for i in range(120):                                 # stones, all clear of the edge line
            a, b, d, e = r[300 + 4 * i:304 + 4 * i]
            x = 70 - (a ** 1.4) * 740
            s = 16 + 34 * d
            pts = [(X(x + s * 1.25 * math.cos(q) * (0.8 + 0.3 * math.sin(3 * q + 9 * e))), b * SHAFT_H + s * math.sin(q)) for q in [j * math.pi / 4 for j in range(8)]]
            for k in (-1, 0, 1):
                pen.poly([(u, v + k * SHAFT_H) for u, v in pts], light if e > 0.55 else dark)
        pen.line([(X(a), b) for a, b in edge], INK, 9)
    return im.crop((0, SHAFT_H, SHAFT_W, 2 * SHAFT_H)).convert("RGB")


@lru_cache(maxsize=2)
def _streak_tile(_=0):
    im, pen = _sheet(1080, 3 * SHAFT_H, 1.0, None, 0, -SHAFT_H)
    r = _rnd(77, 400)
    for i in range(44):
        a, b, d, e = r[4 * i:4 * i + 4]
        x = 10 + 112 * a if i % 2 else 958 + 112 * a
        for k in (-1, 0, 1):
            y = b * SHAFT_H + k * SHAFT_H
            pen.line([(x, y), (x, y + 260 + 380 * d)], "white", 5 + 6 * e, alpha=0.92)
    return im.crop((0, SHAFT_H, 1080, 2 * SHAFT_H))


@lru_cache(maxsize=2)
def _front_mask(wide):
    """Jagged edge between two rock layers: L mask 60 px high (white = the new layer) and its edge line."""
    w = SHAFT_W if wide else 1080
    r = _rnd(5, 80)
    pts = [(i * 45, 8 + 44 * r[i % 80]) for i in range(w // 45 + 2)]
    m = Image.new("L", (w, 60), 0)
    ImageDraw.Draw(m).polygon(pts + [(w + 50, 60), (0, 60)], fill=255)
    e = Image.new("L", (w, 60), 0)
    ImageDraw.Draw(e).line(pts, fill=255, width=9, joint="curve")
    return m, e


def shaft_scroll(el, ts):
    """Pixels the walls have moved up at ts: s0 + the sum of `speed` (k, px/s, straight lines between keys) since its first key."""
    v = el.get("speed", 0)
    if not isinstance(v, list):
        return el.get("s0", 0) + v * ts
    s, q = el.get("s0", 0), v[0][0]
    if ts <= q:
        return s + v[0][1] * (ts - q)
    for (t0, v0), (t1, v1) in zip(v, v[1:]):
        e = min(ts, t1)
        if e <= t0:
            return s
        ve = v0 + (v1 - v0) * (e - t0) / max(t1 - t0, 1e-6)
        s += (v0 + ve) / 2 * (e - t0)
    return s + v[-1][1] * max(0.0, ts - v[-1][0])


@lru_cache(maxsize=4)
def _band_mask(y0, y1, soft, a):
    m = Image.new("L", (1, 1920), 0)
    for y in range(1920):
        u = min(1.0, max(0.0, min((y - y0) / soft, (y1 - y) / soft)))
        m.putpixel((0, y), int(255 * a * u * u * (3 - 2 * u)))
    return m.resize((1080, 1920))


def draw_shaft(pen, el, p, t, ts, tg):
    """Close view inside the tunnel (backdrop): the rock walls rush UP. speed (k, px/s), s0 = start offset (carry it over a cut with
    shaft_scroll). layers [[colour, second it comes in from below], ...]: brown | red | yellow, hard edges, so red and yellow never
    mix to orange. streaks (k) 0-1 white speed lines on the walls. turn (k, deg) turns the picture around (540, 840); alpha (k).
    A calm light band lies behind the subtitles."""
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al <= 0.004:
        return
    turn = glide(el.get("turn", 0), ts)
    wide = abs(turn) > 0.05
    off = shaft_scroll(el, ts)
    v = (shaft_scroll(el, ts + 0.02) - shaft_scroll(el, ts - 0.02)) / 0.04
    blur = 0 if v < 500 else 24 if v < 1100 else 48 if v < 1900 else 80 if v < 3000 else 120
    h, top = (2420, 840 - 1210) if wide else (1920, 0)
    im = None
    for c, s in el.get("layers", [["brown", -99]]):
        y = 1950 - (off - shaft_scroll(el, s)) if s > -50 else -999
        if im is None or y < top + h:
            tile = _rock_tile(c, wide, blur)
            if im is None or y + 60 <= top:
                im = _rows(tile, off + top, h)
            else:
                a = max(top, int(y))
                m, e = _front_mask(wide)
                if y + 60 < top + h:
                    im.paste(_rows(tile, off + int(y) + 60, top + h - int(y) - 60), (0, int(y) + 60 - top))
                im.paste(_rows(tile, off + int(y), 60), (0, int(y) - top), m)
                im.paste(rgba("ink")[:3], (0, int(y) - top, im.width, int(y) - top + 60), e)
    st = glide(el.get("streaks", 0), ts)
    if st > 0.01 and not wide:
        s = _rows(_streak_tile(), off * 1.35, 1920)
        im.paste((255, 255, 255), (0, 0), s.getchannel("A").point(lambda q: int(q * st)))
    if wide:
        a = math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        cx, cy = 540 - SHAFT_X0, 840 - top
        im = im.transform((1080, 1920), Image.AFFINE, (c, s, cx - c * 540 - s * 840, -s, c, cy + s * 540 - c * 840), Image.BILINEAR)
    im.paste((30, 22, 34), (0, 0), _band_mask(-400, 700, 500, 0.24))
    im.paste((255, 250, 240), (0, 0), _band_mask(1130, 1830, 270, 0.62))
    _put1(pen, im, mask=None if al >= 1 else Image.new("L", im.size, int(255 * al)))


# -- surface view: photo behind, drawn ice in front, round hole
HOLE22 = (540, 1060, 140, 40)


@lru_cache(maxsize=2)
def _ice_still(_=0):
    """Drawn ice floor x -670..1750, y 940..2060 (k 2), calm behind the subtitles; its far edge is at y ~990."""
    im, pen = _sheet(2420, 1120, 2.0, None, -670, 940)
    r = _rnd(31, 200)
    edge = spline([(-700 + 105 * i, 984 + 22 * r[i]) for i in range(25)], 400)
    pen.poly(edge + [(1800, 2100), (-720, 2100)], "#E3EFF6")
    grad = Image.new("L", (1, 280))
    for i in range(280):
        grad.putpixel((0, i), int(150 * max(0.0, 1 - abs(i - 135) / 75)))
    white = Image.new("RGBA", im.size, (255, 255, 255, 0))
    white.putalpha(ImageChops.multiply(grad.resize(im.size, Image.BILINEAR), im.getchannel("A")))
    im.alpha_composite(white)
    for i in range(40):                                      # soft snow ripples, none behind the subtitles
        x, y = -660 + 2400 * r[40 + i], 1025 + 900 * r[90 + i]
        if 1345 < y < 1610 or (abs(x + 60 - 540) < 260 and y < 1125):
            continue
        L = 50 + 90 * r[140 + i]
        pen.line([(x, y), (x + L / 2, y - 7), (x + L, y)], "#BCD5E4", 8)
    pen.line(edge, INK, 9)
    pen.line([(x, y + 11) for x, y in edge], "white", 10)
    return _pm(im)


def _draw_hole(pen, z=1.0):
    x, y, rx, ry = HOLE22
    if z > 0.03:
        pen.ellipse(x, y, (rx + 5) * z, (ry + 5) * z, "#8DB9D3", 9 * min(1, z))       # thickness of the ice
        pen.ellipse(x, y + 7 * z, (rx - 13) * z, (ry - 11) * z, "#1B2540")


@lru_cache(maxsize=3)
def _bg22(path, dim):
    im = Image.open(REPO / path).convert("RGB")
    return ImageEnhance.Brightness(im).enhance(1 - dim) if dim else im


@lru_cache(maxsize=2)
def _surface_still(path, ox, oy, dim):
    """The whole surface view 2420 x 2420 around (540, 840), for turning."""
    im = Image.new("RGB", (2420, 2420), (226, 238, 245))
    ph = _bg22(path, dim)
    im.paste(ph, (ox - SHAFT_X0, oy + 370))
    ice = _ice_still().convert("RGBA").reduce(2)
    im.paste(ice, (0, 940 + 370), ice)
    big = im.crop((370, 1000, 2050, 1600)).resize((3360, 1200))
    pen = Pen(big, 370 + SHAFT_X0, 1000 - 370, 2)
    _draw_hole(pen)
    im.paste(big.reduce(2), (370, 1000))
    return im


def draw_surface(pen, el, p, t, ts, tg):
    """Surface view (backdrop): photo, drawn ice floor in front (far edge y ~990, feet at y 1060) and the round hole x 400-680.
    path = prepared 1x still, origin [x, y] = its top-left in the frame, zoom (k) of the photo about (540, 990), dim 0-0.4,
    hole = second it snaps open (none = no hole; -9 = open), turn (k, deg around (540, 840)), alpha (k). Add a `credit`."""
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al <= 0.004:
        return
    (ox, oy), turn, dim = el.get("origin", [0, 0]), glide(el.get("turn", 0), ts), el.get("dim", 0.12)
    if abs(turn) > 0.05 or al < 1:                          # only for a moment, with the hole open
        a = math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        im = _surface_still(el["path"], ox, oy, dim).transform(
            (1080, 1920), Image.AFFINE, (c, s, 1210 - c * 540 - s * 840, -s, c, 1210 + s * 540 - c * 840), Image.BILINEAR)
        k = min(1.0, abs(turn) / 25)                          # while it turns: the same calm band behind the subtitles
        im.paste((238, 245, 250), (0, 0), _band_mask(1130, 1830, 270, 0.62).point(lambda v: int(v * k)))
        _put1(pen, im, mask=None if al >= 1 else Image.new("L", im.size, int(255 * al)))
        return
    z = max(1.0, glide(el.get("zoom", 1.0), ts, 1.0))
    ph = _bg22(el["path"], dim)
    _blit(_CV(pen), ph, 540 + (ox - 540) * z, 990 + (oy - 990) * z, z, 1.0)
    _blit(_CV(pen), _ice_still(), -670, 940, 1.0, 2.0)
    if el.get("hole") is not None and ts > el["hole"]:
        _draw_hole(pen, back(min(1.0, (ts - el["hole"]) / 0.2)))


# -- the kid as a free-moving sticker
def _kid22_face(lp, u, ay, kind):
    Y = lambda v: ay + v * u
    for sx in (-5.5, 5.5):
        lp.ellipse(sx * u, Y(-78), 3.9 * u, 4.2 * u, "skin")
        if kind == "dizzy":                                  # little spirals
            pts = [(sx * u + 0.36 * u * a * math.cos(a), Y(-77.3) + 0.36 * u * a * math.sin(a)) for a in [i * 0.35 for i in range(28)]]
            lp.line(pts, INK, 1.0 * u)
        elif kind == "wide":                                 # wide open
            lp.ellipse(sx * u, Y(-78.5), 4.7 * u, 5.2 * u, "white", 1.0 * u)
            lp.ellipse(sx * u, Y(-78.2), 1.9 * u, 2.1 * u, INK)
        else:                                                # "back": looks up over his shoulder (to the left)
            lp.ellipse((sx - 1.5) * u, Y(-78), 3.6 * u, 3.9 * u, "white", 0.9 * u)
            lp.ellipse((sx - 2.9) * u, Y(-79.6), 1.8 * u, 2.0 * u, INK)


@lru_cache(maxsize=64)
def _kid22(spec, ss, wt):
    """Kid still; the layer centre is his body middle (52 % of his height above the feet)."""
    el = json.loads(spec)
    h = el["h"]
    u, ay = h / 100, 52 * h / 100
    img, lp = sub_layer(1.7 * h, 1.7 * h, ss)
    face = el.pop("face", None)
    rim = el.pop("rim", 0)
    draw_kid(lp, dict(el, x=0, y=ay, shadow=False), 1.0, wt)
    if face:
        _kid22_face(lp, u, ay, face)
    if rim:                                                  # white sticker rim (drawn once per still, so the filter is cheap)
        a = img.getchannel("A").filter(ImageFilter.MaxFilter(2 * int(round(rim * ss)) + 1))
        out = Image.new("RGBA", img.size, (255, 255, 255, 0))
        out.putalpha(a)
        out.alpha_composite(img)
        img = out
    return img


def _moves(moves, ts):
    """moves [[s0, s1, v0, v1, kind], ...]: "in" = speeds up (falling), "out" = slows down (rising), else straight."""
    m = moves[0]
    for q in moves:
        if ts >= q[0]:
            m = q
    s0, s1, v0, v1, kind = m
    u = max(0.0, min(1.0, (ts - s0) / max(s1 - s0, 1e-6)))
    return v0 + (v1 - v0) * (u * u if kind == "in" else 1 - (1 - u) ** 2 if kind == "out" else u)


def diver_state(el, ts, tg=0.0):
    """(x, y of the body middle, tilt, height above the ground or 0) of a `diver`."""
    x, air = glide(el.get("x", 540), ts), 0.0
    if el.get("swing"):                                      # endless swing: slow at the ends, fastest in the middle
        s, half, y0, y1 = el["swing"]
        y = (y0 + y1) / 2 + (y0 - y1) / 2 * math.cos(math.pi * max(0.0, ts - s) / half)
    elif el.get("moves") and ts >= el["moves"][0][0]:
        y = _moves(el["moves"], ts)
    else:
        y = glide(el.get("y", 840), ts)
        if el.get("jump"):                                   # [period, height, second of a top]
            per, high, top = el["jump"]
            f = ((ts - top) / per + 0.5) % 1.0
            air = high * 4 * f * (1 - f)
            y -= air
    b = el.get("bob", 0)
    return x, y + b * math.sin(tg * 3.1), glide(el.get("tilt", 0), ts) + el.get("rock", 0) * math.sin(tg * 5.2), air


def draw_diver(pen, el, p, t, ts, tg):
    """The beanie kid falling, hanging or swinging. x, y (k) = body middle (feet = y + 0.52h, top of the beanie = y - 0.57h),
    h 280, tilt (k, deg clockwise; 180 = upside down), bob, rock. looks [[s, {pose, mood, look, eyes, face}], ...] = steps;
    face "back" (looks up over his shoulder) | "dizzy" | "wide". moves [[s0, s1, y0, y1, "in" | "out" | "lin"], ...]; jump [period, height, second
    of a top] on the spot with a shadow (until the first move); swing [start s, seconds end to end, y0, y1].
    clip: true = he goes in and out of the hole of `surface` (hidden behind its front rim); rim = white sticker edge, px (for the
    tiny kid on dark ground); alpha (k)."""
    x, y, tilt, air = diver_state(el, ts, tg)
    h, al = el.get("h", 280), glide(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01:
        return
    if el.get("jump") and not (el.get("moves") and ts >= el["moves"][0][0]):
        k = 1 - 0.45 * min(1.0, air / 160)
        pen.ellipse(x, el["y"] + 0.53 * h, 0.30 * h * k, 0.055 * h * k, "#33506A", alpha=0.42 * k)
    look = dict(_step(el.get("looks") or [[-99, {}]], ts, {}))
    spec = json.dumps({"pose": "cheer", "mood": "wow", "h": h, "rim": el.get("rim", 0)} | look, sort_keys=True)
    wavy = "wave" in look.get("pose", "")
    wt = round((tg * 7 / (2 * math.pi) % 1.0) * 24) / 24 * 2 * math.pi / 7 if wavy else 0.0
    img = _kid22(spec, pen.ss, wt)
    if abs(tilt) > 0.2:
        img = img.rotate(-tilt, resample=Image.BICUBIC)
    if p < 1 and el.get("anim") == "pop":
        k = max(0.05, back(p))
        img = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.BILINEAR)
    cx, cy = pen.P(x, y)
    px, py = int(round(cx - img.width / 2)), int(round(cy - img.height / 2))
    m = img.getchannel("A")
    if al < 1:
        m = m.point(lambda v: int(v * al))
    if el.get("clip"):
        hx, hy, rx, ry = HOLE22
        keep = Image.new("L", img.size, 0)
        d = ImageDraw.Draw(keep)
        q = lambda a, b: (a * pen.ss - px, b * pen.ss - py)
        if q(0, hy)[1] > 0:
            d.rectangle([(-1, -1), (img.width, q(0, hy)[1])], fill=255)
        d.ellipse([q(hx - rx + 2, hy - ry), q(hx + rx - 2, hy + ry - 3)], fill=255)
        m = ImageChops.multiply(m, keep)
    pen.img.paste(img, (px, py), m)
    if el.get("clip") and look.get("pose") == "rim_wave" and ts >= el["moves"][-1][1] - 0.12:       # mitten over the rim
        hx, hy, rx, ry = HOLE22
        gx, gy = hx - 88, hy + ry * math.sqrt(1 - (88 / rx) ** 2)
        pen.rrect(gx - 17, gy - 15, gx + 17, gy + 13, 12, "skin", 5)
        for d in (-5, 6):
            pen.line([(gx + d, gy + 1), (gx + d, gy + 9)], INK, 3)


def diver_bbox(el):
    if el.get("check") is False:
        return None
    ks = sorted({k[0] for key in ("x", "y", "tilt") if isinstance(el.get(key), list) for k in el[key]}
                | {q for m in el.get("moves", []) for q in m[:2]} | {0.0})
    if el.get("jump"):
        ks += [el["jump"][2], el["jump"][2] + el["jump"][0] / 2 - 0.001]
    if el.get("swing"):
        ks = [el["swing"][0], el["swing"][0] + el["swing"][1]]
    h, bs = el.get("h", 280), []
    for q in ks:
        x, y, tilt, _ = diver_state(dict(el, bob=0, rock=0), q)
        c = [rot(a, b, 0, 0, tilt) for a in (-0.36 * h, 0.36 * h) for b in (-0.57 * h, 0.54 * h)]
        bs.append((x + min(a for a, _ in c), y + min(b for _, b in c), x + max(a for a, _ in c), y + max(b for _, b in c)))
    y1 = max(b[3] for b in bs)
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), min(y1, 1102) if el.get("clip") else y1


# -- the arrow that always points to the centre of the Earth
def draw_pull(pen, el, p, t, ts, tg):
    """Orange gravity arrow, centre fixed at x, y (230, 825). len (k) 380 = full length, 0 = only a round dot (radius 26);
    angle (k, deg clockwise) 0 = down, 180 = up."""
    x, y, L = el.get("x", 230), el.get("y", 825), max(0.0, glide(el.get("len", 380), ts))
    a = glide(el.get("angle", 0), ts)
    k = back(p) if p < 1 and el.get("anim") == "pop" else 1.0
    L *= k
    w = min(1.0, L / 210)
    hw, hl, sw = 58 * w, 96 * w, 23 * w
    q = [(-sw, -L / 2), (sw, -L / 2), (sw, L / 2 - hl), (hw, L / 2 - hl), (0, L / 2), (-hw, L / 2 - hl), (-sw, L / 2 - hl)]
    q = [rot(x + u, y + v, x, y, a) for u, v in q]
    dot = 26 * min(1.0, k) if L < 215 else 0
    if L > 8:
        pen.line(q + [q[0], q[1]], INK, 16)
        pen.poly(q, INK)
    if dot:
        pen.ellipse(x, y, dot + 8, dot + 8, INK)
    if L > 8:
        pen.poly(q, "accent")
    if dot:
        pen.ellipse(x, y, dot, dot, "accent")


# -- the whole Earth, cut open
CUT_LAYERS = ((340, INK), (333, "#4AA3E8"), (306, INK), (301, ROCK22["brown"][0]), (190, INK), (185, ROCK22["red"][0]), (71, INK),
              (66, "#F4E9A6"))


def _cut_face(pen, rim=True):
    r = _rnd(12, 400)
    for rr, c in CUT_LAYERS if rim else CUT_LAYERS[3:]:
        pen.ellipse(0, 0, rr, rr, c)
    if rim:                                                  # green land and white poles on the outer ring
        for a0, a1, c in ((-68, -34, "#6CC76F"), (-18, 14, "#6CC76F"), (30, 52, "#6CC76F"), (128, 160, "#6CC76F"), (184, 214, "#6CC76F"),
                          (228, 246, "#6CC76F"), (-106, -74, "white"), (72, 108, "white")):
            pen.poly(ellipse_pts(0, 0, 333, 333, a0, a1, 24) + ellipse_pts(0, 0, 306, 306, a1, a0, 24), c)
        pen.ellipse(0, 0, 306, 306, None, 5)
    n = 0
    for lo, hi, dk, lt, num, s in ((198, 292, *ROCK22["brown"][1:3], 60, 12), (80, 176, *ROCK22["red"][1:3], 26, 10), (8, 56, "#DDD089", "#FFFBE0", 9, 7)):
        for i in range(num):
            a, b, c = 2 * math.pi * r[n], lo + (hi - lo) * r[n + 1], r[n + 2]
            n += 3
            pen.ellipse(b * math.cos(a), b * math.sin(a), s * (0.7 + 0.8 * c), s * (0.45 + 0.5 * c), dk if c < 0.6 else lt)


@lru_cache(maxsize=4)
def _cut_tex(kind):
    im, pen = _sheet(700, 700, 2.0, None, -350, -350)
    if kind == "face":
        _cut_face(pen)
    else:                                                    # "band": a level strip of the cut face, for the turning Earth
        _cut_face(pen, rim=False)
        m = Image.new("L", im.size, 0)
        mp = ImageDraw.Draw(m)
        mp.rectangle(pen.box(-301, -104, 301, 104), fill=255)
        im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return _pm(im)


LAND22 = [[(-17, 15), (-6, 35), (10, 37), (32, 31), (43, 12), (51, 11), (40, -5), (39, -18), (27, -34), (18, -34), (12, -17), (9, 4), (-8, 5)],
          [(-10, 37), (0, 49), (8, 58), (22, 71), (60, 70), (105, 77), (170, 69), (178, 62), (142, 54), (128, 40), (120, 24), (106, 10), (98, 16),
           (80, 7), (70, 22), (56, 26), (44, 14), (36, 32), (24, 38), (14, 45)],
          [(-165, 62), (-155, 71), (-95, 73), (-62, 57), (-80, 44), (-81, 27), (-97, 27), (-84, 10), (-105, 20), (-124, 40), (-130, 55)],
          [(-78, 8), (-60, 9), (-35, -7), (-48, -26), (-66, -52), (-74, -50), (-71, -18), (-81, -4)],
          [(114, -23), (131, -12), (143, -13), (152, -27), (145, -39), (130, -32), (116, -34)], [(-52, 61), (-24, 71), (-30, 82), (-60, 81), (-68, 76)]]


@lru_cache(maxsize=1)
def _globe_map():
    """(flat map as an array, latitude row, longitude column, mask) for a cheap turning globe, 666 px across."""
    import numpy as np
    w, h = 2160, 1080
    im = Image.new("RGB", (w, h), "#4AA3E8")
    d = ImageDraw.Draw(im)
    for pts in LAND22:
        q = _smooth_loop([((a + 180) / 360 * w, (90 - b) / 180 * h) for a, b in pts])
        for dx in (-w, 0, w):
            d.polygon([(a + dx, b) for a, b in q], fill="#6CC76F")
            d.line([(a + dx, b) for a, b in q + q[:1]], fill="#3E9A55", width=11)
    wob = lambda x, a: a * math.sin(x / w * 2 * math.pi * 7) + 0.6 * a * math.sin(x / w * 2 * math.pi * 11 + 1)
    d.polygon([(0, 0)] + [(x, 74 + wob(x, 12)) for x in range(0, w + 1, 20)] + [(w, 0)], fill="#FFFFFF")
    d.polygon([(0, h)] + [(x, h - 105 + wob(x, 14)) for x in range(0, w + 1, 20)] + [(w, h)], fill="#FFFFFF")
    r = 333
    yy, xx = np.mgrid[-r:r, -r:r] + 0.5
    lat = np.arcsin(np.clip(-yy / r, -1, 1))
    lon = np.arcsin(np.clip(xx / np.maximum(r * np.cos(lat), 1e-6), -1, 1))
    row = np.clip(((0.5 - lat / math.pi) * h).astype(int), 0, h - 1)
    return np.asarray(im), row, (lon / (2 * math.pi) * w).astype(int), w


def draw_cutearth(pen, el, p, t, ts, tg):
    """Whole Earth, centre (540, 850), radius 340 (backdrop, list it after `space`). kind "open" (default): cut open, brown / red /
    pale yellow; tunnel (k) 0-1 = how far the pole-to-pole tunnel is drawn from the top; heat (k) 1 = red glow, 0 = cool dark blue.
    kind "spin": turning globe (spin = second it starts turning, lon = longitude in front) with a level cut and a side-to-side
    tunnel, short white axis; sweep = second a white curved arrow runs around the axis at the top. alpha (k)."""
    X, Y, R = EARTH22
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al <= 0.004:
        return
    cool, hot = "#3A4775", "#D3203C"
    if el.get("kind") == "spin":
        import numpy as np
        for y0, y1 in ((Y - R - 62, Y - R + 20), (Y + R - 20, Y + R + 62)):       # the axis
            pen.line([(X, y0), (X, y1)], INK, 23)
            pen.line([(X, y0), (X, y1)], "white", 12)
        s0 = el.get("spin", 0)
        q = max(0.0, ts - s0)
        turn = el.get("rate", 75) * (q * q / 0.6 if q < 0.3 else q - 0.15)          # degrees turned so far
        a, row, colm, w = _globe_map()
        im = Image.fromarray(a[row, (colm + int((el.get("lon", 20) + 180 - turn) / 360 * w)) % w])
        pen.ellipse(X, Y, R, R, INK)
        m = Image.new("L", (666 * pen.ss,) * 2, 0)
        ImageDraw.Draw(m).ellipse([0, 0, m.width - 1, m.height - 1], fill=255)
        pen.img.paste(im.resize(m.size, Image.NEAREST), ((X - 333) * pen.ss, (Y - 333) * pen.ss), m)
        _blit(_CV(pen), _cut_tex("band"), X - 350, Y - 350, 1.0, 2.0)
        ex = math.sqrt(301 ** 2 - 104 ** 2)
        a0 = math.degrees(math.asin(104 / 301))
        pen.line(ellipse_pts(X, Y, 301, 301, -a0, a0, 20) + ellipse_pts(X, Y, 301, 301, 180 - a0, 180 + a0, 20) + [(X + ex, Y - 104)], INK, 8)
        pen.d.rectangle(pen.box(X - 338, Y - 42, X + 338, Y + 42), fill=rgba(cool))
        for s in (-1, 1):
            pen.line([(X - 334, Y + s * 42), (X + 334, Y + s * 42)], INK, 8)
        if el.get("sweep") is not None and ts > el["sweep"]:                        # left -> front -> right, like the surface
            u = ease(min(1.0, (ts - el["sweep"]) / 0.55))
            pts = ellipse_pts(X, Y - R - 18, 128, 30, 205, 205 - 230 * u, 40)
            (x1, y1), (x0, y0) = pts[-1], pts[-4]
            d = math.degrees(math.atan2(y1 - y0, x1 - x0))
            head = [rot(x1 + a, y1 + b, x1, y1, d) for a, b in ((30, 0), (-12, -27), (-12, 27))]
            pen.line(pts, INK, 27)
            pen.line(head + [head[0], head[1]], INK, 14)
            pen.line(pts, "white", 14)
            pen.poly(head, "white")
        return
    _blit(_CV(pen), _cut_tex("face"), X - 350, Y - 350, 1.0, 2.0, al)
    k = max(0.0, min(1.0, glide(el.get("tunnel", 1.0), ts, 1.0)))
    if k > 0.002 and al > 0.5:
        w, y0 = 47, Y - R - 1
        y1 = y0 + (2 * R + 2) * k
        c = _mix(cool, hot, max(0.0, min(1.0, glide(el.get("heat", 0), ts))))
        pen.d.rectangle(pen.box(X - w - 7, y0 + 3, X + w + 7, y1 - (3 if k >= 1 else 0)), fill=rgba(INK))
        pen.d.rectangle(pen.box(X - w, y0, X + w, y1), fill=rgba(c))
        pen.d.rectangle(pen.box(X - 0.55 * w, y0, X + 0.55 * w, y1), fill=rgba(_mix(c, "white", 0.14)))


def draw_airburst(pen, el, p, t, ts, tg):
    """Small white puffs that shoot out of both ends of the pole-to-pole tunnel at second `s` and vanish (0.9 s)."""
    X, Y, R = EARTH22
    for end in (-1, 1):
        for i, (deg, far, size) in enumerate(((0, 100, 24), (-42, 92, 20), (42, 92, 20), (-16, 55, 17), (20, 58, 16))):
            u = (ts - el["s"] - 0.05 * i) / 0.72
            if not 0 < u < 1:
                continue
            d, a = far * (1 - (1 - u) ** 2.2), math.radians(deg)
            cx, cy = X + 1.15 * d * math.sin(a), Y + end * (R - 4 + d * math.cos(a))
            k, al = size * (0.5 + 0.7 * u), min(1.0, u * 7) * min(1.0, (1 - u) * 2.6)
            ov = ((-0.65, 0.15, 0.72), (0.65, 0.15, 0.72), (0, -0.2, 0.95))
            if al > 0.75:
                for dx, dy, r in ov:
                    pen.ellipse(cx + dx * k, cy + dy * k, r * k + 5, r * k + 5, INK)
            for dx, dy, r in ov:
                pen.ellipse(cx + dx * k, cy + dy * k, r * k, r * k, "white", alpha=al)


def draw_signpop(pen, el, p, t, ts, tg):
    """White text sign that pops up in place. x, y (centre), text, w 300, h 110."""
    _stamp(pen, _tex21("sign", el["text"], el.get("w", 300), el.get("h", 110)), el["x"], el["y"], max(0.05, back(p)), min(1.0, 4 * p))


def draw_centerline(pen, el, p, t, ts, tg):
    """Thin white dashed line across the tunnel, y (k); skip = [x, half width] left free around the arrow dot."""
    y, x = glide(el["y"], ts), 172
    while x < 905:
        if abs(x + 21 - 230) > 70:
            pen.line([(x, y), (x + 40, y)], INK, 17)
            pen.line([(x, y), (x + 40, y)], "white", 9)
        x += 74


def draw_wallbump(pen, el, p, t, ts, tg):
    """Round close-up (540, 850, radius 300): the kid drifts right and bumps the tunnel wall with his shoulder at second `hit`:
    white stars, dizzy face. Opens over `dur`."""
    X, Y, _ = EARTH22
    ss, r, hit = pen.ss, 300, el["hit"]
    x0 = 505 - SHAFT_X0                                      # tunnel wall from x ~ +130 of the middle
    base = _rows(_rock_tile("brown", True, 24), 900 + 420 * ts, 2 * r).crop((x0, 0, x0 + 600, 600))
    img = base.resize((600 * ss, 600 * ss), Image.NEAREST).convert("RGBA")
    lp = Pen(img, -300, -300, ss)
    q = ts - hit
    dx = -110 + 144 * max(0.0, 1 + q / 0.32) ** 1.4 if q < 0 else 34 - 26 * math.sin(math.pi * min(1.0, q / 0.45)) * (1 - 0.3 * min(1, q))
    tilt = 0 if q < 0 else -9 * math.sin(math.pi * min(1.0, q / 0.5)) - 3 * math.sin(max(0.0, q) * 9)
    look = {"pose": "cheer", "mood": "wow", "h": 380} if q < 0 else {"pose": "stand", "mood": "worried", "face": "dizzy", "h": 380}
    kid = _kid22(json.dumps(look, sort_keys=True), ss, 0.0).rotate(-tilt, resample=Image.BICUBIC)
    lp.paste(kid, dx - 0.85 * 380, 8 - 0.85 * 380)
    if q >= 0:
        for i, (sx, sy, s) in enumerate(((118, -150, 36), (192, -96, 28), (196, 6, 32), (150, 84, 22))):
            k = back(min(1.0, max(0.0, q - 0.04 * i) / 0.18)) * (1 + 0.14 * math.sin(tg * 9 + i * 2))
            if k > 0.05:
                pts = [rot(sx + (s if j % 2 == 0 else 0.45 * s) * k * math.cos(j * math.pi / 5 - math.pi / 2),
                           sy + (s if j % 2 == 0 else 0.45 * s) * k * math.sin(j * math.pi / 5 - math.pi / 2), sx, sy, 14 * i) for j in range(10)]
                lp.line(pts + pts[:2], INK, 11)
                lp.poly(pts, "white")
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, img.width - 1, img.height - 1], fill=255)
    k = max(0.04, back(p))
    if abs(k - 1) > 1e-3:
        n = max(2, int(img.width * k))
        img, m = img.resize((n, n), Image.BILINEAR), m.resize((n, n), Image.BILINEAR)
    pen.img.paste(img.convert("RGB"), (int(X * ss - img.width / 2), int(Y * ss - img.height / 2)), m)
    pen.ellipse(X, Y, r * k + 14, r * k + 14, None, 20)
    pen.ellipse(X, Y, r * k + 9, r * k + 9, None, 10, "white")


# -- penguin (pale yellow beak, pink feet: nothing orange)
@lru_cache(maxsize=160)
def _penguin(h, fl, fr, look, shut, ss):
    """Still, feet at the layer centre bottom third. fl, fr = flipper angles (0 = down, 160 = up); look -1 left .. 1 right."""
    u = h / 100
    img, pen = sub_layer(1.7 * h, 2.4 * h, ss)
    ow = 2.8 * u
    for s in (-1, 1):
        pen.ellipse(s * 11 * u, -2 * u, 10 * u, 4.2 * u, "#EFA9B4", ow * 0.8)
    for s, a in ((-1, fl), (1, fr)):
        q = [(0, -5), (6, 4), (7.5, 20), (2, 37), (-4, 22), (-6, 5)]
        pen.poly([(u * (s * 19 + x), u * (-60 + y)) for x, y in [rot(a_, b_, 0, 0, -s * a) for a_, b_ in q]], "#2C3448", ow)
    pen.ellipse(0, -43 * u, 25 * u, 40 * u, "#2C3448", ow)
    pen.ellipse(0, -36 * u, 18 * u, 30 * u, "white")
    pen.ellipse(0, -84 * u, 18 * u, 16.5 * u, "#2C3448", ow)
    lx = look * 5
    for s in (-1, 1):
        ex = lx + s * 6.4
        pen.ellipse(ex * u, -87 * u, 4.7 * u, 4.9 * u, "white")
        if shut:
            pen.line([((ex - 3.2) * u, -86.6 * u), ((ex + 3.2) * u, -86.6 * u)], INK, 1.7 * u)
        else:
            pen.ellipse((ex + 1.2 * look) * u, -86.8 * u, 2.3 * u, 2.6 * u, INK)
    bx = lx + 3.2 * look
    pen.poly([((bx - 6) * u, -81.5 * u), ((bx + 6) * u, -81.5 * u), ((bx + 3.4 * look) * u, -71.5 * u)], "#F6E79A", 1.8 * u)
    return img


def penguin_state(el, ts, tg):
    x, y = glide(el.get("x", 800), ts), el.get("y", 1060)
    for s, high, air in el.get("hops", []):
        f = (ts - s) / air
        if 0 < f < 1:
            y -= high * 4 * f * (1 - f)
    lean, turn = glide(el.get("lean", 0), ts), glide(el.get("turn", 0), ts)
    if abs(turn) > 0.05:
        x, y = rot(x, y, 540, 840, turn)
    return x, y, lean + turn


def draw_penguin(pen, el, p, t, ts, tg):
    """Friendly penguin, feet at x (k), y 1060, h 210. look (k) -1 left .. 1 right; up (k) 0-1 flippers raised; wave: true = waves
    with the flipper on the kid's side; turn (k) = turns with a turning `surface`; lean (k, deg, minus = to the left); hops [[s, height, seconds], ...]; blinks = [seconds]."""
    h, (x, y, lean) = el.get("h", 210), penguin_state(el, ts, tg)
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01:
        return
    up = glide(el.get("up", 0), ts)
    flap = 14 + 5 * math.sin(tg * 5)
    fl = fr = round((flap + (145 - flap) * up) / 5) * 5
    if el.get("wave"):
        fl = round((125 + 28 * math.sin(tg * 8.5)) / 7) * 7
    shut = any(0 <= ts - b < 0.13 for b in el.get("blinks", []))
    img = _penguin(h, fl, fr, round(glide(el.get("look", 0), ts) * 4) / 4, shut, pen.ss)
    if abs(glide(el.get("turn", 0), ts)) < 1:
        pen.ellipse(x, el.get("y", 1060) + 2, 0.24 * h, 0.045 * h, "#33506A", alpha=0.35 * al)
    if abs(lean) > 0.3:                                      # leans about its feet (= layer centre)
        img = img.rotate(-lean, resample=Image.BICUBIC)
    cx, cy = pen.P(x, y)
    m = img.getchannel("A")
    pen.img.paste(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))), m.point(lambda v: int(v * al)) if al < 1 else m)


def penguin_bbox(el):
    ks = _key_times(el.get("x"), el.get("lean"), el.get("up")) + [s + a / 2 for s, _, a in el.get("hops", [])]
    h, bs = el.get("h", 210), []
    side = 0.56 if el.get("wave") or max(_kvals(el.get("up", 0))) > 0 else 0.34
    for q in ks:
        x, y, lean = penguin_state(el, q, 0)
        c = [rot(a, b, 0, 0, lean) for a in (-side * h, side * h) for b in (-1.03 * h, 0.03 * h)]
        bs.append((x + min(a for a, _ in c), y + min(b for _, b in c), x + max(a for a, _ in c), y + max(b for _, b in c)))
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)


for _n, (_f, _b) in {
        "shaft": (draw_shaft, None), "surface": (draw_surface, None), "cutearth": (draw_cutearth, None), "airburst": (draw_airburst, None),
        "diver": (draw_diver, diver_bbox), "penguin": (draw_penguin, penguin_bbox),
        "pull": (draw_pull, lambda el: (lambda x, y, r: (x - 66, y - r, x + 66, y + r))(el.get("x", 230), el.get("y", 825), max(_kvals(el.get("len", 380))) / 2 + 9)),
        "signpop": (draw_signpop, lambda el: (el["x"] - el.get("w", 300) / 2, el["y"] - el.get("h", 110) / 2, el["x"] + el.get("w", 300) / 2 + 8, el["y"] + el.get("h", 110) / 2 + 12)),
        "centerline": (draw_centerline, lambda el: None),            # slides in and out through the frame edge on purpose
        "wallbump": (draw_wallbump, lambda el: (EARTH22[0] - 324, EARTH22[1] - 324, EARTH22[0] + 324, EARTH22[1] + 324))}.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)
TEXTY.add("signpop")


# ---- Ep23 dark-night-sky props: the kid on a pale hill with the ORANGE LINE OF SIGHT, and one drawn sky that can be a star field,
# a forest of trunks, a solid bright sky or a dark sky with a violet glow. Speed rule as before: hill, kid and sprites are painted
# once; the sky is a stretched one-pixel column plus plain shapes. (k) = number or keyframes [[s, v], ...] in speech seconds.
HILL_Y = 1365                                                # top of the hill in every scene
EYE23 = (240.5, 1126.5)                                      # the kid's eye: x 224, feet on HILL_Y, height 300, looking up
SKY23 = {"dark": ("#0E1743", "#31509E"), "bright": ("#FFF1AE", "#FFF1AE"), "violet": ("#4A3A9C", "#7A62C9")}
STAR_TONES = ("#FFFFFF", "#FFF6CF", "#FFEFA6")
VIOLET = "#B79BFF"
FIRST_STARS = ((90, 560, 17), (965, 470, 19), (610, 480, 16), (150, 860, 14), (1005, 720, 13), (290, 500, 15), (770, 112, 15),
               (620, 1040, 14), (95, 122, 16), (900, 1060, 15), (400, 124, 13), (1022, 112, 17))     # in switch-on order


def _full(el):
    return None


def _paint_hill(pen):
    pts = [(-20, HILL_Y)] + [(x, HILL_Y + 5 * math.sin(x / 190.0)) for x in range(-20, 1121, 20)] + [(1120, 1940), (-20, 1940)]
    pen.poly(pts, "#C6D3E0")
    pen.line([(x, y + 16) for x, y in pts[1:-2]], "#DCE6EF", 14)
    pen.line(pts[1:-2], INK, 9)
    for x, y, w in ((120, 1660, 60), (820, 1640, 80), (470, 1735, 70), (930, 1790, 56), (240, 1830, 80), (660, 1865, 64)):
        pen.line([(x, y), (x + w / 2, y - 9), (x + w, y)], "#A9BACB", 6)


@lru_cache(maxsize=4)
def _hill_tex(ss):
    im = Image.new("RGBA", (sm.W * ss, (sm.H - 1340) * ss), (0, 0, 0, 0))
    _paint_hill(Pen(im, 0, 1340, ss))
    return im, im.getchannel("A")


def draw_hill(pen, el, p, t, ts, tg):
    """Pale blue-grey hill, the same in every scene: full width from y 1365 down, empty behind the subtitles."""
    im, m = _hill_tex(pen.ss)
    pen.img.paste(im, (0, 1340 * pen.ss), m)


# -- kid + line of sight
def tip_at(tips, ts):
    """End of the line: tips [[s, x, y], ...] are turned about the eye (angle + length), so a sweep is an arc, not a chord."""
    q = [(s, math.atan2(x - EYE23[0], EYE23[1] - y), math.hypot(x - EYE23[0], y - EYE23[1])) for s, x, y in tips]
    a, r = glide([[s, v] for s, v, _ in q], ts), glide([[s, v] for s, _, v in q], ts)
    return EYE23[0] + r * math.sin(a), EYE23[1] - r * math.cos(a)


@lru_cache(maxsize=4)
def _shades23(ss):
    img, lp = sub_layer(80, 40, ss)
    for x in (-16.5, 16.5):
        lp.rrect(x - 15, -10, x + 15, 10, 7, INK, 0)
        lp.line([(x - 8, -5), (x - 2, -5)], "white", 3)
    lp.line([(-4, -5), (4, -5)], INK, 5)
    return img


def draw_gazer(pen, el, p, t, ts, tg):
    """The beanie kid on the hill (x 224, feet y 1365, h 300) and the orange line from his eye. looks [[s, {pose, mood, eyes,
    face: wide, flip}], ...] = steps (always looking up, so the eye never moves); blinks [s, ...]; tip [[s, x, y], ...] = end of the
    line (leave out = no line); line (k) = its alpha; shades [on, off] = seconds the sunglasses drop on and go."""
    look = {"pose": "look_up", "mood": "smile", "h": 300, "look": "up"} | dict(_step(el.get("looks") or [[-99, {}]], ts, {}))
    wide = look.pop("face", None) == "wide"
    shut = any(0 <= ts - b < 0.13 for b in el.get("blinks", []))
    if shut:
        look["eyes"], wide = 0, False
    wavy = "wave" in look["pose"]
    wt = round((tg * 7 / (2 * math.pi) % 1.0) * 24) / 24 * 2 * math.pi / 7 if wavy else 0.0
    img = _kid22(json.dumps(look, sort_keys=True), pen.ss, wt)
    pen.ellipse(224, HILL_Y + 3, 88, 12, "#33506A", alpha=0.38)
    cx, cy = pen.P(224, HILL_Y - 156)
    pen.img.paste(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))), img)
    ex, ey = EYE23
    if wide:
        for x in (207.5, ex):
            pen.ellipse(x, ey, 14, 15, "white", 3)
            pen.ellipse(x, ey - 2, 6, 6.6, INK)
    on, off = el.get("shades", (99, 99))
    glass = on - 0.3 <= ts < off + 0.3
    if glass:
        u = min(1.0, max(0.0, (ts - on + 0.3) / 0.3))
        v = max(0.0, (ts - off) / 0.3)
        dy, al = -230 * (1 - u * u) - 190 * v * v, min(1.0, 5 * u) * (1 - v)
        g = _shades23(pen.ss)
        gx, gy = pen.P(224, ey + dy)
        m = g.getchannel("A")
        pen.img.paste(g, (int(gx - g.width / 2), int(gy - g.height / 2)), m.point(lambda q: int(q * al)) if al < 1 else m)
    al = glide(el.get("line", 1.0), ts, 1.0)
    if el.get("tip") and al > 0.01:
        x, y = tip_at(el["tip"], ts)
        if al < 1:                                           # fading: draw on a small layer so edge and core fade as one
            x0, y0 = min(x, ex) - 14, min(y, ey) - 14
            lay = Image.new("RGBA", (int((abs(x - ex) + 28) * pen.ss), int((abs(y - ey) + 28) * pen.ss)), (0, 0, 0, 0))
            Pen(lay, x0, y0, pen.ss).oline([(ex, ey), (x, y)], "accent", 12, 3)
            pen.img.paste(lay, tuple(int(q) for q in pen.P(x0, y0)), lay.getchannel("A").point(lambda q: int(q * al)))
        else:
            pen.oline([(ex, ey), (x, y)], "accent", 12, 3)
        if not shut and not glass and look.get("eyes", 1) > 0.9:
            pen.ellipse(ex, ey, 5.4, 6.2, INK)               # his pupil stays visible at the start of the line


# -- the sky
@lru_cache(maxsize=8)
def _field23(_=0):
    """Stars (x, y, r, tone, turn, near 0-1, order 0-1, trunk) - trunk = (half width, colour, outline) for those that become trees."""
    import random
    r, out = random.Random(23), []
    hits = ((400, 560), (640, 520), (860, 620))

    def clear(x, y, s):                                      # nothing big in front of the three stars the line stops on
        for hx, hy in hits:
            dx, dy = hx - EYE23[0], hy - EYE23[1]
            L = math.hypot(dx, dy)
            f = ((x - EYE23[0]) * dx + (y - EYE23[1]) * dy) / L
            if 0 < f < L + 60 and abs((x - EYE23[0]) * dy - (y - EYE23[1]) * dx) / L < s + 14:
                return False
        return all(math.hypot(x - a[0], y - a[1]) > 1.25 * (s + a[2]) + 6 for a in out)

    near = [(400, 560), (640, 520), (860, 620), (84, 700), (1000, 800), (520, 1010), (250, 330), (760, 1100), (985, 330), (90, 200)]
    for i, (x, y) in enumerate(near):
        s = (31, 28, 33, 29, 27, 24, 25, 26, 24, 23)[i]
        out.append((x, y, s, 2 if i % 3 != 1 else 1, r.uniform(-14, 14), 1.0, 0.13 * i / 10, (s * 1.6, "#4C5B76", 6)))
    for n, s0, s1, o0, o1, dep, tr in ((17, 10, 14, 0.13, 0.36, 0.55, (20, "#7687A3", 4)), (46, 5, 7.5, 0.36, 0.66, 0.28, (17, "#A7B6CA", 2.5)),
                                       (300, 1.6, 3.6, 0.66, 1.0, 0.1, None)):
        for i in range(n):
            s = r.uniform(s0, s1)
            for _t in range(300):
                x = (i + r.uniform(0.2, 0.8)) * 1080 / n if tr else r.uniform(10, 1070)
                y = r.uniform(110, 1290)
                if clear(x, y, s):
                    break
            else:
                continue
            out.append((x, y, s, r.randrange(3), r.uniform(-20, 20), dep, o0 + (o1 - o0) * (r.random() if n > 40 else i / n), tr))
    return out


def _star23(pen, x, y, r, c, turn=0.0, alpha=1.0, outline=True):
    """Star sign: big = five soft points with a dark edge, middle = four thin points, small = dot."""
    if r < 4.5:
        pen.ellipse(x, y, r, r, c, alpha=alpha)
        return
    five = r >= 11
    n, inner = (5, 0.56) if five else (4, 0.34)
    k = 1.12 if five else 1.45
    pts = []
    for j in range(2 * n):
        a, q = math.pi * j / n - math.pi / 2 + math.radians(turn), r * k * (1 if j % 2 == 0 else inner)
        pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    if five and outline and alpha > 0.55:
        pen.line(pts + pts[:2], INK, max(5, r * 0.36))
    pen.poly(pts, c, alpha=alpha)


@lru_cache(maxsize=2)
def _fill_map(_=0):
    """When each sky pixel gets covered while star after star closes the gaps (0 first .. 235 last), painted once."""
    import random
    r = random.Random(7)
    im = Image.new("L", (sm.W * 2, HILL_Y * 2 + 20), 235)
    d = ImageDraw.Draw(im)
    disc = [(r.uniform(-20, 1100), r.uniform(-20, 1390), r.uniform(26, 58), 45 + 190 * (i / 1500) ** 0.8) for i in range(1500)]
    disc += [(x, y, s * 2.2 + 6, 40 * o) for x, y, s, _c, _t, _n, o, _k in _field23()]
    for x, y, s, v in sorted(disc, key=lambda q: -q[3]):
        d.ellipse([2 * (x - s), 2 * (y - s), 2 * (x + s), 2 * (y + s)], fill=int(v))
    return im.reduce(2)


@lru_cache(maxsize=24)
def _sky23(wash, glow, w, h):
    col1 = Image.new("RGB", (1, 128))
    for i in range(128):
        u = i / 127
        c = _mix(SKY23["dark"][0], SKY23["dark"][1], u ** 1.3)
        c = _mix(c, _mix(SKY23["violet"][0], SKY23["violet"][1], u), glow / 255)
        v = wash / 255                                       # yellow <-> pale blue <-> dark blue (straight mixing turns muddy)
        c = _mix(c, "#A9BFEA", v * 2) if v < 0.5 else _mix("#A9BFEA", SKY23["bright"][0], v * 2 - 1)
        col1.putpixel((0, i), rgba(c)[:3])
    return col1.resize((w, h), Image.BILINEAR)


def draw_nightsky(pen, el, p, t, ts, tg):
    """Drawn sky (backdrop) above the hill. Dark blue, or: wash (k) 0-1 = solid pale yellow; glow (k) 0-1 = even violet everywhere.
    field (k) 0-1 = how many of the endless stars are out, near big ones first; dim (k) = their alpha; push (k) 0-1 = camera push
    (near stars slide apart faster); dust (k) = faint far specks; trunks (k) 0-1 = the stars stretch into a wall of tree trunks; fill (k) 0-1 = star after star
    closes every gap until the sky is solid yellow; first = [start, end] seconds in which the twelve first stars switch on."""
    ss = pen.ss
    q = lambda k: int(round(255 * max(0.0, min(1.0, glide(el.get(k, 0), ts)))))
    w, h = pen.img.width, (HILL_Y + 10) * ss
    pen.img.paste(_sky23(q("wash"), q("glow"), w, h), (0, 0))
    f, dim, push, tr, fill = (glide(el.get(k, d), ts, d) for k, d in (("field", 0), ("dim", 1), ("push", 1), ("trunks", 0), ("fill", 0)))
    dust = glide(el.get("dust", 0), ts)
    if dust > 0.02 and fill < 1:                             # faint specks that make the camera push visible
        q4 = _rnd(41, 260)
        for i in range(65):
            dep = 0.35 + 0.65 * q4[4 * i + 2]
            z = 1 - 0.62 * dep * (1 - push)
            pen.ellipse(540 + (q4[4 * i] * 1240 - 620) * z, 620 + (q4[4 * i + 1] * 1440 - 640) * z, 2 + 1.7 * dep, 2 + 1.7 * dep, "#CFE0FF", alpha=0.6 * dust * dim)
    if f > 0 and fill < 1:
        trees = []
        for i, (x, y, r, c, turn, near, order, trunk) in enumerate(_field23()):
            u = min(1.0, max(0.0, (f * 1.06 - order) / 0.05))
            if u <= 0:
                continue
            z = 1 - 0.36 * near * (1 - push)
            x, y = 540 + (x - 540) * z, 620 + (y - 620) * z
            if trunk and tr > 0:
                trees.append((near, x, y, r, STAR_TONES[c], trunk, i))
                continue
            _star23(pen, x, y, r * z * (back(u) if near > 0.2 else u), STAR_TONES[c], turn, dim)
        for near, x, y, r, c, (hw, tone, ow), i in sorted(trees, key=lambda q: q[0]):
            v = min(1.0, max(0.0, tr * 1.3 - 0.3 * ((i * 37) % 10) / 10))
            v = v * v * (3 - 2 * v)
            if v < 0.03:
                _star23(pen, x, y, r, c, 0, dim)
                continue
            down, up = min(1.0, v * 1.5), max(0.0, v * 1.5 - 0.5)
            hw2 = _lerp(r * 0.6, hw, v)
            y0, y1 = _lerp(y - r * 0.6, -40, up), _lerp(y + r * 0.6, 1420, down)
            pen.rrect(x - hw2, y0, x + hw2, y1, min(hw2, 24), _mix(c, tone, min(1.0, v * 1.8)), ow)
            if near > 0.5 and v > 0.75:                      # a little bark
                b = (v - 0.75) * 4
                for j in range(9):
                    bx, by = x + hw * (((i * 7 + j * 5) % 11) / 11 - 0.5) * 1.2, 70 + j * 150 + (i * 53) % 110
                    pen.line([(bx, by), (bx, by + 46)], INK, 4, alpha=0.3 * b)
    if 0 < fill:
        if fill >= 1:
            pen.img.paste(rgba(SKY23["bright"][0])[:3], (0, 0, w, h))
        else:
            e, soft = fill * 262, 26
            m = _fill_map().point([int(255 * max(0.0, min(1.0, (e - v) / soft))) for v in range(256)])
            m = m if ss == 1 else m.resize((m.width * ss, m.height * ss), Image.NEAREST)
            pen.img.paste(rgba(SKY23["bright"][0])[:3], (0, 0), m)
    if el.get("first"):
        s0, s1 = el["first"]
        for i, (x, y, r) in enumerate(FIRST_STARS):
            u = (ts - s0 - (s1 - s0) * i / len(FIRST_STARS)) / 0.4
            if u > 0:
                _star23(pen, x, y, r * back(u), "#FFFFFF", (i * 23) % 40 - 20)


def draw_hitring(pen, el, p, t, ts, tg):
    """Small white ring that opens around a star the line has stopped on: at = [[s, x, y], ...]; fades after 0.75 s."""
    for s, x, y in el["hits"]:
        u = (ts - s) / 0.75
        if 0 <= u < 1:
            r, al = 40 + 20 * ease(min(1.0, u * 2)), min(1.0, 2.2 * (1 - u))
            pen.arc(x, y, r + 3, r + 3, 0, 360, INK, 15) if al > 0.9 else None
            pen.d.arc(pen.box(x - r, y - r, x + r, y + r), 0, 360, fill=rgba("white", al), width=pen.w(8))


def draw_lowsun(pen, el, p, t, ts, tg):
    """Pale yellow cartoon Sun: x, y (k), r 100, alpha (k). List it before the hill and it sinks behind it."""
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01:
        return
    x, y, r = el["x"], glide(el["y"], ts), el.get("r", 100)
    im = _sun23(r, pen.ss)
    cx, cy = pen.P(x, y)
    m = im.getchannel("A")
    pen.img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), m.point(lambda v: int(v * al)) if al < 1 else m)


@lru_cache(maxsize=4)
def _sun23(r, ss):
    img, lp = sub_layer(3.4 * r, 3.4 * r, ss)
    for i in range(12):
        a = math.pi * i / 6
        lp.oline([(1.24 * r * math.cos(a), 1.24 * r * math.sin(a)), (1.46 * r * math.cos(a), 1.46 * r * math.sin(a))], "#FFF1AE", 0.13 * r, 5)
    lp.ellipse(0, 0, r, r, "#FFF1AE", 8)
    lp.arc(0, 0, 0.74 * r, 0.74 * r, 195, 255, "white", 0.1 * r)
    return img


def draw_crossout(pen, el, p, t, ts, tg):
    """White text sign (text, w, h; pops in over `dur`) and / or a black cross with a white rim that lands at second `cross`
    (size, width), centred on the sign or moved by cross_off [dx, dy] so it hides no key word. Without text only the cross. alpha (k) fades both as one."""
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01:
        return
    if el.get("text"):
        _stamp(pen, _tex21("sign", el["text"], el.get("w", 430), el.get("h", 130)), el["x"], el["y"], max(0.05, back(p)), min(al, 4 * p))
    k = (ts - el.get("cross", 99)) / 0.35
    if k > 0:
        im = _cross23(el.get("size", 180), el.get("width", 30), round(min(1.0, k) * 20) / 20, pen.ss)
        dx, dy = el.get("cross_off", (0, 0))
        cx, cy = pen.P(el["x"] + dx, el["y"] + dy)
        m = im.getchannel("A")
        pen.img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), m.point(lambda v: int(v * al)) if al < 1 else m)


@lru_cache(maxsize=48)
def _cross23(size, width, k, ss):
    img, lp = sub_layer(size + width + 40, size + width + 40, ss)
    draw_cross(lp, {"x": 0, "y": 0, "size": size, "width": width, "color": "ink", "outline_color": "white"}, k, 0)
    return img


# -- balance scale
def draw_starscale(pen, el, p, t, ts, tg):
    """White balance scale (centre x 640, y 560-960): one big star in the left pan against far stars in the right one.
    alpha (k); tilt (k, deg, + = left side down); one = second the single faint star drops in; pour = [start, end] of the stream."""
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01:
        return
    ss = pen.ss
    lay = Image.new("RGBA", (740 * ss, 500 * ss), (0, 0, 0, 0))
    lp = Pen(lay, 340, 480, ss)
    X, Y, arm = 640, 592, 170
    a = math.radians(glide(el.get("tilt", 14), ts))
    L, R = (X - arm * math.cos(a), Y + arm * math.sin(a)), (X + arm * math.cos(a), Y - arm * math.sin(a))
    lp.rrect(X - 105, 928, X + 105, 960, 14, "white", 6)
    lp.rrect(X - 14, Y, X + 14, 936, 8, "white", 6)
    PH = 168                                                 # pan below the end of the beam
    pour = el.get("pour", (99, 100))
    heap = _heap23()
    for (bx, by), left in ((L, True), (R, False)):
        for s in (-1, 1):
            lp.line([(bx, by), (bx + s * 84, by + PH)], INK, 8)
            lp.line([(bx, by), (bx + s * 84, by + PH)], "white", 3)
        if left:
            _star23(lp, bx, by + PH - 48, 54, "#FFEFA6", 0)
        else:
            u = (ts - el.get("one", 99)) / 0.45
            if u > 0:
                _star23(lp, bx, by + PH - 8 - 150 * (1 - min(1.0, u) ** 2), 9, "#FFFFFF", 0, 0.85)
            for i, (hx, hy, r, c) in enumerate(heap):
                land = pour[0] + 0.45 + (pour[1] - pour[0] - 0.45) * (i / len(heap)) ** 0.8
                v = (ts - land + 0.45) / 0.45
                if v <= 0:
                    continue
                v = min(1.0, v)
                sx, sy = 1050 - 26 * ((i * 7) % 5) / 5, 566 + 11 * ((i * 11) % 7)
                fx, fy = bx + hx, by + PH - 8 - hy
                mx, my = fx + 40, sy - 20
                qx = (1 - v) ** 2 * sx + 2 * v * (1 - v) * mx + v * v * fx
                qy = (1 - v) ** 2 * sy + 2 * v * (1 - v) * my + v * v * fy
                lp.ellipse(qx, qy, r, r, STAR_TONES[c], 1.5)
        pan = ellipse_pts(bx, by + PH, 96, 40, 0, 180, 24)
        lp.poly(pan, "white", 6)
        lp.line([(bx - 96, by + PH), (bx + 96, by + PH)], INK, 7)
    lp.oline([L, (X, Y), R], "white", 15, 6)
    lp.ellipse(X, Y, 19, 19, "white", 6)
    m = lay.getchannel("A")
    pen.img.paste(lay, (340 * ss, 480 * ss), m.point(lambda v: int(v * al)) if al < 1 else m)


@lru_cache(maxsize=2)
def _heap23(_=0):
    """Resting places of the many small stars: a heap in the right pan (dx, height, r, tone), bottom row first."""
    import random
    r, out, row = random.Random(5), [], 0
    while row < 7:
        n = 13 - 2 * row
        for i in range(n):
            out.append(((i - (n - 1) / 2) * 11.5 + r.uniform(-2, 2), 3 + row * 9.5 + r.uniform(-1.5, 1.5), r.uniform(4.6, 6.6), r.randrange(3)))
        row += 1
    return out


# -- far starlight and the stretched violet wave
FAR_STARS = ((775, 505), (888, 548), (866, 652))


def draw_starlight(pen, el, p, t, ts, tg):
    """Three far-off stars (pale outlines at the right) and light dots on their way to the kid. s0 = second they set out (keep it
    equal minus the scene length at a cut), speed 0.1 = share of the way per second; alpha (k)."""
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01 or ts < el["s0"] - 0.35:
        return
    pop = back(min(1.0, max(0.0, (ts - el["s0"] + 0.35) / 0.35)))
    for i, (x, y) in enumerate(FAR_STARS):
        pts = []
        for j in range(10):
            a, q = math.pi * j / 5 - math.pi / 2, 27 * pop * (1 if j % 2 == 0 else 0.55)
            pts.append((x + q * math.cos(a), y + q * math.sin(a)))
        pen.line(pts + pts[:2], "#C9D8FF", 4, alpha=0.75 * al)
        for k in range(14):
            f = el.get("speed", 0.1) * (ts - el["s0"] - 0.42 * k)
            if f <= 0:
                break
            qx, qy = _lerp(x, EYE23[0], f), _lerp(y, EYE23[1], f)
            if math.hypot(qx - x, qy - y) < 30:
                continue
            r = 7.5 if k == 0 else 5
            pen.ellipse(qx, qy, r, r, "#FFFFFF", alpha=al)


def draw_violetwave(pen, el, p, t, ts, tg):
    """One violet light wave in the open sky, y 700, x 480-920, drifting left. lam (k) = length of a ripple in px, alpha (k)."""
    al = glide(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01:
        return
    x0, x1, lam = 484 - 34 * min(1.0, max(0.0, (ts - 0.9) / 3.2)), 918 - 34 * min(1.0, max(0.0, (ts - 0.9) / 3.2)), glide(el.get("lam", 46), ts)
    mid, pts = (x0 + x1) / 2, []
    for i in range(221):
        x = _lerp(x0, x1, i / 220)
        env = math.sin(math.pi * i / 220) ** 0.45
        pts.append((x, 700 - 52 * env * math.cos(2 * math.pi * (x - mid) / lam)))
    lay = Image.new("RGBA", (500 * pen.ss, 160 * pen.ss), (0, 0, 0, 0))
    lp = Pen(lay, 432, 620, pen.ss)
    lp.oline(pts, VIOLET, 11, 4)
    m = lay.getchannel("A")
    pen.img.paste(lay, (432 * pen.ss, 620 * pen.ss), m.point(lambda v: int(v * al)) if al < 1 else m)


for _n, (_f, _b) in {
        "nightsky": (draw_nightsky, None), "hill": (draw_hill, None),
        "gazer": (draw_gazer, lambda el: (100, 1030, 350, 1380)),    # the kid; the line itself has no layout box
        "hitring": (draw_hitring, _full), "lowsun": (draw_lowsun, _full), "starlight": (draw_starlight, _full),
        "crossout": (draw_crossout, lambda el: (el["x"] - el.get("w", 180) / 2, el["y"] - el.get("h", 180) / 2, el["x"] + el.get("w", 180) / 2 + 8, el["y"] + el.get("h", 180) / 2 + 12)),
        "starscale": (draw_starscale, lambda el: (375, 565, 905, 965)),
        "violetwave": (draw_violetwave, lambda el: (440, 636, 925, 764))}.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)
TEXTY.add("crossout")


# ---- Ep24 one-side-of-the-Moon props: the ORANGE FLAG on the Moon that always aims at the beanie kid. Angles here are in ordinary
# "math" degrees: 0 = right, 90 = up, 180 = left, growing ANTICLOCKWISE (= the way the Moon orbits and spins seen from above Earth's
# north pole). Speed rule as before: photo faces, Earth, room and kid are painted once, then only moved, turned, scaled or faded; only
# flag cloth, eyes, outlines and dots are drawn per frame. (k) = number or keyframes [[s, v], ...] in speech seconds.
FLOOR24 = "#C6D3E0"                                          # the hill colour, so subtitles look the same in every scene


def _dir24(deg):
    a = math.radians(deg)
    return math.cos(a), -math.sin(a)


def flag24(pen, x, y, deg, L, tg, wave=1.0):
    """Orange flag: pole foot at x, y, pole (white, L px) pointing along `deg`, waving cloth on its clockwise side near the tip."""
    dx, dy = _dir24(deg)
    nx, ny = _dir24(deg - 90)                                # clockwise side on screen (up when the pole points left)
    w = max(5.0, 0.055 * L)
    ow = max(2.6, 0.024 * L)
    pen.oline([(x, y), (x + L * dx, y + L * dy)], "white", w, ow)
    n, out, hi, lo = 12, 0.80 * L, 0.96 * L, 0.42 * L
    edge = lambda base: [(x + dx * (base + q) + nx * s, y + dy * (base + q) + ny * s) for s, q in
                         ((out * i / n + 0.4 * w, wave * 0.075 * L * min(1.0, 2.2 * i / n) * math.sin(5.4 * i / n - 7.5 * tg)) for i in range(n + 1))]
    pts = edge(hi) + edge(lo)[::-1]
    pen.line(pts + pts[:2], INK, 2 * ow + 1)
    pen.poly(pts, "accent")


def kid24(pen, x, y, h, spec, target, ts, tg, blinks=(), hop=0.0):
    """Beanie kid (feet at x, y) with big white eyes whose pupils aim at target (x, y) or None = straight ahead.
    spec: pose, mood, flip, wide (true = wide-eyed). Body stills are cached; only the eyes are drawn per frame."""
    spec = dict(spec)
    wide = bool(spec.pop("wide", False))
    shut = any(0 <= ts - b < 0.13 for b in blinks or ())
    look = {"pose": "stand", "mood": "wow" if wide else "smile", "h": h} | spec
    if shut:
        look["eyes"] = 0
    wt = round((tg * 7 / (2 * math.pi) % 1.0) * 24) / 24 * 2 * math.pi / 7 if "wave" in look["pose"] else 0.0
    u, y = h / 100, y - hop
    img = _kid22(json.dumps(look, sort_keys=True), pen.ss, wt)
    cx, cy = pen.P(x, y - 0.52 * h)
    pen.img.paste(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))), img)
    if shut:
        return
    ey = y - 77.5 * u
    dx, dy = ((target[0] - x), (target[1] - ey)) if target else (0.0, 0.0)
    d = math.hypot(dx, dy)
    k = min(1.0, d / (30 * u)) / d if d > 1 else 0.0
    rx, ry, rp = (5.5, 6.3, 2.2) if wide else (5.0, 5.4, 2.5)
    for sx in (-5.9, 5.9):
        ex = x + sx * u
        pen.ellipse(ex, ey, rx * u, ry * u, "white", max(1.6, 0.9 * u))
        pen.ellipse(ex + dx * k * (rx - rp - 0.7) * u, ey + dy * k * (ry - rp - 0.7) * u, rp * u, rp * u, INK)


@lru_cache(maxsize=4)
def _floor24(y, ss):
    im = Image.new("RGB", (sm.W * ss, max(1, (sm.H - y) * ss)), FLOOR24)
    if y > 0:
        p = Pen(im, 0, y, ss)
        p.d.rectangle(p.box(-9, y, sm.W + 9, y + 9), fill=INK)
        p.d.rectangle(p.box(-9, y + 9, sm.W + 9, y + 22), fill="#DCE6EF")
    return im


def draw_floor(pen, el, p, t, ts, tg):
    """Flat pale blue-grey panel from y (1365) to the bottom, the same colour as `hill`; y 0 = the whole frame."""
    y = int(el.get("y", HILL_Y))
    pen.img.paste(_floor24(y, pen.ss), (0, y * pen.ss))


# -- the real Moon, cut to a disc
@lru_cache(maxsize=4)
def _face24(path, cx, cy, r):
    """Photo disc (premultiplied, 1 texture px per photo px) with a thick #222 edge just outside the photo."""
    m = 0.05 * r
    im = Image.open(REPO / path).convert("RGB")
    n = int(2 * (r + m))
    x0, y0 = int(round(cx - r - m)), int(round(cy - r - m))
    ph = Image.new("RGB", (n, n), (0, 0, 0))
    ph.paste(im.crop((max(0, x0), max(0, y0), x0 + n, y0 + n)), (max(0, -x0), max(0, -y0)))
    c = n / 2

    def mask(q):
        a = Image.new("L", (4 * n, 4 * n), 0)
        ImageDraw.Draw(a).ellipse([4 * (c - q), 4 * (c - q), 4 * (c + q), 4 * (c + q)], fill=255)
        return a.reduce(4)

    out = Image.new("RGBA", (n, n), rgba(INK))
    out.paste(ph, (0, 0), mask(r - 3))
    out.putalpha(mask(r + 0.04 * r))
    return _pm(out)


@lru_cache(maxsize=2)
def _plains24(path):
    return json.loads((REPO / path).read_text())


def _nasa_at(el, ts):
    z = keyed(el.get("grow", 1.0), ts, 1.0)
    b = el.get("bounce")
    if b is not None and 0 < ts - b < 0.5:
        z *= 1 + 0.04 * math.sin(math.pi * (ts - b) / 0.5)
    return smooth(el["x"], ts), smooth(el["y"], ts), el.get("r", 240) * z


def draw_nasamoon(pen, el, p, t, ts, tg):
    """Real photo of the Moon cut to a round disc: path, disc [cx, cy, r] in photo px, x, y (k, eased), r 240, grow (k) size factor,
    bounce = second of one gentle 4 % bump. flag = {len, aim: [x, y]} (aims at that point) or {len, deg} plants the orange flag in the
    middle. plains = JSON file of outlines in disc radii ([[[x, y], ...], ...]) drawn in white during draw [s0, s1]."""
    x, y, r = _nasa_at(el, ts)
    cx, cy, rp = el["disc"]
    im = _face24(el["path"], cx, cy, rp)
    k = rp / el.get("r", 240)                                # texture px per frame px at grow 1
    z = r / el.get("r", 240)
    half = im.width / 2 / k * z
    _blit(_CV(pen), im, x - half, y - half, z, k)
    if el.get("plains") and ts > el["draw"][0]:
        u = min(1.0, (ts - el["draw"][0]) / (el["draw"][1] - el["draw"][0]))
        for q in _plains24(el["plains"]):
            pts = [(x + a * r, y + b * r) for a, b in q + q[:1]]
            pts = pts[:max(2, int(math.ceil(u * len(pts))))]
            pen.line(pts, INK, 11, alpha=1.0)
            pen.line(pts, "white", 6)
    f = el.get("flag")
    if f:
        deg = math.degrees(math.atan2(y - f["aim"][1], f["aim"][0] - x)) if f.get("aim") else f.get("deg", 90)
        L = f.get("len", 170)
        pen.ellipse(x, y, 0.10 * L, 0.07 * L, "#5E646C", max(2.6, 0.02 * L))
        flag24(pen, x, y, deg, L, tg)


def nasamoon_bbox(el):
    r = el.get("r", 240) * max(_kvals(el.get("grow"), 1.0)) * (1.04 if el.get("bounce") is not None else 1.0)
    xs, ys = _kvals(el["x"]), _kvals(el["y"])
    b = max(ys) + r
    return (min(xs) - r, min(ys) - r, max(xs) + r, min(b, HILL_Y - 5) if b > HILL_Y else b - 0.1 * r)   # hidden by the hill / round corner


def draw_watcher(pen, el, p, t, ts, tg):
    """Beanie kid whose eyes follow something: x, y (feet), h 300, target = [x, y] or keyframes [[s, x, y], ...] (eased),
    looks [[s, {pose, mood, wide, flip}], ...] = steps, blinks [s, ...]."""
    x, y, h = el["x"], el["y"], el.get("h", 300)
    q = el.get("target")
    if q and isinstance(q[0], list):
        q = (smooth([[k[0], k[1]] for k in q], ts), smooth([[k[0], k[2]] for k in q], ts))
    pen.ellipse(x, y + 3, 0.29 * h, 0.04 * h, "#33506A", alpha=0.38)
    kid24(pen, x, y, h, _step(el.get("looks") or [[-99, {}]], ts, {}), q, ts, tg, el.get("blinks"))


# -- cartoon Moon and Earth seen from above the north pole
@lru_cache(maxsize=2)
def _surface24(n):
    """Moon surface, n px per radius, flag direction = right (0 deg). One dark patch, one crater, both off-centre; no outline."""
    im = Image.new("RGB", (int(2.4 * n), int(2.4 * n)), "#D9DEE4")
    pen = Pen(im, -1.2, -1.2, n)
    patch = _smooth_loop([(0.30, -0.78), (0.62, -0.52), (0.52, -0.22), (0.18, -0.16), (-0.14, -0.30), (-0.20, -0.62), (0.02, -0.80)])
    pen.poly(patch, "#8793A2")
    pen.d.line([pen.P(*q) for q in patch + patch[:2]], fill="#6F7B8A", width=int(0.045 * n), joint="curve")
    pen.ellipse(-0.36, 0.40, 0.235, 0.235, "#6F7B8A")
    pen.ellipse(-0.36, 0.40, 0.185, 0.185, "#B4BDC8")
    pen.ellipse(-0.33, 0.43, 0.13, 0.13, "#C6CED7")
    return im


def moon24(pen, x, y, r, phi, a=1.0, b=1.0, axis=180.0):
    """Cartoon Moon turned by phi (surface and flag foot), outline stretched by a along `axis` (degrees) and b across it.
    The stretch does NOT turn with phi: the surface slides through the stretched shape. Returns the flag's foot."""
    ss, n = pen.ss, int(round(r * 1.5 * pen.ss))
    tex = _surface24(n)
    half = int(math.ceil(r * max(a, 1.0) * ss)) + 4
    ux, uy = _dir24(axis)
    s00, s01, s11 = 1 / b + (1 / a - 1 / b) * ux * ux, (1 / a - 1 / b) * ux * uy, 1 / b + (1 / a - 1 / b) * uy * uy
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    q = n / (r * ss)
    m = [q * v for v in (c * s00 - s * s01, c * s01 - s * s11, s * s00 + c * s01, s * s01 + c * s11)]
    o = tex.width / 2
    cx, cy = pen.P(x, y)
    px, py = int(round(cx)), int(round(cy))
    hx, hy = half + cx - px, half + cy - py
    im = tex.transform((2 * half, 2 * half), Image.AFFINE,
                       (m[0], m[1], o - m[0] * hx - m[1] * hy, m[2], m[3], o - m[2] * hx - m[3] * hy), Image.BILINEAR)
    fwd = lambda vx, vy: (lambda e: (x + b * vx + (a - b) * e * ux, y + b * vy + (a - b) * e * uy))(vx * ux + vy * uy)
    rim = [fwd(r * math.cos(math.pi * i / 60), r * math.sin(math.pi * i / 60)) for i in range(121)]
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon([(pen.P(*v)[0] - px + half, pen.P(*v)[1] - py + half) for v in rim], fill=255)
    pen.img.paste(im, (px - half, py - half), mask)
    pen.line(rim, INK, 8)
    dx, dy = _dir24(phi)
    return fwd(r * dx, r * dy)


@lru_cache(maxsize=4)
def _polar24(R, rot_deg, x0, y0, x1, y1):
    """Cartoon Earth from above the north pole, centre (0, 0), radius R; only the box x0..y1 is painted. Longitude rot_deg points
    right and longitudes grow anticlockwise."""
    import numpy as np
    flat, _r, _l, w = _globe_map()
    k = 2.0
    yy, xx = np.mgrid[0:int((y1 - y0) * k), 0:int((x1 - x0) * k)]
    xx, yy = x0 + (xx + 0.5) / k, y0 + (yy + 0.5) / k
    d = np.hypot(xx, yy)
    lat = np.arccos(np.clip(d / R, 0, 1))
    lon = np.degrees(np.arctan2(-yy, xx)) + rot_deg
    row = np.clip(((0.5 - lat / math.pi) * 1080).astype(int), 0, 1079)
    c = ((lon + 180) % 360 / 360 * w).astype(int) % w
    rgb = flat[row, c].astype(float)
    inner = np.clip((R - 9 - d) * k + 0.5, 0, 1)[..., None]
    rgb = rgb * inner + np.array(rgba(INK)[:3]) * (1 - inner)
    al = np.clip((R - d) * k + 0.5, 0, 1) * 255
    return _pm(Image.fromarray(np.dstack([rgb, al]).astype("uint8"), "RGBA"))


ORBIT24 = (540, 850, 320, 80, 110)                           # Earth centre x, y, orbit radius, Moon radius, Earth radius


def lap_angle(lap, ts):
    """Moon's place on its orbit. lap [s0, s1, deg0, deg1, soft]: even speed from s0, slowing to a stop over the last `soft` s."""
    s0, s1, d0, d1, soft = (list(lap) + [0.5])[:5]
    T = s1 - s0
    v = 1 / (T - soft / 2)
    q = min(max(ts - s0, 0.0), T)
    f = v * q if q < T - soft else 1 - v * (T - q) ** 2 / (2 * soft)
    return d0 + (d1 - d0) * f


def draw_orbitview(pen, el, p, t, ts, tg):
    """Orbit seen from above the north pole: small Earth at (540, 850) with the kid (170 px) in front, Moon (radius 80) on a 320 px
    circle with the flag on its rim. lap [s0, s1, deg0, deg1, soft] (see lap_angle; deg1 > deg0 = anticlockwise). Default: one turn per
    lap, the flag always points at the kid; hold = degrees: the Moon does not turn, the flag keeps that direction. ring true = thin faint
    orbit circle; trail true = white dots left behind the Moon; looks / blinks as in `watcher`; hop = second of a small jump."""
    X, Y, D, r, R = ORBIT24
    if el.get("ring"):
        pen.d.ellipse(pen.box(X - D, Y - D, X + D, Y + D), outline=rgba("white", 0.38), width=pen.w(4))
    a = lap_angle(el["lap"], ts)
    if el.get("trail"):
        a0, n = el["lap"][2], 40
        for i in range(n):
            if a - a0 >= 360 * i / n:
                ux, uy = _dir24(a0 + 360 * i / n)
                pen.ellipse(X + D * ux, Y + D * uy, 7, 7, "white")
    _blit(_CV(pen), _polar24(R, -60, -R - 2, -R - 2, R + 2, R + 2), X - R - 2, Y - R - 2, 1.0, 2.0)
    ux, uy = _dir24(a)
    mx, my = X + D * ux, Y + D * uy
    j = ts - el.get("hop", 99)
    hop = 16 * math.sin(math.pi * j / 0.36) if 0 < j < 0.36 else 0.0
    kid24(pen, X, Y + 85, 170, _step(el.get("looks") or [[-99, {}]], ts, {}), (mx, my), ts, tg, el.get("blinks"), hop)
    phi = el["hold"] if el.get("hold") is not None else a + 180
    fx, fy = moon24(pen, mx, my, r, phi)
    flag24(pen, fx, fy, phi, 70, tg)


def orbitview_bbox(el):
    X, Y, D, r, _R = ORBIT24
    pad = 76 if el.get("hold") is not None else 0            # a flag that does not turn sticks out on the far side
    return (X - D - r - pad, Y - D - r, X + D + r, Y + D + r)


def spin24(el, ts):
    """Direction of the flag while the spin slows down and locks at 180 (left, on the kid) at second `lock`."""
    s0, s1, w, q = el["brake"], el["lock"], el.get("fast", 1.05), 1.6
    left = w * (s1 - s0) / q * ((s1 - max(ts, s0)) / (s1 - s0)) ** q if ts < s1 else 0.0
    return 180 - 360 * (left + w * max(0.0, s0 - ts))


@lru_cache(maxsize=2)
def _tug24(ss):
    img, lp = sub_layer(120, 70, ss)
    lp.oline([(44, 0), (-14, 0)], "white", 13, 5)
    head = [(-50, 0), (-12, -25), (-12, 25)]
    lp.line(head + head[:2], INK, 10)
    lp.poly(head, "white")
    lp.line([(30, 0), (-20, 0)], "white", 13)
    return img.rotate(-17, resample=Image.BICUBIC, expand=True)


def draw_tidelock(pen, el, p, t, ts, tg):
    """Close view from above: Earth's edge at the left with the kid (x 180, feet y 980), Moon (radius 180) at (640, 850) spinning
    anticlockwise `fast` turns a second. stretch = second its outline stretches 12 % (near end 20 deg ahead of the line to Earth, it
    does not turn with the surface); arrows [on, off] = white arrows that tug the near bulge back; the spin slows from `brake` and locks
    at `lock` with the flag on the kid and the bulge on the line to Earth. looks / blinks as in `watcher`."""
    _blit(_CV(pen), _polar24(680, 5, 360, -680, 682, 520), 0, 170, 1.0, 2.0)
    phi = spin24(el, ts)
    u = ease(min(1.0, max(0.0, (ts - el["stretch"]) / 0.8)))
    v = min(1.0, max(0.0, (ts - el["brake"]) / (el["lock"] - el["brake"])))
    v = v * v * (3 - 2 * v)
    hold = math.floor(ts / 0.14) * 0.14                      # eyes jump from place to place, they do not glide
    ex, ey = _dir24(spin24(el, min(hold, ts) if ts < el["lock"] - 0.8 else ts))
    kid24(pen, 180, 980, 260, _step(el.get("looks") or [[-99, {}]], ts, {}), (640 + 250 * ex, 850 + 250 * ey), ts, tg, el.get("blinks"))
    fx, fy = moon24(pen, 640, 850, 180, phi, 1 + 0.12 * u, 1 - 0.05 * u, 200 - 20 * v)
    on, off = el["arrows"]
    if on < ts < off + 0.4:
        k, al = back(min(1.0, (ts - on) / 0.3)), 1 - max(0.0, (ts - off) / 0.4)
        im = _tug24(pen.ss)
        if k < 0.999 or k > 1.001:
            im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
        m = im.getchannel("A")
        m = m.point(lambda q: int(q * al)) if al < 1 else m
        pull = 5 * math.sin(2 * math.pi * 1.2 * (ts - on))   # small steady tug
        for x, y in ((386, 868), (396, 936)):
            cx, cy = pen.P(x - pull, y - 0.3 * pull)
            pen.img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), m)
    flag24(pen, fx, fy, phi, 100, tg)


# -- the walk around the chair, from above
def _paint_room24(pen):
    pen.rrect(80, 470, 920, 1250, 10, INK)
    pen.rrect(102, 492, 898, 1228, 4, "#F3EAD7")
    for y in range(600, 1228, 122):
        pen.line([(106, y), (894, y)], "#E4D8BF", 4)
    # chair: four feet, seat, back rest at the top
    for sx in (-1, 1):
        for sy in (-1, 1):
            pen.ellipse(540 + 50 * sx, 852 + 50 * sy, 13, 13, "#2A5CA6", 5)
    pen.rrect(480, 792, 600, 912, 20, "#3B7DD8", 7)
    pen.rrect(498, 822, 582, 896, 12, "#6AA2EC")
    pen.rrect(472, 778, 608, 808, 14, "#2A5CA6", 7)


ROOM24 = {"door": (540, 474), "window": (91, 850), "clock": (540, 1232), "plant": (866, 850)}


def _paint_item24(pen, kind, lit):
    """One wall thing, centre (0, 0). Unlit = the same thing, greyer."""
    c = (lambda q: q) if lit else (lambda q: _mix(q, "#9AA3AD", 0.45))
    if kind == "door":
        pen.rrect(-62, -70, 62, 70, 8, c("#2A9BA8"), 7)
        for y0, y1 in ((-54, -6), (10, 54)):
            pen.rrect(-42, y0, 42, y1, 6, c("#57BCC7"), 4)
        pen.ellipse(47, 4, 7, 7, c("#FFF1AE"), 3)
    elif kind == "window":
        pen.rrect(-34, -90, 34, 90, 8, c("#FFFFFF"), 7)
        pen.rrect(-20, -76, 20, 76, 3, c("#BFE6FF"), 4)
        pen.line([(-20, 0), (20, 0)], INK, 5)
        pen.line([(-10, -48), (8, -62)], "white", 5)
        pen.line([(-10, 40), (8, 26)], "white", 5)
    elif kind == "clock":
        pen.ellipse(0, 0, 52, 52, c("#FFFFFF"), 8)
        for i in range(12):
            a = math.pi * i / 6
            pen.line([(38 * math.cos(a), 38 * math.sin(a)), (33 * math.cos(a), 33 * math.sin(a))], INK, 3)
        pen.line([(0, 0), (0, -27)], INK, 5)
        pen.line([(0, 0), (18, 8)], INK, 6)
    else:
        pen.poly([(-26, 16), (26, 16), (19, 62), (-19, 62)], c("#FFFFFF"), 6)
        for deg, L in ((90, 74), (55, 62), (125, 62), (25, 46), (155, 46)):
            dx, dy = _dir24(deg)
            px, py = _dir24(deg - 90)
            q = _smooth_loop([(0, 14), (dx * L * 0.5 + px * 13, 14 + dy * L * 0.5 + py * 13), (dx * L, 14 + dy * L),
                              (dx * L * 0.5 - px * 13, 14 + dy * L * 0.5 - py * 13)])
            pen.line(q + q[:2], INK, 9)
            pen.poly(q, c("#4CB86B"))
        pen.rrect(-31, 10, 31, 24, 5, c("#FFFFFF"), 5)


@lru_cache(maxsize=12)
def _room_tex(kind, lit=False):
    if kind == "room":
        im, pen = _sheet(860, 800, 2.0, None, 70, 460)
        _paint_room24(pen)
        return _pm(im)
    im, pen = _sheet(360, 360, 2.0, None, -180, -180)
    if kind == "glow":
        g = Image.radial_gradient("L").resize(im.size, Image.BILINEAR)
        im = Image.new("RGBA", im.size, rgba("#FFE873"))
        im.putalpha(g.point(lambda v: int(245 * max(0.0, min(1.0, 1.5 * (1 - v / 160))) ** 1.3)))
    else:
        _paint_item24(pen, kind, lit)
    return _pm(im)


@lru_cache(maxsize=16)
def _topkid24(step, ss):
    """Beanie kid from straight above, facing up, both arms forward. step 0-7 = place in the side-step (feet)."""
    img, lp = sub_layer(260, 260, ss)
    s = math.sin(2 * math.pi * step / 8)
    for k, off in ((-1, max(0, s)), (1, max(0, -s))):
        lp.ellipse(20 * k + 12 * s, -4 - 10 * off, 13, 24, "#333333", 5)
    for k in (-1, 1):
        lp.oline([(46 * k, 2), (42 * k, -42), (12 * k, -66)], "blue", 19, 5)
        lp.ellipse(8 * k, -68, 11, 11, "skin", 5)
    lp.rrect(-60, -25, 60, 29, 27, "blue", 6)
    lp.ellipse(0, -11, 31, 31, "skin", 5)                    # a little of his face shows in front of the beanie
    lp.ellipse(0, 4, 36, 34, "darkred", 6)
    lp.ellipse(0, 6, 27, 25, "red")
    lp.ellipse(0, 7, 11, 11, "red", 5)
    return img


def draw_chairlap(pen, el, p, t, ts, tg):
    """Square room from above (x 80-920, y 470-1250) with a blue chair in the middle; the kid walks one lap anticlockwise around it,
    always facing it and holding the flag out: lap [s0, s1, deg0, deg1, soft] (start at the bottom = -90). Door, window, clock and
    plant get a pale-yellow glow when he faces them (every quarter lap; the door from the start) and keep it."""
    cv = _CV(pen)
    _blit(cv, _room_tex("room"), 70, 460)
    s0, s1 = el["lap"][:2]
    a0 = el["lap"][2]
    a = lap_angle(el["lap"], ts)
    lit = [1.0] + [ease(min(1.0, max(0.0, (a - a0 - 90 * i + 14) / 16))) for i in (1, 2, 3)]
    for (kind, (x, y)), v in zip(ROOM24.items(), lit):
        if v > 0:
            _blit(cv, _room_tex("glow"), x - 180, y - 180, 1.0, 2.0, v)
        _blit(cv, _room_tex(kind), x - 180, y - 180)
        if v > 0:
            _blit(cv, _room_tex(kind, True), x - 180, y - 180, 1.0, 2.0, v)
    ux, uy = _dir24(a)
    x, y = 540 + 230 * ux, 850 + 230 * uy
    walking = s0 <= ts < s1
    pen.ellipse(x + 5, y + 9, 62, 58, "#6B5B3E", alpha=0.25)
    sway = 2.5 * math.sin(2 * math.pi * 1.9 * ts) if walking else 0.0
    img = _topkid24(int(ts * 1.9 * 8) % 8 if walking else 0, pen.ss).rotate(a + 90 + sway, resample=Image.BICUBIC)
    fx, fy = _dir24(a + 180)                                 # facing the chair
    flag24(pen, x + 60 * fx, y + 60 * fy, a + 180, 80, tg)
    cx, cy = pen.P(x, y)
    pen.img.paste(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))), img)


# -- the sunlit far side in front of Earth (DSCOVR EPIC)
EPIC24 = (326.4, 925.0, 172.0)                               # the Moon in the frame at zoom 1: centre x, y and ring radius


@lru_cache(maxsize=2)
def _epic24(path):
    return Image.open(REPO / path).convert("RGB")


def draw_farphoto(pen, el, p, t, ts, tg):
    """DSCOVR EPIC photo (path) at frame width, top edge at y 250, black above and below (backdrop; list `floor` after it). zoom (k,
    linear) about the Moon; ring [s0, s1] = seconds in which a white ring draws itself around the Moon. Needs a `credit`."""
    im = _epic24(el["path"])
    z, (x, y, r) = keyed(el.get("zoom", 1.0), ts, 1.0), EPIC24
    pen.img.paste((0, 0, 0), (0, 0, pen.img.width, HILL_Y * pen.ss))
    _blit(_CV(pen), im, x * (1 - z), y - (y - 250) * z, z, im.width / sm.W)
    if el.get("ring") and ts > el["ring"][0]:
        u = ease(min(1.0, (ts - el["ring"][0]) / (el["ring"][1] - el["ring"][0])))
        pts = ellipse_pts(x, y, r * z, r * z, 90, 90 + 360 * u, 90)
        pen.line(pts, INK, 13)
        pen.line(pts, "white", 7)


for _n, (_f, _b) in {
        "floor": (draw_floor, None), "farphoto": (draw_farphoto, None),
        "nasamoon": (draw_nasamoon, nasamoon_bbox), "orbitview": (draw_orbitview, orbitview_bbox),
        "watcher": (draw_watcher, lambda el: (el["x"] - 0.42 * el.get("h", 300), el["y"] - 1.1 * el.get("h", 300), el["x"] + 0.42 * el.get("h", 300), el["y"] + 15)),
        "tidelock": (draw_tidelock, lambda el: (355, 565, 925, 1135)),                    # the whole circle swept by the flag
        "chairlap": (draw_chairlap, lambda el: (57, 404, 932, 1292))}.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)


# ---- Ep25 the-Sun-disappears props: the LAST SUNBEAM (orange, with a clear tail) seen from a grassy hill and from space. Speed rule as
# before: skies, Sun, grass, frost, glow and Earth are painted once, then only moved, scaled, masked or faded; only the kid's eyes, lines
# and clock hands are drawn per frame. (k) = number or keyframes [[s, v], ...] in speech seconds. Fixed places of the hill view:
SUN25, SUN25_R, LAND25 = (760, 820), 150, (400, 1325)        # the Sun in the sky, and where the last beam meets the grass
GRASS25, SKYBOT25 = 1290, 1300                               # top of the grass strip (it ends at HILL_Y); the sky is painted down to here
ORB25 = (540, 850, 320, 55, 70)                              # empty middle x, y, orbit radius, Earth radius, radius of the dashed outline
KID_POSES |= {"visor": ((-12, -6), (140, -130)), "grab": ((-150, 150), (150, -150)), "push": ((-30, 60), (120, -135)),
              "drink_up": ((-30, 60), (152, 163))}
for _i in range(9):                                          # the glass travels from the belly (0) to the mouth (8)
    KID_POSES[f"drink{_i}"] = ((-30 - 0.75 * _i, 60 + 7.5 * _i), (12, 6))


def _tint25(lum):
    """Grey value -> pale yellow to white (the same ramp for the photo and for the drawn Sun)."""
    stops = ((0, (58, 54, 44)), (70, (176, 160, 104)), (125, (252, 234, 160)), (170, (255, 240, 176)), (215, (255, 252, 232)), (255, (255, 254, 244)))
    return [tuple(int(_lerp(a[1][c], b[1][c], (v - a[0]) / (b[0] - a[0]))) for a, b in zip(stops, stops[1:]) if a[0] <= v <= b[0])[0] for c in range(3) for v in lum]


@lru_cache(maxsize=6)
def _sun25(photo, r, ss):
    """Sun sprite with a #222 edge. photo "path|cx|cy|r" (fractions of the width) = the real one, grey then tinted; without cut-out
    ("drawn|" + the same) = a smooth cartoon disc with the photo's own average brightness at every distance from its middle."""
    import numpy as np
    drawn = photo.startswith("drawn|")
    f, cx, cy, q = photo.removeprefix("drawn|").split("|")
    g = Image.open(REPO / f).convert("L")
    cx, cy, q = (float(v) * g.width for v in (cx, cy, q))
    n = int(2 * r * ss)
    g = g.crop((int(cx - q), int(cy - q), int(cx + q), int(cy + q))).resize((n, n), Image.LANCZOS)
    if drawn:
        a = np.asarray(g).astype(float)
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.clip((np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5) / (n / 2) * 40).astype(int), 0, 41)
        prof = np.array([np.median(a[d == i]) if (d == i).any() else 0 for i in range(42)])
        fine = np.interp(np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5) / (n / 2) * 40 - 0.5, np.arange(38), prof[:38])
        g = Image.fromarray(fine.astype("uint8"), "L")
    rgb = Image.merge("RGB", (g, g, g)).point(_tint25(range(256)))
    m = int(9 * ss)
    out = Image.new("RGBA", (n + 2 * m, n + 2 * m), rgba(INK, 0))
    big = Image.new("L", (2 * out.width, 2 * out.width), 0)
    ImageDraw.Draw(big).ellipse([2, 2, big.width - 3, big.width - 3], fill=255)
    out.paste(Image.new("RGBA", out.size, rgba(INK)), (0, 0), big.reduce(2))
    big = Image.new("L", (2 * n, 2 * n), 0)
    ImageDraw.Draw(big).ellipse([4, 4, 2 * n - 5, 2 * n - 5], fill=255)
    out.paste(rgb, (m, m), big.reduce(2))
    return out


def _paste25(pen, im, cx, cy, alpha=1.0):
    """Paste a ready sprite (already at pen.ss) centred on a frame point, faded by alpha."""
    if alpha <= 0.004:
        return
    px, py = pen.P(cx, cy)
    m = im.getchannel("A")
    pen.img.paste(im, (int(round(px - im.width / 2)), int(round(py - im.height / 2))), m.point(lambda v: int(v * alpha)) if alpha < 1 else m)


@lru_cache(maxsize=2)
def _daysky25(_=0):
    """(sky, the same sky where a sun ray lies, ray strength by distance), 1 px per frame px, y 0 to SKYBOT25."""
    import numpy as np
    column = Image.new("RGB", (1, 256))
    for i in range(256):
        column.putpixel((0, i), rgba(_mix("#3D9BEA", "#B4E2FB", (i / 255) ** 1.1))[:3])
    sky = column.resize((sm.W, SKYBOT25), Image.BILINEAR)
    yy, xx = np.mgrid[0:SKYBOT25, 0:sm.W]
    d = np.hypot(xx - SUN25[0], yy - SUN25[1])
    halo = np.clip(1 - (d - SUN25_R) / 90, 0, 1) ** 1.5 * 0.55
    lit = Image.new("RGB", sky.size, "#FFF6BE")
    sky = Image.composite(lit, sky, Image.fromarray((255 * halo).astype("uint8"), "L"))
    fall = np.clip(0.80 - 0.50 * (d - 150) / 900, 0.22, 0.80)
    return sky, lit, Image.fromarray((255 * fall).astype("uint8"), "L")


@lru_cache(maxsize=4)
def _nightsky25(ss):
    im = Image.new("RGB", (sm.W * ss, SKYBOT25 * ss))
    im.paste(_sky(16, sm.W * ss, sm.H * ss), (0, 0))
    pen = Pen(im, 0, 0, ss)
    r = _rnd(2501, 400)
    for i in range(62):
        x, y, q = 20 + 1040 * r[3 * i], 20 + 1240 * r[3 * i + 1], 1.7 + 2.3 * r[3 * i + 2] ** 2
        if math.hypot(x - 560, y - 520) > 120 and math.hypot(x - 240, y - 600) > 75:
            pen.ellipse(x, y, q, q, ("#FFFFFF", "#FFF1B8", "#CFE4FF")[i % 3])
    return im


@lru_cache(maxsize=2)
def _halfmoon25(ss):
    img, lp = sub_layer(110, 110, ss)
    a = math.degrees(math.atan2(SUN25[1] - 600, SUN25[0] - 240))                # the lit half faces the Sun
    lp.poly(ellipse_pts(0, 0, 44, 44, a - 90, a + 90, 50), "#FFFFFF")
    for px, py, q in ((20, -14, 7), (12, 20, 9), (30, 10, 5)):
        lp.ellipse(px, py, q, q, "#D5E3EE")
    return img


def draw_hillsky(pen, el, p, t, ts, tg):
    """Sky of the hill view (backdrop; list `grass` after it). sun "path|cx|cy|r" = the real Sun photo toned pale yellow (add a
    `credit`), "drawn|path|cx|cy|r" = the matching drawn Sun, none = no Sun; always at (760, 820), r 150, with slowly swaying pale
    rays. dark = second the day turns to night once, in 0.3 s (-9 = night all along); moon = faint half Moon at (240, 600), goes out
    in 0.2 s at second `moon_out`; jupiter = steady cream dot at (560, 520) in the dark, swells once at second `swell`."""
    ss = pen.ss
    u = min(1.0, max(0.0, (ts - el["dark"]) / 0.3)) if el.get("dark") is not None else 0.0
    u = u * u * (3 - 2 * u)
    if u < 1:
        sky, lit, fall = _daysky25()
        mask = Image.new("L", (sm.W, SKYBOT25), 0)
        d = ImageDraw.Draw(mask)
        sway = 3.2 * math.sin(tg * 2 * math.pi / 6.5)
        for i in range(10):
            mid, half = 143.5 + 36 * i + sway, 8.2 + 1.2 * math.sin(tg * 0.9 + 2.1 * i)     # degrees, 0 = right, downwards positive
            a, b = math.radians(mid - half), math.radians(mid + half)
            R = 1700
            d.polygon([SUN25, (SUN25[0] + R * math.cos(a), SUN25[1] + R * math.sin(a)), (SUN25[0] + R * math.cos(b), SUN25[1] + R * math.sin(b))], fill=255)
        mask = mask.reduce(2).resize(mask.size, Image.BILINEAR)
        day = Image.composite(lit, sky, ImageChops.multiply(mask, fall))
        if ss != 1:
            day = day.resize((day.width * ss, day.height * ss), Image.NEAREST)
        if el.get("sun"):
            _paste25(Pen(day, 0, 0, ss), _sun25(el["sun"], SUN25_R, ss), *SUN25)
        pen.img.paste(day if u <= 0 else Image.blend(day, _nightsky25(ss), u), (0, 0))
    else:
        pen.img.paste(_nightsky25(ss), (0, 0))
    if el.get("moon"):
        _paste25(pen, _halfmoon25(ss), 240, 600, 0.72 * (1 - min(1.0, max(0.0, (ts - el.get("moon_out", 99)) / 0.2))))
    if el.get("jupiter") and u > 0:
        k = (ts - el.get("swell", 99)) / 0.7
        q = 12 * (1 + (0.6 * math.sin(math.pi * k) ** 2 if 0 < k < 1 else 0))
        for w, a in ((2.4, 0.14), (1.65, 0.28)):
            pen.ellipse(560, 520, q * w, q * w, "#FFF6DC", alpha=a * u)
        pen.ellipse(560, 520, q, q, "#FFF6DC", alpha=u)


@lru_cache(maxsize=6)
def _grass25(kind, ss):
    """Grass strip and the pale panel below it. kind day / night = the strip with its blades; frost = icy white layer over the strip."""
    top = GRASS25 - 26
    im = Image.new("RGBA", (sm.W * ss, (HILL_Y - top) * ss), (0, 0, 0, 0))
    pen = Pen(im, 0, top, ss)
    fill, dark, light = {"day": ("#86CF6C", "#4E9E4B", "#B4E59B"), "night": ("#2F6250", "#1E4539", "#4C8169"),
                         "frost": ("#E6F2FB", "#A9C8E0", "#FFFFFF")}[kind]
    r = _rnd(77, 400)
    for i in range(46):                                      # blades along the top edge
        x, h = 12 + 23.2 * i + 9 * r[i], 10 + 13 * r[50 + i]
        q = [(x - 8, GRASS25 + 6), (x + 5 * (r[100 + i] - 0.5), GRASS25 - h), (x + 8, GRASS25 + 6)]
        pen.poly(q, fill)
        pen.line(q, INK, 4)
    pen.d.rectangle(pen.box(-5, GRASS25 + 1, sm.W + 5, HILL_Y), fill=rgba(fill))
    for i in range(70):
        x, y = 1070 * r[150 + i], GRASS25 + 12 + 50 * r[230 + i]
        c = light if i % 2 else dark
        pen.line([(x - 6, y - 7), (x, y + 2), (x + 6, y - 9)], c, 3)
        if kind == "frost" and i % 3 == 0:                   # little ice stars
            for a in (0, 60, 120):
                dx, dy = 9 * math.cos(math.radians(a)), 9 * math.sin(math.radians(a))
                pen.line([(x - dx + 20, y - dy), (x + dx + 20, y + dy)], "#8FB8D8", 2.4)
    return im


@lru_cache(maxsize=2)
def _glow25(ss):
    """Orange patch in the ground, 300 x 50, soft edge."""
    g = Image.radial_gradient("L").resize((300 * ss, 50 * ss), Image.BILINEAR)      # 0 in the middle, 181 at the edge of the ellipse
    out = Image.new("RGBA", g.size, rgba("accent"))
    out.putalpha(g.point(lambda v: int(255 * min(1.0, max(0.0, (181 - v) / 62)))))
    return out


def draw_grass(pen, el, p, t, ts, tg):
    """Ground of the hill view (backdrop, after `hillsky`): green strip y 1290-1365, plain pale panel below it that never darkens.
    dark = second as in `hillsky`. glow [[s, size, alpha], ...] = the orange patch (stored heat) under the kid's feet, 300 x 50 at
    (330, 1330); glow_from = it opens from where the beam landed. frost [s0, s1] = frost creeps in from both frame edges and closes at the kid."""
    ss, top = pen.ss, GRASS25 - 26
    u = min(1.0, max(0.0, (ts - el["dark"]) / 0.3)) if el.get("dark") is not None else 0.0
    pen.img.paste(_floor24(HILL_Y, ss), (0, HILL_Y * ss))
    day, night = _grass25("day", ss), _grass25("night", ss)
    im = day if u <= 0 else night if u >= 1 else Image.blend(day, night, u)
    pen.img.paste(im, (0, top * ss), im)
    if el.get("glow"):
        z, a = (keyed([[k[0], k[i]] for k in el["glow"]], ts) for i in (1, 2))
        if z > 0.03 and a > 0.01:
            g = _glow25(ss)
            g = g.resize((max(2, int(g.width * z)), max(2, int(g.height * (0.35 + 0.65 * z)))), Image.BILINEAR) if z != 1 else g
            _paste25(pen, g, _lerp(LAND25[0], 330, min(1.0, z)) if el.get("glow_from") else 330, 1330, a)
    if el.get("frost") and ts > el["frost"][0]:
        s0, s1 = el["frost"]
        q = min(1.0, (ts - s0) / (s1 - s0))
        fr = _grass25("frost", ss)
        m = Image.new("L", fr.size, 0)
        d = ImageDraw.Draw(m)
        r = _rnd(31, 20)
        h = fr.height
        for edge, goal in ((0, 340), (sm.W, 290)):           # two jagged fronts; they overlap a little when they meet
            s = 1 if goal > edge else -1
            x = _lerp(edge - 40 * s, goal, q)
            pts = [((x + s * (26 if i % 2 else -14) * (0.6 + 0.6 * r[i])) * ss, h * i / 9) for i in range(10)]
            d.polygon([(edge * ss - s * 99, 0)] + pts + [(edge * ss - s * 99, h)], fill=255)
        pen.img.paste(fr, (0, top * ss), ImageChops.multiply(m, fr.getchannel("A")))
    pen.d.rectangle(pen.box(-9, HILL_Y, sm.W + 9, HILL_Y + 9), fill=INK)


def streak25(pen, a, b, tail, tip, width=24):
    """The last sunbeam: round bright tip, body, and a tail that ends in a clear point. tail, tip = px from a towards b."""
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    at = lambda d, s=0.0: (a[0] + ux * d - uy * s, a[1] + uy * d + ux * s)
    n = tip - tail
    if n < 3:
        return
    for w, c in ((width / 2 + 5, INK), (width / 2, "accent")):
        k = min(w, n / 2)
        edge = w - width / 2
        t0 = tail - 1.6 * edge
        cap = [at(tip - w + edge + k * math.sin(math.radians(q)), k * math.cos(math.radians(q))) for q in range(0, 181, 15)]
        pen.poly([at(t0)] + [at(_lerp(t0, tip, 0.55), k)] + cap + [at(_lerp(t0, tip, 0.55), -k)], c)
    if n > 50:
        pen.line([at(tail + 0.55 * n, 0), at(tip - 0.45 * width, 0)], "#FFB27A", width * 0.22)


def draw_lastbeam(pen, el, p, t, ts, tg):
    """The orange last sunbeam on its fixed line from the Sun (edge = 150 px) to the grass at (400, 1325) (= 620 px). ray true = the whole
    line, steady; else tail (k, linear) = px of its tail from the middle of the Sun, len 100. What is outside 150-620 px is hidden."""
    if el.get("ray"):
        q = [(SUN25[0] + (LAND25[0] - SUN25[0]) * f, SUN25[1] + (LAND25[1] - SUN25[1]) * f) for f in (0.262, 1.0)]
        pen.ellipse(LAND25[0], LAND25[1] + 3, 46, 10, "accent")
        pen.line(q, INK, 26)
        pen.line(q, "accent", 16)
        return
    d = keyed(el["tail"], ts)
    if d < 620:
        streak25(pen, SUN25, LAND25, max(156, d), min(620, d + el.get("len", 100)))


# -- the kid of the hill view
@lru_cache(maxsize=32)
def _glass25(h, level, iced, ss):
    """Teal drink in a glass with a straw, h px tall without the straw; iced = frozen solid, pale."""
    img, lp = sub_layer(1.5 * h, 2.2 * h, ss)
    w0, w1, b, o = 0.24 * h, 0.33 * h, 0.5 * h, max(3, 0.055 * h)
    at = lambda f: _lerp(w0, w1, f)
    lp.line([(0.02 * h, 0.3 * h), (0.10 * h, -0.62 * h), (0.34 * h, -0.80 * h)], INK, 0.13 * h)
    lp.line([(0.02 * h, 0.3 * h), (0.10 * h, -0.62 * h), (0.34 * h, -0.80 * h)], "#F4F8FB" if not iced else "#D6EAF7", 0.07 * h)
    lp.poly([(-w1, -b), (w1, -b), (w0, b), (-w0, b)], "#E9F6FB", alpha=0.75)
    top = b - h * level
    fill = lp.overlay()
    fill.poly([(-at(level), top), (at(level), top), (w0, b), (-w0, b)], "#BFE3F2" if iced else "teal")
    if iced:
        fill.poly([(-at(level), top), (-0.10 * h, top - 0.13 * h), (0.08 * h, top - 0.06 * h), (at(level), top)], "#DDF1FA")
        for q in ([(-0.16 * h, -0.20 * h), (-0.02 * h, 0.02 * h), (-0.14 * h, 0.22 * h)], [(-0.02 * h, 0.02 * h), (0.17 * h, -0.10 * h)], [(0.02 * h, 0.36 * h), (0.14 * h, 0.16 * h)]):
            fill.line(q, "#FFFFFF", 0.05 * h)
    else:
        fill.line([(-at(level) + o, top + 1), (at(level) - o, top + 1)], "#7FD0D8", 0.06 * h)
    lp.merge(fill)
    lp.line([(-w1, -b), (-w0, b), (w0, b), (w1, -b), (-w1, -b)], INK, o)
    if iced:                                                 # a few icicles on the rim
        for x in (-0.24, -0.06, 0.13):
            lp.poly([(x * h - 0.06 * h, -b), (x * h + 0.06 * h, -b), (x * h, -b + 0.2 * h)], "#FFFFFF", 2)
    else:
        lp.line([(-0.19 * h, -0.34 * h), (-0.15 * h, 0.26 * h)], "#FFFFFF", 0.05 * h, alpha=0.8)
    return img


@lru_cache(maxsize=2)
def _blanket25(u, ss):
    img, lp = sub_layer(70 * u, 60 * u, ss)                  # centre = 45 units above his feet
    Y = lambda v: (v + 45) * u
    left = [(0, Y(-66)), (-15 * u, Y(-67)), (-24 * u, Y(-58)), (-30 * u, Y(-34)), (-29 * u, Y(-21)), (-20 * u, Y(-18)), (-10 * u, Y(-21)), (-4 * u, Y(-38))]
    for s in (1, -1):
        pts = [(s * x, y) for x, y in left]
        lp.poly(pts, "teal")
        lp.line(pts + pts[:2], INK, 2.2 * u)
        lp.line([(s * -19 * u, Y(-55)), (s * -22 * u, Y(-30))], "#1F7C87", 1.8 * u)
        lp.line([(s * -11 * u, Y(-56)), (s * -13 * u, Y(-27))], "#1F7C87", 1.8 * u)
    lp.rrect(-15 * u, Y(-69), 15 * u, Y(-60), 4.5 * u, "#3FB3BF", 2.2 * u)
    return img


def draw_sunkid(pen, el, p, t, ts, tg):
    """Beanie kid of the hill view: x 300, y 1325 (feet), h 300. looks [[s, {pose, mood (+ grin), to: [x, y] = where he looks, none = at
    you, wide, shut: closed eyes, flip}], ...] = steps; blinks [s]. Extra poses: visor (hand over his eyes), grab (both hands on his
    beanie), push. shades [on, up] = seconds the sunglasses slide on / are pushed up onto the beanie (-9 = already).
    shadow (k) 0.35 = darkness of his shadow (less on the glow). drink: level (k) of the glass in his hand, sip [s0, s1] = at his mouth. blanket = second a teal one drops; shiver = second he starts
    to shake, with small breath puffs."""
    x, y, h = el.get("x", 300), el.get("y", 1325), el.get("h", 300)
    u = h / 100
    spec = dict(_step(el.get("looks") or [[-99, {}]], ts, {}))
    to, shut, grin = spec.pop("to", None), spec.pop("shut", False), spec.get("mood") == "grin"
    sip = 0
    if el.get("drink") is not None:
        s0, s1 = el.get("sip", (99, 100))
        sip = int(round(8 * max(0.0, min(1.0, (ts - s0) / 0.3, (s1 - ts) / 0.3))))
        if spec.get("pose", "stand") == "stand":
            spec["pose"] = f"drink{sip}"
    cold = el.get("shiver") is not None and ts > el["shiver"]
    pen.ellipse(x, y + 3, 0.29 * h, 0.035 * h, "#16302A", alpha=keyed(el.get("shadow"), ts, 0.35))
    if cold:
        x += 2.6 * (math.sin(tg * 47) + 0.5 * math.sin(tg * 83))
    kid24(pen, x, y, h, spec, to, ts, tg, [ts] if shut else el.get("blinks"))
    if grin:
        bx = pen.box(x - 6.4 * u, y - 76 * u, x + 6.4 * u, y - 65.5 * u)
        pen.d.chord(bx, 0, 180, fill=rgba("#7A2430"), outline=rgba(INK), width=pen.w(1.2 * u))
        pen.d.rectangle(pen.box(x - 4.9 * u, y - 70.3 * u, x + 4.9 * u, y - 68.6 * u), fill=rgba("white"))
    if spec.get("pose") == "visor":                          # flat hand above his eyes
        pen.oline([(x + 15 * u, y - 80 * u), (x + 2 * u, y - 83.5 * u)], "skin", 4.6 * u, 1.6 * u)
    if el.get("shades"):
        on, up = el["shades"]
        if ts >= on - 0.3:
            k, v = min(1.0, (ts - on + 0.3) / 0.3), ease(min(1.0, max(0.0, (ts - up) / 0.35)))
            gy = y - (77.3 + 13.7 * v) * u
            gx = x + 46 * (1 - k) ** 2 * u
            for sx in (-6.2, 6.2):
                pen.rrect(gx + (sx - 5.7) * u, gy - 4.6 * u, gx + (sx + 5.7) * u, gy + 4.6 * u, 3 * u, INK)
                pen.line([(gx + (sx - 2.6) * u, gy - 2 * u), (gx + (sx - 0.2) * u, gy - 2 * u)], "white", 1.1 * u)
            pen.line([(gx - 2 * u, gy - 2 * u), (gx + 2 * u, gy - 2 * u)], INK, 1.8 * u)
    if el.get("drink") is not None:
        _sh, _el, hand = kid_hand({"x": x, "y": y, "h": h, "pose": spec["pose"]}, "left")
        _paste25(pen, _glass25(round(21 * u), round(keyed(el["drink"], ts) * 50) / 50, False, pen.ss), hand[0] + 3.5 * u, hand[1] - 1.5 * u)
        pen.ellipse(hand[0] - 2.2 * u, hand[1], 4.2 * u, 4.2 * u, "skin", 1.8 * u)
    if el.get("blanket") is not None and ts > el["blanket"]:
        k = min(1.0, (ts - el["blanket"]) / 0.35)
        _paste25(pen, _blanket25(u, pen.ss), x, y - 45 * u - 190 * (1 - k * k), min(1.0, 5 * k))
    if cold:
        for i in range(3):                                   # breath: three small clouds drift off to the right
            q = ((tg / 1.5) + i / 3) % 1.0
            a = 0.85 * min(1.0, 5 * q) * (1 - q) ** 0.7 * min(1.0, (ts - el["shiver"]) / 0.4)
            pen.ellipse(x + (14 + 32 * q) * u, y - (71 + 9 * q) * u, (2.2 + 4.2 * q) * u, (1.9 + 3.3 * q) * u, "white", alpha=a)


def draw_icedrink(pen, el, p, t, ts, tg):
    """The teal drink standing in the grass: x, y (foot), h 84; freezes solid with a small bounce at second `freeze`."""
    h, k = el.get("h", 84), ts - el.get("freeze", 99)
    im = _glass25(h, el.get("level", 0.7), k >= 0, pen.ss)
    z = 1 + 0.16 * math.sin(math.pi * k / 0.32) if 0 < k < 0.32 else 1.0
    if z != 1:
        im = im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR)
    pen.ellipse(el["x"], el["y"] + 1, 0.42 * h, 0.08 * h, "#16302A", alpha=0.35)
    _paste25(pen, im, el["x"], el["y"] - 0.5 * h * z)


# -- thought cloud, clocks, rewind
@lru_cache(maxsize=4)
def _cloud25(kind, ss):
    img, lp = sub_layer(400, 270, ss)
    puffs_ = ((-120, 18, 62), (-82, -48, 62), (0, -66, 62), (84, -46, 64), (122, 22, 60), (64, 62, 58), (-10, 66, 58), (-76, 60, 58))
    if kind == "white":
        for g, c in ((0, INK), (-8, "white")):
            for x, y, r in puffs_:
                lp.ellipse(x, y, r + g, r + g, c)
            lp.ellipse(0, 0, 130 + g, 84 + g, c)
    else:                                                    # the inside, day or dark blue
        c = "#8CCBF5" if kind == "day" else "#18245A"
        for x, y, r in puffs_:
            lp.ellipse(x * 0.93, y * 0.9, r - 25, r - 25, c)
        lp.ellipse(0, 0, 128, 76, c)
        if kind == "dark":
            for x, y, q in ((-110, 10, 4), (-64, -52, 3), (70, -56, 4), (118, 20, 3), (52, 54, 3), (-60, 56, 4), (-8, -70, 3)):
                lp.ellipse(x, y, q, q, "#FFF6D8")
    return img


def draw_suncloud(pen, el, p, t, ts, tg):
    """Thought cloud (centre x, y, about 380 x 260) above the kid, pops in over `dur`: a small pale Sun on light blue inside. At second
    `pop` the small Sun bursts like a bubble and the inside fades to dark blue. trail = [[x, y, r], ...] the small thought bubbles."""
    x, y, k = el["x"], el["y"], ts - el.get("pop", 99)
    for i, (bx, by, r) in enumerate(el.get("trail") or ()):
        if p > 0.15 * i:
            pen.ellipse(bx, by, r, r, "white", 7)
    z = max(0.05, back(p))
    al = min(1.0, 4 * p)

    def put(im, a=1.0):
        if z != 1:
            im = im.resize((max(1, int(im.width * z)), max(1, int(im.height * z))), Image.BILINEAR)
        _paste25(pen, im, x, y, a * al)

    put(_cloud25("white", pen.ss))
    u = min(1.0, max(0.0, (k - 0.1) / 0.5))
    put(_cloud25("day", pen.ss))
    if u > 0:
        put(_cloud25("dark", pen.ss), ease(u))
    if k < 0.1:
        r = 46 * z * (1 + 0.28 * max(0.0, k) / 0.1)
        for i in range(10):
            a = math.pi * i / 5
            pen.line([(x + 1.28 * r * math.cos(a), y + 1.28 * r * math.sin(a)), (x + 1.55 * r * math.cos(a), y + 1.55 * r * math.sin(a))], "#FFF6BE", 6)
        pen.ellipse(x, y, r, r, "#FFF0B0", 6)
    elif k < 0.42:                                           # the burst: short strokes fly outwards
        q = (k - 0.1) / 0.32
        for i in range(9):
            a = 2 * math.pi * i / 9
            r0, r1 = 46 + 34 * q, 62 + 40 * q
            pen.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], "#FFF6BE", 8 * (1 - q) + 1)


@lru_cache(maxsize=8)
def _dial25(r, ss):
    img, lp = sub_layer(2.3 * r, 2.3 * r, ss)
    lp.ellipse(4, 7, r, r, "#000000", alpha=0.3)
    lp.ellipse(0, 0, r, r, "white", max(5, 0.075 * r))
    for i in range(12):
        a = math.radians(30 * i)
        lp.line([(0.76 * r * math.sin(a), -0.76 * r * math.cos(a)), (0.85 * r * math.sin(a), -0.85 * r * math.cos(a))], "#8C9AA9", max(3, 0.035 * r))
    return img


@lru_cache(maxsize=8)
def _plate25(w, h, label, track, ss):
    img, lp = sub_layer(w + 40, h + 40, ss)
    lp.rrect(-w / 2 + 5, -h / 2 + 9, w / 2 + 5, h / 2 + 9, 28, "#000000", alpha=0.3)
    lp.rrect(-w / 2, -h / 2, w / 2, h / 2, 28, "white", 9)
    lp.text(label, 0, -h / 2 + 46, 42, "ink")
    if track:                                                # the whole trip: about a tenth of it done
        x0, x1, y = -w / 2 + 44, w / 2 - 50, h / 2 - 38
        lp.line([(x0, y), (x1, y)], "#B4C0CC", 7)
        lp.ellipse(x1, y, 14, 14, "blue", 4)
        lp.ellipse(x0, y, 7, 7, "#B4C0CC")
        streak25(lp, (x0, y), (x1, y), 0.0, 0.115 * (x1 - x0), 15)
    return img


def draw_sunclock(pen, el, p, t, ts, tg):
    """White clock without orange. kind round (default): dial r 120 at x, y with m:ss in the middle, a hand that turns once in ten
    minutes, and the label on a plate below; count (k, linear) = seconds shown, never over `stop`. kind sign: white sign w x h with
    label, m:ss and a small dial; clock = true ticks with the REAL time of the finished video: v0 = time of this scene's first frame;
    or text "8:20" standing still; track = small orange streak on its way to a blue dot; bump = second of a gentle bounce. alpha (k)."""
    x, y, al = el["x"], el["y"], keyed(el.get("alpha", 1.0), ts, 1.0)
    if al < 0.01:
        return
    v = t + el["v0"] + 1e-4 if el.get("clock") else min(keyed(el.get("count", 0), ts), el.get("stop", 1e9))
    txt = el.get("text_time") or _clock_text(v)
    if el.get("kind") == "sign":
        w, h = el.get("w", 410), el.get("h", 250)
        k = (ts - el.get("bump", 99)) / 0.45
        z = 1 + 0.045 * math.sin(math.pi * k) if 0 < k < 1 else 1.0
        im = _sign25(w, h, el["label"], bool(el.get("track")), txt, pen.ss)
        if z != 1:
            im = im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR)
        _paste25(pen, im, x, y, al)
        return
    r = el.get("r", 120)
    lay = _round25(r, el["label"], txt, round(v / 600 * 360), pen.ss)
    _paste25(pen, lay, x, y + 30, al)


@lru_cache(maxsize=4)
def _sign25(w, h, label, track, txt, ss):
    im = _plate25(w, h, label, track, ss).copy()
    lp = Pen(im, -(w + 40) / 2, -(h + 40) / 2, ss)
    cy = 10 if track else 32
    sec = int(txt.split(":")[1])
    tw, _ = text_size(txt, 96)
    r = 40
    x0 = -(tw + 2 * r + 24) / 2
    lp.ellipse(x0 + r, cy, r, r, "white", 7)
    for i in range(4):
        dx, dy = _dir24(90 * i)
        lp.line([(x0 + r + 0.66 * r * dx, cy + 0.66 * r * dy), (x0 + r + 0.74 * r * dx, cy + 0.74 * r * dy)], "#8C9AA9", 4)
    dx, dy = _dir24(90 - 6 * sec)
    lp.line([(x0 + r, cy), (x0 + r + 0.62 * r * dx, cy + 0.62 * r * dy)], INK, 6)
    lp.ellipse(x0 + r, cy, 5, 5, INK)
    lp.text(txt, x0 + 2 * r + 24 + tw / 2, cy, 96, "ink")
    return im


@lru_cache(maxsize=4)
def _round25(r, label, txt, deg, ss):
    """Dial, hand, digits and label plate on one layer (centre = 30 px below the dial's centre)."""
    img, lp = sub_layer(440, 2 * r + 120, ss)
    oy = -30
    _paste_local = _dial25(r, ss)
    lp.paste(_paste_local, -_paste_local.width / 2 / ss, oy - _paste_local.height / 2 / ss)
    a = math.radians(deg)
    if deg > 1:
        lp.arc(0, oy, 0.90 * r, 0.90 * r, -90, -90 + deg, "#3B7DD8", 0.085 * r)
    lp.ellipse(0.855 * r * math.sin(a), oy - 0.855 * r * math.cos(a), 0.09 * r, 0.09 * r, "#3B7DD8", 4)
    lp.text(txt, 0, oy, 0.62 * r, "ink")
    tw, _ = text_size(label, 38)
    lp.rrect(-tw / 2 - 24, oy + r - 6, tw / 2 + 24, oy + r + 56, 31, "white", 6)
    lp.text(label, 0, oy + r + 25, 38, "ink")
    return img


def sunclock_bbox(el):
    if el.get("kind") == "sign":
        w, h = el.get("w", 410) / 2 + 5, el.get("h", 250) / 2 + 5
        return (el["x"] - w, el["y"] - h, el["x"] + w, el["y"] + h)
    r = el.get("r", 120)
    return (el["x"] - 200, el["y"] - r - 4, el["x"] + 200, el["y"] + r + 62)


def draw_rewindmark(pen, el, p, t):
    """Small white double arrow pointing left, x, y (centre), size 90."""
    x, y, s = el["x"], el["y"], el.get("size", 90) / 2
    for c, o in ((INK, 9), ("white", 0)):
        for dx in (-0.55 * s, 0.55 * s):
            q = [(x + dx - 0.5 * s, y), (x + dx + 0.45 * s, y - 0.72 * s), (x + dx + 0.45 * s, y + 0.72 * s)]
            pen.line(q + q[:2], c, 2 * o + 3)
            pen.poly(q, c)


# -- space views
def draw_sunray(pen, el, p, t, ts, tg):
    """Space view: drawn Sun (x, y, r 90, look = "drawn|path|cx|cy|r") and a soft pale band of light to `to` [x, y]. At second `gone` the
    Sun shrinks away in 0.4 s and leaves a dashed white outline. beam [s0, s1, tip0, tip1] = the orange streak (len 150) leaves the outline
    at s0 with its tip tip0 px from the Sun's middle and runs to tip1 at s1, even speed; the band behind its tail is gone for good."""
    x, y, r = el["x"], el["y"], el.get("r", 90)
    bx, by = el["to"]
    L = math.dist((x, y), (bx, by))
    ux, uy = (bx - x) / L, (by - y) / L
    tail = tip = None
    if el.get("beam") and ts >= el["beam"][0]:
        s0, s1, d0, d1 = el["beam"]
        tip = d0 + (d1 - d0) * (ts - s0) / (s1 - s0)
        tail = max(r + 8, tip - el.get("len", 150))
    band = _band25(int(L), el.get("width", 104))
    if ts > el.get("gone", 99):                              # its end is soft: nothing at the tail (or the outline), full at the tip
        b0, b1 = (tail + 10, max(tip, tail + 60)) if tail is not None else (r - 20 * (1 - min(1.0, (ts - el["gone"]) / 0.4)), r + 4 + 50 * min(1.0, (ts - el["gone"]) / 0.4))
        band = band.copy()
        m = Image.new("L", (band.height, 1), 0)
        for i in range(band.height):
            m.putpixel((i, 0), int(255 * min(1.0, max(0.0, (i - b0) / (b1 - b0)))))
        m = m.rotate(-90, expand=True).resize(band.size)
        band.putalpha(ImageChops.multiply(band.getchannel("A"), m))
    deg = math.degrees(math.atan2(ux, uy))                   # band runs downwards in its own picture
    im = band.rotate(deg, resample=Image.BICUBIC, expand=True)
    if pen.ss != 1:
        im = im.resize((im.width * pen.ss, im.height * pen.ss), Image.BILINEAR)
    _paste25(pen, im, x + ux * L / 2, y + uy * L / 2)
    k = (ts - el.get("gone", 99)) / 0.4
    if k > 0:
        dashed25(pen, x, y, r, min(1.0, k))
    if k < 1:
        s = _sun25(el["look"], r, pen.ss)
        if k > 0:
            z = 1 - k ** 1.5
            s = s.resize((max(2, int(s.width * z)), max(2, int(s.height * z))), Image.BILINEAR)
        _paste25(pen, s, x, y)
    if tail is not None:
        streak25(pen, (x, y), (bx, by), tail, tip, 30)


@lru_cache(maxsize=2)
def _band25(L, w):
    """Soft pale band, L long (downwards), w wide, 1 px per frame px."""
    row = Image.new("L", (w, 1), 0)
    for i in range(w):
        row.putpixel((i, 0), int(225 * (math.sin(math.pi * (i + 0.5) / w)) ** 0.8))
    im = Image.new("RGBA", (w, L), rgba("#FFF8CC"))
    im.putalpha(row.resize((w, L)))
    return im


def dashed25(pen, x, y, r, alpha=1.0, n=14):
    for i in range(n):
        a = 360 * i / n
        pen.d.arc(pen.box(x - r, y - r, x + r, y + r), a, a + 210 / n, fill=rgba("white", alpha), width=pen.w(7))


@lru_cache(maxsize=2)
def _earth25(ss):
    """Small cartoon Earth, radius 55."""
    R = ORB25[3]
    img, lp = sub_layer(2.3 * R, 2.3 * R, ss)
    lp.ellipse(0, 0, R, R, "#4AA3E8")
    ov = lp.overlay()
    for pts in ([(-46, -22), (-30, -42), (-8, -44), (4, -30), (-8, -16), (-16, 2), (-28, 6), (-40, -6)],
                [(-14, 14), (4, 10), (14, 24), (4, 42), (-8, 46), (-14, 30)], [(20, -30), (42, -24), (52, -4), (40, 16), (28, 8), (24, -12)]):
        ov.poly(_smooth_loop(pts), "#6CC76F")
    for x, y, s in ((-20, 12, 1.0), (22, 30, 0.8), (14, -36, 0.8)):
        for dx, q in ((-10, 5), (0, 7), (10, 5)):
            ov.ellipse(x + dx * s, y, q * 1.5 * s, q * s, "#F4FAFF")
    keep = Image.new("L", img.size, 0)
    ImageDraw.Draw(keep).ellipse(lp.box(-R + 3, -R + 3, R - 3, R - 3), fill=255)
    ov.img.putalpha(ImageChops.multiply(ov.img.getchannel("A"), keep))
    lp.merge(ov)
    lp.ellipse(0, 0, R, R, None, 6)
    return img


def earth_at(el, ts):
    """Earth's middle: even speed on the circle (anticlockwise), exactly at the right end at second `stop`, then straight up."""
    X, Y, D, _R, _O = ORB25
    s = (ts - el["stop"]) * el.get("speed", 130)
    if s >= 0:
        return X + D, Y - s
    return X + D * math.cos(s / D), Y - D * math.sin(s / D)


def draw_letgo(pen, el, p, t, ts, tg):
    """Seen from above: Earth (r 55, tiny kid h 110 on top) circles a dashed empty outline at (540, 850), orbit radius 320, joined to the
    middle by a white pull line. stop = second (may lie after this scene) at which Earth is exactly at (860, 850): there the tail of the
    orange streak reaches it, the line vanishes, and Earth goes straight up at the same speed, 130 px a second, leaving white dots.
    beam = second the streak (len 100) leaves the outline; pulse = second of one gentle pulse of the outline; looks / blinks as in `watcher`.
    Two scenes join without a jump when their `stop` is the same moment."""
    X, Y, D, R, O = ORB25
    ex, ey = earth_at(el, ts)
    pen.d.ellipse(pen.box(X - D, Y - D, X + D, Y + D), outline=rgba("white", 0.38), width=pen.w(4))
    q = (ts - el.get("pulse", 99)) / 0.7
    dashed25(pen, X, Y, O * (1 + (0.16 * math.sin(math.pi * q) ** 2 if 0 < q < 1 else 0)))
    if ts < el["stop"]:
        pen.line([(X, Y), (ex, ey)], INK, 15)
        pen.line([(X, Y), (ex, ey)], "white", 8)
        pen.ellipse(X, Y, 10, 10, "white", 4)
        L, s0 = el.get("len", 100), el["beam"]
        v = (D - R - 10 - (O + 30 - L)) / (el["stop"] - s0)   # the streak is just coming out of the outline at s0; its tail ends at Earth's edge
        tail = O + 30 - L + v * (ts - s0)
        streak25(pen, (X, Y), (X + D, Y), max(O + 8, tail), min(D - 6, tail + L), 24)
    else:
        for i in range(1, 60):
            if Y - 30 * i + 15 < ey:
                break
            pen.ellipse(X + D, Y - 30 * i + 15, 6, 6, "white")
    _paste25(pen, _earth25(pen.ss), ex, ey)
    spec = dict(_step(el.get("looks") or [[-99, {}]], ts, {}))
    to = spec.pop("to", (X, Y))
    kid24(pen, ex, ey - R + 5, 110, spec, to, ts, tg, el.get("blinks"))


def letgo_bbox(el):
    X, Y, D, R, _O = ORB25
    if el.get("to_end") is None:
        return (X - D - R, Y - 130, X + D + R, Y + D + R)
    y = earth_at(el, el["to_end"])[1]
    return (X - 78, y - R - 118, X + D + R, Y + 110)


SPECS["rewindmark"] = dict(bbox=lambda el: tuple(el[k] + s * 0.62 * el.get("size", 90) for k, s in (("x", -1), ("y", -1), ("x", 1), ("y", 1))),
                           draw=draw_rewindmark, anim="pop")
sm.DRAW["rewindmark"] = draw_element
for _n, (_f, _b) in {
        "hillsky": (draw_hillsky, None), "grass": (draw_grass, None), "lastbeam": (draw_lastbeam, _full), "sunray": (draw_sunray, _full),
        "sunkid": (draw_sunkid, lambda el: (el.get("x", 300) - 0.36 * el.get("h", 300), el.get("y", 1325) - 1.1 * el.get("h", 300), el.get("x", 300) + 0.36 * el.get("h", 300), el.get("y", 1325) + 15)),
        "icedrink": (draw_icedrink, lambda el: (el["x"] - 0.5 * el.get("h", 84), el["y"] - 1.4 * el.get("h", 84), el["x"] + 0.5 * el.get("h", 84), el["y"] + 10)),
        "suncloud": (draw_suncloud, lambda el: (el["x"] - 190, el["y"] - 132, el["x"] + 190, el["y"] + 132)),
        "sunclock": (draw_sunclock, sunclock_bbox), "letgo": (draw_letgo, letgo_bbox)}.items():
    SPECS[_n] = dict(bbox=_b or _frame_box, draw=_f, anim="none", uses_p=True, live=lambda el: True)
    sm.DRAW[_n] = _direct(_f)
    if _b is None:
        BACKDROP.add(_n)
TEXTY.add("sunclock")
