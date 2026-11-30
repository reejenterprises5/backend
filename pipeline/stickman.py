"""Drawing library for the channel's visual style.

Stickman drawings on off-white, black ink, one orange "spark" accent.
All coordinates are in 1920x1080 space; drawing happens at SS x supersampling
and is downscaled for smooth lines.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from common import STYLE, VIDEO

W, H = VIDEO["width"], VIDEO["height"]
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

    def finish(self) -> Image.Image:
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
    if el.get("from"):  # slide in from another spot (walk-ins); no pop-in scaling
        fx, fy = el["from"]
        x, y = fx + (x - fx) * k, fy + (y - fy) * k
    else:
        h *= 0.85 + 0.15 * k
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


def _write_on(cv: Canvas, txt, x, y, size, col, k):
    """draw text revealed left-to-right up to fraction k (hand-written feel)."""
    if k <= 0:
        return
    if k >= 1:
        cv.text(txt, x, y, size, col)
        return
    S = int(cv.s(size))
    l, tp, r, b = text_bbox(txt, cv.s(x), cv.s(y), S)
    pad = int(S * 0.2)
    l, tp, r, b = int(l) - pad, int(tp) - pad, int(r) + pad, int(b) + pad
    layer = Image.new("RGBA", (r - l, b - tp), (0, 0, 0, 0))
    ImageDraw.Draw(layer).multiline_text((cv.s(x) - l, cv.s(y) - tp), txt, font=font(S), fill=color(col), anchor="mm",
                                         align="center", spacing=int(S * 0.2))
    cut = max(1, int((r - l) * k))
    layer = layer.crop((0, 0, cut, b - tp))
    cv.img.paste(layer, (l, tp), layer)


def draw_text(cv: Canvas, el: dict, p: float, t: float):
    size = el.get("size", 64 if el["type"] == "text" else 44)
    if el.get("write"):
        _write_on(cv, el["text"], el["x"], el["y"], size, el.get("color", "ink"), min(1.0, p))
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
    if el.get("from"):  # move/resize from another rectangle (card flips, slides into a corner)
        f = el["from"]
        x0, y0, x1, y1 = (a + (b - a) * k for a, b in zip(f, (x0, y0, x1, y1)))
        cv.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], col, w)
        if el.get("label"):
            size = el.get("size", 48)
            size = el.get("from_size", size) + (size - el.get("from_size", size)) * k
            cv.text(el["label"], (x0 + x1) / 2, (y0 + y1) / 2, max(1, int(size)), col)
        return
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
    if len(pts) > 1:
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


def _poly_len(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def _poly_at(pts, d):
    """point at distance d along the polyline, plus the sub-polyline up to it."""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        seg = math.dist(a, b)
        if d <= seg and seg > 0:
            f = d / seg
            q = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            out.append(q)
            return q, out
        d -= seg
        out.append(tuple(b))
    return tuple(pts[-1]), out


def _dashed(cv, pts, upto, on, off, col, w):
    d = 0.0
    while d < upto:
        e = min(d + on, upto)
        _, a = _poly_at(pts, d)
        q, b = _poly_at(pts, e)
        seg = [a[-1]] + b[len(a) - 1:-1] + [q]
        cv.line(seg, col, w)
        d += on + off


def draw_path(cv: Canvas, el: dict, p: float, t: float):
    pts = el["points"]
    if el.get("dash"):
        on, off = el["dash"]
        _dashed(cv, pts, _poly_len(pts) * ease(p), on, off, el.get("color", "ink"), el.get("width", 8))
        return
    n = max(2, int(round(1 + (len(pts) - 1) * ease(p))))
    cv.line(pts[:n], el.get("color", "ink"), el.get("width", 8))


def draw_image(cv: Canvas, el: dict, p: float, t: float):
    im = Image.open(el["path"]).convert("RGBA")
    w = int(cv.s(el.get("w", im.width)))
    im = im.resize((w, int(im.height * w / im.width)))
    a = im.getchannel("A").point(lambda v: int(v * ease(p)))
    im.putalpha(a)
    cv.img.paste(im, (int(cv.s(el["x"]) - im.width / 2), int(cv.s(el["y"]) - im.height / 2)), im)


DROP_ARMS = {  # (upper, lower) angles like POSES, left arm then right arm
    "none": None, "down": ((-40, -20), (40, 20)), "wave": ((-40, -20), (130, 170)), "up": ((-140, -165), (140, 165)),
    "relax": ((-140, -60), (140, 60)), "thumb": ((-40, -20), (120, 180)), "hold": ((-70, -110), (70, 110)),
}


def draw_drop(cv: Canvas, el: dict, p: float, t: float):
    """Drip: a little water-drop character. x, y = centre of the round body, r = body radius.
    Optional: path [[x,y],...] -> travels along it during `dur` (ends at the last point; x, y ignored),
    trail (bool) -> dashed orange trail behind it, arms (see DROP_ARMS), legs (bool),
    mood smile/surprised/worried/sweat/none, squash 0..1 (flattened by pressure), color (accent)."""
    r = el.get("r", 30)
    col = el.get("color", "accent")
    k = ease(p)
    if el.get("path"):
        pts = el["path"]
        L = _poly_len(pts)
        kk = p * p * (3 - 2 * p) if p < 1 else 1.0  # ease in-out for travel
        (x, y), done = _poly_at(pts, L * kk)
        if el.get("trail") and len(done) > 1:
            _dashed(cv, done + [(x, y)], _poly_len(done + [(x, y)]), 22, 16, "accent", max(4, r * 0.18))
    else:
        x, y = el["x"], el["y"]
        r *= 0.6 + 0.4 * k
    sq = el.get("squash", 0)
    sx, sy = 1 + 0.35 * sq, 1 - 0.45 * sq
    y_base = y + r  # keep the bottom on the same line when squashed
    cy = y_base - r * sy
    d = 1.9 * r
    phi = math.acos(r / d)
    pts = [(0, -d)]
    for i in range(41):
        a = -math.pi / 2 + phi + (2 * math.pi - 2 * phi) * i / 40
        pts.append((math.cos(a) * r, math.sin(a) * r))
    pts.append((0, -d))
    poly = [(cv.s(x + px * sx), cv.s(cy + py * sy)) for px, py in pts]
    cv.d.polygon(poly, fill=color(col))
    lw = max(3, r * 0.16)
    arms = DROP_ARMS.get(el.get("arms", "none"))
    if arms:
        for side, (up, low) in zip((-1, 1), arms):
            sh = (x + side * r * 0.85 * sx, cy + r * 0.05 * sy)
            if el.get("arms") == "wave" and side == 1:
                low = low + 25 * math.sin(t * 8)
            el_ = _pt(sh, up, r * 0.6)
            cv.line([sh, el_, _pt(el_, low, r * 0.55)], col, lw)
            if el.get("arms") == "thumb" and side == 1:
                hx, hy = _pt(el_, low, r * 0.55)
                cv.line([(hx, hy), (hx, hy - r * 0.35)], col, lw)
    if el.get("legs", True):
        for side in (-1, 1):
            hp = (x + side * r * 0.35 * sx, cy + r * 0.9 * sy)
            cv.line([hp, (hp[0] + side * r * 0.15, y_base + r * 0.55)], col, lw)
    mood = el.get("mood", "smile")
    if mood != "none" and r * sy >= 12:
        ex, ey = r * 0.33 * sx, cy - r * 0.1 * sy
        er = max(2.0, r * 0.1)
        for dx in (-ex, ex):
            cv.circle(x + dx, ey, er, "ink", 1, fill="ink")
        my = cy + r * 0.35 * sy
        mw = r * 0.32 * sx
        if mood in ("smile", "sweat"):
            cv.d.arc([cv.s(x - mw), cv.s(my - mw * 0.7), cv.s(x + mw), cv.s(my + mw * 0.4)], 20, 160, fill=color("ink"),
                     width=int(cv.s(max(2, r * 0.07))))
        elif mood == "surprised":
            cv.circle(x, my, mw * 0.4, "ink", max(2, r * 0.07))
        elif mood == "worried":
            cv.d.arc([cv.s(x - mw), cv.s(my), cv.s(x + mw), cv.s(my + mw)], 200, 340, fill=color("ink"),
                     width=int(cv.s(max(2, r * 0.07))))
        if mood == "sweat":
            for dx in (-1, 1):
                bx = x + dx * (r * sx + r * 0.35)
                by = cy - r * 0.5 * sy + r * 0.12 * math.sin(t * 6 + dx)
                cv.circle(bx, by, r * 0.12, "muted", 2, fill="muted")


DRAW = {"drop": draw_drop, "stickman": draw_stickman, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image}
CONTINUOUS = {"spark"}  # always animating
