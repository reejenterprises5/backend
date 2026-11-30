"""Thumbnail generator for Episode 3 - How Water Towers Really Work.

Same approach as Episode 2 (pipeline/stickman.py): off-white bg, black ink,
orange spark as the only accent - here the spark is Drip, the orange drop.
Rendered in 1920x1080 space with ss=2, then resized to 1280x720.

Usage:  python3 thumbnail_src.py            -> thumbnail.png (A) + thumbnail-b.png (B)
        python3 thumbnail_src.py OUTDIR     -> writes both into OUTDIR
Bottom-right 375x180 (1920 space) is kept empty for YouTube's duration badge.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))

from PIL import Image, ImageFont  # noqa: E402

import stickman as sm  # noqa: E402
from stickman import Canvas, color, draw_stickman  # noqa: E402

BLACK_FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"

# Custom pose (angles: 0 = down, + = viewer's right): one hand on head, one pointing right
sm.POSES["shock_point"] = dict(lu=-140, ll=-165, ru=78, rl=72, lleg=-17, rleg=17)


def bold(size, path=BLACK_FONT):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return sm.font(size)


def big_text(cv: Canvas, txt, x, y, size, col="ink", anchor="ls"):
    cv.d.text((cv.s(x), cv.s(y)), txt, font=bold(int(cv.s(size))), fill=color(col), anchor=anchor)


def text_width(cv: Canvas, txt, size):
    l, t, r, b = cv.d.textbbox((0, 0), txt, font=bold(int(cv.s(size))))
    return (r - l) / cv.ss


def fit_size(cv, txt, size, max_w):
    while text_width(cv, txt, size) > max_w and size > 40:
        size -= 2
    return size


def shocked_face(cv: Canvas, x, feet_y, h):
    head_r = h * 0.1
    cy = feet_y - h * 0.8 - head_r
    ex = head_r * 0.38
    eye_y = cy - head_r * 0.12
    for dx in (-ex, ex):
        cv.circle(x + dx, eye_y, head_r * 0.15, "ink", 2, fill="ink")
        cv.line([(x + dx - head_r * 0.16, eye_y - head_r * 0.36),
                 (x + dx + head_r * 0.16, eye_y - head_r * 0.36)], "ink", h * 0.014)
    my = cy + head_r * 0.45
    cv.d.ellipse([cv.s(x - head_r * 0.2), cv.s(my - head_r * 0.27),
                  cv.s(x + head_r * 0.2), cv.s(my + head_r * 0.27)],
                 outline=color("ink"), width=int(cv.s(h * 0.014)))


def stick(cv, x, feet_y, h, pose="shock_point"):
    draw_stickman(cv, dict(x=x, y=feet_y, h=h, pose=pose, face=False), 1.0, 0.0)
    shocked_face(cv, x, feet_y, h)


def surprise_lines(cv, x, feet_y, h, side=2):
    head_r = h * 0.1
    cx, cy = x, feet_y - h * 0.8 - head_r
    for a in (-30, 0, 30):
        ang = math.radians(-90 + a + side * 12)
        r0, r1 = head_r * 1.3, head_r * 1.85
        cv.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
                 (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)], "ink", 14)


def drip(cv, x, y, r, face=True):
    """Drip: a chunky orange water drop (round body + pointed top), small happy face."""
    tip_y = y - r * 2.0
    cv.d.ellipse([cv.s(x - r), cv.s(y - r), cv.s(x + r), cv.s(y + r)], fill=color("accent"))
    half = r * 0.866  # tangent points for a tip 2r above the centre
    cv.d.polygon([(cv.s(x - half), cv.s(y - r * 0.5)), (cv.s(x + half), cv.s(y - r * 0.5)),
                  (cv.s(x), cv.s(tip_y))], fill=color("accent"))
    if face:
        for dx in (-r * 0.32, r * 0.32):
            cv.circle(x + dx, y - r * 0.05, r * 0.11, "ink", 2, fill="ink")
        cv.d.arc([cv.s(x - r * 0.35), cv.s(y - r * 0.05), cv.s(x + r * 0.35), cv.s(y + r * 0.5)],
                 20, 160, fill=color("ink"), width=int(cv.s(r * 0.09)))


def tower(cv, cx, cy, r, base_y, level=0.15, fill_col=None, nub=False, w=26):
    """Golf-ball water tower: sphere tank on one column, flared foot, water line inside.

    level: water surface height relative to centre (fraction of r, + = above centre).
    fill_col: colour to fill the water segment (None = outline line only).
    nub: draw a battery '+' terminal on top of the tank.
    """
    col_w = r * 0.32
    top = cy + r * 0.85
    # column + flared foot
    cv.d.polygon([(cv.s(cx - col_w / 2), cv.s(top)), (cv.s(cx + col_w / 2), cv.s(top)),
                  (cv.s(cx + col_w * 0.95), cv.s(base_y)), (cv.s(cx - col_w * 0.95), cv.s(base_y))],
                 outline=color("ink"), width=int(cv.s(w)), fill=color("bg"))
    cv.line([(cx - col_w * 1.6, base_y), (cx + col_w * 1.6, base_y)], "ink", w)
    # water segment
    ly = cy - level * r
    a = math.degrees(math.asin(max(-1.0, min(1.0, (ly - cy) / r))))
    box = [cv.s(cx - r), cv.s(cy - r), cv.s(cx + r), cv.s(cy + r)]
    cv.d.ellipse(box, fill=color("bg"))
    if fill_col:
        cv.d.chord(box, a, 180 - a, fill=color(fill_col))
    half = math.sqrt(max(0.0, r * r - (ly - cy) ** 2))
    cv.line([(cx - half + w, ly), (cx + half - w, ly)], "ink", w * 0.6)
    cv.d.ellipse(box, outline=color("ink"), width=int(cv.s(w)))
    if nub:
        nw, nh = r * 0.42, r * 0.2
        cv.d.rounded_rectangle([cv.s(cx - nw / 2), cv.s(cy - r - nh + w / 2), cv.s(cx + nw / 2), cv.s(cy - r + w)],
                               radius=cv.s(10), fill=color("ink"))
    return ly


def down_arrow(cv, x, y0, y1, w=34):
    cv.line([(x, y0), (x, y1 - w * 1.6)], "accent", w)
    cv.d.polygon([(cv.s(x - w * 1.8), cv.s(y1 - w * 2.4)), (cv.s(x + w * 1.8), cv.s(y1 - w * 2.4)),
                  (cv.s(x), cv.s(y1))], fill=color("accent"))


def badge_guard(cv):
    cv.line([(1920 - 375, 1080 - 180), (1920, 1080 - 180)], "muted", 2)
    cv.line([(1920 - 375, 1080 - 180), (1920 - 375, 1080)], "muted", 2)


def variant_a(debug=False) -> Image.Image:
    """Recommended: 'NO PUMP?' - shocked stickman points at a golf-ball tower; Drip on the
    water surface, an orange arrow down the column = gravity does the pushing."""
    cv = Canvas(ss=2)
    size = fit_size(cv, "NO PUMP?", 230, 1920 - 680 - 50)
    wn = text_width(cv, "NO ", size)
    big_text(cv, "NO", 680, 250, size, "accent")
    big_text(cv, "PUMP?", 680 + wn, 250, size, "ink")
    cx, cy, r = 1120, 560, 200
    ly = tower(cv, cx, cy, r, base_y=1040, level=0.2)
    drip(cv, cx, ly - 58, 58)
    down_arrow(cv, cx + r + 120, cy - 60, 1000)
    stick(cv, 360, 1030, 800)
    surprise_lines(cv, 360, 1030, 800)
    if debug:
        badge_guard(cv)
    return cv.finish()


def variant_b(debug=False) -> Image.Image:
    """Alternative (the twist): 'WATER BATTERY?' - the tank drawn as a battery,
    its water filled orange like charge, Drip on top."""
    cv = Canvas(ss=2)
    big_text(cv, "WATER", 680, 230, 210, "ink")
    size = fit_size(cv, "BATTERY?", 210, 1920 - 680 - 50)
    big_text(cv, "BATTERY?", 680, 230 + size * 1.0, size, "accent")
    cx, cy, r = 1180, 660, 165
    ly = tower(cv, cx, cy, r, base_y=1040, level=0.25, fill_col="accent", nub=True)
    # '+' beside the terminal and '-' at the foot: reads as a battery, not a kettle grill
    pw = 18
    px, py = cx + r * 0.95, cy - r * 1.05
    cv.line([(px - 36, py), (px + 36, py)], "ink", pw)
    cv.line([(px, py - 36), (px, py + 36)], "ink", pw)
    mx, my = cx + r * 1.15, 990
    cv.line([(mx - 36, my), (mx + 36, my)], "ink", pw)
    stick(cv, 360, 1030, 800)
    surprise_lines(cv, 360, 1030, 800)
    if debug:
        badge_guard(cv)
    return cv.finish()


def save(img: Image.Image, path: Path):
    img.resize((1280, 720), Image.LANCZOS).save(path, "PNG", optimize=True)
    print(path, path.stat().st_size, "bytes")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = Path(args[0]) if args else HERE
    debug = "--debug" in sys.argv
    save(variant_a(debug), out / "thumbnail.png")
    save(variant_b(debug), out / "thumbnail-b.png")
