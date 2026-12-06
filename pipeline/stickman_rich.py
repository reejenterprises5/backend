"""Ep8 additions to the drawing library: richer faces and props for the stickman, plus the elements
scene_bg, title_card, caption_word, smoke, prop (card, terminal, phone, ... ), orbit, bar.

Everything is drawn in code (PIL), no downloaded art. Imported at the bottom of stickman.py, which binds the
helpers and registers the new element types in DRAW. All new keys are optional: scenes.json of older episodes
render exactly as before (tests/test_ep8_elements.py compares a render against a pre-change hash).

Colours: ink / off-white / orange stay the base. Scene tints (cream, dusk blue-grey) are only used inside rich
clips (scene_bg and the props drawn on top of it).
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import stickman as sm

INK, BG, ACC = "#222222", "#F7F4EC", "#FF7A1A"
GREEN, RED = "#2E9E5B", "#D64545"
PAPER = "#FCFAF5"
SKIN = "#F1E6CF"


# ---------------------------------------------------------------- small helpers
@lru_cache(maxsize=32)
def bold(size: int):
    from PIL import ImageFont
    for p in sm.FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return sm.font(size)


def rgb(c):
    c = sm.color(c)
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def blob(cv, x, y, rx, ry, col, a=1.0):
    """Soft alpha ellipse (smoke, shadows, glows)."""
    if a <= 0 or rx <= 0 or ry <= 0:
        return
    x0, y0 = int(cv.s(x - rx)), int(cv.s(y - ry))
    x1, y1 = int(cv.s(x + rx)) + 1, int(cv.s(y + ry)) + 1
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).ellipse([0, 0, x1 - x0 - 1, y1 - y0 - 1], fill=int(255 * min(1, a)))
    cv.img.paste(rgb(col), (x0, y0), m)


def poly(cv, pts, fill=None, outline=None, width=0):
    P = [(cv.s(x), cv.s(y)) for x, y in pts]
    if fill:
        cv.d.polygon(P, fill=sm.color(fill))
    if outline:
        cv.line(list(pts) + [pts[0]], outline, width)


def rect(cv, x0, y0, x1, y1, fill=None, outline=None, width=5, r=0):
    box = [cv.s(x0), cv.s(y0), cv.s(x1), cv.s(y1)]
    kw = dict(fill=sm.color(fill) if fill else None, outline=sm.color(outline) if outline else None,
              width=int(cv.s(width)) if outline else 0)
    if r:
        cv.d.rounded_rectangle(box, radius=int(cv.s(r)), **kw)
    else:
        cv.d.rectangle(box, **kw)


def ell(cv, x, y, rx, ry, fill=None, outline=None, width=4):
    cv.d.ellipse([cv.s(x - rx), cv.s(y - ry), cv.s(x + rx), cv.s(y + ry)],
                 fill=sm.color(fill) if fill else None, outline=sm.color(outline) if outline else None,
                 width=int(cv.s(width)) if outline else 0)


def shade(c, f):
    """Darker (f<1) or lighter (f>1) version of a colour."""
    r, g, b = rgb(c)
    if f <= 1:
        return "#%02x%02x%02x" % (round(r * f), round(g * f), round(b * f))
    f = f - 1
    return "#%02x%02x%02x" % (round(r + (255 - r) * f), round(g + (255 - g) * f), round(b + (255 - b) * f))


# ---------------------------------------------------------------- stickman helpers (called from draw_stickman)
def shadow(cv, x, y, h):
    blob(cv, x, y + 4, h * 0.26, h * 0.035, "#000000", 0.22)


def hoodie_back(cv, x, neck, head_r, h, col):
    """Hood behind the head and a dark hooded torso (the thief)."""
    hood = "#3B4252"
    ell(cv, x, neck[1] - head_r * 0.95, head_r * 1.42, head_r * 1.38, fill=hood, outline=INK, width=max(4, h * 0.012))
    sh = neck[1] + h * 0.05
    poly(cv, [(x - h * 0.13, sh), (x + h * 0.13, sh), (x + h * 0.12, sh + h * 0.30), (x - h * 0.12, sh + h * 0.30)],
         fill=hood, outline=INK, width=max(4, h * 0.012))


def apron(cv, x, neck, hip, h, col):
    top = neck[1] + h * 0.07
    poly(cv, [(x - h * 0.075, top), (x + h * 0.075, top), (x + h * 0.095, hip[1] + h * 0.11), (x - h * 0.095, hip[1] + h * 0.11)],
         fill="#E6C98F", outline=INK, width=max(3, h * 0.01))


def face_rich(cv, el, x, neck, head_r, h, w, col, t):
    """Faces for the Ep8 poses/moods: big_eyes (white eyes with pupils), smug (half-closed + smirk),
    meh (brows + flat mouth, for a shrug), surprised (wide eyes, O mouth)."""
    pose = el.get("pose", "stand")
    mood = el.get("mood") or POSE_MOOD_DEFAULT.get(pose, "smile")
    flip = -1 if el.get("flip") else 1
    big = bool(el.get("big_eyes"))
    ex = head_r * (0.42 if big else 0.36)
    cy = neck[1] - head_r * 1.08
    my = neck[1] - head_r * 0.5
    lw = max(3, w * 0.6)
    look = {"left": -1, "right": 1, "camera": 0}.get(el.get("look", "camera"), 0)
    er = head_r * (0.30 if mood != "surprised" else 0.36)
    for dx in (-ex, ex):
        if big or mood == "surprised":
            cv.circle(x + dx, cy, er, INK, max(2, w * 0.35), fill="#FFFFFF")
            pr = er * (0.55 if mood != "surprised" else 0.38)
            cv.circle(x + dx + look * er * 0.32, cy + er * 0.05, pr, INK, 1, fill=INK)
            cv.circle(x + dx + look * er * 0.32 - pr * 0.3, cy - pr * 0.35, max(1.5, pr * 0.3), "#FFFFFF", 1, fill="#FFFFFF")
        elif mood == "smug":
            ew = head_r * 0.22
            cv.line([(x + dx - ew, cy), (x + dx + ew, cy)], INK, lw)            # lid line
            cv.d.pieslice([cv.s(x + dx - ew), cv.s(cy), cv.s(x + dx + ew), cv.s(cy + ew * 1.5)], 0, 180, fill=sm.color(INK))
        else:
            cv.circle(x + dx, cy, h * 0.006 + 1, col, w * 0.6, fill=col)
    if mood == "smug":
        cv.line([(x - ex * 0.5, my + head_r * 0.06), (x + ex * 0.6, my - head_r * 0.02 * flip),
                 (x + ex * 1.0 * flip + ex * 0.2, my - head_r * 0.14)] if flip > 0 else
                [(x + ex * 0.5, my + head_r * 0.06), (x - ex * 0.6, my - head_r * 0.02), (x - ex * 1.2, my - head_r * 0.14)],
                INK, lw)
        cv.line([(x - ex * 1.5, cy - er * 1.5), (x - ex * 0.4, cy - er * 1.2)], INK, lw)
        cv.line([(x + ex * 0.4, cy - er * 1.3), (x + ex * 1.5, cy - er * 1.7)], INK, lw)
    elif mood == "meh":
        cv.line([(x - ex * 0.5, my + head_r * 0.08), (x + ex * 0.5, my + head_r * 0.08)], INK, lw)
        cv.line([(x - ex * 1.6, cy - er * 1.9), (x - ex * 0.4, cy - er * 2.5)], INK, lw)
        cv.line([(x + ex * 0.4, cy - er * 2.5), (x + ex * 1.6, cy - er * 1.9)], INK, lw)
    elif mood == "surprised":
        cv.circle(x, my + head_r * 0.12, head_r * 0.15, INK, lw, fill="#8A4B3A")
        cv.line([(x - ex * 1.5, cy - er * 1.9), (x - ex * 0.5, cy - er * 2.3)], INK, lw)
        cv.line([(x + ex * 0.5, cy - er * 2.3), (x + ex * 1.5, cy - er * 1.9)], INK, lw)
    elif mood == "smile":
        cv.d.arc([cv.s(x - ex), cv.s(my - ex * 0.8), cv.s(x + ex), cv.s(my + ex * 0.5)], 20, 160, fill=sm.color(INK),
                 width=int(cv.s(lw)))
    elif mood == "none":
        pass


POSE_MOOD_DEFAULT = {"surprised": "surprised", "smug": "smug"}


def prop_front(cv, pr, el, x, neck, head_r, h, w, col, t):
    flip = -1 if el.get("flip") else 1
    hy = neck[1] - head_r
    if pr == "cap":
        # crown (half disc over the top of the head) + a brim on the facing side
        cx, top = x, hy - head_r
        cv.d.pieslice([cv.s(cx - head_r * 1.02), cv.s(hy - head_r * 1.05), cv.s(cx + head_r * 1.02), cv.s(hy + head_r * 0.05)],
                      180, 360, fill=sm.color("#3B4A63"), outline=sm.color(INK), width=int(cv.s(max(3, w * 0.5))))
        cv.line([(cx - head_r * 0.2 * flip, hy - head_r * 0.5), (cx + head_r * 1.5 * flip, hy - head_r * 0.5)], INK,
                max(5, w * 1.1))
    elif pr == "mask":
        ex = head_r * 0.42
        cy = neck[1] - head_r * 1.08
        rect(cv, x - head_r * 0.98, cy - head_r * 0.30, x + head_r * 0.98, cy + head_r * 0.30, fill=INK, r=head_r * 0.2)
        for dx in (-ex, ex):          # eye holes
            cv.circle(x + dx, cy, head_r * 0.2, INK, 1, fill="#FFFFFF")
            cv.circle(x + dx - head_r * 0.03, cy, head_r * 0.09, INK, 1, fill=INK)
    elif pr == "hair":
        for i, dx in enumerate((-0.35, 0.0, 0.35)):
            sh = math.sin(t * 22 + i) * head_r * 0.12 if el.get("shiver") else 0
            bx = x + dx * head_r
            cv.line([(bx, hy - head_r * 0.98), (bx + sh + dx * head_r * 0.5, hy - head_r * 1.55)], INK, max(3, w * 0.8))


# ---------------------------------------------------------------- scene_bg
SCENES = {
    "shop": dict(top="#F6E8C3", bot="#E3C98F", vig=0.28),
    "night": dict(top="#161B2B", bot="#39425C", vig=0.4),
    "dusk_map": dict(top="#2C3752", bot="#5A6A8C", vig=0.35),
}


@lru_cache(maxsize=8)
def _bg_layer(preset: str, ss: int):
    conf = SCENES[preset]
    yy = np.linspace(0, 1, sm.H, dtype=np.float32)[:, None, None]
    top, bot = np.array(rgb(conf["top"]), np.float32), np.array(rgb(conf["bot"]), np.float32)
    arr = np.broadcast_to(top + (bot - top) * yy, (sm.H, sm.W, 3)).copy()
    im = Image.fromarray(arr.astype(np.uint8), "RGB").resize((sm.W * ss, sm.H * ss), Image.BILINEAR)
    cv = sm.Canvas(ss)
    cv.img = im
    cv.d = ImageDraw.Draw(im)
    {"shop": _shop, "night": _night, "dusk_map": _dusk_map}[preset](cv)
    # vignette: darken the corners, smoothly
    v = conf["vig"]
    gy, gx = np.mgrid[0:sm.H // 4, 0:sm.W // 4].astype(np.float32)
    r2 = ((gx / (sm.W / 4) - 0.5) * 2) ** 2 * 0.8 + ((gy / (sm.H / 4) - 0.5) * 2) ** 2
    m = Image.fromarray((np.clip(r2 / 1.8, 0, 1) ** 1.6 * v * 255).astype(np.uint8), "L").resize(im.size, Image.BICUBIC)
    im.paste((0, 0, 0), (0, 0), m)
    return im


def _shop(cv):
    rect(cv, 0, 0, 1920, 800, fill="#F2E1B6")                        # back wall
    for x in range(0, 1920, 160):                                       # faint wallpaper stripes
        rect(cv, x, 0, x + 80, 800, fill="#EEDCAE")
    rect(cv, 0, 790, 1920, 1080, fill="#C9A86E")                       # floor
    for i in range(6):
        cv.line([(0, 830 + i * 55), (1920, 830 + i * 55)], "#B8955C", 3)
    rect(cv, 0, 780, 1920, 800, fill="#A98A56")                        # skirting (dark edge)
    # shelf + jars behind the counter (right)
    for sy in (330, 500):
        rect(cv, 1180, sy, 1860, sy + 16, fill="#9B7648")
        rect(cv, 1180, sy + 16, 1860, sy + 24, fill="#7C5B34")
        for i, jx in enumerate(range(1220, 1830, 95)):
            jh = 70 + (i * 13) % 40
            col = ("#D9A560", "#9DB5A3", "#C97B5C", "#E8D49A")[i % 4]
            rect(cv, jx, sy - jh, jx + 62, sy, fill=col, outline="#6C5230", width=3, r=10)
            rect(cv, jx + 8, sy - jh - 12, jx + 54, sy - jh + 2, fill="#6C5230", r=4)
    # window on the left with a warm light
    rect(cv, 140, 250, 560, 640, fill="#BFD7D8", outline="#7C5B34", width=10, r=8)
    cv.line([(350, 250), (350, 640)], "#7C5B34", 8)
    cv.line([(140, 445), (560, 445)], "#7C5B34", 8)
    poly(cv, [(160, 640), (290, 270), (330, 270), (200, 640)], fill="#D5E6E4")
    # counter: lit top, darker front, darker end side
    rect(cv, 1180, 640, 1920, 668, fill="#EBD3A0", outline="#6C5230", width=4)             # top face (lit)
    rect(cv, 1180, 668, 1920, 940, fill="#B98F5A", outline="#6C5230", width=4)             # front
    rect(cv, 1180, 760, 1920, 940, fill="#A57C48")                                         # darker lower panel
    for i in range(1200, 1900, 120):
        rect(cv, i, 700, i + 90, 925, outline="#8C6738", width=4, r=6)
    # awning with scalloped edge and bunting
    for i, x in enumerate(range(0, 1920, 120)):
        c = "#E5AE55" if i % 2 == 0 else "#F8F0DA"
        rect(cv, x, 0, x + 120, 120, fill=c)
        cv.d.pieslice([cv.s(x), cv.s(60), cv.s(x + 120), cv.s(180)], 0, 180, fill=sm.color(c))
        cv.d.pieslice([cv.s(x), cv.s(60), cv.s(x + 120), cv.s(180)], 0, 180, outline=sm.color("#8C6738"), width=int(cv.s(3)))
    rect(cv, 0, 0, 1920, 36, fill="#C58B3B")
    cols = ("#C96F3B", "#5E7A8C", "#E7C36A", "#7C9A6B")
    pts = [(0, 215), (480, 270), (960, 285), (1440, 270), (1920, 215)]
    cv.line(pts, "#6C5230", 3)
    for i in range(0, 1920, 80):
        yl = np.interp(i, [p[0] for p in pts], [p[1] for p in pts])
        poly(cv, [(i, yl), (i + 52, yl + 4), (i + 26, yl + 56)], fill=cols[(i // 80) % 4], outline="#6C5230", width=3)


def _night(cv):
    rect(cv, 900, 0, 1920, 790, fill="#4A5068")                       # brick wall
    for row in range(0, 790, 52):
        off = 0 if (row // 52) % 2 == 0 else 60
        cv.line([(900, row), (1920, row)], "#2F3448", 4)
        for bx in range(900 + off, 1920, 120):
            cv.line([(bx, row), (bx, row + 52)], "#2F3448", 4)
    for i in range(14):                                                # a few lighter/darker bricks for texture
        bx = 900 + (i * 237) % 980
        by = (i * 131) % 740
        rect(cv, bx + 6, by + 6, bx + 108, by + 46, fill="#565D78" if i % 2 else "#3F455C")
    rect(cv, 0, 780, 1920, 1080, fill="#262B3D")                      # pavement
    poly(cv, [(0, 780), (1920, 780), (1920, 820), (0, 820)], fill="#3A4260")   # kerb, lit edge
    for i in range(0, 1920, 240):
        cv.line([(i, 900), (i + 120, 900)], "#323A55", 5)
    # lamp post and glow
    lx = 330
    for i in range(14):
        rr = 430 - i * 28
        blob(cv, lx + 60, 250, rr, rr, "#FFD98A", 0.028)
    poly(cv, [(lx + 60, 250), (lx - 180, 790), (lx + 300, 790)], fill=None)
    blob(cv, lx + 60, 800, 330, 46, "#FFD98A", 0.14)
    rect(cv, lx - 8, 250, lx + 8, 790, fill="#11141C")
    rect(cv, lx - 30, 770, lx + 30, 792, fill="#11141C")
    cv.line([(lx, 250), (lx + 60, 210)], "#11141C", 14)
    poly(cv, [(lx + 20, 210), (lx + 100, 210), (lx + 88, 250), (lx + 32, 250)], fill="#11141C")
    ell(cv, lx + 60, 262, 26, 14, fill="#FFE7A8")
    # a shuttered shop window on the wall (left of the wall) - a dark door
    rect(cv, 1280, 330, 1560, 790, fill="#1B2030", outline="#2F3448", width=6)
    rect(cv, 1300, 350, 1540, 560, fill="#27304A")


def _dusk_map(cv):
    for gx in range(-60, 1980, 300):                                   # city blocks
        for gy in range(-60, 1140, 300):
            rect(cv, gx + 20, gy + 20, gx + 280, gy + 280, fill="#3B4766", r=18)
            rect(cv, gx + 20, gy + 20, gx + 280, gy + 52, fill="#46547A", r=14)       # lit upper edge
            for k in range(3):
                rect(cv, gx + 48 + k * 78, gy + 90 + ((gx // 300 + gy // 300 + k) % 3) * 22, gx + 100 + k * 78,
                     gy + 160 + ((gx // 300 + gy // 300 + k) % 3) * 22, fill="#34405C", r=6)
    for gx in range(-60, 1980, 300):                                   # streets (lighter than the blocks)
        cv.line([(gx + 300, 0), (gx + 300, 1080)], "#6E7DA0", 4)
    for gy in range(-60, 1140, 300):
        cv.line([(0, gy + 300), (1920, gy + 300)], "#6E7DA0", 4)


def draw_scene_bg(cv, el, p, t):
    """A shaded full-frame background: preset 'shop' | 'night' | 'dusk_map' (gradient, vignette, lit props). Draw it first."""
    preset = el.get("preset", "shop")
    if preset not in SCENES:
        raise sm.ImageError(f"unknown scene_bg preset {preset!r} (use {', '.join(SCENES)})")
    layer = _bg_layer(preset, cv.ss)
    k = sm.ease(p / 1.0) if el.get("fade") else 1.0
    if k >= 1:
        cv.img.paste(layer, (0, 0))
    else:
        cv.img.paste(Image.blend(cv.img, layer, k), (0, 0))


# ---------------------------------------------------------------- title card, caption word
def _text_w(txt, size, fnt=bold):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    b = d.textbbox((0, 0), txt, font=fnt(size))
    return b[2] - b[0]


def title_layout(el):
    """Lines of words with the highlighted word marked; returns (lines, size, width, height)."""
    size = el.get("size", 92)
    hl = (el.get("highlight") or "").upper()
    lines = []
    for ln in str(el["text"]).split("\n"):
        lines.append([(w, w.upper().strip(".,!?") == hl and bool(hl)) for w in ln.split()])
    gap = size * 0.28
    widths = [sum(_text_w(w, size) for w, _ in ln) + gap * (len(ln) - 1) for ln in lines]
    pad_x, pad_y = size * 0.6, size * 0.42
    W_ = max(widths) + 2 * pad_x
    H_ = len(lines) * size * 1.18 + 2 * pad_y
    return lines, size, widths, W_, H_, gap


def title_bbox(el):
    lines, size, widths, W_, H_, gap = title_layout(el)
    return (el["x"] - W_ / 2, el["y"] - H_ / 2, el["x"] + W_ / 2, el["y"] + H_ / 2)


def draw_title_card(cv, el, p, t):
    """Bold title plate with ONE orange highlighted word that slams in (scale-down + settle). Keys: text ('\\n' for
    lines), highlight (the word), x, y, size (92), dark (true = ink plate with light text, for night scenes)."""
    lines, size, widths, W_, H_, gap = title_layout(el)
    k = min(1.0, p)
    if k <= 0:
        return
    sc = 1 + 0.55 * (1 - sm.ease(k * 1.6)) + (0.05 * math.sin(k * 9) * (1 - k) if k < 1 else 0)
    a = min(1.0, k * 3)
    # draw plate on its own canvas layer, then scale and alpha it
    ss = cv.ss
    lw, lh = int((W_ + 70) * ss), int((H_ + 70) * ss)
    layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = 35 * ss, 35 * ss
    dark = el.get("dark")
    fill = INK if dark else PAPER
    d.rounded_rectangle([ox + 12 * ss, oy + 14 * ss, ox + W_ * ss + 12 * ss, oy + H_ * ss + 14 * ss], radius=int(26 * ss),
                        fill=(0, 0, 0, 90))                                   # drop shadow
    d.rounded_rectangle([ox, oy, ox + W_ * ss, oy + H_ * ss], radius=int(26 * ss), fill=fill,
                        outline=sm.color(ACC if dark else INK), width=int(8 * ss))
    f = bold(int(size * ss))
    y = oy + (H_ * ss - len(lines) * size * 1.18 * ss) / 2 + size * 0.59 * ss
    for ln, wd in zip(lines, widths):
        x = ox + (W_ * ss - wd * ss) / 2
        for w_, hi in ln:
            ww = _text_w(w_, int(size * ss))
            col = ACC if hi else (BG if dark else INK)
            d.text((x, y), w_, font=f, fill=col, anchor="lm")
            if hi:
                d.line([(x, y + size * 0.52 * ss), (x + ww, y + size * 0.5 * ss)], fill=sm.color(ACC), width=int(7 * ss))
            x += ww + gap * ss
        y += size * 1.18 * ss
    if abs(sc - 1) > 1e-3:
        layer = layer.resize((max(1, int(lw * sc)), max(1, int(lh * sc))), Image.LANCZOS)
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    cx, cy = el["x"] * ss, el["y"] * ss
    cv.img.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)


def caption_bbox(el):
    size = el.get("size", 120)
    w_ = _text_w(el["text"], size)
    return (el["x"] - w_ / 2 - 20, el["y"] - size * 0.62, el["x"] + w_ / 2 + 20, el["y"] + size * 0.62)


def draw_caption_word(cv, el, p, t):
    """One burned-in caption word near the action: bold white with a thick ink outline and a pop. Keys: text, x, y,
    size (120), color (default white; 'accent' for the orange word), angle."""
    k = min(1.0, p)
    if k <= 0:
        return
    size = el.get("size", 120)
    sc = 1 + 0.45 * (1 - sm.ease(k * 1.5)) + (0.04 * math.sin(k * 10) * (1 - k) if k < 1 else 0)
    ss = cv.ss
    s_px = int(size * ss * sc)
    w_ = _text_w(el["text"], s_px)
    pad = int(40 * ss)
    layer = Image.new("RGBA", (w_ + 2 * pad, int(s_px * 1.5) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    col = el.get("color", "#FFFFFF")
    col = sm.color(col)
    d.text((layer.width / 2, layer.height / 2), el["text"], font=bold(s_px), fill=col, anchor="mm",
           stroke_width=int(size * 0.075 * ss * sc), stroke_fill=sm.color(INK))
    if el.get("angle"):
        layer = layer.rotate(el["angle"], expand=True, resample=Image.BICUBIC)
    cv.img.paste(layer, (int(el["x"] * ss - layer.width / 2), int(el["y"] * ss - layer.height / 2)), layer)


# ---------------------------------------------------------------- smoke
_PUFFS = [(-0.9, 0.0, 0.8), (0.0, -0.3, 1.0), (0.9, 0.05, 0.85), (-0.45, -0.75, 0.7), (0.5, -0.8, 0.75), (0.0, -1.4, 0.6)]


def draw_smoke(cv, el, p, t):
    """Puff of smoke: 6 grey blobs that grow, drift up and fade. Keys: x, y (base), r (puff size, 50), dur (1.2)."""
    k = min(1.0, p)
    if k <= 0 or k >= 1:
        return
    r = el.get("r", 50)
    for i, (dx, dy, s) in enumerate(_PUFFS):
        kk = max(0.0, min(1.0, (k - i * 0.04) / 0.9))
        grow = sm.ease(kk)
        a = 0.9 * (1 - kk ** 2.2)
        c = "#F2EFE8" if i % 2 else "#D5D1C6"
        blob(cv, el["x"] + dx * r * 1.1 * (0.5 + grow), el["y"] + dy * r * (0.6 + grow) - kk * r * 0.9,
             r * s * (0.35 + 0.95 * grow), r * s * (0.35 + 0.95 * grow) * 0.92, c, a)
        blob(cv, el["x"] + dx * r * 1.1 * (0.5 + grow) + r * 0.08, el["y"] + dy * r * (0.6 + grow) - kk * r * 0.9 + r * 0.1,
             r * s * (0.28 + 0.75 * grow), r * s * (0.28 + 0.75 * grow) * 0.8, "#BDB8AB", a * 0.35)


def smoke_bbox(el):
    r = el.get("r", 50)
    return (el["x"] - r * 2.4, el["y"] - r * 3.2, el["x"] + r * 2.4, el["y"] + r * 1.1)


# ---------------------------------------------------------------- orbit (dots running round a closed path)
def draw_orbit(cv, el, p, t):
    """Dots circulating on a closed polygon (electrons pushed round a loop). Keys: points, n (6), r (11), speed
    (px/s, 380), color (accent), fig (true = tiny round running figures with big eyes), osc (true = sloshes back and
    forth instead of going round, for alternating current)."""
    pts = [tuple(q) for q in el["points"]]
    pts = pts + [pts[0]]
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    n = el.get("n", 6)
    k = sm.ease(p)
    for i in range(n):
        if el.get("osc"):
            s = (i / n + 0.12 * math.sin(t * 5 * el.get("rate", 1))) % 1.0
        else:
            s = (i / n + t * el.get("speed", 380) / total) % 1.0
        d = s * total
        for (a, b), L in zip(zip(pts, pts[1:]), seg):
            if d <= L:
                f = d / L if L else 0
                x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                break
            d -= L
        r = el.get("r", 11) * k
        if el.get("fig"):
            _electron(cv, x, y, r, t + i * 0.3)
        else:
            cv.circle(x, y, r, el.get("color", "accent"), 1, fill=el.get("color", "accent"))


def _electron(cv, x, y, r, t):
    leg = math.sin(t * 14) * r * 0.5
    cv.line([(x - r * 0.3, y + r * 0.8), (x - r * 0.3 + leg, y + r * 1.6)], INK, max(3, r * 0.22))
    cv.line([(x + r * 0.3, y + r * 0.8), (x + r * 0.3 - leg, y + r * 1.6)], INK, max(3, r * 0.22))
    cv.circle(x, y, r, INK, max(3, r * 0.2), fill="#D9ECF7")
    for dx in (-0.35, 0.35):
        cv.circle(x + dx * r, y - r * 0.15, r * 0.24, INK, 1, fill="#FFFFFF")
        cv.circle(x + dx * r + r * 0.07, y - r * 0.15, r * 0.11, INK, 1, fill=INK)
    cv.line([(x - r * 0.25, y + r * 0.42), (x + r * 0.25, y + r * 0.42)], INK, max(2, r * 0.14))


# ---------------------------------------------------------------- bar (meter)
def draw_bar(cv, el, p, t):
    """Meter. Keys: xy [x0,y0,x1,y1] (vertical bar), f0, f1 (fill fraction at start/end of the draw-in), color."""
    x0, y0, x1, y1 = el["xy"]
    k = sm.ease(p)
    f = el.get("f0", 1.0) + (el.get("f1", el.get("f0", 1.0)) - el.get("f0", 1.0)) * k
    rect(cv, x0, y0, x1, y1, fill=PAPER, outline=INK, width=6, r=8)
    if f > 0:
        rect(cv, x0 + 6, y1 - 6 - (y1 - y0 - 12) * f, x1 - 6, y1 - 6, fill=el.get("color", "accent"), r=4)


# ---------------------------------------------------------------- props
CONT_KINDS = {"swing", "electron"}


def draw_prop(cv, el, p, t):
    kind = el["kind"]
    fn = PROPS.get(kind)
    if fn is None:
        raise sm.ImageError(f"unknown prop kind {kind!r} (use {', '.join(PROPS)})")
    k = sm.ease(p)
    if k <= 0:
        return
    fn(cv, el, k, t)


def _card(cv, el, k, t):
    w = el.get("w", 220) * (0.7 + 0.3 * k)
    h = w * 0.63
    x, y = el["x"], el["y"]
    rect(cv, x - w / 2 + 5, y - h / 2 + 7, x + w / 2 + 5, y + h / 2 + 7, fill="#00000030" if False else shade(BG, 0.82), r=w * 0.07)
    rect(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=el.get("fill", "#FBF8F0"), outline=INK, width=max(4, w * 0.025), r=w * 0.07)
    rect(cv, x - w * 0.38, y - h * 0.12, x - w * 0.22, y + h * 0.12, fill="#CFC8B8", outline=INK, width=max(2, w * 0.014), r=w * 0.015)
    for i in range(3):          # contactless symbol
        rr = w * (0.04 + 0.03 * i)
        cv.d.arc([cv.s(x + w * 0.2 - rr), cv.s(y - rr), cv.s(x + w * 0.2 + rr), cv.s(y + rr)], -50, 50, fill=sm.color(INK),
                 width=int(cv.s(max(2, w * 0.014))))
    cv.line([(x - w * 0.3, y + h * 0.3), (x + w * 0.1, y + h * 0.3)], "#BDB6A6", max(3, w * 0.025))
    if el.get("face"):          # eyes and a flat closed mouth (a card that cannot talk)
        for dx in (-0.1, 0.12):
            cv.circle(x + w * dx, y - h * 0.12, w * 0.05, INK, 3, fill="#FFFFFF")
            cv.circle(x + w * dx, y - h * 0.12, w * 0.02, INK, 1, fill=INK)
        cv.line([(x - w * 0.05, y + h * 0.1), (x + w * 0.1, y + h * 0.1)], INK, max(3, w * 0.02))
    if el.get("loop"):
        inset = w * 0.06
        pts = [(x - w / 2 + inset, y - h / 2 + inset), (x + w / 2 - inset, y - h / 2 + inset),
               (x + w / 2 - inset, y + h / 2 - inset), (x - w / 2 + inset, y + h / 2 - inset)]
        cv.line(pts + [pts[0]], "accent", max(4, w * 0.03))


def _terminal(cv, el, k, t):
    w = el.get("w", 220)
    h = w * 0.95
    x, y = el["x"], el["y"]                               # bottom centre of the base
    if el.get("glow"):
        for rr, a in ((1.7, 0.10), (1.35, 0.16), (1.05, 0.22)):
            blob(cv, x, y - h * 0.5, w * rr * 0.75, h * rr * 0.6, ACC, a)
    blob(cv, x, y + 3, w * 0.62, w * 0.07, "#000000", 0.2)
    body = [(x - w * 0.5, y), (x + w * 0.5, y), (x + w * 0.4, y - h), (x - w * 0.4, y - h)]
    poly(cv, body, fill="#4A505C", outline=INK, width=6)
    poly(cv, [(x + w * 0.5, y), (x + w * 0.4, y - h), (x + w * 0.31, y - h), (x + w * 0.4, y)], fill="#383D47")   # shaded side
    rect(cv, x - w * 0.32, y - h * 0.98, x + w * 0.32, y - h * 0.88, fill="#7C8493", r=8)                       # contactless pad
    state = el.get("screen", "idle")
    sc = {"idle": "#A9C6B0", "ok": "#7FD39B", "no": "#E58A8A", "pin": "#F2D58A"}[state]
    rect(cv, x - w * 0.3, y - h * 0.8, x + w * 0.3, y - h * 0.5, fill=sc, outline=INK, width=4, r=8)
    if state == "ok":
        cv.line([(x - w * 0.14, y - h * 0.64), (x - w * 0.04, y - h * 0.56), (x + w * 0.16, y - h * 0.74)], "#14532D", 7)
    elif state == "no":
        cv.line([(x - w * 0.1, y - h * 0.72), (x + w * 0.1, y - h * 0.58)], "#7F1D1D", 7)
        cv.line([(x + w * 0.1, y - h * 0.72), (x - w * 0.1, y - h * 0.58)], "#7F1D1D", 7)
    elif state == "pin":
        for i in range(el.get("dots", 4)):
            cv.circle(x - w * 0.17 + i * w * 0.115, y - h * 0.65, w * 0.03, INK, 1, fill=INK)
    for r_ in range(3):                                   # keypad
        for c_ in range(3):
            cv.circle(x - w * 0.15 + c_ * w * 0.15, y - h * 0.38 + r_ * h * 0.12, w * 0.032, "#C5CAD3", 1, fill="#C5CAD3")


def _phone(cv, el, k, t):
    w = el.get("w", 150)
    h = w * 1.9
    x, y = el["x"], el["y"]
    rect(cv, x - w / 2 + 6, y - h / 2 + 8, x + w / 2 + 6, y + h / 2 + 8, fill=shade(BG, 0.8), r=w * 0.16)
    rect(cv, x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill="#343A46", outline=INK, width=6, r=w * 0.16)
    rect(cv, x - w * 0.42, y - h * 0.44, x + w * 0.42, y + h * 0.42, fill=el.get("screen_fill", "#DCE8F0"), r=w * 0.08)
    if el.get("text"):
        cv.text(el["text"], x, y, el.get("size", 30), INK)


def _magnifier(cv, el, k, t):
    r = el.get("r", 80)
    x, y = el["x"], el["y"]
    ang = math.radians(45)
    hx, hy = x + math.cos(ang) * r * 2.1, y + math.sin(ang) * r * 2.1
    cv.line([(x + math.cos(ang) * r, y + math.sin(ang) * r), (hx, hy)], "#7C5B34", max(12, r * 0.2))
    blob(cv, x, y, r, r, "#FFFFFF", 0.28)
    cv.circle(x, y, r, INK, max(6, r * 0.1))


def _tick(cv, el, k, t):
    r = el.get("r", 36) * (0.5 + 0.5 * k)
    cv.circle(el["x"], el["y"], r, GREEN, 1, fill=GREEN)
    x, y = el["x"], el["y"]
    cv.line([(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], "#FFFFFF", max(5, r * 0.22))


def _cross(cv, el, k, t):
    r = el.get("r", 36) * (0.5 + 0.5 * k)
    x, y = el["x"], el["y"]
    cv.circle(x, y, r, RED, 1, fill=RED)
    for s in (-1, 1):
        cv.line([(x - r * 0.4, y - s * r * 0.4), (x + r * 0.4, y + s * r * 0.4)], "#FFFFFF", max(5, r * 0.22))


def _cat(cv, el, k, t):
    r = el.get("r", 70)
    x, y = el["x"], el["y"]                               # head centre
    fur = el.get("fill", "#E3B56F")
    if el.get("body", True):
        by = min(y + r * 3.2, el.get("clip_y", 1e9))
        rect(cv, x - r * 0.85, y + r * 0.7, x + r * 0.85, by, fill=fur, outline=INK, width=5, r=r * 0.35)
        rect(cv, x - r * 0.55, y + r * 1.2, x + r * 0.55, by, fill="#F3E8CC", r=r * 0.2) if by > y + r * 1.3 else None
    poly(cv, [(x - r * 0.95, y - r * 0.3), (x - r * 0.75, y - r * 1.35), (x - r * 0.15, y - r * 0.85)], fill=fur, outline=INK, width=5)
    poly(cv, [(x + r * 0.95, y - r * 0.3), (x + r * 0.75, y - r * 1.35), (x + r * 0.15, y - r * 0.85)], fill=fur, outline=INK, width=5)
    cv.circle(x, y, r, INK, 5, fill=fur)
    big = el.get("mood", "surprised") == "surprised"
    for dx in (-0.42, 0.42):
        cv.circle(x + dx * r, y - r * 0.12, r * (0.3 if big else 0.22), INK, 3, fill="#FFFFFF")
        cv.circle(x + dx * r, y - r * 0.12, r * (0.09 if big else 0.12), INK, 1, fill=INK)
    poly(cv, [(x - r * 0.08, y + r * 0.12), (x + r * 0.08, y + r * 0.12), (x, y + r * 0.24)], fill="#D77A7A")
    if big:
        cv.circle(x, y + r * 0.5, r * 0.13, INK, 3, fill="#7B3F3F")
    else:
        cv.line([(x - r * 0.2, y + r * 0.45), (x, y + r * 0.52), (x + r * 0.2, y + r * 0.45)], INK, 3)
    for s in (-1, 1):
        for dy in (0.1, 0.3):
            cv.line([(x + s * r * 0.55, y + r * dy), (x + s * r * 1.3, y + r * (dy - 0.1 + 0.2 * dy))], INK, 3)


def _coffee(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 80)
    poly(cv, [(x - w / 2, y - w * 0.8), (x + w / 2, y - w * 0.8), (x + w * 0.38, y), (x - w * 0.38, y)], fill="#F8F2E3", outline=INK, width=5)
    rect(cv, x - w * 0.5, y - w * 0.52, x + w * 0.5, y - w * 0.3, fill="#9B6B43")
    cv.d.arc([cv.s(x + w * 0.35), cv.s(y - w * 0.65), cv.s(x + w * 0.8), cv.s(y - w * 0.15)], -80, 80, fill=sm.color(INK), width=int(cv.s(5)))
    for dx in (-0.2, 0.15):
        cv.line([(x + dx * w, y - w * 0.95), (x + dx * w + 8, y - w * 1.15), (x + dx * w - 6, y - w * 1.35)], "#B8B2A2", 4)


def _lamp(cv, el, k, t):
    x, y, r = el["x"], el["y"], el.get("r", 36)
    on = el.get("on", True)
    if on:
        for rr, a in ((2.2, 0.12), (1.7, 0.2)):
            blob(cv, x, y, r * rr, r * rr, ACC, a)
    cv.circle(x, y, r, INK, 6, fill=ACC if on else "#D8D4C8")
    rect(cv, x - r * 0.5, y + r * 0.95, x + r * 0.5, y + r * 1.45, fill="#6B6F7A", outline=INK, width=4, r=4)
    if on:
        for a in range(-60, 61, 30):
            ar = math.radians(a - 90)
            cv.line([(x + math.cos(ar) * r * 1.3, y + math.sin(ar) * r * 1.3), (x + math.cos(ar) * r * 1.8, y + math.sin(ar) * r * 1.8)], ACC, 5)


def bubble_bbox(el):
    size = el.get("size", 40)
    l, t_, r, b = sm.text_bbox(el["text"], el["x"], el["y"], size)
    return (l - 26, t_ - 18, r + 26, b + 18)


def _bubble(cv, el, k, t):
    l, t_, r, b = bubble_bbox(el)
    rect(cv, l, t_, r, b, fill=el.get("fill", PAPER), outline=INK, width=5, r=26)
    tail = el.get("tail")
    if tail:
        tx, ty = tail
        bx = min(max(tx, l + 40), r - 40)
        by = b if ty > b else t_
        poly(cv, [(bx - 20, by - (3 if ty > b else -3)), (bx + 20, by - (3 if ty > b else -3)), (tx, ty)], fill=el.get("fill", PAPER))
        cv.line([(bx - 20, by), (tx, ty), (bx + 20, by)], INK, 5)
    cv.text(el["text"], el["x"], el["y"], el.get("size", 40), el.get("color", "ink"), alpha=min(1, k * 1.5))


def tag_bbox(el):
    return tuple(el["xy"])


def _tag(cv, el, k, t):
    x0, y0, x1, y1 = el["xy"]
    rect(cv, x0, y0, x1, y1, fill=el.get("fill", PAPER), outline=el.get("outline", INK), width=el.get("width", 5), r=18)
    cv.text(el["text"], (x0 + x1) / 2, (y0 + y1) / 2, el.get("size", 40), el.get("color", "ink"), alpha=min(1, k * 1.5))


def stamp_bbox(el):
    size = el.get("size", 72)
    w_ = _text_w(el["text"], size) + size * 0.8
    h_ = size * 1.5
    c = abs(math.cos(math.radians(el.get("angle", -12)))); s = abs(math.sin(math.radians(el.get("angle", -12))))
    bw, bh = w_ * c + h_ * s, w_ * s + h_ * c
    return (el["x"] - bw / 2, el["y"] - bh / 2, el["x"] + bw / 2, el["y"] + bh / 2)


def _stamp(cv, el, k, t):
    size = el.get("size", 72)
    ss = cv.ss
    col = sm.color(el.get("color", RED))
    w_ = _text_w(el["text"], size) + size * 0.8
    h_ = size * 1.5
    sc = 1 + 1.0 * (1 - sm.ease(min(1, k * 1.4)))
    layer = Image.new("RGBA", (int((w_ + 40) * ss), int((h_ + 40) * ss)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([20 * ss, 20 * ss, (20 + w_) * ss, (20 + h_) * ss], radius=int(10 * ss), outline=col, width=int(9 * ss),
                        fill=(255, 255, 255, 150))
    d.text((layer.width / 2, layer.height / 2), el["text"], font=bold(int(size * ss)), fill=col, anchor="mm")
    layer = layer.rotate(el.get("angle", -12), expand=True, resample=Image.BICUBIC)
    if sc > 1.001:
        layer = layer.resize((int(layer.width * sc), int(layer.height * sc)), Image.LANCZOS)
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * min(1, k * 2.5))))
    cv.img.paste(layer, (int(el["x"] * ss - layer.width / 2), int(el["y"] * ss - layer.height / 2)), layer)


def _keybox(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 120)
    cv.d.arc([cv.s(x - w * 0.28), cv.s(y - w * 0.62), cv.s(x + w * 0.28), cv.s(y - w * 0.05)], 180, 360, fill=sm.color(INK), width=int(cv.s(9)))
    rect(cv, x - w * 0.42, y - w * 0.25, x + w * 0.42, y + w * 0.4, fill="#D9C27A", outline=INK, width=5, r=10)
    cv.circle(x, y + w * 0.02, w * 0.07, INK, 1, fill=INK)
    cv.line([(x, y + w * 0.05), (x, y + w * 0.22)], INK, 7)


def _chip(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 200)
    for i in range(5):
        o = -w * 0.32 + i * w * 0.16
        for s in (-1, 1):
            rect(cv, x + o - w * 0.035, y + s * w * 0.5 - (w * 0.1 if s < 0 else 0), x + o + w * 0.035, y + s * w * 0.5 + (0 if s < 0 else w * 0.1), fill="#B9B5A9")
            rect(cv, x + s * w * 0.5 - (w * 0.1 if s < 0 else 0), y + o - w * 0.035, x + s * w * 0.5 + (0 if s < 0 else w * 0.1), y + o + w * 0.035, fill="#B9B5A9")
    if el.get("awake"):
        blob(cv, x, y, w * 0.9, w * 0.9, ACC, 0.16)
    rect(cv, x - w / 2, y - w / 2, x + w / 2, y + w / 2, fill="#3D4352", outline=INK, width=6, r=w * 0.08)
    rect(cv, x - w / 2 + 8, y - w / 2 + 8, x + w / 2 - 8, y - w / 2 + 22, fill="#4F566A", r=4)
    if el.get("face"):
        for dx in (-0.2, 0.2):
            cv.circle(x + dx * w, y - w * 0.08, w * 0.09, INK, 3, fill="#FFFFFF")
            cv.circle(x + dx * w, y - w * 0.08, w * 0.04, INK, 1, fill=INK)
        if el.get("mood", "smile") == "smile":
            cv.d.arc([cv.s(x - w * 0.18), cv.s(y + w * 0.02), cv.s(x + w * 0.18), cv.s(y + w * 0.28)], 20, 160, fill=sm.color("#FFFFFF"), width=int(cv.s(6)))
    elif el.get("awake"):
        cv.circle(x, y, w * 0.16, "#FFFFFF", 1, fill=ACC)


def _coil(cv, el, k, t):
    x, y, r = el["x"], el["y"], el.get("r", 100)
    sq = el.get("squash", 0.35)
    pts = []
    for i in range(0, 361 * 4, 8):
        a = math.radians(i)
        rr = r * (0.2 + 0.8 * i / (361 * 4))
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * sq))
    cv.line(pts, el.get("color", "ink"), 6)


def _house(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 260)           # bottom centre
    lit = el.get("lit", False)
    if lit:
        blob(cv, x, y - w * 0.35, w * 1.0, w * 0.8, ACC, 0.16)
    rect(cv, x - w / 2, y - w * 0.55, x + w / 2, y, fill="#7C86A5" if not lit else "#8C90A8", outline=INK, width=6)
    rect(cv, x + w * 0.3, y - w * 0.55, x + w / 2, y, fill="#5E6888")                       # shaded side
    poly(cv, [(x - w * 0.58, y - w * 0.55), (x + w * 0.58, y - w * 0.55), (x, y - w * 0.95)], fill="#45506F", outline=INK, width=6)
    rect(cv, x + w * 0.22, y - w * 1.05, x + w * 0.4, y - w * 0.62, fill="#9AA2BC", outline=INK, width=5)   # chimney = capacitor
    for dx in (-0.25, 0.1):
        rect(cv, x + dx * w - w * 0.08, y - w * 0.42, x + dx * w + w * 0.08, y - w * 0.22, fill=ACC if lit else "#2A3248", outline=INK, width=4, r=4)
    rect(cv, x - w * 0.08, y - w * 0.25, x + w * 0.0, y, fill="#2A3248")


def _swing(cv, el, k, t):
    x, y, ln = el["x"], el["y"], el.get("len", 330)          # pivot at the top bar
    amp = el.get("amp", 22)
    a = math.radians(amp * math.sin(t * el.get("rate", 2.2)))
    sx, sy = x + math.sin(a) * ln, y + math.cos(a) * ln
    cv.line([(x - 150, y + 420), (x - 110, y), (x + 110, y), (x + 150, y + 420)], INK, 10)
    for dx in (-26, 26):
        cv.line([(x + dx * 0.4, y), (sx + dx, sy)], INK, 4)
    cv.line([(sx - 40, sy), (sx + 40, sy)], INK, 12)
    # kid sitting on the seat, leaning with the swing
    kid = math.sin(t * el.get("rate", 2.2) + 0.5) * 6
    cv.line([(sx, sy - 6), (sx + kid, sy - 84)], INK, 7)
    cv.circle(sx + kid * 1.1, sy - 112, 26, INK, 6, fill="#F1E6CF")
    cv.circle(sx + kid * 1.1 - 8, sy - 116, 4, INK, 1, fill=INK)
    cv.circle(sx + kid * 1.1 + 8, sy - 116, 4, INK, 1, fill=INK)
    cv.line([(sx, sy - 6), (sx + 46, sy - 8), (sx + 38, sy + 52)], INK, 7)
    cv.line([(sx + kid * 0.4, sy - 60), (sx - 28, sy - 30)], INK, 6)


def _pile(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 300)
    cols = ("#C9955A", "#B7C2A5", "#D9B26B", "#9CB1C2")
    boxes = [(-0.5, 0, 0.5, 0.45), (-0.4, 0.45, 0.15, 0.85), (0.0, 0.45, 0.5, 0.78), (-0.2, 0.85, 0.35, 1.2)]
    for i, (a, b, c, d) in enumerate(boxes):
        rect(cv, x + a * w, y - d * w * 0.8, x + c * w, y - b * w * 0.8, fill=cols[i % 4], outline=INK, width=5, r=6)
        cv.line([(x + (a + c) / 2 * w, y - d * w * 0.8), (x + (a + c) / 2 * w, y - b * w * 0.8)], "#8C6738", 5)


def _bank(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 300)
    poly(cv, [(x - w * 0.55, y - w * 0.65), (x + w * 0.55, y - w * 0.65), (x, y - w * 1.0)], fill="#C8C2B2", outline=INK, width=6)
    for i in range(4):
        cx = x - w * 0.36 + i * w * 0.24
        rect(cv, cx - w * 0.05, y - w * 0.62, cx + w * 0.05, y - w * 0.08, fill="#EDE8DA", outline=INK, width=4)
    rect(cv, x - w * 0.58, y - w * 0.08, x + w * 0.58, y, fill="#A9A394", outline=INK, width=5)
    cv.text("BANK", x, y - w * 0.76, int(w * 0.13), INK)


def _desk(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 360)
    rect(cv, x - w / 2, y - w * 0.3, x + w / 2, y, fill="#B98F5A", outline=INK, width=6)
    rect(cv, x - w / 2 - 14, y - w * 0.36, x + w / 2 + 14, y - w * 0.28, fill="#EBD3A0", outline=INK, width=5)


def _electron_prop(cv, el, k, t):
    _electron(cv, el["x"], el["y"], el.get("r", 26), t)


PROPS = {"card": _card, "terminal": _terminal, "phone": _phone, "magnifier": _magnifier, "tick": _tick, "cross": _cross,
         "cat": _cat, "coffee": _coffee, "lamp": _lamp, "bubble": _bubble, "tag": _tag, "stamp": _stamp,
         "keybox": _keybox, "chip": _chip, "coil": _coil, "house": _house, "swing": _swing, "pile": _pile,
         "bank": _bank, "desk": _desk, "electron": _electron_prop}


def _zip(cv, el, k, t):
    """Zip: the orange squiggle (one wiggle of the field) with two eyes. Keys: w (130), squeeze (0-0.6: flattens it),
    mood (smile|surprised|grin)."""
    w = el.get("w", 130) * (0.6 + 0.4 * k)
    x, y = el["x"], el["y"] + math.sin(t * 4) * 5
    sq = 1 - el.get("squeeze", 0)
    amp = w * 0.22 * sq
    pts = [(x - w / 2 + w * i / 24, y + math.sin(i / 24 * 2 * math.pi * 1.5 + 0.4) * amp) for i in range(25)]
    cv.line(pts, ACC, max(8, w * 0.17))
    ey = y - w * 0.04 * sq
    for dx in (-0.1, 0.1):
        cv.circle(x + dx * w, ey, w * 0.07, INK, 3, fill="#FFFFFF")
        cv.circle(x + dx * w, ey, w * 0.03, INK, 1, fill=INK)
    mood = el.get("mood", "smile")
    if mood == "surprised":
        cv.circle(x, y + w * 0.12 * sq, w * 0.04, INK, 3)
    else:
        cv.d.arc([cv.s(x - w * 0.07), cv.s(y + w * 0.02 * sq), cv.s(x + w * 0.07), cv.s(y + w * 0.14 * sq + 4)], 20, 160, fill=sm.color(INK), width=int(cv.s(4)))


def _magnet(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 160)
    h = w * 0.4
    rect(cv, x - w / 2, y - h / 2, x, y + h / 2, fill="#D64545", outline=INK, width=5)
    rect(cv, x, y - h / 2, x + w / 2, y + h / 2, fill="#4A78C2", outline=INK, width=5)
    cv.text("N" if not el.get("flip") else "S", x - w / 4, y, int(h * 0.6), "#FFFFFF")
    cv.text("S" if not el.get("flip") else "N", x + w / 4, y, int(h * 0.6), "#FFFFFF")


def _wifi(cv, el, k, t):
    x, y, r = el["x"], el["y"], el.get("r", 100)
    for i in (1, 2, 3):
        rr = r * i / 3
        cv.d.arc([cv.s(x - rr), cv.s(y - rr), cv.s(x + rr), cv.s(y + rr)], 225, 315, fill=sm.color(INK), width=int(cv.s(max(8, r * 0.1))))
    cv.circle(x, y, r * 0.07, INK, 1, fill=INK)


def _plug(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 120)
    rect(cv, x - w / 2, y - w * 0.3, x + w / 2, y + w * 0.3, fill="#D8D4C8", outline=INK, width=6, r=14)
    for dx in (-0.2, 0.2):
        rect(cv, x + dx * w - 7, y - w * 0.55, x + dx * w + 7, y - w * 0.3, fill=INK)
    cv.line([(x, y + w * 0.3), (x, y + w * 0.5), (x + w * 0.5, y + w * 0.7)], INK, 8)


def _plant(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 220)
    for dx in (-0.22, 0.22):
        poly(cv, [(x + dx * w - w * 0.13, y), (x + dx * w + w * 0.13, y), (x + dx * w + w * 0.08, y - w * 0.4), (x + dx * w - w * 0.08, y - w * 0.4)],
             fill="#D8D4C8", outline=INK, width=5)
        for i in range(3):
            blob(cv, x + dx * w + (i - 1) * w * 0.05, y - w * 0.52 - i * w * 0.07 - (t * 8 % 12), w * (0.08 + i * 0.02), w * (0.06 + i * 0.02), "#BDB8AB", 0.7 - i * 0.15)
    rect(cv, x - w * 0.5, y - w * 0.08, x + w * 0.5, y, fill="#A9A394", outline=INK, width=4)


def _headphones(cv, el, k, t):
    x, y, w = el["x"], el["y"], el.get("w", 300)
    cv.d.arc([cv.s(x - w / 2), cv.s(y - w / 2), cv.s(x + w / 2), cv.s(y + w / 2)], 180, 360, fill=sm.color(INK), width=int(cv.s(w * 0.05)))
    for s_ in (-1, 1):
        rect(cv, x + s_ * w / 2 - w * 0.09, y - w * 0.06, x + s_ * w / 2 + w * 0.09, y + w * 0.2, fill=ACC if el.get("accent") else "#4A505C", outline=INK, width=5, r=w * 0.05)


PROPS.update({"zip": _zip, "magnet": _magnet, "wifi": _wifi, "plug": _plug, "plant": _plant, "headphones": _headphones})
CONT_KINDS.update({"zip", "plant"})


def prop_bbox(el):
    k = el["kind"]
    x, y = el.get("x", 0), el.get("y", 0)
    if k == "card":
        w = el.get("w", 220)
        return (x - w / 2 - 6, y - w * 0.315 - 6, x + w / 2 + 8, y + w * 0.315 + 10)
    if k == "terminal":
        w = el.get("w", 220)
        return (x - w * 0.52, y - w * 0.95 - 4, x + w * 0.52, y + 6)
    if k == "phone":
        w = el.get("w", 150)
        return (x - w / 2 - 4, y - w * 0.95 - 4, x + w / 2 + 10, y + w * 0.95 + 12)
    if k == "magnifier":
        r = el.get("r", 80)
        return (x - r - 6, y - r - 6, x + r * 2.1 * 0.72 + r * 0.2, y + r * 2.1 * 0.72 + r * 0.2)
    if k in ("tick", "cross"):
        r = el.get("r", 36)
        return (x - r, y - r, x + r, y + r)
    if k == "cat":
        r = el.get("r", 70)
        return (x - r * 1.4, y - r * 1.4, x + r * 1.4, y + (r * 3.2 if el.get("body", True) else r * 1.1))
    if k == "coffee":
        w = el.get("w", 80)
        return (x - w * 0.55, y - w * 1.4, x + w * 0.85, y)
    if k == "lamp":
        r = el.get("r", 36)
        return (x - r * 1.8, y - r * 1.8, x + r * 1.8, y + r * 1.5)
    if k == "bubble":
        return bubble_bbox(el)
    if k == "tag":
        return tag_bbox(el)
    if k == "stamp":
        return stamp_bbox(el)
    if k == "keybox":
        w = el.get("w", 120)
        return (x - w * 0.45, y - w * 0.65, x + w * 0.45, y + w * 0.42)
    if k == "chip":
        w = el.get("w", 200)
        return (x - w * 0.62, y - w * 0.62, x + w * 0.62, y + w * 0.62)
    if k == "coil":
        r = el.get("r", 100)
        return (x - r, y - r * el.get("squash", 0.35), x + r, y + r * el.get("squash", 0.35))
    if k == "house":
        w = el.get("w", 260)
        return (x - w * 0.58, y - w * 1.05, x + w * 0.58, y)
    if k == "swing":
        ln = el.get("len", 330)
        return (x - 150, y, x + 150, y + 420)
    if k == "pile":
        w = el.get("w", 300)
        return (x - w * 0.5, y - w * 0.96, x + w * 0.5, y)
    if k == "bank":
        w = el.get("w", 300)
        return (x - w * 0.58, y - w, x + w * 0.58, y)
    if k == "desk":
        w = el.get("w", 360)
        return (x - w / 2 - 14, y - w * 0.36, x + w / 2 + 14, y)
    if k == "electron":
        r = el.get("r", 26)
        return (x - r, y - r, x + r, y + r * 1.6)
    if k == "zip":
        w = el.get("w", 130)
        return (x - w * 0.55, y - w * 0.4, x + w * 0.55, y + w * 0.4)
    if k == "magnet":
        w = el.get("w", 160)
        return (x - w / 2, y - w * 0.2, x + w / 2, y + w * 0.2)
    if k == "wifi":
        r = el.get("r", 100)
        return (x - r * 0.75, y - r, x + r * 0.75, y + r * 0.1)
    if k == "plug":
        w = el.get("w", 120)
        return (x - w / 2, y - w * 0.55, x + w * 0.5, y + w * 0.7)
    if k == "plant":
        w = el.get("w", 220)
        return (x - w * 0.5, y - w * 0.8, x + w * 0.5, y)
    if k == "headphones":
        w = el.get("w", 300)
        return (x - w * 0.6, y - w / 2, x + w * 0.6, y + w * 0.2)
    return None


def bbox_of(el):
    """Bounding boxes of the Ep8 element types (None = no box / not checked)."""
    t = el["type"]
    if t == "title_card":
        return title_bbox(el)
    if t == "caption_word":
        return caption_bbox(el)
    if t == "smoke":
        return smoke_bbox(el)
    if t == "prop":
        return prop_bbox(el)
    if t == "bar":
        return tuple(el["xy"])
    if t == "orbit":
        xs = [q[0] for q in el["points"]]
        ys = [q[1] for q in el["points"]]
        g = el.get("r", 11) * 1.1
        return (min(xs) - g, min(ys) - g, max(xs) + g, max(ys) + g)
    return None


TEXTY_PROPS = {"bubble", "tag", "stamp"}


def is_texty(el) -> bool:
    return el["type"] in ("text", "label", "box", "title_card", "caption_word") or (el["type"] == "prop" and el.get("kind") in TEXTY_PROPS)


def hand_xy(el, which="r", p=1.0, t=0.0):
    """Position of a stickman's hand (so a card/phone/magnifier can be placed exactly in it). Same maths as
    draw_stickman at full draw-in (p=1)."""
    pose = dict(sm.POSES[el.get("pose", "stand")])
    if el.get("pose") == "tap":
        pose["rl"] = 80 + math.sin(t * 9) * 9
    if el.get("flip"):
        pose = {k: -v for k, v in pose.items()}
    h = el.get("h", 320)
    x, y = el["x"], el["y"]
    neck = (x, y - h * 0.80)
    sh = (x, neck[1] + h * 0.05)
    up, low = ("lu", "ll") if which == "l" else ("ru", "rl")
    elbow = sm._pt(sh, pose[up], h * 0.2)
    return sm._pt(elbow, pose[low], h * 0.2)


def register(DRAW, CONTINUOUS):
    DRAW.update({"scene_bg": draw_scene_bg, "title_card": draw_title_card, "caption_word": draw_caption_word,
                 "smoke": draw_smoke, "prop": draw_prop, "orbit": draw_orbit, "bar": draw_bar})
    CONTINUOUS.update({"orbit"})
