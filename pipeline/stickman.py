"""Drawing library for the channel's visual style.

Stickman drawings on off-white, black ink, one orange "spark" accent.
All coordinates are in 1920x1080 space; drawing happens at SS x supersampling
and is downscaled for smooth lines.

Scenes with a "background" get their own colour or gradient, and light ink when it is
dark. Everything added for that look is opt-in: older scenes render unchanged.
"""
from __future__ import annotations

import json
import math
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from common import STYLE, VIDEO

W, H = VIDEO["width"], VIDEO["height"]
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
HAND_FONT = Path(__file__).resolve().parent.parent / "channel" / "assets" / "font.ttf"


# default ink on dark backgrounds
DARK = {"ink": "#EDEAE0", "muted": "#A3B1C9"}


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
    "shiver":      dict(lu=-35, ll=75, ru=35, rl=-75, lleg=-6, rleg=6),   # arms hugged, trembling
    "lie":         dict(lu=-14, ll=-6, ru=14, rl=6, lleg=-5, rleg=5),     # flat on the back
}

# Bent poses, drawn facing right (mirrored by `flip` or by moving left). hip = its height, tilt = torso
# lean, legs and arms = (upper, lower) angles; box = room behind, in front and above, all x h.
BENT = {
    "kneel":  dict(hip=0.23, tilt=8, legs=[(0, -90), (90, 0)], arms=[(30, 70), (45, 85)], box=(0.27, 0.48, 0.80)),
    "crouch": dict(hip=0.20, tilt=30, legs=[(80, -46), (97, -8)], arms=[(35, 60), (50, 75)], box=(0.20, 0.58, 0.74)),
    "crawl":  dict(hip=0.23, tilt=65, legs=[(0, -90), (0, -90)], arms=[(27, 27), (27, 27)], box=(0.38, 0.62, 0.62)),
    "lean":   dict(hip=0.45, tilt=35, legs=[(-8, -5), (6, 3)], arms=[(40, 55), (50, 50)], box=(0.20, 0.55, 0.96)),
}


def _pt(origin, angle_deg, length):
    a = math.radians(angle_deg)
    return origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length


def rgb(c: str) -> tuple[int, int, int]:
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


@lru_cache(maxsize=16)
def gradient(colors: tuple, w: int, h: int) -> Image.Image:
    """Vertical gradient, top to bottom, lightly dithered so dark skies don't band."""
    stops = np.linspace(0, 1, len(colors))
    ys = np.linspace(0, 1, h)
    cols = np.stack([np.interp(ys, stops, [rgb(c)[i] for c in colors]) for i in range(3)], axis=1)
    noise = np.random.default_rng(0).random((h, w, 1), dtype=np.float32) * 2 - 1
    return Image.fromarray(np.clip(cols[:, None, :] + noise + 0.5, 0, 255).astype(np.uint8), "RGB")


class Canvas:
    def __init__(self, ss: int = 2, background=None, ink: str | None = None, img: Image.Image | None = None):
        self.ss = ss
        self.style = dict(STYLE)
        self.custom_bg = background is not None
        size = (W * ss, H * ss)
        if background is not None:
            stops = [color(c) for c in ([background] if isinstance(background, str) else background)]
            mean = [sum(rgb(c)[i] for c in stops) / len(stops) for i in range(3)]
            self.style["bg"] = "#%02x%02x%02x" % tuple(round(v) for v in mean)
            if 0.299 * mean[0] + 0.587 * mean[1] + 0.114 * mean[2] < 110:
                self.style.update(DARK)
            if img is None:
                img = gradient(tuple(stops), *size).copy() if len(stops) > 1 else Image.new("RGB", size, stops[0])
        if ink:
            self.style["ink"] = ink
        self.img = img if img is not None else Image.new("RGB", size, self.color("bg"))
        self.d = ImageDraw.Draw(self.img)

    def color(self, c: str | None, default="ink") -> str:
        c = c or default
        return self.style.get(c, c)

    @contextmanager
    def blended(self, bbox, alpha: float):
        """Whatever is drawn inside the block lands at `alpha` opacity (bbox None = whole frame)."""
        if bbox is None:
            box = (0, 0, *self.img.size)
        else:
            box = (max(0, int(self.s(bbox[0]))), max(0, int(self.s(bbox[1]))),
                   min(self.img.width, int(self.s(bbox[2])) + 1), min(self.img.height, int(self.s(bbox[3])) + 1))
        visible = box[2] > box[0] and box[3] > box[1]
        before = self.img.crop(box) if visible else None
        yield
        if visible:
            self.img.paste(Image.blend(before, self.img.crop(box), max(0.0, min(1.0, alpha))), box[:2])

    def polygon(self, pts, fill):
        """Fill a polygon with a colour, or a vertical gradient when `fill` is a list of colours."""
        q = [(self.s(x), self.s(y)) for x, y in pts]
        if isinstance(fill, str):
            self.d.polygon(q, fill=self.color(fill))
            return
        x0, y0 = (int(math.floor(min(v[i] for v in q))) for i in (0, 1))
        x1, y1 = (int(math.ceil(max(v[i] for v in q))) + 1 for i in (0, 1))
        mask = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in q], fill=255)
        self.img.paste(gradient(tuple(self.color(c) for c in fill), *mask.size), (x0, y0), mask)

    def s(self, v):
        return v * self.ss

    def line(self, pts, col="ink", width=8):
        pts = [(self.s(x), self.s(y)) for x, y in pts]
        w = self.s(width)
        self.d.line(pts, fill=self.color(col), width=int(w), joint="curve")
        r = w / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=self.color(col))

    def circle(self, x, y, r, col="ink", width=8, fill=None):
        x, y, r = self.s(x), self.s(y), self.s(r)
        self.d.ellipse([x - r, y - r, x + r, y + r], outline=self.color(col), width=int(self.s(width)),
                       fill=self.color(fill) if fill else None)

    def text(self, txt, x, y, size=56, col="ink", anchor="mm", alpha=1.0):
        f = font(int(self.s(size)))
        fill = self.color(col)
        if alpha < 1 and self.custom_bg:  # real transparency: the text may sit on a filled shape
            if alpha > 0:
                l, tp, r, b = text_bbox(txt, x, y, size)
                with self.blended((l - 4, tp - 4, r + 4, b + 4), alpha):
                    self.text(txt, x, y, size, col, anchor)
            return
        if alpha < 1:
            fill = blend(fill, self.color("bg"), alpha)
        self.d.multiline_text((self.s(x), self.s(y)), txt, font=f, fill=fill, anchor=anchor, align="center",
                              spacing=int(self.s(size * 0.2)))

    def finish(self, view=None) -> Image.Image:
        if view:  # camera: (x0, y0, x1, y1) of the canvas fills the frame
            return self.img.resize((W, H), Image.LANCZOS, box=tuple(self.s(v) for v in view))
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
    if el.get("pose") == "walk" and el.get("_moving", True):
        # with "move", steps follow the distance covered so the feet don't skate
        phase = el["_walked"] / (0.39 * h) * math.pi if "_walked" in el else t * 6
        sw = math.sin(phase) * 25
        pose.update(lleg=-sw, rleg=sw, lu=sw * 0.8, ru=-sw * 0.8)
    elif el.get("pose") == "walk":
        pose = dict(POSES["stand"])
    elif el.get("pose") == "shiver":
        x += math.sin(t * 47) * h * 0.006
    lying, bent = el.get("pose") == "lie", BENT.get(el.get("pose"))
    if el.get("flip") and not lying:
        pose = {k: -v for k, v in pose.items()}
    k = ease(p)
    scale = 0.85 + 0.15 * k
    h *= scale
    col = el.get("color", "ink")
    dressed = any(el.get(k) for k in ("scarf", "coat", "hood", "sledge", "mask", "snowshoes"))
    w = max(3 if dressed else 6, h * 0.035)  # finer lines keep a tiny dressed figure readable
    hip = (x, y - h * 0.45)
    neck = (x, y - h * 0.80)
    head_r = h * 0.1 * el.get("head", 1)
    coat = el.get("coat")
    hood = coat if el.get("hood") is True else el.get("hood")
    if lying:
        # x = middle of the body, y = the surface it lies on; head left, or right with flip
        side = 1 if el.get("flip") else -1
        lift = max(head_r * (1.35 if hood else 1) + w / 2, h * 0.14 if coat else 0)

        def place(pt):
            return x + side * (y - pt[1] - h * 0.5), y - lift + side * (pt[0] - x)
    elif bent:
        d, tilt = facing(el), math.radians(el.get("tilt", bent["tilt"]))
        hip = (x, y - h * bent["hip"])
        neck = (x, hip[1] - h * 0.35)

        def place(pt):
            dx, up = pt[0] - x, hip[1] - pt[1]
            return (x + dx * math.cos(tilt) + d * up * math.sin(tilt),
                    hip[1] - up * math.cos(tilt) + d * dx * math.sin(tilt))
    else:
        def place(pt):
            return pt
    swing = math.sin(el.get("_walked", 0) / (0.14 * h) * math.pi) * 18 if el.get("pose") == "crawl" else 0
    legs = []
    for i, leg in enumerate(("lleg", "rleg")):
        if bent:
            a, b = bent["legs"][i]
            knee = _pt(hip, d * (a + (swing if i else -swing)), h * 0.23)
            legs.append([hip, knee, _pt(knee, d * b, h * 0.23)])
        else:
            knee = _pt(hip, pose[leg], h * 0.23)
            legs.append([place(hip), place(knee), place(_pt(knee, pose[leg] * 0.6, h * 0.23))])
    if el.get("snowshoes") and not lying and el.get("pose") not in ("kneel", "crouch", "crawl", "sit"):
        wood = el["snowshoes"] if isinstance(el["snowshoes"], str) else "#C9A06A"
        for q in legs:
            fx, fy = q[2]
            cv.line([(fx - h * 0.06, fy + w * 0.5), (fx + h * 0.06, fy + w * 0.5)], wood, w * 1.3)
    if el.get("sledge") and not lying:
        _sledge(cv, el, x, y, h, hip, col, w)
    for q in legs:
        cv.line(q, col, w)
    cv.line([place(hip), place(neck)], col, w)
    if coat:
        hem = hip[1] + h * (0.03 if bent or el.get("pose") == "sit" else 0.1)
        body = [place(q) for q in ((x - h * 0.06, neck[1] + h * 0.01), (x + h * 0.06, neck[1] + h * 0.01),
                                   (x + h * 0.12, hem), (x - h * 0.12, hem))]
        cv.polygon(body, coat)
        cv.line([*body, body[0]], col, w * 0.5)
    shoulder = (x, neck[1] + h * 0.05)
    for up, low in (("lu", "ll"), ("ru", "rl")):
        start = (x + (-1 if up == "lu" else 1) * h * 0.045, shoulder[1]) if coat else shoulder
        if bent:  # arm angles are absolute: the torso leans, the arms still reach where they should
            i = 0 if up == "lu" else 1
            a, b = bent["arms"][i]
            arm = [place(start)]
            arm.append(_pt(arm[0], d * (a + (-swing if i else swing) * 0.7), h * 0.2))
            if el.get("pose") == "crawl":  # the hand meets the ground
                b = math.degrees(math.acos(max(0.0, min(1.0, (y - arm[1][1]) / (h * 0.2)))))
            arm.append(_pt(arm[1], d * b, h * 0.2))
        else:
            elbow = _pt(start, pose[up], h * 0.2)
            arm = [place(start), place(elbow), place(_pt(elbow, pose[low], h * 0.2))]
        if coat:  # sleeve with a thin outline, and a mitten
            cv.line(arm, col, w * 2.3)
            cv.line(arm, coat, w * 1.4)
            cv.circle(*arm[-1], w * 1.05, width=0, fill=col)
        else:
            cv.line(arm, col, w)
    head = place((x, neck[1] - head_r))
    if bent:  # the head stays more upright than the back
        nx, ny = place(neck)
        head = nx + d * head_r * math.sin(tilt / 2), ny - head_r * math.cos(tilt / 2)
    ring = w * 0.7 if "head" in el else w  # a resized head gets a finer ring: more room for the face
    if hood:
        inside = el.get("hood_face", "bg")
        if inside == "clear":  # a ring, so whatever is behind the head shows through
            cv.circle(*head, head_r * 1.35, hood, head_r * 0.38)
            cv.circle(*head, head_r * 1.35, col, w * 0.5)
            cv.circle(*head, head_r, col, ring)
        else:
            cv.circle(*head, head_r * 1.35, col, w * 0.5, fill=hood)
            cv.circle(*head, head_r, col, ring, fill=inside)
    else:
        cv.circle(*head, head_r, col, ring)
    if el.get("scarf"):
        _scarf(cv, el, x, neck, h, t, place, hang=bool(bent))
    r = (head_r - ring) / 0.84  # keeps brows and mouth clear of the ring

    def on_head(u, v):
        return (head[0] + u * r, head[1] + v * r) if bent else place((x + u * r, neck[1] - head_r + v * r))
    _draw_face(cv, el, x, neck, h, head_r, r, w, col, on_head, lying, bent and facing(el))
    if el.get("mask") and r > 4:
        cloth = el["mask"] if isinstance(el["mask"], str) else "#8FA3C4"
        cv.polygon([on_head(0.86 * math.cos(i * math.pi / 14), 0.12 + 0.74 * math.sin(i * math.pi / 14))
                    for i in range(15)] + [on_head(0, 0.02)], cloth)


def _draw_face(cv: Canvas, el, x, neck, h, head_r, r, w, col, on_head, lying, looking):
    if not el.get("face", True):
        return
    mood = el.get("mood", "sleep" if lying else "smile")
    if mood in FACES or lying or looking:
        if r > 7:  # a bent figure looks the way it faces
            _face(cv, mood, lambda u, v: on_head(u + 0.14 * (looking or 0), v), r, col)
    elif h > 150:
        ex = head_r * 0.35
        cy = neck[1] - head_r * 1.1
        for dx in (-ex, ex):
            cv.circle(x + dx, cy, h * 0.006 + 1, col, w * 0.6, fill=col)
        my = neck[1] - head_r * 0.6
        if mood == "smile":
            cv.d.arc([cv.s(x - ex), cv.s(my - ex * 0.8), cv.s(x + ex), cv.s(my + ex * 0.5)], 20, 160,
                     fill=cv.color(col), width=int(cv.s(w * 0.6)))
        elif mood == "surprised":
            cv.circle(x, my, ex * 0.4, col, w * 0.6)


# Faces in head units: (0, 0) = middle of the head, 1 = about its radius, y down.
# "lines" are mirrored strokes for the right side (brows, eyes), "mouth" is drawn once.
FACES = {
    "worried": dict(eye=0.10, lines=[[(0.60, -0.30), (0.20, -0.52)]],
                    mouth=[(-0.28, 0.46), (-0.10, 0.36), (0.10, 0.44), (0.28, 0.36)]),
    "sad":     dict(eye=0.10, lines=[[(0.58, -0.30), (0.22, -0.46)]], tear=True,
                    mouth=[(-0.34, 0.58), (-0.18, 0.41), (0, 0.35), (0.18, 0.41), (0.34, 0.58)]),
    "scared":  dict(ring=0.20, lines=[[(0.56, -0.52), (0.24, -0.62)]], open=(0.20, 0.24)),
    "tired":   dict(lines=[[(0.18, -0.10), (0.56, -0.02)], [(0.24, 0.12), (0.46, 0.16)]],
                    mouth=[(-0.20, 0.50), (0.20, 0.50)]),
    "pained":  dict(lines=[[(0.58, -0.32), (0.20, -0.12), (0.58, 0.06)]],
                    mouth=[(-0.36, 0.52), (-0.18, 0.36), (0, 0.52), (0.18, 0.36), (0.36, 0.52)]),
    "sleep":   dict(lines=[[(0.18, -0.08), (0.28, 0.01), (0.44, 0.01), (0.54, -0.08)]],
                    mouth=[(-0.14, 0.42), (0, 0.47), (0.14, 0.42)]),
}
# the older moods, used here only for a lying or bent figure
LYING_FACES = {
    "smile": dict(eye=0.10, mouth=[(-0.32, 0.34), (-0.16, 0.48), (0, 0.52), (0.16, 0.48), (0.32, 0.34)]),
    "surprised": dict(eye=0.10, open=(0.14, 0.16)),
}


def _face(cv: Canvas, mood: str, at, r: float, col):
    f = FACES.get(mood) or LYING_FACES.get(mood) or dict(eye=0.10)
    w = max(2.6, r * 0.12)
    for side in (-1, 1):
        if "eye" in f:
            cv.circle(*at(side * 0.38, -0.10), max(2.2, r * f["eye"]), width=0, fill=col)
        if "ring" in f:
            cv.circle(*at(side * 0.38, -0.14), r * f["ring"] + w / 2, col, w * 0.8)
            cv.circle(*at(side * 0.38, -0.14), max(1.4, r * 0.07), width=0, fill=col)
        for ln in f.get("lines", [])[:None if r > 20 else 1]:  # no fine extras on small heads
            cv.line([at(side * u, v) for u, v in ln], col, w)
    if f.get("mouth"):
        cv.line([at(u, v) for u, v in f["mouth"]], col, w)
    if f.get("open"):
        rx, ry = f["open"]
        cv.polygon([at(rx * math.cos(i * math.pi / 12), 0.48 + ry * math.sin(i * math.pi / 12)) for i in range(24)], col)
    if f.get("tear"):
        cv.line([at(0.44, 0.14), at(0.44, 0.28)], "#7FC4F5", w * 1.4)


def _scarf(cv: Canvas, el, x, neck, h, t, place, hang=False):
    """A wrap at the neck and one loose end: it hangs, or streams behind while the figure moves."""
    col, y = el["scarf"], neck[1] + h * 0.012
    end = blend(cv.color(col), "#000000", 0.8)
    if el.get("_moving"):
        back = -facing(el)
        tail = [(x + back * h * u, y + h * (0.02 + 0.10 * u + 0.022 * math.sin(t * 9 - u * 16)))
                for u in (0.04, 0.10, 0.16, 0.22, 0.28)]
    else:
        s = -1 if el.get("flip") else 1
        tail = [(x + s * h * 0.045, y), (x + s * h * 0.065, y + h * 0.10), (x + s * h * 0.055, y + h * 0.19)]
    if hang:  # leaning body: the loose end still falls straight down
        nx, ny = place((x, y))
        tail = [(nx + qx - x, ny + qy - y) for qx, qy in tail]
    else:
        tail = [place(q) for q in tail]
    cv.line(tail, end, max(5, h * 0.045))
    cv.line([place((x - h * 0.05, y)), place((x + h * 0.05, y))], col, max(6, h * 0.06))


def _sledge(cv: Canvas, el, x, y, h, hip, col, w):
    """Small loaded sledge on a rope behind the figure."""
    d = -facing(el)

    def at(u, v):
        return x + d * h * u, y - h * v
    cv.line([(hip[0], hip[1]), at(0.62, 0.10)], col, max(2, w * 0.35))
    wood = "#A87B4F"
    for q in (0.72, 1.02):
        cv.line([at(q, 0.02), at(q, 0.10)], wood, w * 0.6)
    load = el["sledge"] if isinstance(el["sledge"], str) else "#7C8FA8"
    cv.polygon([at(0.68, 0.12), at(1.08, 0.12), at(1.06, 0.27), at(0.71, 0.27)], load)
    cv.line([at(0.82, 0.13), at(0.82, 0.26)], col, w * 0.35)
    cv.line([at(0.96, 0.13), at(0.96, 0.26)], col, w * 0.35)
    cv.line([at(0.62, 0.11), at(1.12, 0.11)], wood, w * 0.7)
    cv.line([at(0.56, 0.09), at(0.62, 0.02), at(1.14, 0.02)], wood, w * 0.7)


def facing(el) -> int:
    """1 = travelling right, -1 = left. Without a move, `flip` turns it to the left."""
    return el.get("_dir") or (-1 if el.get("flip") else 1)


def figure_box(el):
    """Area a standing or sitting stickman covers, with its bigger head, hood or sledge."""
    x, y, h, head = el["x"], el["y"], el.get("h", 320), el.get("head", 1)
    top = y - h * (0.8 + 0.2 * head + (0.035 * head if el.get("hood") else 0)) if head != 1 or el.get("hood") else y - h
    left = right = h * 0.3
    if el.get("pose") in BENT:
        back, front, high = BENT[el["pose"]]["box"]
        top = y - h * (high + 0.2 * (head - 1) + (0.035 * head if el.get("hood") else 0))
        left, right = (h * back, h * front) if facing(el) > 0 else (h * front, h * back)
    if el.get("sledge"):
        left, right = (h * 1.18, right) if facing(el) > 0 else (left, h * 1.18)
    return x - left, top, x + right, y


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
        with cv.blended((x0, y0, x1, y1), k * el.get("fill_opacity", 1)):
            cv.polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], el["fill"])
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
    if len(pts) > 1 and w > 0:
        cv.line(pts, col, w)
    if el.get("label"):
        cv.text(el["label"], (x0 + x1) / 2, (y0 + y1) / 2, el.get("size", 48), col, alpha=ease(p * 1.5 - 0.5))


def draw_circle(cv: Canvas, el: dict, p: float, t: float):
    k = ease(p)
    if k <= 0:
        return
    x, y, r = el["x"], el["y"], el["r"]
    col, w = el.get("color", "ink"), el.get("width", 8)
    if el.get("fill"):
        with cv.blended((x - r, y - r, x + r, y + r), k * el.get("fill_opacity", 1)):
            cv.d.ellipse([cv.s(x - r), cv.s(y - r), cv.s(x + r), cv.s(y + r)], fill=cv.color(el["fill"]))
    if w > 0:
        cv.d.arc([cv.s(x - r), cv.s(y - r), cv.s(x + r), cv.s(y + r)], -90, -90 + 360 * k, fill=cv.color(col),
                 width=int(cv.s(w)))
    if el.get("label"):
        cv.text(el["label"], x, y, el.get("size", 44), col, alpha=ease(p * 1.5 - 0.5))


def draw_path(cv: Canvas, el: dict, p: float, t: float):
    pts = _curved(el)
    n = max(2, int(round(1 + (len(pts) - 1) * ease(p))))
    cv.line(pts[:n], el.get("color", "ink"), el.get("width", 8))


def draw_image(cv: Canvas, el: dict, p: float, t: float):
    im = Image.open(el["path"]).convert("RGBA")
    w = int(cv.s(el.get("w", im.width)))
    im = im.resize((w, int(im.height * w / im.width)))
    a = im.getchannel("A").point(lambda v: int(v * ease(p)))
    im.putalpha(a)
    cv.img.paste(im, (int(cv.s(el["x"]) - im.width / 2), int(cv.s(el["y"]) - im.height / 2)), im)


# ---------- colour-scene elements (filled shapes, light, water, weather)
def draw_polygon(cv: Canvas, el: dict, p: float, t: float):
    pts = el["points"]
    if el.get("round"):  # start mid-edge so every corner gets rounded
        mid = [(a + b) / 2 for a, b in zip(pts[0], pts[1])]
        pts = _curved({**el, "points": [mid, *pts[1:], pts[0], mid]})
    if el.get("fill"):
        cv.polygon(pts, el["fill"])
    if el.get("color") and el.get("width", 6) > 0:
        cv.line([*pts, pts[0]], el["color"], el.get("width", 6))


@lru_cache(maxsize=32)
def _glow_mask(spec: str, ss: int):
    """Soft mask, built small and blurred, then enlarged. Returns (mask, left, top) in canvas pixels."""
    el = json.loads(spec)
    q, spread = 4, el["spread"]
    x0, y0, x1, y1 = el["core"]
    pad = spread * 2.5
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    size = (max(1, int((x1 - x0) / q)), max(1, int((y1 - y0) / q)))
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    if el.get("points"):
        d.line([((x - x0) / q, (y - y0) / q) for x, y in el["points"]], fill=255,
               width=max(1, round(el["width"] / q)), joint="curve")
    else:
        inner = [pad / q, pad / q, size[0] - pad / q, size[1] - pad / q]
        (d.ellipse if el["round"] else d.rectangle)(inner, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(spread / q))
    return m.resize((int((x1 - x0) * ss), int((y1 - y0) * ss)), Image.BICUBIC), int(x0 * ss), int(y0 * ss)


def draw_glow(cv: Canvas, el: dict, p: float, t: float):
    """Soft light around a point (x, y, r), a rectangle (xy) or a line (points)."""
    spec = {"spread": el.get("spread", 40), "round": "r" in el}
    if "points" in el:
        spec.update(points=el["points"], width=el.get("width", 30), core=_bounds(el["points"]))
    elif "xy" in el:
        spec["core"] = el["xy"]
    else:
        r = el["r"] * 0.5
        spec.update(core=[el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r], spread=el.get("spread", el["r"] * 0.4))
    mask, left, top = _glow_mask(json.dumps(spec), cv.ss)
    k = el.get("strength", 0.6) * ease(p)
    cv.img.paste(cv.color(el.get("color"), "accent"), (left, top), mask.point([round(v * k) for v in range(256)]))


@lru_cache(maxsize=64)
def _rounded(pts: tuple, radius: float):
    """Polyline with its corners rounded, and the running length at every point."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        r = min(radius, la / 2, lc / 2)
        if r < 1:
            out.append(b)
            continue
        s, e = ([b[i] + (o[i] - b[i]) * r / n for i in (0, 1)] for o, n in ((a, la), (c, lc)))
        for j in range(9):
            u = j / 8
            out.append(tuple((1 - u) ** 2 * s[i] + 2 * u * (1 - u) * b[i] + u * u * e[i] for i in (0, 1)))
    out.append(pts[-1])
    q = np.array(out, dtype=float)
    return q, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])


def _curved(el: dict):
    """The element's points, with soft corners when it has a `round` radius."""
    if not el.get("round"):
        return el["points"]
    return [tuple(q) for q in _rounded(tuple(map(tuple, el["points"])), el["round"])[0]]


def _section(q, length, a: float, b: float):
    """The part of a polyline between distances a and b."""
    keep = (length > a) & (length < b)
    ends = [(np.interp(v, length, q[:, 0]), np.interp(v, length, q[:, 1])) for v in (a, b)]
    return [ends[0], *map(tuple, q[keep]), ends[1]]


def draw_flow(cv: Canvas, el: dict, p: float, t: float):
    """Flowing water in a pipe: a line with bright dashes travelling along it."""
    q, length = _rounded(tuple(map(tuple, el["points"])), el.get("round", 30))
    total, end = length[-1], length[-1] * ease(p)
    if end < 1:
        return
    w = el.get("width", 16)
    c1, c2 = cv.color(el.get("color"), "accent"), el.get("color_end")
    if c2:  # cools along the way
        c2, step = cv.color(c2), 24
        cv.line(_section(q, length, 0, min(end, 2)), c1, w)
        for a in np.arange(0, end, step):  # flat-ended pieces, slightly overlapping, so the edge stays smooth
            piece = _section(q, length, a, min(end, a + step + 2))
            cv.d.line([(cv.s(x), cv.s(y)) for x, y in piece], fill=blend(c2, c1, a / total), width=int(cv.s(w)),
                      joint="curve")
        cv.line(_section(q, length, max(0, end - 2), end), blend(c2, c1, end / total), w)
    else:
        cv.line(_section(q, length, 0, end), c1, w)
    speed = el.get("speed", 140)
    if speed:
        dash, period = el.get("dash", 26), el.get("gap", 90) + el.get("dash", 26)
        for a in np.arange((t * speed) % period - period, end, period):
            s, e = max(0, a), min(end, a + dash)
            if e - s > 1:
                cv.line(_section(q, length, s, e), el.get("dash_color", "#FFE0BF"), w * 0.38)


def draw_water(cv: Canvas, el: dict, p: float, t: float):
    """A container filled to `level` (0-1), rising or falling when level is [from, to]."""
    x0, y0, x1, y1 = el["xy"]
    level = _level(el, t)
    if level <= 0:
        return
    top, amp = y1 - (y1 - y0) * level, el.get("wave", 4)
    xs = np.linspace(x0, x1, max(2, int((x1 - x0) / 12)))
    surf = [(x, min(y1, max(y0, top + amp * math.sin(x / 38 + t * 2.4)))) for x in xs]
    cv.polygon([*surf, (x1, y1), (x0, y1)], el.get("color", "accent"))
    if el.get("surface"):
        cv.line(surf, el["surface"], 4)


def _level(el, t):
    lv = el.get("level", 1)
    if isinstance(lv, (int, float)):
        return lv
    return lv[0] + (lv[1] - lv[0]) * span(t, el["start"], el["end"])


@lru_cache(maxsize=32)
def _scatter(seed: int, n: int):
    return np.random.default_rng(seed).random((n, 4))


def draw_stars(cv: Canvas, el: dict, p: float, t: float):
    x0, y0, x1, y1 = el.get("xy", [0, 0, W, H * 0.6])
    for a, b, c, d in _scatter(el.get("seed", 1), el.get("count", 90)):
        r = (0.9 + 1.7 * c ** 3) * el.get("size", 1)
        cv.circle(x0 + a * (x1 - x0), y0 + b * (y1 - y0), r, width=0,
                  fill=blend(cv.color(el.get("color", "#E8EEFF")), cv.color("bg"), 0.35 + 0.65 * d))


def draw_snow(cv: Canvas, el: dict, p: float, t: float):
    """Falling flakes. `floor` = [[x, y], ...] (left to right): flakes stop at that line."""
    x0, y0, x1, y1 = el.get("xy", [0, 0, W, H])
    floor = np.array(el["floor"], dtype=float) if el.get("floor") else None
    col, bg = cv.color(el.get("color", "#DCE6F7")), cv.color("bg")
    for a, b, c, d in _scatter(el.get("seed", 2), el.get("count", 70)):
        near = 0.35 + 0.65 * c
        x = x0 + (a * (x1 - x0) + el.get("drift", 14) * near * t + math.sin(t * 1.1 + d * 6.3) * 9) % (x1 - x0)
        y = y0 + (b * (y1 - y0) + el.get("speed", 70) * near * t) % (y1 - y0)
        if floor is not None and y > np.interp(x, floor[:, 0], floor[:, 1]):
            continue
        cv.circle(x, y, el.get("size", 4) * near, width=0, fill=blend(col, bg, 0.3 + 0.7 * near))


@lru_cache(maxsize=1)
def _puff():
    y, x = np.mgrid[-1:1:96j, -1:1:96j]
    return Image.fromarray((np.clip(1 - np.hypot(x, y), 0, 1) ** 1.5 * 255).astype(np.uint8), "L")


def draw_steam(cv: Canvas, el: dict, p: float, t: float):
    """Soft puffs rising from (x, y) over height h, drifting within about w."""
    n, h, w = el.get("puffs", 12), el.get("h", 160), el.get("w", 60)
    for i, (a, b, c, _) in enumerate(_scatter(el.get("seed", 3), n)):
        u = (t * el.get("speed", 45) / h + i / n) % 1
        size = int(cv.s(el.get("size", 34) * (0.6 + u) * (0.8 + 0.4 * c)))
        k = el.get("strength", 0.35) * math.sin(math.pi * u) * ease(p)
        if size < 1 or k <= 0:
            continue
        x = el["x"] + (a - 0.5) * w * 0.5 + math.sin(u * 4 + b * 6.3) * w * 0.5 * u
        m = _puff().resize((size * 2, size * 2), Image.BILINEAR).point([round(v * k) for v in range(256)])
        cv.img.paste(cv.color(el.get("color", "#E8EEF6")), (int(cv.s(x)) - size, int(cv.s(el["y"] - u * h)) - size), m)


# ---------- time, movement and transparency shared by all elements
def span(t, start, end) -> float:
    """0 before start, 1 after end, linear in between."""
    return 1.0 if t >= end else max(0.0, (t - start) / (end - start))


def _bounds(pts):
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def moved(el: dict, t: float) -> dict:
    """The element where it is at time t. `move` times are already seconds here."""
    if not el.get("move"):
        return el
    dx = dy = walked = 0.0
    moving, heading = False, 0
    for m in el["move"]:
        k = span(t, m["start"], m["end"])
        if m.get("ease"):
            k = k * k * (3 - 2 * k)
        dx, dy = dx + m["by"][0] * k, dy + m["by"][1] * k
        walked += math.hypot(*m["by"]) * k
        moving |= m["start"] <= t < m["end"]
        if m["by"][0] and (t >= m["start"] or not heading):  # latest leg started, or the first one to come
            heading = 1 if m["by"][0] > 0 else -1
    out = {**el, "_walked": walked, "_moving": moving, "_dir": heading}
    if "x" in el:
        out["x"], out["y"] = el["x"] + dx, el["y"] + dy
    if "xy" in el:
        x0, y0, x1, y1 = el["xy"]
        out["xy"] = [x0 + dx, y0 + dy, x1 + dx, y1 + dy]
    if "points" in el:
        out["points"] = [[x + dx, y + dy] for x, y in el["points"]]
    for key in ("from", "to"):
        if key in el:
            out[key] = [el[key][0] + dx, el[key][1] + dy]
    return out


def paint_box(el: dict):
    """Generous area an element can paint on (None = anywhere)."""
    t = el["type"]
    if t in ("polygon", "path", "flow"):
        b = _bounds(el["points"])
    elif t in ("box", "water"):
        b = el["xy"]
    elif t == "circle":
        b = [el["x"] - el["r"], el["y"] - el["r"], el["x"] + el["r"], el["y"] + el["r"]]
    elif t == "stickman":
        h = el.get("h", 320)
        f = figure_box(el)
        b = [min(el["x"] - h * 0.6, f[0]), min(el["y"] - h * 1.1, f[1]), max(el["x"] + h * 0.6, f[2]), el["y"] + h * 0.1]
    elif t in ("stars", "snow") and "xy" in el:
        b = el["xy"]
    else:
        return None
    pad = el.get("width", 8) + 6
    return b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad


def animating(el: dict, p: float, t: float) -> bool:
    """Does this element look different on the next frame?"""
    if p < 1 or el["type"] in CONTINUOUS or el.get("pose") == "shiver":
        return True
    if el.get("move") and any(m["start"] <= t <= m["end"] + 0.1 for m in el["move"]):
        return True
    if el["type"] == "water":
        return el.get("wave", 4) > 0 or (isinstance(el.get("level", 1), list) and el["start"] <= t <= el["end"] + 0.1)
    if el["type"] == "flow":
        return el.get("speed", 140) != 0
    return el.get("pose") == "walk" and not el.get("move")


def draw_element(cv: Canvas, el: dict, p: float, t: float):
    el = moved(el, t)
    alpha = el.get("opacity", 1) * (ease(p) if el["type"] in FADES_IN else 1)
    if alpha >= 1:
        DRAW[el["type"]](cv, el, p, t)
    elif alpha > 0:
        with cv.blended(paint_box(el), alpha):
            DRAW[el["type"]](cv, el, p, t)


DRAW = {"stickman": draw_stickman, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image,
        "polygon": draw_polygon, "glow": draw_glow, "flow": draw_flow, "water": draw_water, "stars": draw_stars,
        "snow": draw_snow, "steam": draw_steam}
CONTINUOUS = {"spark", "snow", "steam"}  # always animating
FADES_IN = {"polygon", "water", "stars", "snow"}  # appear by fading in over `dur`
