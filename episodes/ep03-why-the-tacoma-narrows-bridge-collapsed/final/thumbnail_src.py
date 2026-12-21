"""Thumbnail generator for Episode 3 - Why the Tacoma Narrows Bridge Tore Itself Apart.

Drawn with the channel's own library (pipeline/stickman.py): off-white bg, black ink,
one orange spark at the centre of the twist. No photos, no AI images.
Rendered in 1920x1080 space with ss=2, then resized to 1280x720.

Usage:  python3 thumbnail_src.py          -> thumbnail.png (A: IT TWISTED ITSELF) + thumbnail-b.png (B: NOT RESONANCE)
        python3 thumbnail_src.py OUTDIR   -> writes both into OUTDIR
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
from stickman import Canvas, color, draw_spark  # noqa: E402

BLACK_FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"


def bold(size):
    try:
        return ImageFont.truetype(BLACK_FONT, size)
    except OSError:
        return sm.font(size)


def big_text(cv, txt, x, y, size, col="ink", anchor="ls"):
    cv.d.text((cv.s(x), cv.s(y)), txt, font=bold(int(cv.s(size))), fill=color(col), anchor=anchor)


def text_width(cv, txt, size):
    l, _, r, _ = cv.d.textbbox((0, 0), txt, font=bold(int(cv.s(size))))
    return (r - l) / cv.ss


def fit(cv, txt, size, max_w):
    while text_width(cv, txt, size) > max_w and size > 40:
        size -= 2
    return size


def tower(cv, cx, half, top, bottom, col, lw, beams):
    """End-on suspension tower: two legs + cross beams (portal frame)."""
    for sx in (-1, 1):
        cv.line([(cx + sx * half, top), (cx + sx * half, bottom)], col, lw)
    for by in beams:
        cv.line([(cx - half, by), (cx + half, by)], col, lw * 0.8)


def scene(cv, cx=560, cy=640, tilt_deg=24):
    """Towers behind, twisted deck end-on in front, orange spark at the centre of the twist."""
    # far tower (smaller, grey) - depth cue
    tower(cv, cx, 175, 300, 900, "muted", 12, [330, 470])
    # near tower
    tower(cv, cx, 420, 110, 1000, "ink", 26, [150, 290])
    # main cables seen end-on: from near tower tops sagging toward mid-span (where the deck is)
    a = math.radians(tilt_deg)
    w = 600
    left_edge = (cx - w / 2 * math.cos(a), cy - w / 2 * math.sin(a))
    right_edge = (cx + w / 2 * math.cos(a), cy + w / 2 * math.sin(a))
    for top, edge in (((cx - 420, 120), left_edge), ((cx + 420, 120), right_edge)):
        pts = []
        for i in range(21):
            u = i / 20
            x = top[0] + (edge[0] - top[0]) * u
            y = top[1] + (edge[1] - 60 - top[1]) * (u ** 1.6)
            pts.append((x, y))
        cv.line(pts, "ink", 10)
        cv.line([pts[-1], edge], "ink", 7)  # hanger down to the deck edge
    # level line (where the deck should be)
    dash, xx = 30, cx - 420
    while xx < cx + 420:
        cv.line([(xx, cy), (min(xx + 16, cx + 420), cy)], "muted", 6)
        xx += dash
    # the twisted deck (Gertie's thin girder): road + two edge plates, left edge up
    sm.draw_deck(cv, dict(x=cx, y=cy, w=w, d=70, kind="girder", angle=tilt_deg, width=30, dot=False), 1.0, 0.0)
    # twist arrows: left edge up, right edge down
    for sx, up in ((-1, True), (1, False)):
        ex = cx + sx * (w / 2 + 55)
        ey = cy + sx * (w / 2) * math.sin(a)
        y0, y1 = (ey + 70, ey - 70) if up else (ey - 70, ey + 70)
        cv.line([(ex, y0), (ex, y1)], "ink", 16)
        d = -1 if up else 1
        for hx in (ex - 24, ex + 24):
            cv.line([(ex, y1), (hx, y1 - d * 30)], "ink", 16)
    # the one orange spark
    draw_spark(cv, dict(x=cx, y=cy + 18, r=110, pulse=False, rays=12), 1.0, 0.0)
    cv.circle(cx, cy + 18, 26, "accent", 2, fill="accent")


def variant(lines, accent_line):
    cv = Canvas(ss=2)
    scene(cv)
    x0, max_w = 1090, 1920 - 1090 - 60
    size = min(fit(cv, l, 210, max_w) for l in lines)
    y = 330 if len(lines) == 3 else 440
    for i, l in enumerate(lines):
        big_text(cv, l, x0, y, size, "accent" if i == accent_line else "ink")
        y += size * 1.05
    return cv.finish()


def save(img, path):
    img.resize((1280, 720), Image.LANCZOS).save(path, "PNG", optimize=True)
    print(path, path.stat().st_size, "bytes")


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    save(variant(["IT", "TWISTED", "ITSELF"], 1), out / "thumbnail.png")
    save(variant(["NOT", "RESONANCE"], 0), out / "thumbnail-b.png")
