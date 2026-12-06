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
    "hold":        dict(lu=-28, ll=-10, ru=30, rl=100, lleg=-12, rleg=12),   # right hand out to the side (clipboard)
    # Ep8: acting poses. reach = right arm out forward at hand height (holding a card); tap = same, forearm angled
    # down-forward and pressing (small oscillation); surprised = both arms up a little; smug = left arm down, right
    # hand on hip.
    "reach":       dict(lu=-28, ll=-10, ru=70, rl=95, lleg=-12, rleg=12),
    "tap":         dict(lu=-28, ll=-10, ru=72, rl=80, lleg=-12, rleg=12),
    "surprised":   dict(lu=-62, ll=-105, ru=62, rl=105, lleg=-14, rleg=14),
    "smug":        dict(lu=-28, ll=-10, ru=58, rl=-35, lleg=-10, rleg=14),
}
POSE_MOOD = {"surprised": "surprised", "smug": "smug"}   # default face of the new poses (old poses keep "smile")
ANIMATED_POSES = {"walk", "tap"}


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
    if el.get("pose") == "tap":
        pose["rl"] = 80 + math.sin(t * 9) * 9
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
    if el.get("shadow"):
        _shadow(cv, x, y, h)
    props = el.get("props") or []
    if "hoodie" in props:
        _hoodie_back(cv, x, neck, head_r, h, col)
    if "apron" in props:
        _apron(cv, x, neck, hip, h, col)
    cv.line([hip, neck], col, w)
    if el.get("head_fill") or "hoodie" in props:
        cv.circle(x, neck[1] - head_r, head_r, col, w, fill=el.get("head_fill") or "#F1E6CF")
    else:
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
    if el.get("face", True) and h > 150 and (el.get("big_eyes") or el.get("pose") in POSE_MOOD
                                             or el.get("mood") in ("smug", "meh")):
        _face_rich(cv, el, x, neck, head_r, h, w, col, t)
    elif el.get("face", True) and h > 150:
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
    for pr in props:
        _prop_front(cv, pr, el, x, neck, head_r, h, w, col, t)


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


def draw_pip(cv: Canvas, el: dict, p: float, t: float):
    """Pip, the little traveller: an orange spark with a round face and a tiny ink backpack.
    Keys like spark: x, y, r, pulse, spin; plus mood ('smile'|'surprised'|'none'), flip (backpack side)."""
    x, y, r = el["x"], el["y"], el.get("r", 40)
    k = ease(p)
    pulse = 1 + 0.08 * math.sin(t * 5) if el.get("pulse", True) else 1
    rr = r * k * pulse
    sgn = -1 if el.get("flip") else 1
    n = el.get("rays", 8)
    for i in range(n):
        a = i * 2 * math.pi / n + t * 0.5 * el.get("spin", 1)
        inner, outer = rr * 0.62, rr * (1.0 if i % 2 == 0 else 0.82)
        cv.line([(x + math.cos(a) * inner, y + math.sin(a) * inner), (x + math.cos(a) * outer, y + math.sin(a) * outer)],
                "accent", max(4, r * 0.13))
    cv.circle(x, y, rr * 0.55, "accent", 2, fill="accent")
    # backpack
    bw, bh = rr * 0.4, rr * 0.62
    bx = x - sgn * rr * 0.66
    cv.d.rounded_rectangle([cv.s(bx - bw / 2), cv.s(y - bh * 0.4), cv.s(bx + bw / 2), cv.s(y + bh * 0.7)],
                           radius=cv.s(bw * 0.3), outline=color("ink"), width=int(cv.s(max(3, r * 0.07))),
                           fill=color("bg"))
    ew = max(2.5, rr * 0.065)
    for dx in (-0.2, 0.2):
        cv.circle(x + dx * rr + sgn * rr * 0.06, y - rr * 0.1, rr * 0.075, "ink", 1, fill="ink")
    mood = el.get("mood", "smile")
    if mood == "smile":
        cv.d.arc([cv.s(x - rr * 0.16 + sgn * rr * 0.06), cv.s(y - rr * 0.02), cv.s(x + rr * 0.16 + sgn * rr * 0.06),
                  cv.s(y + rr * 0.22)], 15, 165, fill=color("ink"), width=int(cv.s(ew)))
    elif mood == "surprised":
        cv.circle(x + sgn * rr * 0.06, y + rr * 0.15, rr * 0.06, "ink", ew)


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
    if el.get("fill"):  # optional solid fill (e.g. eyes, drops); fades in with the draw-in
        cv.circle(x, y, r * k, col, 1, fill=el["fill"])
    cv.d.arc([cv.s(x - r), cv.s(y - r), cv.s(x + r), cv.s(y + r)], -90, -90 + 360 * k, fill=color(col),
             width=int(cv.s(w)))
    if el.get("label"):
        cv.text(el["label"], x, y, el.get("size", 44), col, alpha=ease(p * 1.5 - 0.5))


def draw_path(cv: Canvas, el: dict, p: float, t: float):
    pts = el["points"]
    if el.get("closed") and pts[0] != pts[-1]:
        pts = list(pts) + [pts[0]]
    n = max(2, int(round(1 + (len(pts) - 1) * ease(p))))
    if el.get("fill") and n >= 3:  # optional solid fill of the drawn part (hides lines behind a shape)
        cv.d.polygon([(cv.s(x), cv.s(y)) for x, y in pts[:n]], fill=color(el["fill"]))
    cv.line(pts[:n], el.get("color", "ink"), el.get("width", 8))


# ---------- pictures ("image" element) ----------
# Keys: path (absolute, or relative to the episode folder e.g. work/images/x.jpg), x, y (centre of the picture),
# w, optional h (cover-crop, aspect kept; default = natural aspect), caption, credit, frame (default true),
# tone ("natural" | "ink"), highlight [x0,y0,x1,y1] (fractions of the picture) + highlight_shape ("box"|"ellipse"),
# at/dur (fade-in), move (like any element).
IMAGE_ROOT: Path | None = None   # episode folder; set by render_scenes
IMG_PAD, IMG_BORDER, IMG_CAP_SIZE, IMG_CREDIT_SIZE = 16, 5, 30, 20
MAT = "#FCFAF5"                  # off-white mat, a touch lighter than the background


class ImageError(Exception):
    pass


def set_image_root(root) -> None:
    global IMAGE_ROOT
    IMAGE_ROOT = Path(root) if root else None
    _img_info.cache_clear()
    _image_layer.cache_clear()


def image_path(el_or_path) -> Path:
    p = Path(el_or_path["path"] if isinstance(el_or_path, dict) else el_or_path)
    if not p.is_absolute() and IMAGE_ROOT is not None:
        p = IMAGE_ROOT / p
    return p


def image_file(el: dict) -> Path:
    """Resolved path of the picture; raises ImageError naming the file when it is missing/unreadable."""
    if "path" not in el:
        raise ImageError("image element has no 'path'")
    p = image_path(el)
    if not p.is_file():
        raise ImageError(f"image file not found: {p} (given as {el['path']!r})")
    return p


@lru_cache(maxsize=256)
def _img_info(path: str, mtime: int, size: int):
    try:
        with Image.open(path) as im:
            return im.size
    except Exception as e:  # noqa: BLE001
        raise ImageError(f"cannot read image file {path}: {e}")


def image_size(el: dict) -> tuple[int, int]:
    p = image_file(el)
    st = p.stat()
    return _img_info(str(p), st.st_mtime_ns, st.st_size)


def image_layout(el: dict) -> dict:
    """Geometry in 1920x1080 space: picture rect, outer frame rect, caption/credit text, total bbox."""
    iw, ih = image_size(el)
    w = float(el.get("w", min(iw, 700)))
    h = float(el.get("h") or w * ih / iw)
    x, y = el["x"], el["y"]
    pic = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    pad = IMG_PAD if el.get("frame", True) else 0
    outer = (pic[0] - pad, pic[1] - pad, pic[2] + pad, pic[3] + pad)
    boxes = [outer]
    cap = cred = None
    ty = outer[3]
    if el.get("caption"):
        size = el.get("caption_size", IMG_CAP_SIZE)
        cap = (str(el["caption"]), x, ty + 12 + size * 0.6, size)
        boxes.append(text_bbox(*cap))
        ty = boxes[-1][3]
    if el.get("credit"):
        cred = (str(el["credit"]), x, ty + 8 + IMG_CREDIT_SIZE * 0.6, IMG_CREDIT_SIZE)
        boxes.append(text_bbox(*cred))
    bb = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    return {"pic": pic, "outer": outer, "caption": cap, "credit": cred, "bbox": bb, "w": w, "h": h}


def _toned(im: Image.Image, tone: str) -> Image.Image:
    """RGBA picture -> RGBA in the requested tone (alpha kept)."""
    if tone == "natural":
        return im
    if tone != "ink":
        raise ImageError(f"unknown tone {tone!r} (use 'natural' or 'ink')")
    from PIL import ImageOps
    a = im.getchannel("A")
    flat = Image.new("RGB", im.size, "white")   # transparent parts count as white, not black, for the contrast stretch
    flat.paste(im, mask=a)
    g = ImageOps.autocontrast(flat.convert("L"), cutoff=1)
    out = ImageOps.colorize(g, black=color("ink"), white=color("bg"), mid=blend(color("ink"), color("bg"), 0.55))
    out = out.convert("RGBA")
    out.putalpha(a)
    return out


@lru_cache(maxsize=16)
def _image_layer(path: str, mtime: int, size: int, ss: int, spec: str):
    """Opaque-ish RGBA layer of the whole picture block (frame, picture, caption, credit, highlight) plus the
    top-left of the layer in canvas pixels. Cached: only the fade changes between frames."""
    import json as _json
    el = _json.loads(spec)
    L = image_layout(el)
    pad = 6
    ox, oy = int((L["bbox"][0] - pad) * ss), int((L["bbox"][1] - pad) * ss)
    ex, ey = int((L["bbox"][2] + pad) * ss) + 1, int((L["bbox"][3] + pad) * ss) + 1
    layer = Image.new("RGBA", (ex - ox, ey - oy), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    S = lambda v, o: int(round(v * ss)) - o
    framed = el.get("frame", True)
    px0, py0, px1, py1 = L["pic"]
    pw, ph = max(1, int(round((px1 - px0) * ss))), max(1, int(round((py1 - py0) * ss)))
    with Image.open(path) as src:
        im = src.convert("RGBA")
    scale = max(pw / im.width, ph / im.height)                       # cover
    im = im.resize((max(pw, round(im.width * scale)), max(ph, round(im.height * scale))), Image.LANCZOS)
    l, t = (im.width - pw) // 2, (im.height - ph) // 2
    im = _toned(im.crop((l, t, l + pw, t + ph)), el.get("tone", "natural"))
    if framed:
        ox0, oy0, ox1, oy1 = L["outer"]
        d.rounded_rectangle([S(ox0, ox), S(oy0, oy), S(ox1, ox), S(oy1, oy)], radius=int(18 * ss),
                            fill=MAT, outline=color("ink"), width=int(IMG_BORDER * ss))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(8 * ss), fill=255)
        im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), mask))
    layer.alpha_composite(im, (S(px0, ox), S(py0, oy)))
    if el.get("highlight"):
        hx0, hy0, hx1, hy1 = el["highlight"]
        r = (px0 + hx0 * (px1 - px0), py0 + hy0 * (py1 - py0), px0 + hx1 * (px1 - px0), py0 + hy1 * (py1 - py0))
        hw = int(el.get("highlight_width", 6) * ss)
        if el.get("highlight_shape", "box") == "ellipse":
            d.ellipse([S(r[0], ox), S(r[1], oy), S(r[2], ox), S(r[3], oy)], outline=color("accent"), width=hw)
        else:
            d.rounded_rectangle([S(r[0], ox), S(r[1], oy), S(r[2], ox), S(r[3], oy)], radius=int(6 * ss),
                                outline=color("accent"), width=hw)
    for key, col in (("caption", blend(color("ink"), color("bg"), 0.7)), ("credit", color("muted"))):
        if L[key]:
            txt, tx, ty, tsz = L[key]
            d.multiline_text((S(tx, ox), S(ty, oy)), txt, font=font(int(tsz * ss)), fill=col, anchor="mm",
                             align="center", spacing=int(tsz * 0.2 * ss))
    return layer, ox, oy


def draw_image(cv: Canvas, el: dict, p: float, t: float):
    import json as _json
    path = image_file(el)
    st = path.stat()
    keys = ("w", "h", "caption", "caption_size", "credit", "frame", "tone", "highlight",
            "highlight_shape", "highlight_width", "path")
    spec = _json.dumps({"x": 0, "y": 0, **{k: el[k] for k in keys if k in el}}, sort_keys=True)  # drawn at 0,0, pasted at x,y (moves reuse the layer)
    layer, ox, oy = _image_layer(str(path), st.st_mtime_ns, st.st_size, cv.ss, spec)
    k = ease(p)
    if k < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * k)))
    cv.img.paste(layer, (ox + int(round(el["x"] * cv.ss)), oy + int(round(el["y"] * cv.ss))), layer)


# (the Ep8 helpers used above live in stickman_rich.py; they are bound at the bottom of this file)
DRAW = {"stickman": draw_stickman, "spark": draw_spark, "text": draw_text, "label": draw_text,
        "pip": draw_pip, "arrow": draw_arrow, "box": draw_box, "circle": draw_circle, "path": draw_path, "image": draw_image}
CONTINUOUS = {"spark", "pip"}  # always animating


# ---------- move tween (optional "move" key on any element) ----------
# "move": {"via": [[x,y],...] | "to": [x,y], "at": <time>, "dur": 1.0, "ease": "inout"|"linear"|"out",
#          "smooth": false, "r_to": <spark/circle radius at the end>}
# Waypoints are ABSOLUTE positions for the element's anchor (x,y; box: top-left; arrow: "from";
# path: first point). The anchor starts at its own position and visits each waypoint at constant speed
# (eased overall); the rest of the element is shifted by the same offset. "smooth" rounds the corners
# (Catmull-Rom), handy for hops.
def move_waypoints(el: dict) -> list[tuple[float, float]]:
    m = el["move"]
    wps = [tuple(w) for w in (m.get("via") or [m["to"]])]
    return [anchor(el)] + wps


def anchor(el: dict) -> tuple[float, float]:
    if "x" in el:
        return float(el["x"]), float(el["y"])
    if "xy" in el:
        return float(el["xy"][0]), float(el["xy"][1])
    if "from" in el:
        return float(el["from"][0]), float(el["from"][1])
    if "points" in el:
        return float(el["points"][0][0]), float(el["points"][0][1])
    raise ValueError(f"element type {el.get('type')!r} cannot move")


def _catmull(pts, u):
    """Point at fraction u (0-1, by segment index) along a Catmull-Rom spline through pts."""
    n = len(pts) - 1
    s = min(u * n, n - 1e-9)
    i = int(s)
    f = s - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
    return tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * f + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * f * f
                        + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * f ** 3) for k in (0, 1))


def _eased(m: dict, u: float) -> float:
    u = max(0.0, min(1.0, u))
    mode = m.get("ease", "inout")
    if mode == "inout":
        return u * u * (3 - 2 * u)
    if mode == "out":
        return ease(u)
    return u


def move_position(el: dict, u: float) -> tuple[float, float]:
    """Anchor position at raw progress u (0-1)."""
    m = el["move"]
    u = _eased(m, u)
    pts = move_waypoints(el)
    if m.get("smooth"):
        return _catmull(pts, u)
    lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total = sum(lens)
    if total == 0:
        return pts[0]
    left = u * total
    for (a, b), L in zip(zip(pts, pts[1:]), lens):
        if left <= L or (a, b) == (pts[-2], pts[-1]):
            f = left / L if L else 1.0
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        left -= L
    return pts[-1]


def moved(el: dict, u: float) -> dict:
    """Copy of el at move progress u, shifted and (for spark/circle) resized. Without "move": el itself."""
    if "move" not in el:
        return el
    ax, ay = anchor(el)
    px, py = move_position(el, u)
    e = shifted(el, px - ax, py - ay)
    r_to = el["move"].get("r_to")
    if r_to is not None and e.get("type") in ("spark", "circle", "pip"):
        r0 = el.get("r", 40)
        e["r"] = r0 + (r_to - r0) * _eased(el["move"], u)
    return e


def shifted(el: dict, dx: float, dy: float) -> dict:
    """Copy of el with all its coordinates shifted."""
    e = dict(el)
    if "x" in e:
        e["x"], e["y"] = e["x"] + dx, e["y"] + dy
    if "xy" in e:
        x0, y0, x1, y1 = e["xy"]
        e["xy"] = [x0 + dx, y0 + dy, x1 + dx, y1 + dy]
    if "from" in e:
        e["from"] = [e["from"][0] + dx, e["from"][1] + dy]
        e["to"] = [e["to"][0] + dx, e["to"][1] + dy]
    elif "to" in e and e.get("type") == "label":
        e["to"] = [e["to"][0] + dx, e["to"][1] + dy]
    if "points" in e:
        e["points"] = [[x + dx, y + dy] for x, y in e["points"]]
    return e


# ---------- Ep8: rich elements (scene_bg, title_card, caption_word, smoke, prop, ...) live in stickman_rich.py
import stickman_rich as _rich  # noqa: E402  (needs everything above to be defined)
_shadow, _hoodie_back, _apron = _rich.shadow, _rich.hoodie_back, _rich.apron
_face_rich, _prop_front = _rich.face_rich, _rich.prop_front
_rich.register(DRAW, CONTINUOUS)
