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
    # Episode 2 (batteries): additive poses
    "offer":       dict(lu=-28, ll=-10, ru=55,  rl=100, lleg=-12, rleg=12),   # right hand out, palm up
    "push":        dict(lu=75,  ll=90,  ru=85,  rl=95,  lleg=-20, rleg=20),   # both arms straight to the right
    "stop":        dict(lu=-28, ll=-10, ru=95,  rl=170, lleg=-12, rleg=12),   # right forearm up, "stop" hand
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

    def arc(self, cx, cy, rx, ry, a0, a1, col="ink", width=8):
        self.d.arc([self.s(cx - rx), self.s(cy - ry), self.s(cx + rx), self.s(cy + ry)], a0, a1,
                   fill=color(col), width=int(self.s(width)))

    def polygon(self, pts, fill="ink", outline=None, width=0):
        pts = [(self.s(x), self.s(y)) for x, y in pts]
        self.d.polygon(pts, fill=color(fill) if fill else None,
                       outline=color(outline) if outline else None, width=int(self.s(width)))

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
    scale = 0.85 + 0.15 * k
    h *= scale
    col = el.get("color", "ink")
    w = max(6, h * 0.035)
    if el.get("angle"):  # rotate the whole figure around its feet (90 = lying, head to the right)
        cv = _Rotated(cv, x, y, el["angle"])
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
            cv.arc(x, my - ex * 0.15, ex, ex * 0.65, 20, 160, col, w * 0.6)
        elif mood == "surprised":
            cv.circle(x, my, ex * 0.4, col, w * 0.6)
        elif mood == "worried":  # Episode 2: downturned mouth (uncomfortable / sad)
            cv.arc(x, my + ex * 0.35, ex * 0.8, ex * 0.5, 200, 340, col, w * 0.6)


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
    if el.get("fill") and k > 0:
        cv.polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=blend(color(el["fill"]), color("bg"), min(1, k * 1.5)))
    if el.get("dash"):
        _dashed(cv, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], k, col, w, el["dash"])
        if el.get("label"):
            cv.text(el["label"], (x0 + x1) / 2, (y0 + y1) / 2, el.get("size", 48), col, alpha=ease(p * 1.5 - 0.5))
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


def draw_path(cv: Canvas, el: dict, p: float, t: float):
    pts = [tuple(q) for q in el["points"]]
    if el.get("fill"):
        cv.polygon(pts, fill=blend(color(el["fill"]), color("bg"), min(1, ease(p) * 1.5)))
    if el.get("dash"):
        _dashed(cv, pts, ease(p), el.get("color", "ink"), el.get("width", 8), el["dash"])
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


# ---------- additions for Episode 3 (elevators); all keep the ink + one-accent style
class _Rotated:
    """Canvas proxy that rotates every point around (ox, oy) by `deg` (clockwise on screen)."""

    def __init__(self, cv, ox, oy, deg):
        self.cv, self.ox, self.oy = cv, ox, oy
        a = math.radians(deg)
        self.c, self.sn = math.cos(a), math.sin(a)
        self.ss, self.d = cv.ss, cv.d

    def _r(self, x, y):
        dx, dy = x - self.ox, y - self.oy
        return self.ox + dx * self.c - dy * self.sn, self.oy + dx * self.sn + dy * self.c

    def s(self, v):
        return self.cv.s(v)

    def line(self, pts, col="ink", width=8):
        self.cv.line([self._r(*q) for q in pts], col, width)

    def circle(self, x, y, r, col="ink", width=8, fill=None):
        self.cv.circle(*self._r(x, y), r, col, width, fill)

    def arc(self, cx, cy, rx, ry, a0, a1, col="ink", width=8):
        x, y = self._r(cx, cy)
        d = math.degrees(math.atan2(self.sn, self.c))
        self.cv.arc(x, y, rx, ry, a0 + d, a1 + d, col, width)


def _dashed(cv, pts, k, col, w, dash):
    """Dashed polyline, drawn progressively up to fraction k of its length."""
    dash = 24.0 if dash is True else float(dash)
    segs = list(zip(pts, pts[1:]))
    total = sum(math.dist(a, b) for a, b in segs) * k
    run = 0.0
    for a, b in segs:
        L = math.dist(a, b)
        pos = 0.0
        while pos < L - 1e-6 and run < total - 1e-6:
            idx = int((run + 1e-6) // dash)
            step = min((idx + 1) * dash - run, L - pos, total - run)
            if idx % 2 == 0 and L > 0:
                f0, f1 = pos / L, (pos + step) / L
                cv.line([(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0),
                         (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)], col, w)
            pos += step
            run += step


def draw_cross(cv: Canvas, el: dict, p: float, t: float):
    """Big hand-drawn X (crossing something out). x, y, r, color (accent), width."""
    x, y, r = el["x"], el["y"], el.get("r", 80)
    col, w = el.get("color", "accent"), el.get("width", 14)
    k1, k2 = ease(min(1, p * 2)), ease(max(0, p * 2 - 1))
    cv.line([(x - r, y - r), (x - r + 2 * r * k1, y - r + 2 * r * k1)], col, w)
    if k2 > 0:
        cv.line([(x + r, y - r), (x + r - 2 * r * k2, y - r + 2 * r * k2)], col, w)


def draw_scissors(cv: Canvas, el: dict, p: float, t: float):
    """The saboteur: black-ink scissors held by a fist on a sleeve.
    x, y = pivot; size = blade length; angle = direction the blades point (0 = right, 90 = down);
    open = half-opening in degrees; snip = animate snipping; arm = sleeve length in blade lengths (0 = no hand)."""
    x, y, L = el["x"], el["y"], el.get("size", 160)
    ang = math.radians(el.get("angle", 0))
    col = el.get("color", "ink")
    half = el.get("open", 14)
    if el.get("snip"):
        half = 2 + (half + 6) * abs(math.sin(t * el.get("snip_speed", 4)))
    L *= 0.6 + 0.4 * ease(p)
    w = max(4, L * 0.045)
    dx0, dy0 = math.cos(ang), math.sin(ang)
    for sgn in (1, -1):
        a = ang + sgn * math.radians(half)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy * sgn, dx * sgn
        bw = L * 0.16
        cv.polygon([(x + px * bw * 0.55 - dx * bw * 0.3, y + py * bw * 0.55 - dy * bw * 0.3),
                    (x + dx * L * 0.55 + px * bw * 0.35, y + dy * L * 0.55 + py * bw * 0.35),
                    (x + dx * L, y + dy * L),
                    (x - px * bw * 0.1, y - py * bw * 0.1)], fill=col)
        hc = (x - dx * L * 0.5, y - dy * L * 0.5)
        hr = L * 0.15
        cv.line([(x, y), (hc[0] + dx * hr, hc[1] + dy * hr)], col, w * 1.5)
        cv.circle(hc[0], hc[1], hr, col, w)
    cv.circle(x, y, max(3, L * 0.035), col, 2, fill="bg")
    arm = el.get("arm", 1.6)
    if arm:
        px, py = -dy0, dx0
        fx, fy = x - dx0 * L * 0.55, y - dy0 * L * 0.55        # fist centre (over the handles)
        fr = L * 0.21
        sw = L * 0.15                                           # sleeve half-width
        cx, cy = fx - dx0 * fr * 0.9, fy - dy0 * fr * 0.9       # cuff
        ex, ey = cx - dx0 * L * arm, cy - dy0 * L * arm
        cv.polygon([(cx + px * sw, cy + py * sw), (ex + px * sw, ey + py * sw),
                    (ex - px * sw, ey - py * sw), (cx - px * sw, cy - py * sw)], fill="bg")
        cv.line([(cx + px * sw, cy + py * sw), (ex + px * sw, ey + py * sw)], col, w)
        cv.line([(cx - px * sw, cy - py * sw), (ex - px * sw, ey - py * sw)], col, w)
        cv.line([(cx + px * sw * 1.1, cy + py * sw * 1.1), (cx - px * sw * 1.1, cy - py * sw * 1.1)], col, w * 1.3)
        cv.circle(fx, fy, fr, col, w, fill="bg")
        for i in (-1, 0, 1):  # knuckles
            kx, ky = fx + dx0 * fr * 0.55 + px * fr * 0.5 * i, fy + dy0 * fr * 0.55 + py * fr * 0.5 * i
            cv.arc(kx, ky, fr * 0.28, fr * 0.28, math.degrees(ang) - 90, math.degrees(ang) + 90, col, w * 0.7)
        tx, ty = fx + px * fr * 0.95, fy + py * fr * 0.95       # thumb
        cv.line([(tx, ty), (tx + dx0 * fr * 0.7, ty + dy0 * fr * 0.7)], col, w * 1.2)


def draw_wheel(cv: Canvas, el: dict, p: float, t: float):
    """Grooved wheel / pulley. x, y, r, spin (turns per second, + = clockwise), spokes, groove, color."""
    x, y, r = el["x"], el["y"], el["r"]
    k = ease(p)
    col, w = el.get("color", "ink"), el.get("width", 8)
    cv.d.arc([cv.s(x - r), cv.s(y - r), cv.s(x + r), cv.s(y + r)], -90, -90 + 360 * k, fill=color(col),
             width=int(cv.s(w)))
    if k < 0.6:
        return
    if el.get("groove", True):
        cv.circle(x, y, r * 0.8, col, max(3, w * 0.5))
    rot = math.radians(el.get("spin", 0) * 360 * t)
    n = el.get("spokes", 3)
    for i in range(n):
        a = rot + i * 2 * math.pi / n
        cv.line([(x, y), (x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78)], col, max(3, w * 0.6))
    cv.circle(x, y, max(4, r * 0.12), col, 2, fill=col)


def draw_gauge(cv: Canvas, el: dict, p: float, t: float):
    """Speedometer. x, y, r; needle moves from `start` to `value` (0..1) over the draw-in;
    optional orange `mark` (0..1) = trip point."""
    x, y, r = el["x"], el["y"], el.get("r", 70)
    col, w = el.get("color", "ink"), el.get("width", 6)
    cv.arc(x, y, r, r, 180, 360, col, w)
    cv.line([(x - r, y), (x + r, y)], col, w)
    for i in range(5):
        a = math.pi + math.pi * i / 4
        cv.line([(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8), (x + math.cos(a) * r, y + math.sin(a) * r)], col, w * 0.6)
    if el.get("mark") is not None:
        a = math.pi + math.pi * el["mark"]
        cv.line([(x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7),
                 (x + math.cos(a) * r * 1.08, y + math.sin(a) * r * 1.08)], "accent", w * 1.5)
    v0, v1 = el.get("start", 0.1), el.get("value", 0.3)
    v = v0 + (v1 - v0) * ease(p)
    a = math.pi + math.pi * v
    cv.line([(x, y), (x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75)], el.get("needle", col), w)
    cv.circle(x, y, w, col, 2, fill=col)


_SHIFT_KEYS = ("x", "y")


def shift_element(el: dict, dx: float, dy: float) -> dict:
    """Copy of `el` moved by (dx, dy) - works for every element type, including nested groups."""
    e = dict(el)
    if "x" in e: e["x"] = e["x"] + dx
    if "y" in e: e["y"] = e["y"] + dy
    if "xy" in e:
        x0, y0, x1, y1 = e["xy"]; e["xy"] = [x0 + dx, y0 + dy, x1 + dx, y1 + dy]
    for key in ("from", "to"):
        if key in e and isinstance(e[key], (list, tuple)):
            e[key] = [e[key][0] + dx, e[key][1] + dy]
    if "points" in e:
        e["points"] = [[q[0] + dx, q[1] + dy] for q in e["points"]]
    if e.get("type") == "group":
        e["children"] = [shift_element(c, dx, dy) for c in e["children"]]
        e.pop("move", None)
    return e


def group_offset(el: dict, p: float) -> tuple[float, float]:
    dur = el.get("dur", 0.5)
    move_at = el.get("move_at", 0)
    if not el.get("move"):
        return 0.0, 0.0
    e = p * dur
    md = max(1e-6, dur - move_at)
    f = max(0.0, min(1.0, (e - move_at) / md))
    f = {"linear": f, "in": f * f, "out": ease(f)}.get(el.get("motion", "out"), ease(f))
    return el["move"][0] * f, el["move"][1] * f


def draw_group(cv: Canvas, el: dict, p: float, t: float):
    """Several elements that appear together and can slide.
    children; move [dx, dy]; dur = total seconds; move_at = seconds after appearing when the slide
    starts (slide runs move_at..dur); motion out|linear|in; instant = children start fully drawn;
    clip [x0, y0, x1, y1] = only draw inside this window (e.g. ropes that move with a car)."""
    dx, dy = group_offset(el, p)
    e = p * el.get("dur", 0.5)
    target = cv
    if el.get("clip"):
        target = Canvas.__new__(Canvas)
        target.ss = cv.ss
        target.img = Image.new("RGBA", cv.img.size, (0, 0, 0, 0))
        target.d = ImageDraw.Draw(target.img)
    for c in el["children"]:
        cp = 1.0 if el.get("instant") else min(1.0, e / c.get("dur", 0.5)) if p < 1 else 1.0
        cc = shift_element(c, dx, dy) if (dx or dy) else c
        DRAW[cc["type"]](target, cc, cp, t)
    if el.get("clip"):
        box = tuple(int(cv.s(v)) for v in el["clip"])
        layer = target.img.crop(box)
        cv.img.paste(layer.convert("RGB"), box[:2], layer.getchannel("A"))


def draw_doors(cv: Canvas, el: dict, p: float, t: float):
    """Sliding elevator doors in an opening xy. mode: close | open (animated over dur) | closed | opened."""
    x0, y0, x1, y1 = el["xy"]
    mode = el.get("mode", "close")
    f = {"close": ease(p), "open": 1 - ease(p), "closed": 1.0, "opened": 0.0}.get(mode, 1.0)
    pw = (x1 - x0) / 2 * f
    col, w = el.get("color", "ink"), el.get("width", 6)
    if pw < 2:
        return
    for a, b in ((x0, x0 + pw), (x1 - pw, x1)):
        cv.polygon([(a, y0), (b, y0), (b, y1), (a, y1)], fill=el.get("fill", "bg"))
        cv.line([(a, y0), (b, y0), (b, y1), (a, y1), (a, y0)], col, w)


def animated(el: dict) -> bool:
    """True if the element changes every frame even after drawing in."""
    tp = el["type"]
    if tp == "spark" and el.get("pulse") is False and el.get("spin", 1) == 0:
        return False  # a still spark (small icon) - no need to redraw every frame
    if tp in CONTINUOUS or el.get("pose") == "walk":
        return True
    if tp == "wheel" and el.get("spin"):
        return True
    if tp == "scissors" and el.get("snip"):
        return True
    if tp == "group":
        return any(animated(c) for c in el["children"])
    return False


def flatten_for_check(el: dict) -> list[dict]:
    """Group -> its children (at start and end of the slide) with the group's timing, for layout checks."""
    if el["type"] != "group":
        return [el]
    out = []
    mv = el.get("move") or [0, 0]
    for dx, dy in ({(0, 0), tuple(mv)}):
        for c in el["children"]:
            cc = shift_element(c, dx, dy)
            for key in ("at", "until"):
                if key in el: cc[key] = el[key]
                else: cc.pop(key, None)
            if el.get("allow_overlap"):
                cc["allow_overlap"] = True
            win = _clip_window(el)
            if win:  # children are only drawn inside the clip window (edge checks use it)
                cc["_clip"] = win
            for f in flatten_for_check(cc):
                f.setdefault("_pos", []).append((id(el), (dx, dy)))  # start/end copies of one slide
                out.append(f)
    return out


def _clip_window(el: dict):
    """The screen window a group's children are drawn in: its own clip, inside any outer group's clip."""
    wins = [w for w in (el.get("clip"), el.get("_clip")) if w]
    if not wins:
        return None
    return [max(w[0] for w in wins), max(w[1] for w in wins), min(w[2] for w in wins), min(w[3] for w in wins)]


def same_slide_other_end(a: dict, b: dict) -> bool:
    """True if a and b are copies of one sliding group at different ends of the slide (never on screen together)."""
    pa, pb = dict(a.get("_pos", [])), dict(b.get("_pos", []))
    return any(g in pb and pa[g] != pb[g] for g in pa)


DRAW = {"stickman": draw_stickman, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image,
        "cross": draw_cross, "scissors": draw_scissors, "wheel": draw_wheel, "gauge": draw_gauge,
        "group": draw_group, "doors": draw_doors}
CONTINUOUS = {"spark"}  # always animating
