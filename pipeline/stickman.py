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
# Vertical Shorts: burned subtitles (FontSize 7, MarginV 60) measured on Ep 9: x 211-867, y 1422-1531 -> box with
# a ~20-30 px margin (2026-12-10; was the bottom 140 px). render_scenes --check flags drawings in it.
SUB_BOX = (420, 880, 1500, 1010) if W > H else (190, 1400, 890, 1560)
# Photo credits keep their old placement rule (move above the bottom 140 px on Shorts) so old scenes render identically.
CREDIT_CLEAR_BOX = (420, 880, 1500, 1010) if W > H else (0, H - 140, W, H)
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
HAND_FONT = Path(__file__).resolve().parent.parent / "channel" / "assets" / "font.ttf"
SERIF_FONTS = ["/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
               "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf", "C:/Windows/Fonts/timesbd.ttf"]


def color(c: str | None, default="ink") -> str:
    c = c or default
    return STYLE.get(c, c)


@lru_cache(maxsize=64)
def font(size: int, family: str | None = None):
    """family None = channel font (hand font or Inter Bold); "serif" = bold serif (map labels); "sans" = Inter Bold."""
    cands = {"serif": SERIF_FONTS, "sans": FONT_CANDIDATES}.get(family) if family else None
    for p in ([*map(Path, cands)] if cands else [HAND_FONT, *map(Path, FONT_CANDIDATES)]):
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


def text_bbox(txt, x, y, size, family=None, stroke=0) -> tuple[float, float, float, float]:
    f = font(size, family) if family else font(size)
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    l, t, r, b = d.multiline_textbbox((x, y), txt, font=f, anchor="mm", align="center", spacing=int(size * 0.2))
    return l - stroke, t - stroke, r + stroke, b + stroke


def _el_text_bbox(el, size):
    fam, sw = el.get("font"), _stroke_w(el, size)
    return text_bbox(el["text"], el["x"], el["y"], size, fam, sw) if (fam or sw) else text_bbox(el["text"], el["x"], el["y"], size)


def _stroke_w(el, size):
    if not el.get("stroke"):
        return 0
    return el.get("stroke_width", max(2, round(size * 0.08)))


def styled_text(cv, txt, x, y, size, col, k=1.0, family=None, stroke=None, stroke_width=0, anchor="mm"):
    """Text with a real alpha fade (works on photos), optional font family and outline (stroke)."""
    f = font(int(cv.s(size)), family) if family else font(int(cv.s(size)))
    kw = dict(font=f, anchor=anchor, align="center", spacing=int(cv.s(size * 0.2)),
              stroke_width=int(cv.s(stroke_width)) if stroke else 0, stroke_fill=color(stroke) if stroke else None)
    if k >= 1:
        cv.d.multiline_text((cv.s(x), cv.s(y)), txt, fill=color(col), **kw)
        return
    if k <= 0:
        return
    l, t, r, b = cv.d.multiline_textbbox((cv.s(x), cv.s(y)), txt, **{a: v for a, v in kw.items() if a != "stroke_fill"})
    l, t, r, b = int(l) - 2, int(t) - 2, int(r) + 3, int(b) + 3
    layer = Image.new("RGBA", (r - l, b - t), (0, 0, 0, 0))
    ImageDraw.Draw(layer).multiline_text((cv.s(x) - l, cv.s(y) - t), txt, fill=color(col), **kw)
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * k)))
    cv.img.paste(layer, (l, t), layer)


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
        draw_plate(cv, _el_text_bbox(el, size), el["plate"], ease(p * 1.5))
    if el.get("font") or el.get("stroke"):  # map-look text: serif/sans, outline, real alpha fade
        styled_text(cv, el["text"], el["x"], el["y"], size, el.get("color", "ink"), ease(p * 1.5), el.get("font"),
                    el.get("stroke"), _stroke_w(el, size))
    else:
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
    if el.get("dash"):  # dashed line (map travel line / orbit): dash [on, off] px, drawn in by length
        draw_dashed(cv, pts, el["dash"], el.get("color", "ink"), el.get("width", 8), ease(p), el.get("march", 0) * t)
        return
    n = max(2, int(round(1 + (len(pts) - 1) * ease(p))))
    cv.line(pts[:n], el.get("color", "ink"), el.get("width", 8))


def draw_dashed(cv, pts, dash, col, width, k=1.0, offset=0.0):
    on, off = (dash, dash) if isinstance(dash, (int, float)) else dash
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seg) * k
    period = on + off
    pos = -(offset % period)

    def at(d):
        j, a = 0, 0.0
        while j < len(seg) - 1 and a + seg[j] < d:
            a += seg[j]; j += 1
        f = (d - a) / seg[j] if seg[j] else 0
        return (pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f)

    while pos < total:
        d0, d1 = max(0.0, pos), min(total, pos + on)
        if d1 > d0:
            n = max(2, int((d1 - d0) / 12) + 1)
            cv.line([at(d0 + (d1 - d0) * q / (n - 1)) for q in range(n)], col, width)
        pos += period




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
    B = CREDIT_CLEAR_BOX
    if B[0] < cx + tw / 2 and cx - tw / 2 < B[2] and cy + th / 2 > B[1] and cy - th / 2 < B[3]:
        cy = B[1] - 12 - th / 2  # keep photo credits above the subtitles (16:9) / the bottom 140 px (Shorts)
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
    if el.get("sign") or el.get("stroke") or el.get("font"):  # (Ep 8) "+3 °C" -> "-2 °C", outlined text on photos
        v = el.get("from", 0) + (el.get("to", 0) - el.get("from", 0)) * ease_by(el.get("ease", "out"), p)
        d = int(el.get("decimals", 0))
        v = round(v, d) + 0.0
        num = f"{v:.{d}f}"
        if num.lstrip("-").strip("0.") == "":
            num = f"{0:.{d}f}"
        elif el.get("sign") and v > 0:
            num = "+" + num
        txt = f"{el.get('prefix', '')}{num}{el.get('suffix', '')}"
        size = el.get("size", 96)
        styled_text(cv, txt, el["x"], el["y"], size, el.get("color", "ink"), min(1.0, ease(p * 4)), el.get("font"),
                    el.get("stroke"), el.get("stroke_width", max(2, round(size * 0.07))) if el.get("stroke") else 0)
        return
    if el.get("plate"):
        draw_plate(cv, text_bbox(counter_text(el, 1.0), el["x"], el["y"], el.get("size", 96)), el["plate"])
    cv.text(txt, el["x"], el["y"], el.get("size", 96),
            el.get("color", "ink"), alpha=min(1.0, ease(p * 4)))


# ---------- map + cartoon look (Ep 6): flat cartoon people, sun, filled shapes, map pins, snow, end-card buttons
CARTOON = {"skin": "#F2C49B", "shirt": "#C0392B", "pants": "#4A4E69", "shoe": "#3B2F2F", "hat": "#2E86DE",
           "scarf": "#E74C3C", "sun": "#FFC83D", "pin": "#E0483B", "white": "#FFFFFF", "space": "#0B1426"}


def ccol(c, default):
    c = c or default
    return CARTOON.get(c, color(c))


def pop_scale(p, overshoot=True):
    """0 -> 1 with a small overshoot (back-out) - the cartoon 'pop' in."""
    q = max(0.0, min(1.0, p))
    if not overshoot:
        return ease(q)
    c1 = 1.70158 * 1.2
    return 1 + (c1 + 1) * (q - 1) ** 3 + c1 * (q - 1) ** 2


def _poly(cv, pts, fill=None, outline="ink", width=0, alpha=1.0):
    """Filled polygon (frame coords) with optional ink outline and real alpha."""
    P = [(cv.s(a), cv.s(b)) for a, b in pts]
    if fill and alpha > 0:
        if cv.img.mode == "RGBA":  # rotation layer: write colour + alpha directly (no blend with transparent black)
            h = color(fill)
            cv.d.polygon(P, fill=tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (int(255 * min(1.0, alpha)),))
        elif alpha >= 1:
            cv.d.polygon(P, fill=color(fill))
        else:
            xs, ys = [q[0] for q in P], [q[1] for q in P]
            x0, y0 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1)
            x1, y1 = min(cv.img.width, int(max(xs)) + 2), min(cv.img.height, int(max(ys)) + 2)
            if x1 > x0 and y1 > y0:
                m = Image.new("L", (x1 - x0, y1 - y0), 0)
                ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in P], fill=int(255 * alpha))
                cv.img.paste(Image.new(cv.img.mode, m.size, color(fill)), (x0, y0), m)
    if width and outline:
        cv.line(list(pts) + [pts[0]], outline, width)


def ellipse_pts(cx, cy, rx, ry, n=72, a0=0.0, a1=360.0, rot=0.0):
    out = []
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        dx, dy = math.cos(a) * rx, math.sin(a) * ry
        out.append((cx + dx * cr - dy * sr, cy + dx * sr + dy * cr))
    return out


def _oval(cv, cx, cy, rx, ry, fill=None, outline="ink", width=0):
    b = [cv.s(cx - rx), cv.s(cy - ry), cv.s(cx + rx), cv.s(cy + ry)]
    cv.d.ellipse(b, fill=color(fill) if fill else None, outline=color(outline) if width else None,
                 width=int(cv.s(width)) if width else 0)


def _limb(cv, pts, col, w, ow):
    cv.line(pts, "ink", w + 2 * ow)
    cv.line(pts, col, w)


def draw_cartoon_person(cv: Canvas, el: dict, p: float, t: float):
    """Flat cartoon person (map look). x, y = feet, h = height (incl. head). Keys: shirt, pants, skin, hat
    (beanie / sunhat / cap / none), hat_color, scarf (colour or false), sunglasses, mood (happy / cold / surprised /
    angry / neutral), pose (stickman POSES), flip, shiver, belt (colour), outline width scale."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    h = el.get("h", 360) * (0.85 + 0.15 * k) if p < 1 else el.get("h", 360)
    x, y = el["x"], el["y"]
    if el.get("shiver"):
        x += math.sin(t * 55) * h * 0.012
    ow = max(2.5, h * 0.012)  # ink outline
    skin = ccol(el.get("skin"), "skin")
    shirt, pants = ccol(el.get("shirt"), "shirt"), ccol(el.get("pants"), "pants")
    pose = dict(POSES.get(el.get("pose", "stand"), POSES["stand"]))
    if el.get("pose") == "walk":
        sw = math.sin(t * 6) * 25
        pose.update(lleg=-sw, rleg=sw, lu=sw * 0.8, ru=-sw * 0.8)
    if el.get("arms"):  # (Ep 8) per-limb angle overrides, e.g. {"lu": -150, "ll": -175} (0 = down, 90 = right)
        pose.update(el["arms"])
    if el.get("scrub"):  # (Ep 8) holding forearm scrubs back and forth (degrees)
        pose["ll" if el.get("hold_hand", "left") == "left" else "rl"] += math.sin(t * 13) * float(el["scrub"])
    if el.get("flip"):
        pose = {kk: -v for kk, v in pose.items()}
    # legs
    hip_y = y - h * 0.25
    for side, leg in ((-1, "lleg"), (1, "rleg")):
        top = (x + side * h * 0.07, hip_y)
        foot = _pt(top, pose[leg] * 0.5, h * 0.22)
        _limb(cv, [top, foot], pants, h * 0.075, ow)
        _oval(cv, foot[0] + side * h * 0.02, foot[1], h * 0.055, h * 0.03, ccol(el.get("shoe"), "shoe"), "ink", ow)
    # arms (drawn before the body so the shoulders tuck under the tunic)
    sh_y = y - h * 0.58
    hands, elbows = [], []
    for side, up, low in ((-1, "lu", "ll"), (1, "ru", "rl")):
        s0 = (x + side * h * 0.13, sh_y + h * 0.03)
        e = _pt(s0, pose[up], h * 0.16)
        hnd = _pt(e, pose[low], h * 0.14)
        _limb(cv, [s0, e, hnd], shirt, h * 0.07, ow)
        hands.append(hnd)
        elbows.append(e)
    # body / tunic
    tunic = ellipse_pts(x, sh_y + h * 0.05, h * 0.15, h * 0.06, 16, 180, 360) + \
        [(x + h * 0.19, y - h * 0.22)] + ellipse_pts(x, y - h * 0.22, h * 0.19, h * 0.025, 12, 0, 180)[1:-1] + \
        [(x - h * 0.19, y - h * 0.22)]
    _poly(cv, tunic, shirt, "ink", ow)
    if el.get("belt"):
        by = y - h * 0.3
        cv.d.rectangle([cv.s(x - h * 0.18 + ow), cv.s(by - h * 0.02), cv.s(x + h * 0.18 - ow), cv.s(by + h * 0.02)],
                       fill=ccol(el["belt"], "white"))
    if el.get("hold") == "scraper":  # (Ep 8) ice scraper in one hand: handle along the forearm, blade at the tip
        i = 0 if el.get("hold_hand", "left") == "left" else 1
        (ex, ey), (hx, hy) = elbows[i], hands[i]
        L = math.hypot(hx - ex, hy - ey) or 1
        ux, uy = (hx - ex) / L, (hy - ey) / L
        tip = (hx + ux * h * 0.12, hy + uy * h * 0.12)
        cv.line([(hx - ux * h * 0.02, hy - uy * h * 0.02), tip], "ink", h * 0.03 + 2 * ow)
        cv.line([(hx - ux * h * 0.02, hy - uy * h * 0.02), tip], ccol(el.get("hold_color"), "#F4D03F"), h * 0.03)
        nx, ny = -uy, ux
        bw, bd = h * 0.06, h * 0.035
        _poly(cv, [(tip[0] + nx * bw, tip[1] + ny * bw), (tip[0] - nx * bw, tip[1] - ny * bw),
                   (tip[0] - nx * bw * 0.8 + ux * bd, tip[1] - ny * bw * 0.8 + uy * bd),
                   (tip[0] + nx * bw * 0.8 + ux * bd, tip[1] + ny * bw * 0.8 + uy * bd)],
              ccol(el.get("hold_color"), "#F4D03F"), "ink", ow)
    if el.get("hold") == "bag":  # (Ep 9) briefcase hanging from one hand (hold_hand left/right, hold_color)
        bx, by = hands[0 if el.get("hold_hand", "left") == "left" else 1]
        bw, bh = h * 0.2, h * 0.14
        top = by + h * 0.035
        cv.line([(bx - bw * 0.2, top + 2), (bx - bw * 0.2, by - h * 0.01), (bx + bw * 0.2, by - h * 0.01),
                 (bx + bw * 0.2, top + 2)], "ink", max(2, ow * 1.2))
        _rrect(cv, (bx - bw / 2, top, bx + bw / 2, top + bh), h * 0.02, ccol(el.get("hold_color"), "#8D5524"), "ink", ow)
        cv.line([(bx - bw / 2 + ow, top + bh * 0.38), (bx + bw / 2 - ow, top + bh * 0.38)], "ink", max(1.5, ow * 0.7))
    for hx, hy in hands:
        _oval(cv, hx, hy, h * 0.042, h * 0.042, skin, "ink", ow)
    # head
    r = h * 0.19
    hx, hy = x, sh_y - r * 0.92
    if el.get("scarf"):
        sc = ccol(el["scarf"] if isinstance(el["scarf"], str) else None, "scarf")
        cv.d.rounded_rectangle([cv.s(x - h * 0.16), cv.s(sh_y - h * 0.045), cv.s(x + h * 0.16), cv.s(sh_y + h * 0.05)],
                               int(cv.s(h * 0.04)), fill=sc, outline=color("ink"), width=int(cv.s(ow)))
    _oval(cv, hx, hy, r, r, skin, "ink", ow)
    mood = el.get("mood", "happy")
    ey = hy + r * 0.02
    for dx in (-r * 0.36, r * 0.36):
        if el.get("sunglasses"):
            cv.d.rounded_rectangle([cv.s(hx + dx - r * 0.3), cv.s(ey - r * 0.2), cv.s(hx + dx + r * 0.3),
                                    cv.s(ey + r * 0.18)], int(cv.s(r * 0.12)), fill=color("ink"))
        else:
            _oval(cv, hx + dx, ey, r * 0.085, r * 0.11, "ink")
    if el.get("sunglasses"):
        cv.line([(hx - r * 0.08, ey - r * 0.08), (hx + r * 0.08, ey - r * 0.08)], "ink", ow)
    if mood in ("happy", "cold"):  # rosy cheeks (cold: red nose too)
        for dx in (-r * 0.58, r * 0.58):
            _oval(cv, hx + dx, ey + r * 0.3, r * 0.14, r * 0.09, "#F29C8F")
    if mood == "cold":
        _oval(cv, hx, ey + r * 0.22, r * 0.13, r * 0.11, "#E8695A")
    my = hy + r * 0.52
    mw = int(cv.s(max(2, ow * 0.9)))
    if mood == "happy":
        cv.d.arc([cv.s(hx - r * 0.34), cv.s(my - r * 0.3), cv.s(hx + r * 0.34), cv.s(my + r * 0.16)], 15, 165,
                 fill=color("ink"), width=mw)
    elif mood == "cold":  # chattering zig-zag mouth
        zz = [(hx - r * 0.3 + i * r * 0.1, my + (r * 0.05 if i % 2 else -r * 0.05)) for i in range(7)]
        cv.line(zz, "ink", ow * 0.8)
    elif mood == "surprised":
        _oval(cv, hx, my, r * 0.11, r * 0.15, "ink")
    elif mood == "angry":
        cv.d.arc([cv.s(hx - r * 0.3), cv.s(my - r * 0.02), cv.s(hx + r * 0.3), cv.s(my + r * 0.3)], 200, 340,
                 fill=color("ink"), width=mw)
        for sd in (-1, 1):
            cv.line([(hx + sd * r * 0.55, ey - r * 0.3), (hx + sd * r * 0.15, ey - r * 0.18)], "ink", ow)
    else:
        cv.line([(hx - r * 0.2, my), (hx + r * 0.2, my)], "ink", ow * 0.8)
    hat = el.get("hat")
    hc = ccol(el.get("hat_color"), "hat")
    if hat == "beanie":
        _poly(cv, ellipse_pts(hx, hy - r * 0.2, r * 1.02, r * 0.95, 40, 180, 360), hc, "ink", ow)
        cv.d.rounded_rectangle([cv.s(hx - r * 1.08), cv.s(hy - r * 0.38), cv.s(hx + r * 1.08), cv.s(hy - r * 0.08)],
                               int(cv.s(r * 0.12)), fill=color(blend(hc, "#FFFFFF", 0.8)), outline=color("ink"),
                               width=int(cv.s(ow)))
        _oval(cv, hx, hy - r * 1.18, r * 0.2, r * 0.2, "#FFFFFF", "ink", ow)
    elif hat == "sunhat":
        _oval(cv, hx, hy - r * 0.45, r * 1.6, r * 0.3, hc, "ink", ow)
        _poly(cv, ellipse_pts(hx, hy - r * 0.5, r * 0.82, r * 0.7, 30, 180, 360), hc, "ink", ow)
        cv.line([(hx - r * 0.8, hy - r * 0.6), (hx + r * 0.8, hy - r * 0.6)], ccol(el.get("band"), "#E74C3C"), ow * 2)
    elif hat == "cap":
        _poly(cv, ellipse_pts(hx, hy - r * 0.35, r * 0.98, r * 0.75, 30, 180, 360), hc, "ink", ow)
        _oval(cv, hx + (-1 if el.get("flip") else 1) * r * 0.75, hy - r * 0.38, r * 0.55, r * 0.12, hc, "ink", ow)


def cartoon_person_bbox(el):
    h = el.get("h", 360)
    top = h * (1.17 if el.get("hat") == "beanie" else 1.05)
    return el["x"] - h * 0.3, el["y"] - top, el["x"] + h * 0.3, el["y"] + h * 0.03


def draw_sun(cv: Canvas, el: dict, p: float, t: float):
    """Cartoon sun: yellow disc, ink outline, spinning triangle rays, optional face. x, y, r, rays (12), spin, face."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    x, y, r = el["x"], el["y"], el.get("r", 90) * k
    fill = ccol(el.get("fill"), "sun")
    ow = el.get("width", max(3, r * 0.05))
    n = el.get("rays", 12)
    a0 = t * 0.4 * el.get("spin", 1)
    for i in range(n):
        a = a0 + i * 2 * math.pi / n
        da = math.pi / n * 0.55
        _poly(cv, [(x + math.cos(a - da) * r * 1.12, y + math.sin(a - da) * r * 1.12),
                   (x + math.cos(a) * r * 1.55, y + math.sin(a) * r * 1.55),
                   (x + math.cos(a + da) * r * 1.12, y + math.sin(a + da) * r * 1.12)], fill, "ink", ow * 0.8)
    _oval(cv, x, y, r, r, fill, "ink", ow)
    if el.get("face"):
        for dx in (-r * 0.32, r * 0.32):
            _oval(cv, x + dx, y - r * 0.12, r * 0.08, r * 0.11, "ink")
        cv.d.arc([cv.s(x - r * 0.38), cv.s(y - r * 0.05), cv.s(x + r * 0.38), cv.s(y + r * 0.42)], 20, 160,
                 fill=color("ink"), width=int(cv.s(ow)))


def sun_bbox(el):
    r = el.get("r", 90) * 1.55
    return el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r


def draw_poly(cv: Canvas, el: dict, p: float, t: float):
    """Filled shape: points [[x,y],...], fill, fill_opacity (1), color (outline), width (0 = none). Fades in."""
    k = ease(p)
    _poly(cv, [tuple(q) for q in el["points"]], el.get("fill", "accent"), el.get("color", "ink"),
          el.get("width", 0) if k > 0.3 else 0, float(el.get("fill_opacity", 1.0)) * k)


def pin_geom(el, k=1.0):
    s = el.get("size", 56)
    drop = (1 - k) * s * 2.5
    return el["x"], el["y"] - drop, s


def draw_pin(cv: Canvas, el: dict, p: float, t: float):
    """Map pin: x, y = the tip (the place). size (56), color (red), label (white with ink outline),
    label_pos above/right/left/below, label_size (46), label_font "sans" (default since 2026-12-10, Inter Bold like
    captions/subtitles; owner decision) or "serif" (the Ep 6-9 look). Drops in with a bounce."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    x, y, s = pin_geom(el, min(1.0, k))
    col = ccol(el.get("color"), "pin")
    cy, r = y - s * 0.95, s * 0.5
    _poly(cv, [(x, y), (x - r * 0.86, cy + r * 0.5), (x + r * 0.86, cy + r * 0.5)], col)
    _oval(cv, x, cy, r, r, col, "ink", max(2, s * 0.06))
    cv.line([(x - r * 0.62, cy + r * 0.78), (x, y), (x + r * 0.62, cy + r * 0.78)], "ink", max(2, s * 0.06))
    if el.get("icon") == "thermo":  # (Ep 8) mini thermometer in the pin head instead of the white dot
        tw = r * 0.26
        _rrect(cv, (x - tw / 2, cy - r * 0.68, x + tw / 2, cy + r * 0.3), tw / 2, "#FFFFFF", "ink", max(2, s * 0.04))
        _oval(cv, x, cy + r * 0.36, r * 0.24, r * 0.24, "#E53935", "ink", max(2, s * 0.04))
        cv.d.rectangle([cv.s(x - tw * 0.22), cv.s(cy - r * 0.2), cv.s(x + tw * 0.22), cv.s(cy + r * 0.3)],
                       fill=color("#E53935"))
    elif el.get("icon") == "clock":  # (Ep 9) tiny clock face in the pin head; `hands` = time in hours (16.47)
        lw = max(2, s * 0.045)
        _oval(cv, x, cy, r * 0.62, r * 0.62, "#FFFFFF", "ink", lw)
        hrs = float(el.get("hands", 16.47))
        for ang, ln in ((math.radians((hrs % 12) * 30), r * 0.34), (math.radians((hrs % 1) * 360), r * 0.5)):
            cv.line([(x, cy), (x + ln * math.sin(ang), cy - ln * math.cos(ang))], "ink", lw)
    elif el.get("icon") == "calendar":  # (Ep 9) tiny calendar page (red top strip, two rings)
        lw = max(2, s * 0.045)
        _rrect(cv, (x - r * 0.56, cy - r * 0.5, x + r * 0.56, cy + r * 0.52), r * 0.12, "#FFFFFF", "ink", lw)
        _rrect(cv, (x - r * 0.56, cy - r * 0.5, x + r * 0.56, cy - r * 0.16), r * 0.12, "#E53935", "ink", lw)
        for dx in (-r * 0.26, r * 0.26):
            cv.line([(x + dx, cy - r * 0.64), (x + dx, cy - r * 0.36)], "ink", lw * 1.3)
        for i in range(3):
            for j in range(2):
                _oval(cv, x + (i - 1) * r * 0.3, cy + r * 0.0 + j * r * 0.27, r * 0.07, r * 0.07, "ink")
    else:
        _oval(cv, x, cy, r * 0.38, r * 0.38, "#FFFFFF")
    if el.get("label"):
        lx, ly = pin_label_pos(el)
        sz = el.get("label_size", 46)
        styled_text(cv, el["label"], lx, ly, sz, el.get("label_color", "#FFFFFF"), ease(p * 1.5 - 0.3), pin_font(el),
                    el.get("label_stroke", "ink"), max(2, round(sz * 0.09)))


def pin_font(el):
    """Pin label family: "sans" by default (owner, 2026-12-10: one clean font for on-screen text); "serif" = old look."""
    return el.get("label_font", "sans")


def pin_label_pos(el):
    s, sz = el.get("size", 56), el.get("label_size", 46)
    l, tp, r, b = text_bbox(el["label"], 0, 0, sz, pin_font(el))
    w, hh = r - l, b - tp
    pos = el.get("label_pos", "above")
    x, y = el["x"], el["y"]
    if pos == "right":
        return x + s * 0.6 + w / 2 + 10, y - s * 0.95
    if pos == "left":
        return x - s * 0.6 - w / 2 - 10, y - s * 0.95
    if pos == "below":
        return x, y + hh / 2 + 14
    return x, y - s * 1.5 - hh / 2 - 8


def pin_bbox(el):
    s = el.get("size", 56)
    bb = [el["x"] - s * 0.5, el["y"] - s * 1.5, el["x"] + s * 0.5, el["y"]]
    if el.get("label"):
        sz = el.get("label_size", 46)
        lb = text_bbox(el["label"], *pin_label_pos(el), sz, pin_font(el), max(2, round(sz * 0.09)))
        bb = [min(bb[0], lb[0]), min(bb[1], lb[1]), max(bb[2], lb[2]), max(bb[3], lb[3])]
    return tuple(bb)


def draw_snow(cv: Canvas, el: dict, p: float, t: float):
    """Falling snowflakes (or still stars with speed 0) inside xy [x0,y0,x1,y1]: n (40), size (9), speed (90 px/s),
    color (white), seed, outline (light grey ring so flakes read on white)."""
    import random
    x0, y0, x1, y1 = el.get("xy", (0, 0, W, H))
    rnd = random.Random(el.get("seed", 7))
    k = ease(p)
    sp = el.get("speed", 90)
    col = ccol(el.get("color"), "white")
    for i in range(el.get("n", 40)):
        fx, fy, fs = rnd.random(), rnd.random(), 0.6 + 0.8 * rnd.random()
        sz = el.get("size", 9) * fs * k
        hgt = y1 - y0
        yy = y0 + (fy * hgt + t * sp * fs) % hgt
        xx = x0 + fx * (x1 - x0) + (math.sin(t * 1.3 + i) * 12 if sp else 0)
        if el.get("outline", sp > 0):
            _oval(cv, xx, yy, sz + 2, sz + 2, "#9FB3C8")
        _oval(cv, xx, yy, sz, sz, col)


# end-card icons + buttons
def _icon(cv, kind, x, y, s, col="ink", fill="#FFFFFF", ow=4, ang=0.0):
    """s = icon size (px). kinds: like (thumbs-up), comment (speech bubble), bell."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    R = lambda q: (x + q[0] * s * ca - q[1] * s * sa, y + q[0] * s * sa + q[1] * s * ca)
    if kind == "like":
        cuff = [(-0.5, -0.05), (-0.28, -0.05), (-0.28, 0.45), (-0.5, 0.45)]
        hand = [(-0.24, -0.02), (-0.05, -0.12), (0.05, -0.45), (0.14, -0.48), (0.2, -0.38), (0.14, -0.1),
                (0.44, -0.1), (0.5, -0.02), (0.46, 0.08), (0.48, 0.18), (0.42, 0.28), (0.4, 0.38), (0.3, 0.45),
                (-0.24, 0.45)]
        _poly(cv, [R(q) for q in cuff], col, col, ow)
        _poly(cv, [R(q) for q in hand], fill, col, ow)
        for yy in (0.08, 0.18, 0.28):
            cv.line([R((0.2, yy)), R((0.45, yy))], col, ow * 0.7)
    elif kind == "comment":
        body = ellipse_pts(0, -0.05, 0.5, 0.38, 40)
        tail = [(-0.25, 0.22), (-0.38, 0.5), (-0.02, 0.3)]
        _poly(cv, [R(q) for q in tail], fill, col, ow)
        _poly(cv, [R(q) for q in body], fill, col, ow)
        _poly(cv, [R(q) for q in [(-0.27, 0.2), (-0.02, 0.2), (-0.1, 0.32)]], fill)
        for dx in (-0.2, 0, 0.2):
            _oval(cv, *R((dx, -0.05)), s * 0.06, s * 0.06, col)
    elif kind == "bell":
        dome = [(-0.42, 0.28), (-0.3, 0.1), (-0.3, -0.15)] + ellipse_pts(0, -0.15, 0.3, 0.3, 20, 180, 360)[1:-1] + \
               [(0.3, -0.15), (0.3, 0.1), (0.42, 0.28)]
        _oval(cv, *R((0, 0.36)), s * 0.1, s * 0.1, col)
        _poly(cv, [R(q) for q in dome], fill, col, ow)
        _oval(cv, *R((0, -0.5)), s * 0.06, s * 0.06, col)


def draw_icon(cv: Canvas, el: dict, p: float, t: float):
    """Icon: kind like/comment/bell, x, y, size (120), color (outline), fill, ring (bell wobble from `at`)."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    s = el.get("size", 120) * k
    ang = 0.0
    if el.get("ring"):
        tt = t - el.get("_t0", 0.0)
        ang = math.sin(tt * 16) * 22 * math.exp(-max(0.0, tt - 0.3) * 0.9) if tt > 0 else 0
    _icon(cv, el.get("kind", "bell"), el["x"], el["y"], s, el.get("color", "ink"), ccol(el.get("fill"), "white"),
          max(3, s * 0.045), ang)


def icon_bbox(el):
    s = el.get("size", 120) * 0.55
    return el["x"] - s, el["y"] - s, el["x"] + s, el["y"] + s


def button_scale(el, p, t):
    k = pop_scale(p)
    pt = el.get("_press")
    if pt is not None and pt <= t < pt + 0.35:
        k *= 1 - 0.12 * math.sin(math.pi * (t - pt) / 0.35)
    return k


def draw_button(cv: Canvas, el: dict, p: float, t: float):
    """End-card button: x, y (centre), w (620), h (130), text, icon (like/comment/bell/none), fill (white),
    text_color (ink), size (60); pops in, `press_at` (time formats) = pressed (scales down and back);
    `pressed_fill` = colour after the press."""
    k = button_scale(el, p, t)
    if k <= 0.01:
        return
    x, y = el["x"], el["y"]
    w, h = el.get("w", 620) * k, el.get("h", 130) * k
    pt = el.get("_press")
    fill = el.get("pressed_fill") if (pt is not None and t >= pt + 0.15 and el.get("pressed_fill")) else el.get("fill")
    fill = ccol(fill, "white")
    ow = max(3, 6 * k)
    sh = 10 * k  # flat drop shadow
    cv.d.rounded_rectangle([cv.s(x - w / 2), cv.s(y - h / 2 + sh), cv.s(x + w / 2), cv.s(y + h / 2 + sh)],
                           int(cv.s(h / 2)), fill=color("ink"))
    cv.d.rounded_rectangle([cv.s(x - w / 2), cv.s(y - h / 2), cv.s(x + w / 2), cv.s(y + h / 2)], int(cv.s(h / 2)),
                           fill=fill, outline=color("ink"), width=int(cv.s(ow)))
    size = el.get("size", 60) * k
    tx = x
    if el.get("icon"):
        ic = h * 0.62
        l, tp, r, b = text_bbox(el["text"], 0, 0, max(1, int(size)), "sans")
        gap = h * 0.18
        total = ic + gap + (r - l)
        icx = x - total / 2 + ic / 2
        tx = icx + ic / 2 + gap + (r - l) / 2
        _icon(cv, el["icon"], icx, y, ic, "ink", ccol(el.get("icon_fill"), "white"), max(3, ic * 0.05))
    styled_text(cv, el["text"], tx, y, max(1, size), ccol(el.get("text_color"), "ink"), 1.0, "sans")


def button_bbox(el):
    w, h = el.get("w", 620), el.get("h", 130)
    return el["x"] - w / 2, el["y"] - h / 2, el["x"] + w / 2, el["y"] + h / 2 + 10


# ---------- phone + hand + accelerometer chip (added for Ep 7, "how your phone knows which way is up")
def _rrect(cv, box, r, fill=None, outline="ink", width=0):
    cv.d.rounded_rectangle([cv.s(v) for v in box], int(cv.s(r)), fill=color(fill) if fill else None,
                           outline=color(outline) if width else None, width=int(cv.s(width)) if width else 0)


def draw_phone(cv: Canvas, el: dict, p: float, t: float):
    """Cartoon smartphone, portrait: x, y = centre, w (200), h (2 x w). case (#2B2D42), screen (#DDEBF7), outline
    width. content: none / "up" (tiny upright picture: sky, sun, ground, UP arrow) / "chip" (orange weight on
    springs); content_scale (1.0). body: false = draw only the screen content (give it its own `rotate`, e.g. to snap upright after the
    phone turns). Pops in."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    w0 = el.get("w", 200)
    w, h = w0 * k, el.get("h", w0 * 2) * k
    x, y = el["x"], el["y"]
    ow = max(3, w0 * 0.03)
    bez = w * 0.07
    sx0, sy0, sx1, sy1 = x - w / 2 + bez, y - h / 2 + bez * 1.6, x + w / 2 - bez, y + h / 2 - bez * 1.6
    if el.get("body", True):
        _rrect(cv, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), w * 0.16, el.get("case", "#2B2D42"), "ink", ow)
        _rrect(cv, (sx0, sy0, sx1, sy1), w * 0.08, el.get("screen", "#DDEBF7"))
        _rrect(cv, (x - w * 0.14, y - h / 2 + bez * 0.45, x + w * 0.14, y - h / 2 + bez * 1.05), bez * 0.3, "#111111")
    c = el.get("content")
    if not c:
        return
    # content is laid out in a w x w square centred on the phone, so it reads the same in portrait or landscape
    s = w * 0.86 * float(el.get("content_scale", 1.0))
    cx, cy = x, y
    if c == "up":
        _rrect(cv, (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), s * 0.08, "#8FD3FF")
        _rrect(cv, (cx - s / 2, cy + s * 0.18, cx + s / 2, cy + s / 2), s * 0.08, "#6CC24A")
        cv.d.rectangle([cv.s(cx - s / 2), cv.s(cy + s * 0.18), cv.s(cx + s / 2), cv.s(cy + s * 0.3)],
                       fill=color("#6CC24A"))
        _oval(cv, cx + s * 0.27, cy - s * 0.27, s * 0.1, s * 0.1, "#FFC83D", "ink", ow * 0.6)
        a = [(cx, cy - s * 0.36), (cx + s * 0.2, cy - s * 0.1), (cx + s * 0.08, cy - s * 0.1), (cx + s * 0.08, cy + s * 0.14),
             (cx - s * 0.08, cy + s * 0.14), (cx - s * 0.08, cy - s * 0.1), (cx - s * 0.2, cy - s * 0.1)]
        _poly(cv, a, "#FFFFFF", "ink", ow * 0.7)
    elif c == "chip":
        ww, wh = s * 0.42, s * 0.34
        _rrect(cv, (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), s * 0.06, "#0B1426")
        cv.line(_zigzag((cx, cy - s * 0.46), (cx, cy - wh / 2), 3, s * 0.06), "#FFFFFF", ow * 0.7)
        cv.line(_zigzag((cx, cy + wh / 2), (cx, cy + s * 0.46), 3, s * 0.06), "#FFFFFF", ow * 0.7)
        _rrect(cv, (cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2), s * 0.04, "accent", "ink", ow * 0.6)


def phone_bbox(el):
    w = el.get("w", 200)
    h = el.get("h", w * 2)
    return el["x"] - w / 2, el["y"] - h / 2, el["x"] + w / 2, el["y"] + h / 2


def draw_hand(cv: Canvas, el: dict, p: float, t: float):
    """Flat cartoon hand, palm up, holding something from below: x, y = top of the palm (where the held thing
    rests), w (220 = palm width), arm (length of the forearm/sleeve going down, 1.4 x w), skin, sleeve (shirt colour,
    e.g. the episode's "you" colour), cuff (lighter band). Draw it BEFORE the phone, then `thumb: true` copy AFTER the
    phone to put the thumb in front. Pops in."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    w = el.get("w", 220) * (0.85 + 0.15 * k)
    x, y = el["x"], el["y"]
    ow = max(3, w * 0.025)
    skin = ccol(el.get("skin"), "skin")
    if el.get("thumb"):
        _poly(cv, ellipse_pts(x - w * 0.46, y + w * 0.02, w * 0.11, w * 0.2, 30, rot=-18), skin, "ink", ow)
        return
    arm = el.get("arm", w * 1.4)
    sl = ccol(el.get("sleeve"), "#27AE60")
    # sleeve (forearm) going down
    _rrect(cv, (x - w * 0.3, y + w * 0.3, x + w * 0.3, y + w * 0.3 + arm), w * 0.12, sl, "ink", ow)
    _rrect(cv, (x - w * 0.33, y + w * 0.3, x + w * 0.33, y + w * 0.44), w * 0.06,
           blend(sl if sl.startswith("#") else "#27AE60", "#FFFFFF", 0.65), "ink", ow)
    # palm: a cupped bowl shape with four finger bumps along the far edge
    bowl = ellipse_pts(x, y, w / 2, w * 0.34, 30, 0, 180)  # lower half-ellipse
    for i in range(4):  # fingertips peeking above the palm edge
        fx = x + w * (0.33 - i * 0.2)
        _oval(cv, fx, y - w * 0.02, w * 0.1, w * 0.09, skin, "ink", ow)
    _poly(cv, [(x - w / 2, y)] + bowl + [(x + w / 2, y)], skin, "ink", ow)
    cv.line([(x - w / 2 + ow, y), (x + w / 2 - ow, y)], skin, ow * 1.2)


def hand_bbox(el):
    w = el.get("w", 220)
    if el.get("thumb"):
        return el["x"] - w * 0.6, el["y"] - w * 0.22, el["x"] - w * 0.32, el["y"] + w * 0.24
    return el["x"] - w / 2 - w * 0.1, el["y"] - w * 0.2, el["x"] + w / 2, el["y"] + w * 0.3 + el.get("arm", w * 1.4)


def _zigzag(a, b, n=6, amp=12.0):
    """Spring: zig-zag from a to b with n teeth, amp px to each side."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay) or 1
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = -uy, ux
    pts = [a, (ax + ux * L * 0.1, ay + uy * L * 0.1)]
    m = 2 * n
    for i in range(1, m):
        f = 0.1 + 0.8 * i / m
        s = amp if i % 2 else -amp
        pts.append((ax + ux * L * f + nx * s, ay + uy * L * f + ny * s))
    pts += [(ax + ux * L * 0.9, ay + uy * L * 0.9), b]
    return pts


def accel_geom(el):
    w = el.get("w", 760)
    h = el.get("h", w * 0.8)
    return el["x"], el["y"], w, h


def draw_accel(cv: Canvas, el: dict, p: float, t: float):
    """Accelerometer chip cutaway (MEMS): grey frame, an orange proof-mass "weight" with two eyes, hung on four
    zig-zag springs (two above, two below), optional comb fingers left and right. x, y = centre, w (760), h (0.8 w),
    frame (#8A94A6), fill (frame inside, none), spring (#FFFFFF), eyes (true), combs (false) + combs_at (time: fixed
    fingers slide in from the frame), glow (true: narrowed comb gaps light up white in proportion to the sag).
    Animated offsets of the weight (time formats like `rotate`): sag (+ = down, px) and slide (+ = right, px):
    a number or {"from", "to", "at", "dur", "ease"} (a list = several steps)."""
    k = ease(p)
    if k <= 0.01:
        return
    x, y, w, h = accel_geom(el)
    sag, slide = el.get("_sag", el.get("sag", 0) if isinstance(el.get("sag", 0), (int, float)) else 0), \
        el.get("_slide", el.get("slide", 0) if isinstance(el.get("slide", 0), (int, float)) else 0)
    ow = max(3, w * 0.008)
    fr = el.get("frame", "#8A94A6")
    if fr or el.get("fill"):  # frame: false = no outline
        _rrect(cv, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), w * 0.04, el.get("fill"), fr or "ink",
               ow * 1.6 if fr else 0)
    pk = pop_scale(p)  # the weight pops in, the springs follow
    ww, wh = w * 0.34 * pk, h * 0.32 * pk
    if pk < 0.05:
        return
    mx, my = x + slide, y + sag
    sp = el.get("spring", "#FFFFFF")
    for sd in (-1, 1):  # springs: frame top -> weight top, weight bottom -> frame bottom
        ax = x + sd * ww * 0.3
        cv.line(_zigzag((ax, y - h / 2), (mx + sd * ww * 0.3, my - wh / 2), 6, w * 0.022), sp, ow)
        cv.line(_zigzag((mx + sd * ww * 0.3, my + wh / 2), (ax, y + h / 2), 6, w * 0.022), sp, ow)
    # comb fingers (fixed ones from the frame sides, moving ones from the weight), horizontal, interleaved
    combs_k = 0.0
    if el.get("combs"):
        t0 = el.get("_combs_t")
        combs_k = 1.0 if t0 is None else ease(max(0.0, min(1.0, (t - t0) / 0.6)))
    if combs_k > 0:
        n, pitch = 4, wh / 4
        fl = (w / 2 - ww / 2) * 0.8  # finger length (fixed and moving fingers overlap)
        fw = max(4, pitch * 0.16)
        glow = el.get("glow", True)
        for sd in (-1, 1):
            edge = mx + sd * ww / 2
            wall = x + sd * w / 2
            x_in = wall - sd * (fl + ow) * combs_k
            for i in range(n):
                fy = my - wh / 2 + pitch * (i + 0.5)       # moving finger (on the weight)
                gy = y - wh / 2 + pitch * (i + 1.0)        # fixed finger (rest gap = pitch / 2)
                if glow and abs(sag) > 0.5:  # the gap that narrows lights up (sag > 0: the one below each finger)
                    a = min(1.0, abs(sag) / (pitch * 0.25)) * combs_k
                    cyg = (fy + gy) / 2 if sag > 0 else (fy + gy - pitch) / 2  # sag < 0: the gap above
                    xa, xb = sorted((x_in, edge + sd * fl))
                    _glow_rect(cv, (xa, cyg - pitch * 0.3, xb, cyg + pitch * 0.3), "#FFFFFF", 0.45 * a)
                    _glow_rect(cv, (xa, cyg - pitch * 0.14, xb, cyg + pitch * 0.14), "#FFFFFF", 0.8 * a)
                cv.line([(edge, fy), (edge + sd * fl, fy)], "accent", fw)
                cv.line([(wall - sd * ow, gy), (x_in, gy)], "#E8ECF3", fw)
    _rrect(cv, (mx - ww / 2, my - wh / 2, mx + ww / 2, my + wh / 2), w * 0.02, "accent", "ink", ow)
    if el.get("eyes", True):
        for dx in (-ww * 0.17, ww * 0.17):
            _oval(cv, mx + dx, my - wh * 0.08, ww * 0.075, ww * 0.075, "#FFFFFF", "ink", ow * 0.6)
            _oval(cv, mx + dx + ww * 0.012, my - wh * 0.06, ww * 0.035, ww * 0.035, "ink")


def _glow_rect(cv, box, col, alpha):
    if alpha <= 0:
        return
    b = [round(cv.s(v)) for v in box]
    bw, bh = b[2] - b[0], b[3] - b[1]
    if bw < 1 or bh < 1:
        return
    if cv.img.mode == "RGBA":
        h = color(col)
        cv.d.rectangle(b, fill=tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (int(255 * alpha),))
        return
    m = Image.new("L", (bw, bh), int(255 * min(1.0, alpha)))
    cv.img.paste(Image.new(cv.img.mode, (bw, bh), color(col)), (b[0], b[1]), m)


def accel_bbox(el):
    x, y, w, h = accel_geom(el)
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2



# ---------- frost, heat dots, trees, thermometers (added for Ep 8, "frost isn't the air freezing")
def draw_heat(cv: Canvas, el: dict, p: float, t: float):
    """Orange heat-glow dot (the thing we follow): x, y, r (24), color (accent), opacity (1; e.g. 0.5 = faint
    returning heat), halo (true: soft glow rings), pulse (true). Pops in; use `move` to send it along a path."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    a = float(el.get("opacity", 1.0))
    pulse = 1 + 0.1 * math.sin(t * 7) if el.get("pulse", True) else 1
    r = el.get("r", 24) * k * pulse
    x, y = el["x"], el["y"]
    col = el.get("color", "accent")
    if el.get("halo", True):
        _poly(cv, ellipse_pts(x, y, r * 2.3, r * 2.3, 40), col, None, 0, 0.18 * a)
        _poly(cv, ellipse_pts(x, y, r * 1.6, r * 1.6, 40), col, None, 0, 0.32 * a)
    if a >= 0.99:
        _oval(cv, x, y, r, r, col, "ink", max(2, r * 0.12))
        _oval(cv, x - r * 0.3, y - r * 0.3, r * 0.28, r * 0.28, "#FFD2A8")
    else:
        _poly(cv, ellipse_pts(x, y, r, r, 40), col, None, 0, a)


def heat_bbox(el):
    r = el.get("r", 24) * 1.1
    return el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r


def _frost_ferns(key):
    """Fern crystal segments [(x0, y0, x1, y1, order 0-1, width scale)] for a frost region (cached per element)."""
    import random
    pts, n, seed, scale = key
    rnd = random.Random(seed)
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    size = max(max(xs) - min(xs), max(ys) - min(ys)) * scale
    per = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in per]
    tot = sum(lens)
    segs = []

    def fern(x, y, ang, L, depth, t0):
        steps = 6
        for i in range(steps):
            nx_, ny_ = x + math.cos(ang) * L / steps, y + math.sin(ang) * L / steps
            o = t0 + (1 - t0) * i / steps * (0.6 if depth else 1.0)
            segs.append((x, y, nx_, ny_, min(1.0, o), 1.0 if depth == 0 else 0.6))
            if depth < 2 and i in (1, 2, 3, 4):
                for sd in (-1, 1):
                    fern(nx_, ny_, ang + sd * math.radians(55 + rnd.uniform(-10, 10)),
                         L * (0.42 - 0.06 * i) * (1 if depth == 0 else 0.6), depth + 1, o)
            x, y = nx_, ny_
            ang += rnd.uniform(-0.12, 0.12)

    for j in range(n):
        d = rnd.random() * tot
        for (a, b), ln in zip(per, lens):
            if d <= ln:
                f = d / ln if ln else 0
                sx, sy = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                break
            d -= ln
        ang = math.atan2(cy - sy, cx - sx) + rnd.uniform(-0.6, 0.6)
        fern(sx, sy, ang, size * rnd.uniform(0.25, 0.5), 0, rnd.uniform(0, 0.35))
    return segs


_FERN_CACHE: dict = {}


def draw_frost(cv: Canvas, el: dict, p: float, t: float):
    """White frost crystal ferns growing inside a region (a windshield): points [[x,y],...] (the glass polygon),
    n (ferns, 12), seed, color (white), width (3.5), haze (0-1: frosted-white fill under the ferns, 0.55),
    scale (fern length vs region size, 1). The ferns grow in over `dur` (e.g. 1.5)."""
    k = ease(p)
    if k <= 0.01:
        return
    pts = [tuple(q) for q in el["points"]]
    key = (tuple(pts), int(el.get("n", 12)), el.get("seed", 5), float(el.get("scale", 1.0)))
    if key not in _FERN_CACHE:
        _FERN_CACHE[key] = _frost_ferns(key)
    segs = _FERN_CACHE[key]
    P = [(cv.s(a), cv.s(b)) for a, b in pts]
    x0, y0 = max(0, int(min(q[0] for q in P)) - 2), max(0, int(min(q[1] for q in P)) - 2)
    x1, y1 = min(cv.img.width, int(max(q[0] for q in P)) + 3), min(cv.img.height, int(max(q[1] for q in P)) + 3)
    if x1 <= x0 or y1 <= y0:
        return
    lay = Image.new("L", (x1 - x0, y1 - y0), 0)
    d = ImageDraw.Draw(lay)
    hz = float(el.get("haze", 0.55)) * k
    if hz > 0:
        d.polygon([(a - x0, b - y0) for a, b in P], fill=int(255 * min(1.0, hz)))
    w = el.get("width", 3.5)
    for sx, sy, ex, ey, o, ws in segs:
        if o > k:
            continue
        d.line([(cv.s(sx) - x0, cv.s(sy) - y0), (cv.s(ex) - x0, cv.s(ey) - y0)], fill=255,
               width=max(1, int(cv.s(w * ws))))
    mask = Image.new("L", lay.size, 0)
    ImageDraw.Draw(mask).polygon([(a - x0, b - y0) for a, b in P], fill=255)
    lay = ImageChops.multiply(lay, mask)
    cv.img.paste(Image.new(cv.img.mode, lay.size, color(ccol(el.get("color"), "white"))), (x0, y0), lay)


def tree_geom(el):
    h = el.get("h", 700)
    return el["x"], el["y"], h, el.get("w", h * 0.62), el.get("trunk", 0.25)


def draw_tree(cv: Canvas, el: dict, p: float, t: float):
    """Flat cartoon evergreen tree (green tiers, brown trunk, ink outline): x, y = ground at the trunk, h (700),
    w (crown width, 0.62 h), trunk (share of h below the crown, 0.25), tiers (3), fill (#2E9E5B), shade (#1F7A45),
    trunk_color (#8B5A2B), snow (false: white caps), crown "round" (leafy puffy canopy instead of a fir; light =
    highlight colour). Pops in (grows up from the ground)."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    x, y, h, w, tr = tree_geom(el)
    h, w = h * k, w * k
    ow = max(3, h * 0.008)
    fill, shade = el.get("fill", "#2E9E5B"), el.get("shade", "#1F7A45")
    if el.get("crown") == "round":  # leafy evergreen: a puffy round canopy on a trunk with two branches
        ch = h * (1 - tr)
        cy = y - h * tr - ch * 0.42
        tw = w * 0.12
        brown = el.get("trunk_color", "#8B5A2B")
        _poly(cv, [(x - tw / 2, y), (x - tw * 0.4, cy), (x + tw * 0.4, cy), (x + tw / 2, y)], brown, "ink", ow)
        for sd in (-1, 1):
            _limb(cv, [(x, y - h * tr * 0.9), (x + sd * w * 0.18, cy + ch * 0.05)], brown, tw * 0.45, ow)
        puffs = [(-0.30, 0.20, 0.25), (0.30, 0.20, 0.25), (0.0, 0.26, 0.27), (-0.22, -0.12, 0.26),
                 (0.22, -0.12, 0.26), (0.0, -0.30, 0.25), (0.0, 0.0, 0.3), (-0.38, 0.02, 0.18), (0.38, 0.02, 0.18)]
        P = [(x + dx * w, cy + dy * ch, r * w) for dx, dy, r in puffs]
        for px, py, r in P:
            _oval(cv, px, py, r + ow, r + ow, "ink")
        for px, py, r in P:
            _oval(cv, px, py, r, r, fill)
        for px, py, r in P:  # flat shading on the lower right of each puff
            if px >= x - w * 0.05:
                _poly(cv, ellipse_pts(px + r * 0.18, py + r * 0.22, r * 0.72, r * 0.62, 24, -20, 160), shade, None, 0)
        for px, py, r in P[3:6]:  # leaf highlights
            _oval(cv, px - r * 0.35, py - r * 0.35, r * 0.16, r * 0.11, el.get("light", "#5CC07F"))
        return
    tw = w * 0.16
    _poly(cv, [(x - tw / 2, y), (x - tw / 2, y - h * (tr + 0.1)), (x + tw / 2, y - h * (tr + 0.1)), (x + tw / 2, y)],
          el.get("trunk_color", "#8B5A2B"), "ink", ow)
    n = int(el.get("tiers", 3))
    crown = h * (1 - tr)
    for i in range(n):  # bottom tier first
        base = y - h * tr - crown * i * 0.27
        top = base - crown * (0.5 if i < n - 1 else 0.46) - crown * 0.04 * i
        hw = w / 2 * (1 - 0.22 * i)
        tri = [(x - hw, base), (x, top), (x + hw, base)]
        _poly(cv, tri, fill, None, 0)
        _poly(cv, [(x, top), (x + hw, base), (x + hw * 0.15, base)], shade, None, 0)
        # scalloped bottom edge
        m = 4 + (n - i)
        for j in range(m):
            bx = x - hw + (j + 0.5) * 2 * hw / m
            _poly(cv, ellipse_pts(bx, base, hw / m * 1.02, hw / m * 0.55, 16, 0, 180), fill if bx < x + hw * 0.15 else shade,
                  None, 0)
        cv.line(tri, "ink", ow)
        if el.get("snow"):
            _poly(cv, [(x - hw * 0.25, top + (base - top) * 0.25), (x, top), (x + hw * 0.25, top + (base - top) * 0.25)],
                  "#FFFFFF", "ink", ow * 0.6)


def tree_bbox(el):
    x, y, h, w, tr = tree_geom(el)
    if el.get("crown") == "round":
        return x - w * 0.6, y - h * 1.0, x + w * 0.6, y
    return x - w / 2, y - h * 1.02, x + w / 2, y


def thermo_geom(el):
    h = el.get("h", 300)
    return el["x"], el["y"], h, el.get("w", h * 0.16), el.get("post", 0)


def draw_thermometer(cv: Canvas, el: dict, p: float, t: float):
    """Cartoon thermometer: x, y = centre of the bulb, h (300, bulb to tube top), w (tube width 0.16 h), level
    (0-1 red column, 0.45), fill (#E53935), ticks (6), post (px: wooden post below the bulb down to the ground,
    weather-station look), post_color (#8D6E63), roof (true with a post: little white hood on top). Pops in."""
    k = pop_scale(p)
    if k <= 0.01:
        return
    x, y, h, w, post = thermo_geom(el)
    ow = max(3, h * 0.018)
    red = el.get("fill", "#E53935")
    if post:
        pw = w * 0.9
        _rrect(cv, (x - pw / 2, y, x + pw / 2, y + post), pw * 0.15, el.get("post_color", "#8D6E63"), "ink", ow)
        _rrect(cv, (x - w * 1.5, y + w * 0.3, x + w * 1.5, y + w * 0.9), w * 0.15, el.get("post_color", "#8D6E63"),
               "ink", ow)  # mount plate
    hk = h * k
    br = w * 0.95
    top = y - hk
    _rrect(cv, (x - w / 2, top, x + w / 2, y), w / 2, "#FFFFFF", "ink", ow)
    lv = float(el.get("level", 0.45))
    col_top = y - (hk - w * 0.5) * lv
    cv.d.rectangle([cv.s(x - w * 0.2), cv.s(col_top), cv.s(x + w * 0.2), cv.s(y)], fill=color(red))
    _oval(cv, x, y + br * 0.4, br, br, red, "ink", ow)
    _oval(cv, x - br * 0.35, y + br * 0.05, br * 0.22, br * 0.22, "#FF8A80")
    for i in range(1, int(el.get("ticks", 6)) + 1):
        ty = y - br * 0.4 - (hk - w - br * 0.4) * i / (int(el.get("ticks", 6)) + 1)
        cv.line([(x + w / 2 - ow * 0.5, ty), (x + w / 2 + w * (0.45 if i % 2 else 0.3), ty)], "ink", ow * 0.7)
    if post and el.get("roof", True):
        _poly(cv, [(x - w * 1.3, top + w * 0.25), (x, top - w * 0.7), (x + w * 1.3, top + w * 0.25)], "#FFFFFF", "ink", ow)


def thermometer_bbox(el):
    x, y, h, w, post = thermo_geom(el)
    return x - w * 1.5, y - h - (w * 1.1 if post else 0), x + w * 1.5, y + max(post, w * 1.4)

# ---------- (Ep 9) clock with the daylight bar: the orange arc from sunrise to sunset on a 12-hour dial
def _clock_pt(x, y, rad, hrs):
    a = math.radians((hrs % 12) * 30)
    return x + rad * math.sin(a), y - rad * math.cos(a)


def _clock_arc(x, y, r0, r1, h0, h1, n=None):
    """Ring sector between radii r0 < r1 from clock time h0 clockwise to h1 (hours, 24 h ok)."""
    span = (h1 - h0) % 12 or 12
    n = n or max(8, int(span * 12))
    outer = [_clock_pt(x, y, r1, h0 + span * i / n) for i in range(n + 1)]
    inner = [_clock_pt(x, y, r0, h0 + span * i / n) for i in range(n, -1, -1)]
    return outer + inner


def clock_state(el, p):
    """(rise, set, date label) now. `days` [{date, rise, set}, ...] sweeps through over `dur` (p); else rise/set/date."""
    days = el.get("days")
    if not days:
        return el.get("rise"), el.get("set"), el.get("date")
    if len(days) == 1:
        d = days[0]
        return d["rise"], d["set"], d.get("date")
    f = ease_by(el.get("ease", "inout"), p) * (len(days) - 1)
    i = min(int(f), len(days) - 2)
    u = f - i
    a, b = days[i], days[i + 1]
    return (a["rise"] + (b["rise"] - a["rise"]) * u, a["set"] + (b["set"] - a["set"]) * u,
            (a if u < 0.5 else b).get("date"))


def draw_clock(cv: Canvas, el: dict, p: float, t: float):
    """Round clock face (white, ink) with the orange daylight bar from `rise` to `set` (hours, e.g. 7.13 / 16.47).
    x, y (centre), r (200), face (#FFFFFF), bar (accent), numerals (true: 12 3 6 9), hands (time in hours = hour +
    minute hands), date (text in the face), ghost [rise, set] (dashed outline of an earlier bar), noon (true = small
    sun on the middle of the bar: the Sun's highest point), noon_label (text that follows it outside the rim),
    `days` [{date, rise, set}, ...] = the bar + date tick through the days over `dur` (no pop-in then; show_date false
    hides the date), with `noon` + `ghost` a dashed tick marks where the Sun's highest point started,
    scale (number or keyframes like rotate: grows/shrinks around x, y). Pops in otherwise."""
    sweeping = len(el.get("days") or []) > 1
    k = 1.0 if sweeping else pop_scale(p)
    if k <= 0.01:
        return
    sc = el.get("_scale", el.get("scale", 1.0) if isinstance(el.get("scale", 1.0), (int, float)) else 1.0) * k
    x, y, r = el["x"], el["y"], el.get("r", 200) * sc
    lw = max(2.0, r * 0.035)
    rise, sset, date = clock_state(el, p if sweeping else 1.0)
    _oval(cv, x, y, r, r, el.get("face", "#FFFFFF"), "ink", lw)
    r0, r1 = r * 0.66, r * 0.88
    if rise is not None and sset is not None:
        _poly(cv, _clock_arc(x, y, r0, r1, rise, sset), el.get("bar", "accent"), "ink", lw * 0.8)
    if el.get("ghost"):
        g0, g1 = el["ghost"]
        pts = _clock_arc(x, y, r0, r1, g0, g1)
        draw_dashed(cv, pts + [pts[0]], [r * 0.05, r * 0.035], el.get("ghost_color", "ink"), max(2.0, lw * 0.55))
        if el.get("noon"):  # where the Sun's highest point was: dashed tick across the bar and past the rim
            gm = (g0 + g1) / 2
            draw_dashed(cv, [_clock_pt(x, y, r0 - r * 0.06, gm), _clock_pt(x, y, r * 1.06, gm)], [r * 0.04, r * 0.03],
                        el.get("ghost_color", "ink"), max(2.0, lw * 0.6))
    for i in range(12):  # hour ticks on the rim
        big = i % 3 == 0
        cv.line([_clock_pt(x, y, r * (0.9 if big else 0.93), i), _clock_pt(x, y, r * 0.98, i)], "ink",
                lw * (0.9 if big else 0.6))
    if el.get("numerals", True) and r >= 60:
        for n in (12, 3, 6, 9):
            nx, ny = _clock_pt(x, y, r * 0.5, n)
            styled_text(cv, str(n), nx, ny, max(10, int(r * 0.2)), "ink", 1.0, "sans")
    if el.get("noon") and rise is not None and sset is not None:
        mid = (rise + sset) / 2
        sx, sy = _clock_pt(x, y, (r0 + r1) / 2, mid)
        cv.line([_clock_pt(x, y, r0 - r * 0.04, mid), _clock_pt(x, y, r1 + r * 0.04, mid)], "ink", lw * 0.8)
        _oval(cv, sx, sy, r * 0.075, r * 0.075, "#FFC83D", "ink", lw * 0.6)
        if el.get("noon_label"):
            sz = el.get("noon_size", max(14, int(r * 0.11)))
            lx, ly = _clock_pt(x, y, r * 1.0 + sz * 0.95, mid)
            styled_text(cv, el["noon_label"], lx, ly, sz, "#FFFFFF", 1.0, "sans", "ink", max(2, round(sz * 0.12)))
    if date and el.get("show_date", True):
        styled_text(cv, date, x, y + r * 0.27, max(12, int(r * 0.17)), el.get("date_color", "ink"), 1.0, "sans")
    if el.get("hands") is not None:
        hrs = float(el["hands"])
        cv.line([(x, y), _clock_pt(x, y, r * 0.42, hrs)], "ink", lw * 1.2)
        cv.line([(x, y), _clock_pt(x, y, r * 0.62, (hrs % 1) * 12)], "ink", lw * 0.8)
    _oval(cv, x, y, r * 0.045, r * 0.045, "ink")


def clock_bbox(el):
    sc = el.get("scale", 1.0)
    if not isinstance(sc, (int, float)):  # keyframes: size where it starts (a clock that grows usually also moves)
        sc = float((sc if isinstance(sc, list) else [sc])[0].get("from", 1.0))
    r = el.get("r", 200) * sc
    top = r * 1.0 + (el.get("noon_size", max(14, int(r * 0.11))) * 1.6 if el.get("noon_label") else 0)
    return el["x"] - r, el["y"] - top, el["x"] + r, el["y"] + r


DRAW = {"stickman": draw_stickman, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image,
        "airfoil": draw_airfoil, "flow": draw_flow, "force_arrow": draw_force_arrow, "counter": draw_counter,
        "car": draw_car, "cartoon_person": draw_cartoon_person, "sun": draw_sun, "poly": draw_poly, "pin": draw_pin,
        "snow": draw_snow, "icon": draw_icon, "button": draw_button,
        "phone": draw_phone, "hand": draw_hand, "accel": draw_accel,
        "heat": draw_heat, "frost": draw_frost, "tree": draw_tree, "thermometer": draw_thermometer,
        "clock": draw_clock}
CONTINUOUS = {"spark", "flow", "snow"}  # always animating


def is_continuous(el) -> bool:
    if el["type"] in CONTINUOUS:
        return True
    if el["type"] == "car":
        return el.get("spin", True) is not False
    if el["type"] == "sun":
        return el.get("spin", 1) != 0
    if el["type"] == "cartoon_person":
        return bool(el.get("shiver")) or bool(el.get("scrub"))
    if el["type"] == "heat":
        return el.get("pulse", True) is not False
    if el["type"] == "icon":
        return bool(el.get("ring"))
    return el["type"] == "force_arrow" and el.get("pulse", True) is not False
