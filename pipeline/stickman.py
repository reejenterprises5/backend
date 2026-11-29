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
    only = el.get("_only")  # "arms" = redraw just the arms (used by draw_host over the skirt)
    shoulder = (x, neck[1] + h * 0.05)
    if only != "arms":
        cv.line([hip, neck], col, w)
        cv.circle(x, neck[1] - head_r, head_r, col, w)
    for up, low in (("lu", "ll"), ("ru", "rl")):
        elbow = _pt(shoulder, pose[up], h * 0.2)
        hand = _pt(elbow, pose[low], h * 0.2)
        cv.line([shoulder, elbow, hand], col, w)
    if only == "arms":
        return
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


def draw_host(cv: Canvas, el: dict, p: float, t: float):
    """The channel's permanent host (see channel/character.md): a nerdy stick woman -
    big round glasses, hair in a bun with a pencil through it, A-line skirt.
    Same keys as stickman (x, y, h, pose, mood, flip). Episode 3 onward."""
    x, y, h = el["x"], el["y"], el.get("h", 360)
    hs = h * (0.85 + 0.15 * ease(p))
    col = el.get("color", "ink")
    w = max(6, hs * 0.035)
    neck_y = y - hs * 0.80
    head_r = hs * 0.1
    hy = neck_y - head_r
    side = -1 if el.get("flip") else 1
    # hair first (behind the head): a bun on top with a pencil through it, short side locks
    bx, by, br = x - side * head_r * 0.35, hy - head_r * 1.05, head_r * 0.42
    cv.line([(bx - side * br * 1.9, by + br * 0.9), (bx + side * br * 1.7, by - br * 1.3)], col, w * 0.7)
    cv.circle(bx, by, br, col, w * 0.8, fill=col)
    # body + limbs (plain stickman, face drawn below)
    draw_stickman(cv, {**el, "face": False}, p, t)
    cv.d.arc([cv.s(x - head_r), cv.s(hy - head_r), cv.s(x + head_r), cv.s(hy + head_r)], 180, 360,
             fill=color(col), width=int(cv.s(w * 1.6)))  # thicker top of head = fringe
    for dx in (-1, 1):  # side locks
        cv.line([(x + dx * head_r * 0.98, hy - head_r * 0.1), (x + dx * head_r * 1.12, hy + head_r * 0.85)], col, w * 0.9)
    # A-line skirt from the waist, filled with the background so it reads as clothing
    waist, hem = y - hs * 0.60, y - hs * 0.38
    tri = [(x - hs * 0.05, waist), (x + hs * 0.05, waist), (x + hs * 0.15, hem), (x - hs * 0.15, hem)]
    cv.d.polygon([(cv.s(a), cv.s(b)) for a, b in tri], fill=color("bg"))
    cv.line(tri + [tri[0]], col, w)
    draw_stickman(cv, {**el, "_only": "arms"}, p, t)  # arms in front of the skirt
    if h * 0.85 > 150:
        # big round glasses with dot eyes inside
        ex, ey, lr = head_r * 0.44, hy - head_r * 0.12, head_r * 0.38
        for dx in (-ex, ex):
            cv.circle(x + dx, ey, lr, col, w * 0.45)
            cv.circle(x + dx, ey, hs * 0.004 + 1, col, w * 0.4, fill=col)
        cv.line([(x - ex + lr, ey), (x + ex - lr, ey)], col, w * 0.45)
        mood = el.get("mood", "smile")
        my = hy + head_r * 0.5
        m = head_r * 0.3
        if mood == "smile":
            cv.d.arc([cv.s(x - m), cv.s(my - m * 0.8), cv.s(x + m), cv.s(my + m * 0.4)], 20, 160,
                     fill=color(col), width=int(cv.s(w * 0.5)))
        elif mood == "surprised":
            cv.circle(x, my, m * 0.35, col, w * 0.5)


DRAW = {"stickman": draw_stickman, "host": draw_host, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image}
CONTINUOUS = {"spark"}  # always animating


# ---------- entrances: optional `enter` field slides a finished element into frame
# Named by the direction of MOVEMENT ("slide-left" moves left, i.e. comes in from
# the right edge); "from-<edge>" aliases name the edge it comes in from.
ENTRANCES = {"slide-left": (-1, 0), "slide-right": (1, 0), "slide-up": (0, -1), "slide-down": (0, 1),
             "from-right": (-1, 0), "from-left": (1, 0), "from-bottom": (0, -1), "from-top": (0, 1)}
SLIDE_DUR = 0.4


def bounds(el: dict) -> tuple[float, float, float, float]:
    """Rough bounding box of any element (for slide distances)."""
    t = el["type"]
    pts = []
    if t in ("text", "label"):
        l, tp, r, b = text_bbox(el["text"], el["x"], el["y"], el.get("size", 64 if t == "text" else 44))
        pts += [(l, tp), (r, b)]
        if el.get("to"):
            pts.append(tuple(el["to"]))
    elif t == "stickman":
        h = el.get("h", 320)
        pts += [(el["x"] - h * 0.45, el["y"] - h), (el["x"] + h * 0.45, el["y"])]
    elif t == "host":  # bun + pencil reach above the head
        h = el.get("h", 360)
        pts += [(el["x"] - h * 0.45, el["y"] - h * 1.13), (el["x"] + h * 0.45, el["y"])]
    elif t in ("spark", "circle"):
        r = el.get("r", 40)
        pts += [(el["x"] - r, el["y"] - r), (el["x"] + r, el["y"] + r)]
    elif t == "box":
        pts += [tuple(el["xy"][:2]), tuple(el["xy"][2:])]
    elif t == "arrow":
        hl = el.get("head", 34)
        pts += [(x + d, y + d) for x, y in (el["from"], el["to"]) for d in (-hl, hl)]
    elif t == "path":
        pts += [tuple(p) for p in el["points"]]
    elif t == "image":
        w = el.get("w", 400)
        pts += [(el["x"] - w / 2, el["y"] - w / 2), (el["x"] + w / 2, el["y"] + w / 2)]
    xs, ys = [p[0] for p in pts] or [0], [p[1] for p in pts] or [0]
    return min(xs), min(ys), max(xs), max(ys)


def shifted(el: dict, dx: float, dy: float) -> dict:
    """Copy of an element moved by (dx, dy)."""
    e = dict(el)
    if "x" in e:
        e["x"], e["y"] = e["x"] + dx, e["y"] + dy
    if "xy" in e:
        x0, y0, x1, y1 = e["xy"]
        e["xy"] = [x0 + dx, y0 + dy, x1 + dx, y1 + dy]
    for k in ("from", "to"):
        if k in e and e[k] is not None:
            e[k] = [e[k][0] + dx, e[k][1] + dy]
    if "points" in e:
        e["points"] = [[x + dx, y + dy] for x, y in e["points"]]
    return e


def slide_offset(el: dict, q: float) -> tuple[float, float]:
    """Offset at slide progress q (0 = just off-frame, 1 = in place), eased (fast in, soft landing)."""
    mx, my = ENTRANCES[el["enter"]]
    l, t, r, b = bounds(el)
    pad = 20
    # start just outside the frame on the side it comes in from
    if el.get("enter_dist") is not None:  # shared distance so a multi-element diagram slides as one piece
        d = float(el["enter_dist"])
    elif mx < 0:
        d = (W + pad) - l
    elif mx > 0:
        d = r + pad
    elif my < 0:
        d = (H + pad) - t
    else:
        d = b + pad
    k = 1 - ease(q)
    return -mx * d * k, -my * d * k
