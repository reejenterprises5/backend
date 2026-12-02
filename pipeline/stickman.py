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
def _stick_geom(el: dict, t: float = 0.0, scale: float = 1.0):
    x, y, h = el["x"], el["y"], el.get("h", 320) * scale
    pose = dict(POSES.get(el.get("pose", "stand"), POSES["stand"]))
    if el.get("pose") == "walk":
        sw = math.sin(t * 6) * 25
        pose.update(lleg=-sw, rleg=sw, lu=sw * 0.8, ru=-sw * 0.8)
    pose.update(el.get("angles", {}))  # per-scene override of any joint angle
    if el.get("flip"):
        pose = {k: -v for k, v in pose.items()}
    hip = (x, y - h * 0.45)
    neck = (x, y - h * 0.80)
    head_r = h * 0.1
    shoulder = (x, neck[1] + h * 0.05)
    g = dict(pose=pose, h=h, hip=hip, neck=neck, head_r=head_r, shoulder=shoulder,
             head=(x, neck[1] - head_r))
    for side, (up, low) in (("l", ("lu", "ll")), ("r", ("ru", "rl"))):
        elbow = _pt(shoulder, pose[up], h * 0.2)
        g[side + "elbow"] = elbow
        g[side + "hand"] = _pt(elbow, pose[low], h * 0.2)
    return g


def stickman_joints(el: dict) -> dict:
    """Where the head / hands are (for placing props in scenes.json generators)."""
    g = _stick_geom(el)
    return {k: g[k] for k in ("hip", "neck", "head", "shoulder", "lhand", "rhand", "head_r")}


def draw_stickman(cv: Canvas, el: dict, p: float, t: float):
    x, y = el["x"], el["y"]
    k = ease(p)
    g = _stick_geom(el, t, 0.85 + 0.15 * k)
    h, pose, hip, neck, head_r, shoulder = g["h"], g["pose"], g["hip"], g["neck"], g["head_r"], g["shoulder"]
    col = el.get("color", "ink")
    w = max(6, h * 0.035)
    cv.line([hip, neck], col, w)
    cv.circle(x, neck[1] - head_r, head_r, col, w)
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
        mood = el.get("mood", "smile")
        look = el.get("look", 0) * ex * 0.45
        if mood in ("squint", "sneeze"):
            for dx in (-ex, ex):
                cv.line([(x + dx - ex * 0.45, cy), (x + dx + ex * 0.45, cy)], col, w * 0.6)
        elif mood == "shocked":
            for dx in (-ex * 1.1, ex * 1.1):
                cv.circle(x + dx, cy, head_r * 0.2, col, w * 0.5, fill="#FFFFFF")
                cv.circle(x + dx + look, cy, head_r * 0.07, col, 2, fill=col)
        else:
            for dx in (-ex, ex):
                cv.circle(x + dx + look, cy, h * 0.006 + 1, col, w * 0.6, fill=col)
        my = neck[1] - head_r * 0.6
        if mood == "smile":
            cv.d.arc([cv.s(x - ex), cv.s(my - ex * 0.8), cv.s(x + ex), cv.s(my + ex * 0.5)], 20, 160,
                     fill=color(col), width=int(cv.s(w * 0.6)))
        elif mood == "grin":
            cv.d.chord([cv.s(x - ex * 1.1), cv.s(my - ex * 0.9), cv.s(x + ex * 1.1), cv.s(my + ex * 0.7)], 0, 180,
                       fill=color(col))
        elif mood in ("frown", "worried"):
            cv.d.arc([cv.s(x - ex), cv.s(my - ex * 0.2), cv.s(x + ex), cv.s(my + ex * 1.2)], 200, 340,
                     fill=color(col), width=int(cv.s(w * 0.6)))
        elif mood == "flat":
            cv.line([(x - ex * 0.8, my + ex * 0.1), (x + ex * 0.8, my + ex * 0.1)], col, w * 0.6)
        elif mood in ("surprised", "shocked"):
            cv.circle(x, my, ex * 0.4, col, w * 0.6)
        elif mood == "sneeze":
            cv.circle(x, my + ex * 0.2, ex * 0.55, col, w * 0.6, fill=col)


def _tear_drop_pts(x, y, r, n=22):
    """Outline of a drop: pointed tip on top, round belly. (x, y) = centre of the round part."""
    d = r * 1.9
    beta = math.degrees(math.acos(r / d))
    pts = [(x, y - d)]
    for i in range(n + 1):
        a = math.radians(beta + (360 - 2 * beta) * i / n)
        pts.append((x + r * math.sin(a), y - r * math.cos(a)))
    pts.append((x, y - d))
    return pts


def smooth_pts(pts, iters=2, closed=False):
    """Chaikin corner cutting - turns a few points into a soft curve."""
    for _ in range(iters):
        new = [pts[0]] if not closed else []
        rng = range(len(pts)) if closed else range(len(pts) - 1)
        for i in rng:
            a, b = pts[i], pts[(i + 1) % len(pts)]
            new.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            new.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        if not closed:
            new.append(pts[-1])
        pts = new
    return pts


def drip_hands(el: dict) -> dict:
    """Hand positions of a drip (for scene generators)."""
    x, y, r = el["x"], el["y"], el.get("r", 50)
    la, ra = _drip_arms(el, 0)
    out = {}
    for side, ang, sx in (("l", la, -1), ("r", ra, 1)):
        if ang is None:
            continue
        sh = (x + sx * r * 0.92, y + r * 0.3)
        out[side + "hand"] = _pt(sh, ang, r * 0.85)
    return out


def _drip_arms(el, t):
    arms = el.get("arms", [-40, 40])
    if arms in (None, "none"):
        return None, None
    la, ra = arms
    if el.get("wave"):
        ra = 150 + 22 * math.sin(t * 9)
    if el.get("clap"):
        c = (math.sin(t * 4.5) + 1) / 2
        la, ra = -55 + 125 * c, 55 - 125 * c
    return la, ra


def _prop(cv, kind, hx, hy, r, el, col="ink"):
    w = max(4, r * 0.07)
    if kind == "flag":
        cv.line([(hx, hy), (hx, hy - r * 2.3)], col, w)
        fs = el.get("flag_size", int(r * 0.42))
        fw = el.get("flag_w") or (text_bbox(el.get("flag_text", ""), 0, 0, fs)[2] - text_bbox(el.get("flag_text", ""), 0, 0, fs)[0] + 40 if el.get("flag_text") else r * 2.0)
        fh = fs * 1.9
        top = hy - r * 2.3
        cv.d.rectangle([cv.s(hx), cv.s(top), cv.s(hx + fw), cv.s(top + fh)], fill=color("#FFFFFF"),
                       outline=color(col), width=int(cv.s(w * 0.8)))
        if el.get("flag_text"):
            cv.text(el["flag_text"], hx + fw / 2, top + fh / 2, fs, col)
    elif kind == "cup":
        cv.d.rectangle([cv.s(hx - r * 0.3), cv.s(hy - r * 0.45), cv.s(hx + r * 0.3), cv.s(hy)], fill=color("#FFFFFF"),
                       outline=color(col), width=int(cv.s(w * 0.8)))
        cv.circle(hx + r * 0.4, hy - r * 0.22, r * 0.14, col, w * 0.8)
        for dx in (-0.12, 0.12):
            cv.line([(hx + dx * r, hy - r * 0.6), (hx + dx * r + 6, hy - r * 0.8), (hx + dx * r - 6, hy - r * 1.0)],
                    "muted", w * 0.6)
    elif kind == "clipboard":
        cv.d.rectangle([cv.s(hx - r * 0.1), cv.s(hy - r * 1.0), cv.s(hx + r * 0.85), cv.s(hy + r * 0.2)],
                       fill=color("#FFFFFF"), outline=color(col), width=int(cv.s(w * 0.8)))
        for i in range(3):
            yy = hy - r * 0.7 + i * r * 0.3
            cv.line([(hx + r * 0.1, yy), (hx + r * 0.2, yy + r * 0.08), (hx + r * 0.32, yy - r * 0.08)], col, w * 0.7)
            cv.line([(hx + r * 0.42, yy), (hx + r * 0.72, yy)], "muted", w * 0.7)
    elif kind == "flashlight":
        cv.line([(hx, hy), (hx + r * 0.6, hy - r * 0.35)], col, w * 2.2)
        for da in (-0.5, 0.0, 0.5):
            cv.line([(hx + r * 0.75, hy - r * 0.42), (hx + r * 0.75 + 140 * math.cos(-0.5 + da), hy - r * 0.42 + 140 * math.sin(-0.5 + da))],
                    "muted", w * 0.6)
    elif kind == "tray":
        cv.line([(hx - r * 0.6, hy), (hx + r * 0.6, hy)], col, w)
        cv.d.arc([cv.s(hx - r * 0.4), cv.s(hy - r * 0.7), cv.s(hx + r * 0.4), cv.s(hy + r * 0.05)], 180, 360,
                 fill=color(col), width=int(cv.s(w * 0.8)))
    elif kind == "fingers":
        for i, dx in enumerate((-0.18, 0.0, 0.18)):
            cv.line([(hx + dx * r, hy - r * 0.05), (hx + dx * r * 1.4, hy - r * 0.45)], col, w * 0.9)


def draw_drip(cv: Canvas, el: dict, p: float, t: float):
    """Drip, the orange sap drop (running gag). x,y = centre of belly, r = belly radius.
    mood: smile grin smirk flat frown glare sad wince dizzy proud wink blush shocked
    arms: [left, right] degrees (0 = down, +90 = viewer's right, 180 = up) or "none"; wave: true waves the right arm
    props: flag cup clipboard flashlight tray fingers (held in the right hand), tag, hat, vest (worn)."""
    x0, y0, r = el["x"], el["y"], el.get("r", 50)
    k = ease(p)
    sc = 0.4 + 0.6 * k
    mood = el.get("mood", "smile")
    wob = el.get("wobble", 1.0)
    sy = (1 + 0.035 * wob * math.sin(t * 3.4)) * el.get("sq", 1.0)
    sxx = 1 - 0.02 * wob * math.sin(t * 3.4)
    jit = math.sin(t * 40) * r * 0.04 if mood == "shiver" or el.get("shiver") else 0
    x = x0 + jit
    base = y0 + r                       # feet line (bottom of the belly) stays put
    def T(px, py):
        return (x + (px - x) * sxx * sc, base + (py - base) * sy * sc)
    w = max(4, r * 0.07)
    body = [T(*q) for q in _tear_drop_pts(x, y0, r)]
    cv.d.polygon([(cv.s(a), cv.s(b)) for a, b in body], fill=color("accent"))
    cv.line(body, "ink", w)
    cx, cy = T(x, y0)
    rr = r * sc
    ex = rr * 0.32
    ey = cy - rr * 0.12
    blink = (t % 3.6) > 3.45 and mood in ("smile", "grin", "smirk", "flat")
    def dots(dx_off=0):
        for dx in (-ex, ex):
            cv.circle(cx + dx + dx_off, ey, rr * 0.085, "ink", 2, fill="ink")
    if mood in ("proud",):
        for dx in (-ex, ex):
            cv.d.arc([cv.s(cx + dx - rr * 0.1), cv.s(ey - rr * 0.08), cv.s(cx + dx + rr * 0.1), cv.s(ey + rr * 0.12)], 180, 360,
                     fill=color("ink"), width=int(cv.s(w * 0.75)))
    elif blink or mood == "blink":
        for dx in (-ex, ex):
            cv.line([(cx + dx - rr * 0.09, ey), (cx + dx + rr * 0.09, ey)], "ink", w * 0.75)
    elif mood == "wink":
        cv.circle(cx - ex, ey, rr * 0.085, "ink", 2, fill="ink")
        cv.line([(cx + ex - rr * 0.1, ey), (cx + ex + rr * 0.1, ey)], "ink", w * 0.75)
    elif mood == "wince":
        for sgn in (-1, 1):
            cv.line([(cx + sgn * ex - sgn * rr * 0.1, ey - rr * 0.1), (cx + sgn * ex + sgn * rr * 0.1, ey), (cx + sgn * ex - sgn * rr * 0.1, ey + rr * 0.1)], "ink", w * 0.7)
    elif mood == "dizzy":
        for dx in (-ex, ex):
            cv.circle(cx + dx, ey, rr * 0.15, "ink", w * 0.6)
            cv.circle(cx + dx, ey, rr * 0.06, "ink", w * 0.5)
    elif mood == "shocked":
        for dx in (-ex, ex):
            cv.circle(cx + dx, ey, rr * 0.13, "ink", w * 0.6, fill="#FFFFFF")
            cv.circle(cx + dx, ey, rr * 0.05, "ink", 2, fill="ink")
    else:
        dots(el.get("look", 0) * rr * 0.05)
    if mood in ("glare", "sad"):
        # brows: glare = slanted down toward the middle; sad = slanted up toward the middle
        for sgn in (-1, 1):
            hi, lo = ey - rr * 0.32, ey - rr * 0.16
            outer = (cx + sgn * ex + sgn * rr * 0.16, hi if mood == "glare" else lo)
            inner = (cx + sgn * ex - sgn * rr * 0.16, lo if mood == "glare" else hi)
            cv.line([outer, inner], "ink", w * 0.8)
    my = cy + rr * 0.22
    mw = rr * 0.28
    if mood in ("smile", "proud", "blush", "wink"):
        cv.d.arc([cv.s(cx - mw), cv.s(my - mw * 0.9), cv.s(cx + mw), cv.s(my + mw * 0.7)], 20, 160, fill=color("ink"),
                 width=int(cv.s(w * 0.75)))
    elif mood == "grin":
        cv.d.chord([cv.s(cx - mw * 1.1), cv.s(my - mw * 0.8), cv.s(cx + mw * 1.1), cv.s(my + mw * 0.9)], 0, 180, fill=color("ink"))
    elif mood == "smirk":
        cv.line([(cx - mw * 0.7, my + mw * 0.25), (cx + mw * 0.5, my + mw * 0.25), (cx + mw * 0.95, my - mw * 0.1)], "ink", w * 0.75)
    elif mood in ("flat", "dizzy"):
        if mood == "dizzy":
            cv.line([(cx - mw, my), (cx - mw * 0.5, my + mw * 0.25), (cx, my), (cx + mw * 0.5, my + mw * 0.25), (cx + mw, my)], "ink", w * 0.7)
        else:
            cv.line([(cx - mw * 0.8, my + mw * 0.1), (cx + mw * 0.8, my + mw * 0.1)], "ink", w * 0.75)
    elif mood in ("frown", "glare", "sad"):
        cv.d.arc([cv.s(cx - mw), cv.s(my - mw * 0.1), cv.s(cx + mw), cv.s(my + mw * 1.4)], 200, 340, fill=color("ink"),
                 width=int(cv.s(w * 0.75)))
    elif mood == "wince":
        cv.line([(cx - mw, my + mw * 0.1), (cx - mw * 0.5, my - mw * 0.2), (cx, my + mw * 0.1), (cx + mw * 0.5, my - mw * 0.2), (cx + mw, my + mw * 0.1)], "ink", w * 0.7)
    elif mood == "shocked":
        cv.circle(cx, my + mw * 0.1, mw * 0.4, "ink", w * 0.7, fill="#FFFFFF")
    if mood in ("blush", "wince"):
        for sgn in (-1, 1):
            cv.circle(cx + sgn * rr * 0.58, cy + rr * 0.12, rr * 0.13, "#E8460C", 2, fill="#E8460C")
    if mood == "sad":
        cv.line([(cx + rr * 0.55, cy + rr * 0.05), (cx + rr * 0.6, cy + rr * 0.5)], "ink", w * 0.6)
    # arms (little stubs)
    la, ra = _drip_arms(el, t)
    rhand = None
    for side, ang, sgn in (("l", la, -1), ("r", ra, 1)):
        if ang is None:
            continue
        sh = (cx + sgn * rr * 0.92, cy + rr * 0.3)
        hand = _pt(sh, ang, rr * 0.85)
        cv.line([sh, hand], "ink", w)
        if side == "r":
            rhand = hand
    props = el.get("props", [])
    if "vest" in props:
        bib = [(cx - rr * 0.6, cy + rr * 0.42), (cx + rr * 0.6, cy + rr * 0.42), (cx + rr * 0.42, cy + rr * 0.93), (cx - rr * 0.42, cy + rr * 0.93)]
        cv.d.polygon([(cv.s(a), cv.s(b)) for a, b in bib], fill=color("#FFFFFF"))
        cv.line(bib + [bib[0]], "ink", w * 0.75)
        cv.line([(cx, cy + rr * 0.42), (cx, cy + rr * 0.93)], "ink", w * 0.6)
    if "tag" in props:
        tx0, ty0 = cx - rr * 0.62, cy + rr * 0.6
        cv.d.rectangle([cv.s(tx0), cv.s(ty0), cv.s(cx + rr * 0.62), cv.s(ty0 + rr * 0.5)], fill=color("#FFFFFF"),
                       outline=color("ink"), width=int(cv.s(w * 0.7)))
        cv.text(el.get("tag_text", "Drip"), cx, ty0 + rr * 0.25, int(rr * 0.34), "ink")
    if "hat" in props:
        ty = cy - rr * 1.9 * sy
        cv.d.rectangle([cv.s(cx - rr * 0.2), cv.s(ty - rr * 0.34), cv.s(cx + rr * 0.2), cv.s(ty + rr * 0.04)], fill=color("ink"))
        cv.line([(cx - rr * 0.38, ty + rr * 0.04), (cx + rr * 0.38, ty + rr * 0.04)], "ink", w * 1.2)
    if rhand:
        for kd in ("flag", "cup", "clipboard", "flashlight", "tray", "fingers"):
            if kd in props:
                _prop(cv, kd, rhand[0], rhand[1], rr, el)


def _trunc(pts, k):
    """First fraction k (0..1) of a polyline, by length, with an exact end point."""
    if k >= 1 or len(pts) < 2:
        return list(pts)
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    left = sum(segs) * k
    out = [pts[0]]
    for i, sl in enumerate(segs):
        if left >= sl:
            out.append(pts[i + 1]); left -= sl
        else:
            f = left / sl if sl else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
            break
    return out


def _dashes(pts, on, off):
    """Split a polyline into dash pieces (list of point lists)."""
    out, cur, pen, rem = [], [pts[0]], True, on
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        pos = 0.0
        while d - pos > rem:
            pos += rem
            q = (a[0] + (b[0] - a[0]) * pos / d, a[1] + (b[1] - a[1]) * pos / d)
            if pen:
                cur.append(q); out.append(cur); cur = []
            else:
                cur = [q]
            pen = not pen
            rem = on if pen else off
        rem -= d - pos
        if pen:
            cur.append(b)
    if pen and len(cur) > 1:
        out.append(cur)
    return out


def _stroke(cv, pts, el, k):
    pts = _trunc(pts, k)
    if len(pts) < 2:
        return
    col, w = el.get("color", "ink"), el.get("width", 8)
    if el.get("dash"):
        for d in _dashes(pts, *el["dash"]):
            cv.line(d, col, w)
    else:
        cv.line(pts, col, w)


def draw_poly(cv: Canvas, el: dict, p: float, t: float):
    """Free polygon/curve. points, fill (colour or none), color (outline), width, closed, smooth."""
    pts = [tuple(q) for q in el["points"]]
    if el.get("smooth"):
        pts = smooth_pts(pts, el.get("smooth") if isinstance(el.get("smooth"), int) and el.get("smooth") > 1 else 2,
                         closed=el.get("closed", False))
    if el.get("closed") and pts[0] != pts[-1]:
        pts = pts + [pts[0]]
    k = ease(p)
    if el.get("fill"):
        cv.d.polygon([(cv.s(a), cv.s(b)) for a, b in pts], fill=blend(color(el["fill"]), color("bg"), min(1.0, k * 1.3)))
    if el.get("color", "ink") != "none" and el.get("width", 8) > 0:
        _stroke(cv, pts, el, k)


def draw_oval(cv: Canvas, el: dict, p: float, t: float):
    """Ellipse. x, y, rx, ry (or r), fill, color, width. Pops in."""
    k = ease(p)
    x, y = el["x"], el["y"]
    rx = el.get("rx", el.get("r", 20)) * (0.3 + 0.7 * k)
    ry = el.get("ry", el.get("r", 20)) * (0.3 + 0.7 * k)
    fill = el.get("fill")
    if fill:
        fill = blend(color(fill), color("bg"), k)
    cv.d.ellipse([cv.s(x - rx), cv.s(y - ry), cv.s(x + rx), cv.s(y + ry)],
                 fill=color(fill) if fill else None,
                 outline=color(el.get("color", "ink")) if el.get("width", 8) > 0 else None,
                 width=int(cv.s(el.get("width", 8))))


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
    pts = [tuple(q) for q in el["points"]]
    if el.get("smooth"):
        pts = smooth_pts(pts, 3)
    _stroke(cv, pts, el, ease(p))


def draw_image(cv: Canvas, el: dict, p: float, t: float):
    im = Image.open(el["path"]).convert("RGBA")
    w = int(cv.s(el.get("w", im.width)))
    im = im.resize((w, int(im.height * w / im.width)))
    a = im.getchannel("A").point(lambda v: int(v * ease(p)))
    im.putalpha(a)
    cv.img.paste(im, (int(cv.s(el["x"]) - im.width / 2), int(cv.s(el["y"]) - im.height / 2)), im)


DRAW = {"stickman": draw_stickman, "drip": draw_drip, "poly": draw_poly, "oval": draw_oval, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image}
CONTINUOUS = {"spark", "drip"}  # always animating
