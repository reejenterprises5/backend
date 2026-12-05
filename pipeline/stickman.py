"""Drawing library for the channel's visual style.

Stickman drawings on off-white, black ink, one orange "spark" accent.
All coordinates are in 1920x1080 space; drawing happens at SS x supersampling
and is downscaled for smooth lines.
"""
from __future__ import annotations

import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

from common import STYLE, VIDEO

W, H = VIDEO["width"], VIDEO["height"]
# Burned subtitles (2 lines, centred) measured on ep02: x 536-1382, y 902-996.
# Keep drawings out of this box (with margin); outside it, drawings may go to y 1040.
# Vertical Shorts: nothing in the bottom 140 px.
SUB_BOX = (420, 880, 1500, 1010) if W > H else (0, H - 140, W, H)
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
HAND_FONT = Path(__file__).resolve().parent.parent / "channel" / "assets" / "font.ttf"


def color(c: str | None, default="ink") -> str:
    c = c or default
    return STYLE.get(c, c)


@lru_cache(maxsize=64)
def font(size: int):
    for p in [HAND_FONT, *map(Path, FONT_CANDIDATES)]:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


# ---------- poses: angles in degrees, 0 = pointing down, positive = to viewer's right
POSES = {
    "stand":       dict(lu=-28, ll=-10, ru=28,  rl=10,  lleg=-12, rleg=12),
    "wave":        dict(lu=-28, ll=-10, ru=125, rl=165, lleg=-12, rleg=12),
    "point_right": dict(lu=-28, ll=-10, ru=90,  rl=90,  lleg=-12, rleg=12),
    "point_left":  dict(lu=-90, ll=-90, ru=28,  rl=10,  lleg=-12, rleg=12),
    "think":       dict(lu=-28, ll=-10, ru=45,  rl=160, lleg=-12, rleg=12),
    "cheer":       dict(lu=-130, ll=-160, ru=130, rl=160, lleg=-18, rleg=18),
    "shrug":       dict(lu=-60, ll=-150, ru=60, rl=150, lleg=-12, rleg=12),
    "sit":         dict(lu=-20, ll=-40, ru=20, rl=40, lleg=-80, rleg=80),
    "walk":        dict(lu=-25, ll=-10, ru=25, rl=10, lleg=-25, rleg=25),
}


def _pt(origin, angle_deg, length):
    a = math.radians(angle_deg)
    return origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length


class Canvas:
    def __init__(self, ss: int = 2):
        self.ss = ss
        self.img = Image.new("RGB", (W * ss, H * ss), color("bg"))
        self.d = ImageDraw.Draw(self.img)

    def s(self, v):
        return v * self.ss

    def line(self, pts, col="ink", width=8):
        pts = [(self.s(x), self.s(y)) for x, y in pts]
        w = self.s(width)
        self.d.line(pts, fill=color(col), width=int(w), joint="curve")
        r = w / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=color(col))

    def circle(self, x, y, r, col="ink", width=8, fill=None):
        x, y, r = self.s(x), self.s(y), self.s(r)
        self.d.ellipse([x - r, y - r, x + r, y + r], outline=color(col), width=int(self.s(width)),
                       fill=color(fill) if fill else None)

    def text(self, txt, x, y, size=56, col="ink", anchor="mm", alpha=1.0):
        f = font(int(self.s(size)))
        fill = color(col)
        if alpha < 1:
            fill = blend(fill, color("bg"), alpha)
        self.d.multiline_text((self.s(x), self.s(y)), txt, font=f, fill=fill, anchor=anchor, align="center",
                              spacing=int(self.s(size * 0.2)))

    def finish(self, cam=None) -> Image.Image:
        if cam:  # camera (zoom, cx, cy): crop the supersampled frame and scale it to the output size
            z, cx, cy = cam_clamp(cam)
            hw, hh = W / (2 * z), H / (2 * z)
            box = tuple(v * self.ss for v in (cx - hw, cy - hh, cx + hw, cy + hh))
            return self.img.resize((W, H), Image.LANCZOS, box=box)
        return self.img.resize((W, H), Image.LANCZOS) if self.ss != 1 else self.img


def blend(c1: str, c2: str, a: float) -> str:
    h = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    r = [round(x * a + y * (1 - a)) for x, y in zip(h(c1), h(c2))]
    return "#%02x%02x%02x" % tuple(r)


def text_bbox(txt, x, y, size) -> tuple[float, float, float, float]:
    f = font(size)
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    l, t, r, b = d.multiline_textbbox((x, y), txt, font=f, anchor="mm", align="center", spacing=int(size * 0.2))
    return l, t, r, b


# ---------- elements
def draw_stickman(cv: Canvas, el: dict, p: float, t: float):
    x, y, h = el["x"], el["y"], el.get("h", 320)
    pose = dict(POSES.get(el.get("pose", "stand"), POSES["stand"]))
    if el.get("pose") == "walk":
        sw = math.sin(t * 6) * 25
        pose.update(lleg=-sw, rleg=sw, lu=sw * 0.8, ru=-sw * 0.8)
    if el.get("flip"):
        pose = {k: -v for k, v in pose.items()}
    k = ease(p)
    scale = 0.85 + 0.15 * k
    h *= scale
    col = el.get("color", "ink")
    w = max(6, h * 0.035)
    hip = (x, y - h * 0.45)
    neck = (x, y - h * 0.80)
    head_r = h * 0.1
    cv.line([hip, neck], col, w)
    cv.circle(x, neck[1] - head_r, head_r, col, w)
    shoulder = (x, neck[1] + h * 0.05)
    for up, low in (("lu", "ll"), ("ru", "rl")):
        elbow = _pt(shoulder, pose[up], h * 0.2)
        hand = _pt(elbow, pose[low], h * 0.2)
        cv.line([shoulder, elbow, hand], col, w)
    for leg in ("lleg", "rleg"):
        knee = _pt(hip, pose[leg], h * 0.23)
        foot = _pt(knee, pose[leg] * 0.6, h * 0.23)
        cv.line([hip, knee, foot], col, w)
    if el.get("face", True) and h > 150:
        ex = head_r * 0.35
        cy = neck[1] - head_r * 1.1
        for dx in (-ex, ex):
            cv.circle(x + dx, cy, h * 0.006 + 1, col, w * 0.6, fill=col)
        mood = el.get("mood", "smile")
        my = neck[1] - head_r * 0.6
        if mood == "smile":
            cv.d.arc([cv.s(x - ex), cv.s(my - ex * 0.8), cv.s(x + ex), cv.s(my + ex * 0.5)], 20, 160,
                     fill=color(col), width=int(cv.s(w * 0.6)))
        elif mood == "surprised":
            cv.circle(x, my, ex * 0.4, col, w * 0.6)


def draw_spark(cv: Canvas, el: dict, p: float, t: float):
    x, y, r = el["x"], el["y"], el.get("r", 40)
    k = ease(p)
    pulse = 1 + 0.12 * math.sin(t * 5) if el.get("pulse", True) else 1
    rr = r * k * pulse
    n = el.get("rays", 8)
    for i in range(n):
        a = i * 2 * math.pi / n + t * 0.6 * el.get("spin", 1)
        inner, outer = rr * 0.35, rr * (1.0 if i % 2 == 0 else 0.7)
        cv.line([(x + math.cos(a) * inner, y + math.sin(a) * inner), (x + math.cos(a) * outer, y + math.sin(a) * outer)],
                "accent", max(4, r * 0.14))
    cv.circle(x, y, rr * 0.22, "accent", 2, fill="accent")


def draw_text(cv: Canvas, el: dict, p: float, t: float):
    size = el.get("size", 64 if el["type"] == "text" else 44)
    if el.get("plate"):
        draw_plate(cv, text_bbox(el["text"], el["x"], el["y"], size), el["plate"], ease(p * 1.5))
    cv.text(el["text"], el["x"], el["y"], size, el.get("color", "ink"), alpha=ease(p * 1.5))
    if el.get("underline"):
        l, tp, r, b = text_bbox(el["text"], el["x"], el["y"], size)
        cv.line([(l, b + 10), (l + (r - l) * ease(p), b + 10)], "accent", 6)
    if el["type"] == "label" and el.get("to"):
        l, tp, r, b = text_bbox(el["text"], el["x"], el["y"], size)
        tx, ty = el["to"]
        sx = min(max(tx, l), r)
        sy = b + 8 if ty > b else (tp - 8 if ty < tp else el["y"])
        k = ease(p)
        cv.line([(sx, sy), (sx + (tx - sx) * k, sy + (ty - sy) * k)], el.get("color", "muted"), 4)


def draw_arrow(cv: Canvas, el: dict, p: float, t: float):
    (x0, y0), (x1, y1) = el["from"], el["to"]
    k = ease(p)
    ex, ey = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    col, w = el.get("color", "ink"), el.get("width", 8)
    cv.line([(x0, y0), (ex, ey)], col, w)
    if k > 0.05:
        ang = math.atan2(ey - y0, ex - x0)
        hl = el.get("head", 34)
        for da in (2.6, -2.6):
            cv.line([(ex, ey), (ex + math.cos(ang + da) * hl, ey + math.sin(ang + da) * hl)], col, w)


def draw_box(cv: Canvas, el: dict, p: float, t: float):
    x0, y0, x1, y1 = el["xy"]
    k = ease(p)
    col, w = el.get("color", "ink"), el.get("width", 8)
    if el.get("fill"):  # filled panel / haze: fill (colour), fill_opacity (0-1), radius (rounded corners)
        bx = [round(cv.s(v)) for v in (x0, y0, x1, y1)]
        bw, bh = bx[2] - bx[0], bx[3] - bx[1]
        a = max(0.0, min(1.0, float(el.get("fill_opacity", 1.0)))) * k
        if bw > 1 and bh > 1 and a > 0:
            m = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1], int(cv.s(el.get("radius", 0))),
                                                fill=int(255 * a))
            cv.img.paste(Image.new(cv.img.mode, (bw, bh), color(el["fill"])), (bx[0], bx[1]), m)
    if el.get("radius") and w:
        if k > 0.3:
            cv.d.rounded_rectangle([cv.s(x0), cv.s(y0), cv.s(x1), cv.s(y1)], int(cv.s(el["radius"])),
                                   outline=color(col), width=int(cv.s(w)))
        w = 0
    per = 2 * ((x1 - x0) + (y1 - y0))
    pts, left = [(x0, y0)], per * k
    for nx, ny in ((x1, y0), (x1, y1), (x0, y1), (x0, y0)):
        px, py = pts[-1]
        seg = abs(nx - px) + abs(ny - py)
        if left >= seg:
            pts.append((nx, ny)); left -= seg
        else:
            f = left / seg if seg else 0
            pts.append((px + (nx - px) * f, py + (ny - py) * f)); break
    if len(pts) > 1 and w:
        cv.line(pts, col, w)
    if el.get("label"):
        cv.text(el["label"], (x0 + x1) / 2, (y0 + y1) / 2, el.get("size", 48), col, alpha=ease(p * 1.5 - 0.5))


def draw_circle(cv: Canvas, el: dict, p: float, t: float):
    k = ease(p)
    if k <= 0:
        return
    x, y, r = el["x"], el["y"], el["r"]
    col, w = el.get("color", "ink"), el.get("width", 8)
    cv.d.arc([cv.s(x - r), cv.s(y - r), cv.s(x + r), cv.s(y + r)], -90, -90 + 360 * k, fill=color(col),
             width=int(cv.s(w)))
    if el.get("label"):
        cv.text(el["label"], x, y, el.get("size", 44), col, alpha=ease(p * 1.5 - 0.5))


def draw_path(cv: Canvas, el: dict, p: float, t: float):
    pts = el["points"]
    n = max(2, int(round(1 + (len(pts) - 1) * ease(p))))
    cv.line(pts[:n], el.get("color", "ink"), el.get("width", 8))




# ---------- images (cached: each file is opened and scaled once, not every frame)
@lru_cache(maxsize=8)
def _img_file(path: str, mtime: float) -> Image.Image:
    return Image.open(path).convert("RGBA")


def img_file(path: str) -> Image.Image:
    return _img_file(str(path), os.path.getmtime(path))


@lru_cache(maxsize=16)
def _img_legacy(path: str, mtime: float, w: int | None, ss: int) -> Image.Image:
    im = _img_file(path, mtime)
    w = int(ss * (w if w is not None else im.width))
    return im.resize((w, int(im.height * w / im.width)))


def _tint(im: Image.Image, tint) -> Image.Image:
    """'paper' = duotone ink -> off-white (on-style photos); '#hex'/name or {color, amount} = colour wash."""
    if not tint:
        return im
    a = im.getchannel("A")
    if tint == "paper":
        out = ImageOps.colorize(ImageOps.autocontrast(im.convert("L"), cutoff=1), black=color("ink"),
                                white=color("bg")).convert("RGBA")
    else:
        c, amt = (tint.get("color", "accent"), tint.get("amount", 0.25)) if isinstance(tint, dict) else (tint, 0.25)
        out = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, color(c)), amt).convert("RGBA")
    out.putalpha(a)
    return out


@lru_cache(maxsize=8)
def _img_prepared(path: str, mtime: float, tint_key: str, maxw: int, maxh: int, cover: bool) -> Image.Image:
    """Tinted source, downscaled once to just above the largest size any frame needs."""
    import json
    im = _img_file(path, mtime)
    f = (max if cover else min)(maxw / im.width, maxh / im.height)
    if f < 1:
        im = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)
    im = _tint(im, json.loads(tint_key))
    return im.convert("RGB") if im.getextrema()[3][0] == 255 else im  # opaque photo: RGB pastes faster


@lru_cache(maxsize=16)
def _round_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    return m


@lru_cache(maxsize=8)
def _img_static(key: tuple) -> Image.Image:
    return _img_tile(*key)


def _img_tile(path, mtime, tint_key, rw, rh, cover, zoom, fx, fy, radius, opacity, ss=1) -> Image.Image:
    """Fitted tile of size (rw, rh) for zoom/focus (focus = 0..1 inside the image). ss > 1: built at output
    resolution and pixel-doubled (used for Ken Burns frames: the final downscale undoes the doubling, 4x faster)."""
    if ss > 1 and not radius:
        small = _img_tile(path, mtime, tint_key, -(-rw // ss), -(-rh // ss), cover, zoom, fx, fy, 0, opacity)
        return small.resize((rw, rh), Image.NEAREST, box=(0, 0, rw / ss, rh / ss))
    zmax = max(1.0, zoom)
    src = _img_prepared(path, mtime, tint_key, int(rw * zmax) + 2, int(rh * zmax) + 2, cover)
    sw, sh = src.size
    if cover:
        a = rw / rh
        cw, ch = (sh * a, sh) if sw / sh > a else (sw, sw / a)
        cw, ch = cw / zoom, ch / zoom
        cx = min(max(fx * sw, cw / 2), sw - cw / 2)
        cy = min(max(fy * sh, ch / 2), sh - ch / 2)
        tile = src.resize((rw, rh), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    else:
        tile = src.resize((rw, rh), Image.BILINEAR)
    if radius or opacity < 1:
        tile = tile.convert("RGBA")
        a = tile.getchannel("A")
        if radius:
            a = ImageChops.multiply(a, _round_mask(rw, rh, radius))
        if opacity < 1:
            a = a.point(lambda v: int(v * opacity))
        tile.putalpha(a)
    return tile


IMAGE_V2_KEYS = ("fit", "kenburns", "frame", "tint", "opacity", "credit", "xy", "radius")


def image_region(el, im_size=None):
    """Target box (x0, y0, x1, y1) in frame px."""
    fit = el.get("fit")
    if fit in ("cover", "contain"):
        x0, y0, x1, y1 = el.get("xy", (0, 0, W, H))
        if fit == "contain":
            iw, ih = im_size or img_file(el["path"]).size
            f = min((x1 - x0) / iw, (y1 - y0) / ih)
            cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, iw * f, ih * f
            return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        return x0, y0, x1, y1
    iw, ih = im_size or img_file(el["path"]).size
    w = el.get("w", iw)
    h = el.get("h", ih * w / iw)
    return el["x"] - w / 2, el["y"] - h / 2, el["x"] + w / 2, el["y"] + h / 2


def _kenburns(el, t):
    kb = el.get("kenburns")
    if not kb:
        return 1.0, 0.5, 0.5
    kb = {} if kb is True else kb
    t0 = el.get("_t0", 0.0)
    dur = kb.get("dur", max(1.0, el.get("_sd", t0 + 8) - t0))
    k = ease_by(kb.get("ease", "inout"), (t - t0) / dur)
    z0, z1 = kb.get("zoom", [1.0, 1.12])
    f = kb.get("focus", [[0.5, 0.5], [0.5, 0.5]])
    (fx0, fy0), (fx1, fy1) = (f, f) if isinstance(f[0], (int, float)) else f
    return z0 * (z1 / z0) ** k, fx0 + (fx1 - fx0) * k, fy0 + (fy1 - fy0) * k


def draw_image(cv: Canvas, el: dict, p: float, t: float):
    if not any(k in el for k in IMAGE_V2_KEYS):  # original behaviour (now cached)
        path = str(el["path"])
        im = _img_legacy(path, os.path.getmtime(path), el.get("w"), cv.ss)
        if p < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * ease(p))))
        cv.img.paste(im, (int(cv.s(el["x"]) - im.width / 2), int(cv.s(el["y"]) - im.height / 2)), im)
        return
    import json
    path = str(el["path"])
    mt = os.path.getmtime(path)
    x0, y0, x1, y1 = image_region(el, _img_file(path, mt).size)
    bx = [round(cv.s(v)) for v in (x0, y0, x1, y1)]
    rw, rh = bx[2] - bx[0], bx[3] - bx[1]
    if rw < 2 or rh < 2:
        return
    cover = el.get("fit") == "cover"
    fr = el.get("frame")
    fr = {} if fr is True else (fr or None)
    radius = el.get("radius", (fr or {}).get("radius", 24) if fr is not None else 0)
    rpx = int(cv.s(radius))
    opacity = float(el.get("opacity", 1.0))
    zoom, fx, fy = _kenburns(el, t)
    key = (path, mt, json.dumps(el.get("tint")), rw, rh, cover, round(zoom, 5), round(fx, 5), round(fy, 5), rpx,
           opacity)
    tile = _img_static(key) if not el.get("kenburns") else _img_tile(*key, cv.ss)
    k = ease(p)
    if k < 1:
        tile = tile.convert("RGBA")
        tile.putalpha(tile.getchannel("A").point(lambda v: int(v * k)))
    if tile.mode == "RGB" and cv.img.mode == "RGB":
        cv.img.paste(tile, (bx[0], bx[1]))
    else:
        tile = tile.convert("RGBA") if tile.mode != "RGBA" else tile
        cv.img.paste(tile, (bx[0], bx[1]), tile)
    if fr is not None and k > 0.3:
        cv.d.rounded_rectangle(bx, rpx, outline=color(fr.get("color", "ink")), width=int(cv.s(fr.get("width", 8))))
    if el.get("credit"):
        draw_credit(cv, el["credit"], (x0, y0, x1, y1), el.get("credit_pos", "br"), el.get("credit_size", 22), k)


def credit_bbox(txt, region, pos="br", size=22):
    x0, y0, x1, y1 = max(region[0], 0), max(region[1], 0), min(region[2], W), min(region[3], H)
    l, tp, r, b = text_bbox(txt, 0, 0, size)
    tw, th = r - l + 20, b - tp + 12
    inset = 24 if (x0 <= 0 or x1 >= W) else 14
    cx = x1 - inset - tw / 2 if pos[1] == "r" else x0 + inset + tw / 2
    cy = y1 - inset - th / 2 if pos[0] == "b" else y0 + inset + th / 2
    if SUB_BOX[0] < cx + tw / 2 and cx - tw / 2 < SUB_BOX[2] and cy + th / 2 > SUB_BOX[1] and cy - th / 2 < SUB_BOX[3]:
        cy = SUB_BOX[1] - 12 - th / 2  # keep photo credits above the subtitles
    return cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2


def draw_credit(cv, txt, region, pos="br", size=22, k=1.0):
    l, tp, r, b = credit_bbox(txt, region, pos, size)
    cv.d.rounded_rectangle([cv.s(l), cv.s(tp), cv.s(r), cv.s(b)], int(cv.s(8)), fill=color("bg"))
    cv.text(txt, (l + r) / 2, (tp + b) / 2, size, "muted", alpha=k)


# ---------- easing / motion helpers
EASES = {
    "linear": lambda t: t,
    "in": lambda t: t ** 3,
    "out": lambda t: 1 - (1 - t) ** 3,
    "inout": lambda t: 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2,
}


def ease_by(name, t: float) -> float:
    return EASES.get(name or "inout", EASES["inout"])(max(0.0, min(1.0, t)))


def anchor(el) -> tuple[float, float]:
    """The point that `move` moves and `rotate` turns around (unless `pivot` is given)."""
    if "x" in el and "y" in el:
        return el["x"], el["y"]
    if "from" in el:
        return tuple(el["from"])
    if "xy" in el:
        x0, y0, x1, y1 = el["xy"]
        return (x0 + x1) / 2, (y0 + y1) / 2
    if el.get("points"):
        return tuple(el["points"][0])
    if el.get("lines"):
        return tuple(el["lines"][0][0])
    if isinstance(el.get("airfoil"), dict):
        return el["airfoil"]["x"], el["airfoil"]["y"]
    return W / 2, H / 2


def shift_el(el: dict, dx: float, dy: float) -> dict:
    """Copy of el with every coordinate moved by (dx, dy)."""
    if not dx and not dy:
        return el
    e = dict(el)
    sp = lambda pt: [pt[0] + dx, pt[1] + dy]
    if "x" in e:
        e["x"] += dx
    if "y" in e:
        e["y"] += dy
    for k in ("from", "to", "pivot"):
        if isinstance(e.get(k), (list, tuple)) and len(e[k]) == 2:
            e[k] = sp(e[k])
    if "xy" in e:
        x0, y0, x1, y1 = e["xy"]
        e["xy"] = [x0 + dx, y0 + dy, x1 + dx, y1 + dy]
    if "points" in e:
        e["points"] = [sp(q) for q in e["points"]]
    if "lines" in e:
        e["lines"] = [[sp(q) for q in ln] for ln in e["lines"]]
    if isinstance(e.get("airfoil"), dict):
        e["airfoil"] = dict(e["airfoil"], x=e["airfoil"]["x"] + dx, y=e["airfoil"]["y"] + dy)
    return e


def cam_clamp(cam):
    """(zoom, cx, cy) clamped so the view never leaves the drawing (zoom >= 1)."""
    z, cx, cy = cam
    z = max(1.0, float(z))
    hw, hh = W / (2 * z), H / (2 * z)
    return z, min(max(cx, hw), W - hw), min(max(cy, hh), H - hh)


def cam_point(cam, x, y):
    z, cx, cy = cam_clamp(cam)
    return (x - cx) * z + W / 2, (y - cy) * z + H / 2


def draw_element(cv: Canvas, el: dict, p: float, t: float):
    """Draw one element; `_rot` (degrees, + = counter-clockwise) is drawn on a layer and turned around `_pivot`."""
    rot = el.get("_rot", 0.0)
    if not rot:
        DRAW[el["type"]](cv, el, p, t)
        return
    base, based = cv.img, cv.d
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    cv.img, cv.d = layer, ImageDraw.Draw(layer)
    try:
        DRAW[el["type"]](cv, el, p, t)
    finally:
        cv.img, cv.d = base, based
    bb = layer.getbbox()
    if not bb:
        return
    px, py = (cv.s(v) for v in el.get("_pivot", anchor(el)))
    r = math.ceil(max(math.hypot(cx - px, cy - py) for cx in (bb[0], bb[2]) for cy in (bb[1], bb[3]))) + 2
    box = (int(px) - r, int(py) - r, int(px) + r, int(py) + r)
    piece = layer.crop(box).rotate(rot, resample=Image.BILINEAR)
    base.paste(piece, box[:2], piece)


# ---------- airfoil + airflow (Joukowski potential flow: real streamlines, faster over the top)
def _jk(thickness: float, camber: float):
    mu = complex(-thickness / 1.3, 2 * camber)  # circle centre; thickness ~ t/c, camber ~ max camber/c
    return mu, abs(1 - mu)


def _jk_frame(x, y, chord, angle, thickness, camber):
    """Model z-plane -> frame px. Returns (to_px(z) function, scale px per model unit)."""
    import numpy as np
    mu, R = _jk(thickness, camber)
    z = (lambda zz: zz + 1 / zz)(mu + R * np.exp(1j * np.linspace(0, 2 * np.pi, 721)))
    xmin, xmax = z.real.min(), z.real.max()
    s = chord / (xmax - xmin)
    c = complex((xmin + xmax) / 2, 0)
    rot = np.exp(-1j * math.radians(angle))

    def to_px(zz):
        d = (zz - c) * rot * s
        return np.stack([x + d.real, y - d.imag], -1)

    def from_px(X, Y):
        return (X - x - 1j * (Y - y)) / s / rot + c

    return to_px, from_px, s


def airfoil_params(a: dict):
    return (float(a["x"]), float(a["y"]), float(a.get("chord", 600)), float(a.get("angle", 6)),
            float(a.get("thickness", 0.12)), float(a.get("camber", 0.04)))


@lru_cache(maxsize=32)
def airfoil_points(x, y, chord, angle, thickness, camber, n=360):
    import numpy as np
    mu, R = _jk(thickness, camber)
    th = np.linspace(0, 2 * np.pi, n + 1)
    zeta = mu + R * np.exp(1j * th)  # starts at the trailing edge side
    to_px, _, _ = _jk_frame(x, y, chord, angle, thickness, camber)
    return [tuple(q) for q in to_px(zeta + 1 / zeta).tolist()]


def draw_airfoil(cv: Canvas, el: dict, p: float, t: float):
    pts = airfoil_points(*airfoil_params(el))
    k = ease(p)
    fill = el.get("fill", "bg")
    if fill:
        cv.d.polygon([(cv.s(a), cv.s(b)) for a, b in pts], fill=color(fill) if k >= 1 else blend(color(fill), color("bg"), k))
    n = max(2, int(len(pts) * k))
    cv.line(pts[:n], el.get("color", "ink"), el.get("width", 8))


@lru_cache(maxsize=16)
def _flow_jk(x, y, chord, angle, thickness, camber, x0, x1, ys: tuple, speed: float):
    """Trace streamlines (RK4 in the circle plane). Returns [(points Nx2 px, seconds per point)], None if stalled."""
    import numpy as np
    mu, R = _jk(thickness, camber)
    a = math.radians(angle)
    gam = 4 * math.pi * R * math.sin(a + math.asin(2 * camber / R))  # Kutta condition: smooth flow off the trailing edge
    ea, eb = np.exp(-1j * a), np.exp(1j * a)
    to_px, from_px, s = _jk_frame(x, y, chord, angle, thickness, camber)

    def vel(zeta):
        d = zeta - mu
        dw = ea - R * R * eb / d ** 2 + 1j * gam / (2 * math.pi * d)
        return np.conj(dw) / np.abs(1 - 1 / zeta ** 2) ** 2

    zz = from_px(np.full(len(ys), float(x0)), np.array(ys, float))
    r1 = (zz + np.sqrt(zz * zz - 4 + 0j)) / 2
    r2 = (zz - np.sqrt(zz * zz - 4 + 0j)) / 2
    zeta = np.where(np.abs(r1 - mu) >= np.abs(r2 - mu), r1, r2)
    dt = 3.0 / s  # ~3 px per step in free stream
    out = [zeta]
    for _ in range(int(4 * (x1 - x0) / 3)):
        k1 = vel(zeta); k2 = vel(zeta + dt / 2 * k1); k3 = vel(zeta + dt / 2 * k2); k4 = vel(zeta + dt * k3)
        zeta = zeta + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        zeta = np.where(np.abs(zeta - mu) < R * 1.002, mu + (zeta - mu) / np.abs(zeta - mu) * R * 1.002, zeta)
        out.append(zeta)
        if (to_px(zeta + 1 / zeta)[:, 0] > x1).all():
            break
    P = to_px(np.array(out) + 1 / np.array(out))  # steps x lines x 2
    res = []
    for i in range(len(ys)):
        pts = P[:, i]
        done = np.nonzero(pts[:, 0] > x1)[0]
        res.append((pts[:done[0] + 1], dt * s / speed) if len(done) else None)
    return res


def _resample(line, step=3.0):
    import numpy as np
    P = np.asarray(line, float)
    seg = np.hypot(*np.diff(P, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    d = np.arange(0, cum[-1], step)
    return np.stack([np.interp(d, cum, P[:, 0]), np.interp(d, cum, P[:, 1])], -1)


def _flow_key(el):
    import json
    return json.dumps({k: el.get(k) for k in ("lines", "airfoil", "n", "spread", "span", "speed", "downwash",
                                              "downwash_x")}, sort_keys=True)


@lru_cache(maxsize=16)
def flow_lines(key: str):
    """List of (points Nx2, seconds per point) - one per streamline, top to bottom."""
    import json
    import numpy as np
    el = json.loads(key)
    speed = float(el.get("speed") or 260)
    dw = float(el.get("downwash") or 0)
    if el.get("airfoil"):
        x, y, chord, angle, th, cb = airfoil_params(el["airfoil"])
        x0, x1 = el.get("span") or (40, W - 40)
        n, spread = int(el.get("n") or 9), float(el.get("spread") or chord * 1.1)
        ys = tuple(float(v) for v in np.linspace(y - spread / 2, y + spread / 2, n))
        lines = [ln for ln in _flow_jk(x, y, chord, angle, th, cb, float(x0), float(x1), ys, speed) if ln]
        xs, reach = x + chord / 2 * math.cos(math.radians(angle)), chord
        yte = y + chord / 2 * math.sin(math.radians(angle))
    else:
        lines = [(_resample(ln), 3.0 / speed) for ln in el["lines"]]
        allx = [q[0] for ln in el["lines"] for q in ln]
        xs = el["downwash_x"] if el.get("downwash_x") is not None else (min(allx) + max(allx)) / 2
        reach, yte = 400, None
    if dw:  # stylised downwash: streams leaving the wing are pushed down (more for streams near the wing)
        out = []
        for P, spp in lines:
            P = P.copy()
            u = np.clip((P[:, 0] - xs) / (0.55 * reach), 0, 1)
            near = 1.0
            if yte is not None:
                i = int(np.argmin(np.abs(P[:, 0] - xs)))
                near = 1 / (1 + ((P[i, 1] - yte) / (0.9 * reach)) ** 2)
            P[:, 1] += dw * 0.35 * reach * near * (u * u * (3 - 2 * u))
            out.append((P, spp))
        lines = out
    return lines


def draw_flow(cv: Canvas, el: dict, p: float, t: float):
    import numpy as np
    lines = flow_lines(_flow_key(el))
    k = ease(p)
    hl = el.get("highlight", [])
    hl = {hl} if isinstance(hl, int) else set(hl)
    lc = el.get("line_color") or blend(color("muted"), color("bg"), 0.45)
    dc = el.get("dot_color", "ink")
    lw, dot = el.get("width", 3), el.get("dot", 9)
    gap = float(el.get("gap", 90))  # px between dots (in free stream)
    speed = float(el.get("speed") or 260)
    period = gap / speed
    style = el.get("style", "dots")
    for i, (P, spp) in enumerate(lines):
        hot = i in hl
        n = max(2, int(len(P) * k))
        col_l = "accent" if hot else lc
        if el.get("lines_visible", True) or hot:
            cv.line([tuple(q) for q in P[:n:2].tolist()] + [tuple(P[n - 1])], col_l, lw * (1.7 if hot else 1))
        if k < 0.6:
            continue
        T = len(P) * spp
        ph = (i * 0.37 * period) if el.get("stagger") else 0.0
        taus = np.arange((t + ph) % period, T, period)
        col_d = "accent" if hot else dc
        for tau in taus:
            f = tau / spp
            j = int(f)
            if j + 1 >= n:
                break
            q = P[j] + (P[j + 1] - P[j]) * (f - j)
            if style == "dashes":
                j0 = max(0, int((tau - float(el.get("dash", 30)) / speed) / spp))
                cv.line([tuple(P[j0]), tuple(q)], col_d, dot * 0.8)
            else:
                cv.circle(q[0], q[1], dot / 2, col_d, 1, fill=col_d)


# ---------- car (side view, for "hand out of the window" scenes)
CAR_BODY = [(-0.50, -0.10), (-0.50, -0.29), (-0.30, -0.32), (0.22, -0.32), (0.47, -0.28), (0.50, -0.21), (0.50, -0.10)]
CAR_CABIN = [(-0.30, -0.32), (-0.21, -0.50), (0.07, -0.50), (0.22, -0.32)]


def car_geom(el):
    """x = centre, y = ground line under the wheels, w = length. Faces right (flip = faces left)."""
    x, y, w = el["x"], el["y"], el.get("w", 700)
    sx = -1 if el.get("flip") else 1
    P = lambda q: (x + sx * q[0] * w, y + q[1] * w)
    r = 0.095 * w
    wheels = [(x + sx * dx * w, y - r) for dx in (-0.31, 0.31)]
    return [P(q) for q in CAR_BODY], [P(q) for q in CAR_CABIN], wheels, r


def draw_car(cv: Canvas, el: dict, p: float, t: float):
    """Ink outline car; the cabin is open glass (draw a stickman BEFORE the car and its head shows through).
    Keys: x, y (ground), w (700), flip, spin (wheel spokes turn, true), fill (bg), color, width (8)."""
    body, cabin, wheels, r = car_geom(el)
    col, w = el.get("color", "ink"), el.get("width", 8)
    fill = color(el.get("fill", "bg"))
    cv.d.polygon([(cv.s(a), cv.s(b)) for a, b in body], fill=fill)
    cv.line(body + [body[0]], col, w)
    cv.line(cabin, col, w)
    dx = (body[0][0] + body[-1][0]) / 2 - 0.02 * (body[-1][0] - body[0][0])
    cv.line([(dx, body[3][1] + 6), (dx, body[0][1] - 4)], col, w * 0.6)  # door line
    spin = (-1 if el.get("flip") else 1) * (t * 9 if el.get("spin", True) else 0)
    for cx, cy in wheels:
        cv.circle(cx, cy, r, col, w, fill=el.get("fill", "bg"))
        cv.circle(cx, cy, r * 0.18, col, 2, fill=col)
        for i in range(3):
            a = spin + i * 2 * math.pi / 3
            cv.line([(cx + math.cos(a) * r * 0.2, cy + math.sin(a) * r * 0.2),
                     (cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75)], col, w * 0.6)


def car_bbox(el):
    body, cabin, wheels, r = car_geom(el)
    xs = [q[0] for q in body + cabin]
    ys = [q[1] for q in body + cabin] + [el["y"]]
    return min(xs), min(ys), max(xs), max(ys)


# ---------- force arrows + counters
def force_arrow_geom(el, k=1.0, t=0.0):
    (x0, y0), (x1, y1) = el["from"], el["to"]
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    pulse = 1.0
    if el.get("pulse", True) is not False:
        pulse = 1 + float(el.get("pulse_amount", 0.06)) * math.sin(2 * math.pi * t / float(el.get("pulse_period", 1.2)))
    w = el.get("width", 34) * (0.5 + 0.5 * k) * (1 + (pulse - 1) * 0.5)
    L = L * k * pulse
    hl, hw = min(L * 0.6, w * 1.9), w * 1.25
    nx, ny = -uy, ux
    bx, by = x0 + ux * (L - hl), y0 + uy * (L - hl)
    tip = (x0 + ux * L, y0 + uy * L)
    poly = [(x0 + nx * w / 2, y0 + ny * w / 2), (bx + nx * w / 2, by + ny * w / 2), (bx + nx * hw, by + ny * hw), tip,
            (bx - nx * hw, by - ny * hw), (bx - nx * w / 2, by - ny * w / 2), (x0 - nx * w / 2, y0 - ny * w / 2)]
    return poly, tip, (ux, uy)


def force_label_pos(el, tip, u):
    if el.get("label_at"):
        return tuple(el["label_at"])
    size = el.get("size", 52)
    l, tp, r, b = text_bbox(el["label"], 0, 0, size)
    off = 18 + abs(u[0]) * (r - l) / 2 + abs(u[1]) * (b - tp) / 2
    return tip[0] + u[0] * off, tip[1] + u[1] * off


def draw_force_arrow(cv: Canvas, el: dict, p: float, t: float):
    k = ease(p)
    if k <= 0.01:
        return
    poly, tip, u = force_arrow_geom(el, k, t)
    cv.d.polygon([(cv.s(a), cv.s(b)) for a, b in poly], fill=color(el.get("color", "ink")))
    if el.get("label"):
        lx, ly = force_label_pos(el, force_arrow_geom(el, 1.0, 0)[1], u)
        cv.text(el["label"], lx, ly, el.get("size", 52), el.get("label_color", el.get("color", "ink")),
                alpha=ease(p * 1.5 - 0.5))


def counter_text(el, k=1.0):
    v = el.get("from", 0) + (el.get("to", 0) - el.get("from", 0)) * k
    d = int(el.get("decimals", 0))
    s = f"{v:,.{d}f}" if el.get("thousands", True) else f"{v:.{d}f}"
    return f"{el.get('prefix', '')}{s}{el.get('suffix', '')}"


def draw_plate(cv: Canvas, bb, plate, k=1.0):
    """Off-white rounded tag behind text so it reads on photos. plate: true or a colour."""
    if k <= 0:
        return
    pad = 18
    col = color("bg" if plate is True else plate)
    l, tp, r, b = bb
    cv.d.rounded_rectangle([cv.s(l - pad), cv.s(tp - pad * 0.7), cv.s(r + pad), cv.s(b + pad * 0.7)], int(cv.s(14)),
                           fill=col)


def draw_counter(cv: Canvas, el: dict, p: float, t: float):
    txt = counter_text(el, ease_by(el.get("ease", "out"), p))
    if el.get("plate"):
        draw_plate(cv, text_bbox(counter_text(el, 1.0), el["x"], el["y"], el.get("size", 96)), el["plate"])
    cv.text(txt, el["x"], el["y"], el.get("size", 96),
            el.get("color", "ink"), alpha=min(1.0, ease(p * 4)))


DRAW = {"stickman": draw_stickman, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image,
        "airfoil": draw_airfoil, "flow": draw_flow, "force_arrow": draw_force_arrow, "counter": draw_counter,
        "car": draw_car}
CONTINUOUS = {"spark", "flow"}  # always animating


def is_continuous(el) -> bool:
    if el["type"] in CONTINUOUS:
        return True
    if el["type"] == "car":
        return el.get("spin", True) is not False
    return el["type"] == "force_arrow" and el.get("pulse", True) is not False
