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


def photo_view(el, out_w, out_h, ss, zoom, focus, defaults):
    """Cover-fit crop of the (adjusted) photo for an out_w x out_h frame-pixel box."""
    darken = el.get("darken", defaults[0])
    desat = el.get("desat", defaults[1])
    src = _prepared(str(el.get("photo") or el["path"]), int(out_h * ss * max(1.0, zoom) * 1.1),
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
    im = photo_view(el, sm.W, sm.H, cv.ss, z, f, (0.3, 0.25))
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
    return (el["x"] - 0.5 * h, el["y"] - 1.12 * h, el["x"] + 0.5 * h, el["y"] + 0.06 * h)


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


def draw_kid(pen, el, p, t):
    h, x, y = el.get("h", 420), el["x"], el["y"]
    u = h / 100
    fx = -1 if el.get("flip") else 1
    X = lambda v: x + fx * v * u
    Y = lambda v: y + v * u
    ow = el.get("outline", 2.2) * u
    jacket, hat, skin = col(el.get("jacket"), "blue"), col(el.get("hat"), "red"), col(el.get("skin"), "skin")
    if el.get("shadow", True):
        pen.ellipse(X(0), Y(1), 30 * u, 4.5 * u, "#000000", alpha=0.35)
    for sx in (-1, 1):  # legs + shoes
        pen.rrect(min(X(sx * 2), X(sx * 12)), Y(-30), max(X(sx * 2), X(sx * 12)), Y(-3), 2 * u, "navy", ow)
        pen.ellipse(X(sx * 8.5), Y(-2.5), 8.5 * u, 4.2 * u, "#333333", ow * 0.8)
    pen.rrect(X(-18) if fx > 0 else X(18), Y(-64), X(18) if fx > 0 else X(-18), Y(-26), 8 * u, jacket, ow)
    pen.line([(X(0), Y(-59)), (X(0), Y(-28))], INK, 1.3 * u)
    for side in ("left", "right"):
        sh, el_, hand = kid_hand(el, side, t)
        pen.oline([sh, el_, hand], jacket, 7.5 * u, ow)
        pen.ellipse(hand[0], hand[1], 4.4 * u, 4.4 * u, skin, ow * 0.8)
    pen.ellipse(X(0), Y(-80), 16 * u, 16 * u, skin, ow)  # head
    pen.rrect(X(-15) if fx > 0 else X(15), Y(-67), X(15) if fx > 0 else X(-15), Y(-59), 4 * u, "red", ow)  # scarf
    dome = ellipse_pts(X(0), Y(-88), 17 * u, 14 * u, 180, 360, 30)
    pen.poly(dome, hat, ow)
    pen.rrect(X(-18) if fx > 0 else X(18), Y(-92), X(18) if fx > 0 else X(-18), Y(-84), 4 * u, "darkred", ow)
    pen.ellipse(X(0), Y(-103), 5.5 * u, 5.5 * u, hat, ow * 0.9)
    # face
    look_up = el.get("pose") == "look_up" or el.get("look") == "up"
    ey = -79.5 if look_up else -77
    for sx in (-5.5, 5.5):
        pen.ellipse(X(sx), Y(ey), 1.9 * u, 2.2 * u, INK)
        pen.ellipse(X(sx * 1.6), Y(-71.5), 2.6 * u, 1.8 * u, "pink", alpha=0.55)
    mood = el.get("mood", "wow" if look_up else "smile")
    if mood == "smile":
        pen.arc(X(0), Y(-71.5), 5 * u, 3.5 * u, 20, 160, INK, 1.4 * u)
    elif mood == "wow":
        pen.ellipse(X(0), Y(-70.5), 2.4 * u, 2.9 * u, INK)
    elif mood == "worried":
        pen.line([(X(-4), Y(-70)), (X(-1.5), Y(-71.5)), (X(1.5), Y(-70)), (X(4), Y(-71.5))], INK, 1.3 * u)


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
    s = el.get("size", 260) / 2 + 12
    return (el["x"] - s, el["y"] - s, el["x"] + s, el["y"] + s)


def draw_cross(pen, el, p, t):
    x, y, s = el["x"], el["y"], el.get("size", 260) / 2
    w = el.get("width", el.get("size", 260) * 0.12)
    c = col(el.get("color"), "xred")
    k1, k2 = ease(min(1, p * 2)), ease(max(0, p * 2 - 1))
    if k1 > 0:
        pen.oline([(x - s, y - s), (x - s + 2 * s * k1, y - s + 2 * s * k1)], c, w, 5)
    if k2 > 0:
        pen.oline([(x + s, y - s), (x + s - 2 * s * k2, y - s + 2 * s * k2)], c, w, 5)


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
    "kid":      dict(bbox=kid_bbox, draw=draw_kid, anim="pop", live=lambda el: el.get("pose") == "wave",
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
    x0, y0, x1, y1 = spec["bbox"](el)
    ss = cv.ss
    inner = p if spec.get("uses_p") else 1.0
    key = None if (inner < 1 or is_live(el)) else (json.dumps(el, sort_keys=True), ss, sm.W, sm.H)
    layer = _CACHE.get(key) if key else None
    if layer is None:
        layer = Image.new("RGBA", (max(1, math.ceil((x1 - x0) * ss)), max(1, math.ceil((y1 - y0) * ss))), (0, 0, 0, 0))
        spec["draw"](Pen(layer, x0, y0, ss), el, inner, t)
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
            alpha = k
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
