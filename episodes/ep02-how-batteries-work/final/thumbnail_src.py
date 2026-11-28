"""Thumbnail generator for Episode 2 - How Batteries Really Work.

Drawn with the channel's own library (pipeline/stickman.py): off-white bg,
black ink, orange spark (Li) as the only accent. Rendered in 1920x1080 space
with ss=2, then resized to 1280x720.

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
from stickman import Canvas, color, draw_spark, draw_stickman  # noqa: E402

BLACK_FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BOLD_FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

# Custom poses (angles: 0 = down, + = viewer's right)
sm.POSES["shock_point"] = dict(lu=-140, ll=-165, ru=78, rl=72, lleg=-17, rleg=17)


def bold(size, path=BLACK_FONT):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return sm.font(size)


def big_text(cv: Canvas, txt, x, y, size, col="ink", anchor="ls", path=BLACK_FONT):
    cv.d.text((cv.s(x), cv.s(y)), txt, font=bold(int(cv.s(size)), path), fill=color(col), anchor=anchor)


def text_width(cv: Canvas, txt, size, path=BLACK_FONT):
    l, t, r, b = cv.d.textbbox((0, 0), txt, font=bold(int(cv.s(size)), path))
    return (r - l) / cv.ss


def shocked_face(cv: Canvas, x, feet_y, h):
    """Big readable face: wide eyes, raised brows, open 'O' mouth."""
    head_r = h * 0.1
    cy = feet_y - h * 0.8 - head_r
    ex = head_r * 0.38
    eye_y = cy - head_r * 0.12
    for dx in (-ex, ex):
        cv.circle(x + dx, eye_y, head_r * 0.15, "ink", 2, fill="ink")
        # raised brows
        cv.line([(x + dx - head_r * 0.16, eye_y - head_r * 0.36),
                 (x + dx + head_r * 0.16, eye_y - head_r * 0.36)],
                "ink", h * 0.014)
    # open mouth
    my = cy + head_r * 0.45
    cv.d.ellipse([cv.s(x - head_r * 0.2), cv.s(my - head_r * 0.27),
                  cv.s(x + head_r * 0.2), cv.s(my + head_r * 0.27)],
                 outline=color("ink"), width=int(cv.s(h * 0.014)))


def stick(cv, x, feet_y, h, pose):
    draw_stickman(cv, dict(x=x, y=feet_y, h=h, pose=pose, face=False), 1.0, 0.0)
    shocked_face(cv, x, feet_y, h)


def surprise_lines(cv, x, feet_y, h, side=-1):
    """Three short 'shock' strokes beside the head."""
    head_r = h * 0.1
    cx, cy = x, feet_y - h * 0.8 - head_r
    for a in (-30, 0, 30):
        ang = math.radians(-90 + a + side * 12)
        r0, r1 = head_r * 1.3, head_r * 1.85
        cv.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
                 (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)], "ink", 14)


def battery(cv, x0, y0, x1, y1, w=24, bars=0):
    """Horizontal battery: rounded body + positive nub on the right."""
    r = (y1 - y0) * 0.12
    cv.d.rounded_rectangle([cv.s(x0), cv.s(y0), cv.s(x1), cv.s(y1)], radius=cv.s(r),
                           outline=color("ink"), width=int(cv.s(w)))
    nh = (y1 - y0) * 0.34
    cy = (y0 + y1) / 2
    cv.d.rounded_rectangle([cv.s(x1 - w / 2), cv.s(cy - nh / 2), cv.s(x1 + 60), cv.s(cy + nh / 2)],
                           radius=cv.s(14), fill=color("ink"))
    if bars:
        pad = w * 1.6
        bw = 46
        for i in range(bars):
            bx = x0 + pad + i * (bw + 22)
            cv.d.rounded_rectangle([cv.s(bx), cv.s(y0 + pad), cv.s(bx + bw), cv.s(y1 - pad)],
                                   radius=cv.s(8), fill=color("ink"))


def li_spark(cv, x, y, r, label=True):
    draw_spark(cv, dict(x=x, y=y, r=r, pulse=False, rays=12), 1.0, 0.0)
    # chunkier core so it reads at 160x90
    cv.circle(x, y, r * 0.2, "accent", 2, fill="accent")
    if label:
        big_text(cv, "Li", x + r * 1.12, y, r * 0.75, "accent", anchor="lm", path=BLACK_FONT)


def fit_size(cv, txt, size, max_w, path=BLACK_FONT):
    while text_width(cv, txt, size, path) > max_w and size > 40:
        size -= 2
    return size


def neq(cv, x, cy, w):
    """Hand-drawn, chunky orange 'not equal' sign (font glyph is too thin/small)."""
    t = w * 0.2
    for dy in (-w * 0.22, w * 0.22):
        cv.line([(x, cy + dy), (x + w, cy + dy)], "accent", t)
    cv.line([(x + w * 0.3, cy + w * 0.55), (x + w * 0.7, cy - w * 0.55)], "accent", t)


def badge_guard(cv):
    """Debug helper: outline of the zone kept free for the duration badge."""
    cv.line([(1920 - 375, 1080 - 180), (1920, 1080 - 180)], "muted", 2)
    cv.line([(1920 - 375, 1080 - 180), (1920 - 375, 1080)], "muted", 2)


def variant_a(debug=False) -> Image.Image:
    """Recommended: 'NOT ELECTRICITY?' - shocked stickman points at a battery holding the Li spark."""
    cv = Canvas(ss=2)
    # text block, top right
    size = fit_size(cv, "ELECTRICITY?", 200, 1920 - 720 - 60)
    big_text(cv, "NOT", 720, 250, 230, "accent")
    big_text(cv, "ELECTRICITY?", 720, 250 + size * 1.02, size, "ink")
    # battery
    bx0, by0, bx1, by1 = 760, 540, 1440, 880
    battery(cv, bx0, by0, bx1, by1, w=28)
    li_spark(cv, (bx0 + bx1) / 2 - 60, (by0 + by1) / 2, 150)
    # stickman
    stick(cv, 360, 1030, 800, "shock_point")
    surprise_lines(cv, 360, 1030, 800, side=2)
    if debug:
        badge_guard(cv)
    return cv.finish()


def variant_b(debug=False) -> Image.Image:
    """Alternative: 'DEAD ≠ EMPTY' - the twist: a 'dead' battery still full of lithium."""
    cv = Canvas(ss=2)
    big_text(cv, "DEAD", 720, 250, 230, "ink")
    wd = text_width(cv, "DEAD", 230)
    neq(cv, 720 + wd + 70, 165, 160)
    big_text(cv, "EMPTY", 720, 460, 230, "ink")
    bx0, by0, bx1, by1 = 760, 560, 1440, 880
    battery(cv, bx0, by0, bx1, by1, w=28, bars=1)
    li_spark(cv, (bx0 + bx1) / 2 - 10, (by0 + by1) / 2, 140)
    stick(cv, 360, 1030, 800, "shock_point")
    surprise_lines(cv, 360, 1030, 800, side=2)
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
