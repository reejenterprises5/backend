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
    _wear(cv, el.get("wear"), x, neck[1] - head_r, head_r, neck, w, col)


def _wear(cv, wear, hx, hy, r, neck, w, col):
    """small accessories so recurring characters can be told apart: hat, hardhat, glasses, bowtie, cap."""
    for item in ([wear] if isinstance(wear, str) else (wear or [])):
        if item == "hat":  # brimmed 1940s hat
            cv.line([(hx - r * 1.45, hy - r * 0.62), (hx + r * 1.45, hy - r * 0.62)], col, w)
            cv.line([(hx - r * 0.8, hy - r * 0.62), (hx - r * 0.7, hy - r * 1.45), (hx + r * 0.7, hy - r * 1.45),
                     (hx + r * 0.8, hy - r * 0.62)], col, w)
        elif item == "hardhat":
            cv.d.chord([cv.s(hx - r * 1.1), cv.s(hy - r * 1.6), cv.s(hx + r * 1.1), cv.s(hy - r * 0.2)], 180, 360,
                       fill=color(col))
            cv.line([(hx - r * 1.4, hy - r * 0.85), (hx + r * 1.4, hy - r * 0.85)], col, w)
        elif item == "glasses":
            for dx in (-0.38, 0.38):
                cv.circle(hx + dx * r, hy - r * 0.1, r * 0.3, col, max(3, w * 0.5))
        elif item == "bowtie":
            by = neck[1] + r * 0.15
            s = r * 0.45
            cv.line([(hx, by), (hx - s, by - s * 0.6), (hx - s, by + s * 0.6), (hx, by), (hx + s, by - s * 0.6),
                     (hx + s, by + s * 0.6), (hx, by)], col, max(3, w * 0.6))
        elif item == "cap":
            cv.d.chord([cv.s(hx - r), cv.s(hy - r * 1.05), cv.s(hx + r), cv.s(hy + r * 0.3)], 180, 360,
                       fill=color(col))
            cv.line([(hx, hy - r * 0.38), (hx + r * 1.6, hy - r * 0.38)], col, w)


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
    pts = el["points"]
    n = max(2, int(round(1 + (len(pts) - 1) * ease(p))))
    cv.line(pts[:n], el.get("color", "ink"), el.get("width", 8))


def draw_image(cv: Canvas, el: dict, p: float, t: float):
    im = Image.open(el["path"]).convert("RGBA")
    w = int(cv.s(el.get("w", im.width)))
    im = im.resize((w, int(im.height * w / im.width)))
    a = im.getchannel("A").point(lambda v: int(v * ease(p)))
    im.putalpha(a)
    cv.img.paste(im, (int(cv.s(el["x"]) - im.width / 2), int(cv.s(el["y"]) - im.height / 2)), im)


# ---------- moving parts (added for ep03: bridge decks, swings, metronomes)
def _osc(el, t, default_period=2.0):
    """phase in radians for an oscillating element (t = scene time)."""
    return 2 * math.pi * (t / el.get("period", default_period)) + math.radians(el.get("phase", 0))


def _grow(el, t):
    """amplitude multiplier: ramps from `grow_from` to 1 over `grow` seconds after `at_s` (scene seconds)."""
    g = el.get("grow")
    if not g:
        return 1.0
    g0 = el.get("grow_from", 0.15)
    return g0 + (1 - g0) * max(0.0, min(1.0, (t - el.get("at_s", 0)) / g))


def _breath(el, t):
    """'comes and goes': 0..1 multiplier with period `breathe` seconds (None = 1)."""
    b = el.get("breathe")
    if not b:
        return 1.0
    return 0.25 + 0.75 * (0.5 - 0.5 * math.cos(2 * math.pi * t / b))


def _car_lines(cx, cy, s, ang, col="ink"):
    """tiny side-view car standing on (cx, cy), size s (length), rotated by ang radians."""
    body = [(-0.5, 0), (-0.5, -0.32), (-0.25, -0.34), (-0.15, -0.6), (0.22, -0.6), (0.32, -0.34), (0.5, -0.3),
            (0.5, 0), (-0.5, 0)]
    ca, sa = math.cos(ang), math.sin(ang)
    rot = lambda x, y: (cx + (x * ca - y * sa) * s, cy - 0.12 * s + (x * sa + y * ca) * s)
    wheels = [rot(-0.28, 0.02), rot(0.28, 0.02)]
    return [rot(x, y) for x, y in body], wheels


def draw_car(cv: Canvas, el: dict, p: float, t: float):
    """static car: x, y (wheels on y), s (length px), flip, driver (bool), dog (bool), ang (deg)."""
    k = ease(p)
    if k <= 0:
        return
    s = el.get("s", 160) * (0.85 + 0.15 * k)
    ang = math.radians(el.get("ang", 0))
    sgn = -1 if el.get("flip") else 1
    body, wheels = _car_lines(el["x"], el["y"], s, ang)
    if el.get("flip"):
        body = [(2 * el["x"] - x, y) for x, y in body]
        wheels = [(2 * el["x"] - x, y) for x, y in wheels]
    w = max(4, s * 0.045)
    col = el.get("color", "ink")
    cv.line(body, col, w)
    for wx, wy in wheels:
        cv.circle(wx, wy, s * 0.09, col, w, fill="bg")
    ca, sa = math.cos(ang), math.sin(ang)
    def at(x, y):
        x = x * sgn
        return el["x"] + (x * ca - y * sa) * s, el["y"] - 0.12 * s + (x * sa + y * ca) * s
    if el.get("driver"):
        hx, hy = at(0.08, -0.47)
        cv.circle(hx, hy, s * 0.07, col, w * 0.8)
    if el.get("dog"):
        hx, hy = at(-0.2, -0.44)
        cv.circle(hx, hy, s * 0.05, col, w * 0.7)
        ex, ey = at(-0.2 - 0.05 * 1, -0.42)
        cv.line([(ex, ey), at(-0.27, -0.36)], col, w * 0.7)


def draw_ribbon(cv: Canvas, el: dict, p: float, t: float):
    """Side-on deck rolling in waves. x0, x1, y; amp (px), waves (wavelengths per span), period (s per cycle),
    pin: both|left|none, mode: travel|stand, breathe (s, amplitude comes and goes), grow, energy (orange crests),
    cars [u, ...] (0..1 along the span), car (size px), car_speed (spans per second, cars drive along),
    men [u, ...] small standing figures (man_h, wear)."""
    x0, x1, y = el["x0"], el["x1"], el["y"]
    amp = el.get("amp", 40) * _breath(el, t) * _grow(el, t)
    waves = el.get("waves", 1.5)
    ph = _osc(el, t, 3.0)
    pin = el.get("pin", "both")
    n = 90
    k = ease(p)
    def env(u):
        return math.sin(math.pi * u) ** 0.7 if pin == "both" else (u if pin == "left" else 1.0)
    def yy(u):
        if el.get("mode") == "stand":
            return y + amp * env(u) * math.sin(math.pi * waves * u) * math.sin(ph)
        return y + amp * env(u) * math.sin(2 * math.pi * waves * u - ph)
    pts = [(x0 + (x1 - x0) * i / n, yy(i / n)) for i in range(int(n * k) + 1)]
    if len(pts) < 2:
        return
    col, w = el.get("color", "ink"), el.get("width", 10)
    cv.line(pts, col, w)
    if el.get("energy"):
        b = _breath(el, t) if el.get("breathe") else 1.0
        if b > 0.45:
            seg = []
            for (px, py) in pts:
                if py < y - amp * 0.45 * (1 if amp else 0) - 0.5:
                    seg.append((px, py))
                elif len(seg) > 1:
                    cv.line(seg, "accent", w * (0.6 + 0.6 * (b - 0.45)))
                    seg = []
                else:
                    seg = []
            if len(seg) > 1:
                cv.line(seg, "accent", w * (0.6 + 0.6 * (b - 0.45)))
    for u in el.get("men", []):  # small figures standing on the moving deck
        if u > k:
            continue
        draw_stickman(cv, {"x": x0 + (x1 - x0) * u, "y": yy(u) - w / 2, "h": el.get("man_h", 110), "pose": "stand",
                           "mood": "none", "wear": el.get("wear")}, 1.0, t)
    for u in el.get("cars", []):
        if el.get("car_speed"):  # cars drive along the span (wrapping round)
            u = 0.04 + ((u + el["car_speed"] * t) % 1.0) * 0.92
        if u > k:
            continue
        cx = x0 + (x1 - x0) * u
        dy = (yy(min(1, u + 0.01)) - yy(max(0, u - 0.01))) / (0.02 * (x1 - x0))
        draw_car(cv, {"x": cx, "y": yy(u) - w / 2, "s": el.get("car", 70), "ang": math.degrees(math.atan(dy)),
                      "driver": True}, 1.0, t)


def _rot(cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda dx, dy: (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)


def deck_angle(el, t):
    """current tilt in degrees (positive = left edge up)."""
    amp = el.get("amp", 0) * _grow(el, t)
    return el.get("angle", 0) + (amp * math.sin(_osc(el, t, 4.0)) if amp else 0)


def draw_deck(cv: Canvas, el: dict, p: float, t: float):
    """End-on deck cross-section, twisting about its centre.
    x, y (centre), w (width px), d (depth px), kind: girder (Gertie: road + two edge plates) | solid | truss | box,
    angle (static deg, + = left edge up), amp (deg), period, grow, centre (dashed level line),
    man (u in -1..1: tiny stickman holding the rail), push (show wind push arrows following the twist),
    pool (s: orange energy pools in the deck over this many seconds)."""
    k = ease(p)
    if k <= 0:
        return
    x, y, w, d = el["x"], el["y"], el["w"] * (0.9 + 0.1 * k), el.get("d", el["w"] * 0.08)
    a = math.radians(deck_angle(el, t))  # with _rot, + angle lifts the left edge
    R = _rot(x, y, a)
    col = el.get("color", "ink")
    lw = el.get("width", 9)
    if el.get("centre"):
        dash = 26
        xx = x - w * 0.62
        while xx < x + w * 0.62:
            cv.line([(xx, y), (min(xx + dash * 0.55, x + w * 0.62), y)], "muted", 4)
            xx += dash
    kind = el.get("kind", "girder")
    if kind == "girder":
        cv.line([R(-w / 2, 0), R(w / 2, 0)], col, lw)
        for sx in (-1, 1):
            cv.line([R(sx * w / 2, -lw * 0.2), R(sx * w / 2, d)], col, lw * 1.5)
    elif kind == "solid":
        cv.line([R(-w / 2, 0), R(w / 2, 0), R(w / 2, d), R(-w / 2, d), R(-w / 2, 0)], col, lw)
        for i in range(1, 6):
            fx = -w / 2 + w * i / 6
            cv.line([R(fx - d * 0.3, d * 0.85), R(fx + d * 0.3, d * 0.15)], "muted", 3)
    elif kind == "truss":
        cv.line([R(-w / 2, 0), R(w / 2, 0)], col, lw)
        cv.line([R(-w / 2, d), R(w / 2, d)], col, lw * 0.7)
        for sx in (-1, 1):
            cv.line([R(sx * w / 2, 0), R(sx * w / 2, d)], col, lw * 0.7)
    elif kind == "box":
        prof = [(-0.5, 0.15), (-0.32, -0.12), (0.32, -0.12), (0.5, 0.15), (0.3, 0.42), (-0.3, 0.42), (-0.5, 0.15)]
        cv.line([R(px * w, py * d * 2) for px, py in prof], col, lw)
    if el.get("pool"):
        f = max(0.0, min(1.0, (t - el.get("at_s", 0)) / el["pool"]))
        if f > 0.02:
            cv.line([R(-w / 2 * f, d * 0.45), R(w / 2 * f, d * 0.45)], "accent", max(4, d * 0.5 * (0.4 + 0.6 * f)))
    if el.get("dot", True):
        cv.circle(x, y, max(5, lw * 0.6), col, 2, fill=col)
    mu = el.get("man")
    if mu is not None:
        # tiny figure standing on the road at u, body perpendicular to the deck, one hand on the rail
        h = el.get("man_h", 90)
        bx, by = mu * w / 2, 0
        P = lambda dx, dy: R(bx + dx, by - lw / 2 + dy)
        ww = max(4, h * 0.05)
        hip, neck = P(0, -h * 0.45), P(0, -h * 0.8)
        cv.line([hip, neck], col, ww)
        hx, hy = P(0, -h * 0.9)
        cv.circle(hx, hy, h * 0.1, col, ww)
        cv.line([P(-h * 0.12, 0), hip, P(h * 0.12, 0)], col, ww)
        side = 1 if mu > 0 else -1
        cv.line([P(0, -h * 0.72), P(side * h * 0.18, -h * 0.5), P(side * h * 0.28, -h * 0.35)], col, ww)
        cv.line([P(side * h * 0.3, -h * 0.4), P(side * h * 0.3, 0)], col, ww * 0.8)  # railing post
        cv.line([P(0, -h * 0.72), P(-side * h * 0.2, -h * 0.55)], col, ww)
    if el.get("push"):
        # lift push at each edge, always in the direction that edge is already moving (flutter)
        vel = math.cos(_osc(el, t, 4.0)) * (1 if el.get("amp") else 0)
        if el.get("push_static") is not None:
            vel = el["push_static"]
        if abs(vel) > 0.15:
            for sx in (-1, 1):
                ex, ey = R(sx * w / 2, d / 2)
                dirn = sx * (1 if vel > 0 else -1)  # screen-y direction that edge is moving (- = up)
                L = el.get("push_len", 110) * min(1, abs(vel) * 1.3)
                y1 = ey - dirn * 40           # arrow head, just short of the edge
                y0 = y1 - dirn * L            # tail on the far side: the arrow pushes the edge along
                pc = "accent" if el.get("push") == "accent" else col
                cv.line([(ex, y0), (ex, y1)], pc, 8)
                for hx in (ex - 22, ex + 22):
                    cv.line([(ex, y1), (hx, y1 - dirn * 26)], pc, 8)


def draw_swing(cv: Canvas, el: dict, p: float, t: float):
    """Playground swing: x, y (pivot), L (rope px), amp (deg), period, grow, pump (legs pump in time),
    rider (bool, default True)."""
    k = ease(p)
    if k <= 0:
        return
    x, y, L = el["x"], el["y"], el.get("L", 300)
    col = el.get("color", "ink")
    lw = el.get("width", 7)
    bar = L * 0.55
    cv.line([(x - bar, y), (x + bar, y)], col, lw * 1.4)
    for sx in (-1, 1):
        cv.line([(x + sx * bar, y), (x + sx * bar * 1.25, y + L * 1.12)], col, lw * 1.2)
    ph = _osc(el, t, 2.6)
    a = math.radians(el.get("amp", 20) * _grow(el, t) * math.sin(ph))
    R = _rot(x, y, -a)
    seat = R(0, L)
    cv.line([(x, y), seat], col, lw * 0.7)
    cv.line([R(-L * 0.12, L), R(L * 0.12, L)], col, lw * 1.3)
    if el.get("rider", True):
        h = L * 0.55
        hip = R(0, L - lw)
        neck = R(-h * 0.05, L - h * 0.55)
        ww = max(4, h * 0.05)
        cv.line([hip, neck], col, ww)
        hx, hy = R(-h * 0.08, L - h * 0.72)
        cv.circle(hx, hy, h * 0.14, col, ww)
        cv.line([R(-h * 0.03, L - h * 0.45), R(-h * 0.01, L - h * 0.3)], col, ww)  # arm to rope
        legs = 0.5 + 0.5 * math.cos(ph) if el.get("pump") else 0.5
        knee = R(h * 0.3, L - lw)
        foot = R(h * (0.3 + 0.25 * legs), L + h * (0.35 - 0.25 * legs))
        cv.line([hip, knee, foot], col, ww)


def draw_metronome(cv: Canvas, el: dict, p: float, t: float):
    """x, y (base), h, amp (deg), period, tilt (static deg, e.g. 90 = fallen over), kind: metronome | post."""
    k = ease(p)
    if k <= 0:
        return
    x, y, h = el["x"], el["y"], el.get("h", 200) * (0.85 + 0.15 * k)
    col = el.get("color", "ink")
    lw = el.get("width", 7)
    tilt = math.radians(el.get("tilt", 0))
    base = _rot(x, y, tilt)
    swing = math.radians(el.get("amp", 25) * _grow(el, t) * math.sin(_osc(el, t, 1.2)))
    if el.get("kind", "metronome") == "metronome":
        bw = h * 0.32
        cv.line([base(-bw, 0), base(-bw * 0.35, -h), base(bw * 0.35, -h), base(bw, 0), base(-bw, 0)], col, lw)
        pv = base(0, -h * 0.12)
        arm = _rot(pv[0], pv[1], tilt + swing)
        cv.line([arm(0, 0), arm(0, -h * 0.95)], col, lw * 0.8)
        cv.line([arm(-h * 0.07, -h * 0.62), arm(h * 0.07, -h * 0.62), arm(h * 0.07, -h * 0.72),
                 arm(-h * 0.07, -h * 0.72), arm(-h * 0.07, -h * 0.62)], col, lw * 0.8)
    else:  # lamp post rocking about its foot
        arm = _rot(x, y, tilt + swing)
        cv.line([arm(0, 0), arm(0, -h)], col, lw)
        cv.line([arm(0, -h), arm(h * 0.18, -h * 1.02), arm(h * 0.24, -h * 0.94)], col, lw)
        cv.circle(*arm(h * 0.24, -h * 0.9), h * 0.04, col, lw * 0.6)


DRAW = {"stickman": draw_stickman, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image,
        "car": draw_car, "ribbon": draw_ribbon, "deck": draw_deck, "swing": draw_swing, "metronome": draw_metronome}
CONTINUOUS = {"spark", "ribbon", "deck", "swing", "metronome"}  # always animating (static ones set "still": true)
