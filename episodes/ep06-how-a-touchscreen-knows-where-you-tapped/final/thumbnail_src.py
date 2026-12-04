"""Thumbnail generator for Episode 6 - Why Your Phone Obeys a Sausage but Ignores Your Gloves.

Drawn with the channel's own library (pipeline/stickman.py): off-white bg, black ink,
orange spark as the only accent. Rendered in 1920x1080 space (ss=2), resized to 1280x720.
Left: the Sausage in a tiny hat taps the phone and the orange spark lights up.
Right: Gerald the Glove (grumpy) presses and nothing happens.
Text: "SAUSAGE vs GLOVE" (3 words). Bottom-right 375x180 kept empty for the duration badge.

Usage:  python3 thumbnail_src.py            -> thumbnail.png
        python3 thumbnail_src.py OUTDIR     -> writes thumbnail.png into OUTDIR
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
    l, t, r, b = cv.d.textbbox((0, 0), txt, font=bold(int(cv.s(size))))
    return (r - l) / cv.ss


def rrect(cv, x0, y0, x1, y1, r, w=22, fill=None):
    cv.d.rounded_rectangle([cv.s(x0), cv.s(y0), cv.s(x1), cv.s(y1)], radius=cv.s(r),
                           outline=color("ink"), width=int(cv.s(w)),
                           fill=color(fill) if fill else None)


def phone(cv, x0, y0, x1, y1):
    rrect(cv, x0, y0, x1, y1, 60, 22)
    cv.line([((x0 + x1) / 2 - 50, y0 + 40), ((x0 + x1) / 2 + 50, y0 + 40)], "ink", 14)


def eyes(cv, x, y, gap, r, grumpy=False):
    for s in (-1, 1):
        cv.circle(x + s * gap, y, r, "ink", 2, fill="ink")
        if grumpy:  # brows slanting down toward the middle
            cv.line([(x + s * (gap + r * 1.8), y - r * 3.2), (x + s * (gap - r * 1.6), y - r * 1.6)], "ink", 16)


def sausage(cv, cx, cy):
    """Upright sausage (tapping down) with a smile and a tiny hat."""
    w, h = 190, 400
    rrect(cv, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w / 2, 22, fill="bg")
    # grill-ish shine
    cv.line([(cx - 45, cy - 120), (cx - 45, cy + 60)], "ink", 10)
    eyes(cv, cx + 10, cy - 90, 34, 11)
    cv.d.arc([cv.s(cx - 38), cv.s(cy - 70), cv.s(cx + 58), cv.s(cy - 10)], 20, 160,
             fill=color("ink"), width=int(cv.s(12)))
    # tiny top hat
    ty = cy - h / 2 + 6
    cv.d.rectangle([cv.s(cx - 70), cv.s(ty - 22), cv.s(cx + 70), cv.s(ty)], fill=color("ink"))
    cv.d.rectangle([cv.s(cx - 42), cv.s(ty - 100), cv.s(cx + 42), cv.s(ty - 18)], fill=color("ink"))
    cv.line([(cx - 42, ty - 40), (cx + 42, ty - 40)], "accent", 12)


def glove(cv, cx, cy):
    """Chunky grumpy glove pressing down (fingers point down)."""
    w, h = 300, 330
    x0, y0 = cx - w / 2, cy - h / 2
    rrect(cv, x0, y0, x0 + w, y0 + h, 70, 22, fill="bg")
    # fingers
    fw = w / 4
    for i in range(4):
        fx = x0 + i * fw + fw / 2
        rrect(cv, fx - fw / 2 + 6, y0 + h - 30, fx + fw / 2 - 6, y0 + h + 120, 40, 20, fill="bg")
    # thumb
    rrect(cv, x0 - 90, y0 + 90, x0 + 40, y0 + 210, 55, 20, fill="bg")
    # cuff
    cv.d.rectangle([cv.s(x0 + 30), cv.s(y0 - 90), cv.s(x0 + w - 30), cv.s(y0 + 6)], fill=color("ink"))
    eyes(cv, cx, cy - 10, 62, 13, grumpy=True)
    cv.line([(cx - 50, cy + 90), (cx - 15, cy + 62), (cx + 15, cy + 62), (cx + 50, cy + 90)], "ink", 14)


def thumb() -> Image.Image:
    cv = Canvas(ss=2)
    # text, right column
    big_text(cv, "SAUSAGE", 990, 330, 190, "ink")
    big_text(cv, "VS", 990, 540, 170, "accent")
    big_text(cv, "GLOVE", 990, 750, 190, "ink")
    # phone, lower left
    phone(cv, 80, 700, 900, 1040)
    # Sausage (left) taps; the orange spark lights up under it
    sausage(cv, 300, 500)
    draw_spark(cv, dict(x=300, y=850, r=110, pulse=False, rays=12), 1.0, 0.0)
    cv.circle(300, 850, 22, "accent", 2, fill="accent")
    # Gerald (right) presses; screen stays dark
    glove(cv, 690, 415)
    gx, gy = 690, 890
    cv.line([(gx - 36, gy - 36), (gx + 36, gy + 36)], "muted", 16)
    cv.line([(gx - 36, gy + 36), (gx + 36, gy - 36)], "muted", 16)
    return cv.finish()


def save(img, path):
    img.resize((1280, 720), Image.LANCZOS).save(path, "PNG", optimize=True)
    print(path, path.stat().st_size, "bytes")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    save(thumb(), (Path(args[0]) if args else HERE) / "thumbnail.png")
