"""Thumbnail generator for Episode 3 - How Undersea Cables Really Keep the Internet Alive.

Modelled on ep02's thumbnail_src.py: drawn with pipeline/stickman.py, off-white bg,
black ink, orange (#FF7A1A) only for the spark (the blink of light in the cable) and "NOT".
No host (Ada) - she is not in the posted cut. Rendered in 1920x1080 space (ss=2),
then resized to 1280x720. Bottom-right 375x180 kept free of key content (duration badge).

Usage:  python3 thumbnail_src.py [OUTDIR]   -> thumbnail.png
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
from stickman import Canvas, color  # noqa: E402

BLACK_FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"


def bold(size):
    try:
        return ImageFont.truetype(BLACK_FONT, size)
    except OSError:
        return sm.font(size)


def big_text(cv, txt, x, y, size, col="ink", anchor="ls"):
    cv.d.text((cv.s(x), cv.s(y)), txt, font=bold(int(cv.s(size))), fill=color(col), anchor=anchor)


def text_width(cv, txt, size):
    l, t, r, b = cv.d.textbbox((0, 0), txt, font=bold(int(cv.s(size))))
    return (r - l) / cv.ss


def fit_size(cv, txt, size, max_w):
    while text_width(cv, txt, size) > max_w and size > 40:
        size -= 2
    return size


def wave(cv, x0, x1, y, amp, period, width):
    pts = [(x, y + amp * math.sin((x - x0) / period * 2 * math.pi)) for x in range(int(x0), int(x1) + 1, 6)]
    cv.line(pts, "ink", width)


def satellite(cv, x, y, s):
    """Simple satellite: square body + two panel wings + dish stub."""
    b = s * 0.32
    cv.d.rectangle([cv.s(x - b), cv.s(y - b), cv.s(x + b), cv.s(y + b)], outline=color("ink"), width=int(cv.s(14)))
    for side in (-1, 1):
        x_in, x_out = x + side * (b + s * 0.12), x + side * (b + s * 0.95)
        cv.line([(x + side * b, y), (x_in, y)], "ink", 12)
        xa, xb = sorted((x_in, x_out))
        cv.d.rectangle([cv.s(xa), cv.s(y - s * 0.3), cv.s(xb), cv.s(y + s * 0.3)],
                       outline=color("ink"), width=int(cv.s(12)))
        xm = (xa + xb) / 2
        cv.line([(xm, y - s * 0.3), (xm, y + s * 0.3)], "ink", 8)
    cv.line([(x, y + b), (x, y + b + s * 0.25)], "ink", 12)
    cv.circle(x, y + b + s * 0.3, s * 0.09, "ink", 2, fill="ink")


def cross_out(cv, x, y, r, w=30):
    cv.line([(x - r, y - r), (x + r, y + r)], "accent", w)
    cv.line([(x - r, y + r), (x + r, y - r)], "accent", w)


def glow_pulse(cv, x, y, r):
    """The blink: chunky orange dot with rays - must read at 160x90."""
    for i in range(12):
        a = i * math.pi / 6
        cv.line([(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62),
                 (x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05)], "accent", 16)
    cv.circle(x, y, r * 0.42, "accent", 2, fill="accent")


def fish(cv, x, y, s, flip=False):
    d = -1 if flip else 1
    cv.d.ellipse([cv.s(x - s), cv.s(y - s * 0.45), cv.s(x + s), cv.s(y + s * 0.45)],
                 outline=color("ink"), width=int(cv.s(8)))
    tx = x - d * s
    cv.line([(tx, y), (tx - d * s * 0.6, y - s * 0.4), (tx - d * s * 0.6, y + s * 0.4), (tx, y)], "ink", 8)
    cv.circle(x + d * s * 0.5, y - s * 0.08, s * 0.08, "ink", 2, fill="ink")


def thumbnail() -> Image.Image:
    cv = Canvas(ss=2)
    # --- sky: text left, crossed-out satellite right
    size2 = fit_size(cv, "SATELLITES", 230, 1300)
    big_text(cv, "NOT", 70, 215, 230, "accent")
    big_text(cv, "SATELLITES", 70, 215 + size2 * 0.98, size2, "ink")
    satellite(cv, 1650, 230, 190)
    cross_out(cv, 1650, 240, 170, 34)
    # --- sea surface
    sea_y = 500
    wave(cv, 0, 1920, sea_y, 14, 160, 12)
    fish(cv, 1380, 640, 70)
    fish(cv, 1620, 700, 50, flip=True)
    # --- seabed: wavy line, cable lying along it, glowing blink
    bed_y = 820
    wave(cv, 0, 1920, bed_y + 40, 10, 420, 10)
    for hx in [h for h in range(40, 1500, 90) if abs(h - 820) > 200]:
        cv.line([(hx, bed_y + 90), (hx - 40, bed_y + 140)], "ink", 6)
    cable = [(x, bed_y + 6 * math.sin(x / 300)) for x in range(0, 1921, 8)]
    cv.line(cable, "ink", 26)
    px = 800
    glow_pulse(cv, px, bed_y + 6 * math.sin(px / 300), 150)
    # motion trail behind the blink
    for i, dx in enumerate((260, 350, 420)):
        cv.circle(px - dx, bed_y + 6 * math.sin((px - dx) / 300), 26 - i * 6, "accent", 2, fill="accent")
    return cv.finish()


def save(img: Image.Image, path: Path):
    img.resize((1280, 720), Image.LANCZOS).save(path, "PNG", optimize=True)
    print(path, path.stat().st_size, "bytes")


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    save(thumbnail(), out / "thumbnail.png")
