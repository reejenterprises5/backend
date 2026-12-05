"""Thumbnails for Episode 7 - Your Phone Can't Feel Gravity (Here's What It Feels).

Drawn in code with PIL only (no AI images, no paid tools). Channel style: off-white
#F7F4EC, ink #222222, ONE orange accent #FF7A1A. Drawn in 1920x1080 space at 2x
supersampling, saved as 1280x720 PNG. Bottom-right corner (x > 1540, y > 900 in
1920 space) is left empty for YouTube's duration badge.

A: "FEELS NOTHING?" - a shocked phone with a face, tumbling mid-fall (speed lines),
   a giant orange "0" (the sensor reading) beside it.
B: "IN SPACE?"      - a shocked stickman has just dropped his phone; the phone is
   mid-air and its dark screen shows an orange astronaut floating among stars.

Usage:  python3 thumbnail_src.py            -> thumbnail-a.png, thumbnail-b.png here
        python3 thumbnail_src.py OUTDIR     -> writes both into OUTDIR
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BG, INK, ACC = "#F7F4EC", "#222222", "#FF7A1A"
W, H, SS = 1920, 1080, 2
FONTS = ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
         "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def bold(size):
    for f in FONTS:
        try:
            return ImageFont.truetype(f, int(size))
        except OSError:
            pass
    return ImageFont.load_default(int(size))


def S(v):
    return v * SS


class Layer:
    """A drawing surface in 1920x1080 coordinates (optionally transparent)."""

    def __init__(self, w=W, h=H, transparent=False):
        self.img = Image.new("RGBA" if transparent else "RGB", (S(w), S(h)), (0, 0, 0, 0) if transparent else BG)
        self.d = ImageDraw.Draw(self.img)

    def line(self, pts, col=INK, w=16):
        pts = [(S(x), S(y)) for x, y in pts]
        self.d.line(pts, fill=col, width=int(S(w)), joint="curve")
        r = S(w) / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def circle(self, x, y, r, col=INK, w=14, fill=None):
        self.d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], outline=col, width=int(S(w)), fill=fill)

    def dot(self, x, y, r, col=INK):
        self.d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=col)

    def rrect(self, x0, y0, x1, y1, r, col=INK, w=22, fill=None):
        self.d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(r), outline=col,
                                 width=int(S(w)) if w else 0, fill=fill)

    def text(self, txt, x, y, size, col=INK, anchor="ls"):
        self.d.text((S(x), S(y)), txt, font=bold(S(size)), fill=col, anchor=anchor)


def paste_rotated(base: Layer, layer: Layer, cx, cy, angle, scale=1.0):
    im = layer.img
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    rot = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.img.paste(rot, (int(S(cx) - rot.width / 2), int(S(cy) - rot.height / 2)), rot)


def finish(base: Layer) -> Image.Image:
    return base.img.resize((1280, 720), Image.LANCZOS)


# ---------------------------------------------------------------- pieces
def star(L: Layer, x, y, r, col=BG, w=6):
    L.line([(x - r, y), (x + r, y)], col, w)
    L.line([(x, y - r), (x, y + r)], col, w)


def astronaut(L: Layer, cx, cy, k=1.0, col=ACC):
    """Floating stick astronaut: big round helmet with visor, puffy body, limbs spread."""
    lw = 16 * k
    # limbs (drawn first, body covers the joints)
    L.line([(cx - 40 * k, cy + 10 * k), (cx - 105 * k, cy - 40 * k), (cx - 135 * k, cy - 95 * k)], col, lw)  # arm up-left
    L.line([(cx + 40 * k, cy + 20 * k), (cx + 110 * k, cy + 40 * k), (cx + 150 * k, cy + 5 * k)], col, lw)   # arm right
    L.line([(cx - 25 * k, cy + 90 * k), (cx - 70 * k, cy + 160 * k), (cx - 60 * k, cy + 215 * k)], col, lw)  # leg
    L.line([(cx + 25 * k, cy + 90 * k), (cx + 90 * k, cy + 150 * k), (cx + 130 * k, cy + 175 * k)], col, lw)
    # body
    L.rrect(cx - 50 * k, cy - 20 * k, cx + 50 * k, cy + 110 * k, 40 * k, col, 0, fill=col)
    # helmet
    L.dot(cx, cy - 75 * k, 70 * k, col)
    # visor (ink) with a small off-white glint
    L.d.rounded_rectangle([S(cx - 45 * k), S(cy - 105 * k), S(cx + 45 * k), S(cy - 55 * k)],
                          radius=S(25 * k), fill=INK)
    L.line([(cx + 15 * k, cy - 92 * k), (cx + 28 * k, cy - 92 * k)], BG, 7 * k)


def shocked_face(L: Layer, cx, cy, k=1.0):
    for s in (-1, 1):
        L.circle(cx + s * 70 * k, cy, 30 * k, INK, 13 * k, fill=BG)   # wide eyes
        L.dot(cx + s * 70 * k, cy + 4 * k, 12 * k)                    # pupils
        L.d.arc([S(cx + s * 70 * k - 42 * k), S(cy - 100 * k), S(cx + s * 70 * k + 42 * k), S(cy - 40 * k)],
                200, 340, fill=INK, width=int(S(13 * k)))                # high arched brows
    L.d.ellipse([S(cx - 30 * k), S(cy + 60 * k), S(cx + 30 * k), S(cy + 140 * k)], outline=INK,
                width=int(S(13 * k)), fill=INK)                        # "O" mouth


def speed_lines(L: Layer, xs, y0, lens, w=14):
    for x, ln in zip(xs, lens):
        L.line([(x, y0), (x, y0 - ln)], INK, w)


# ---------------------------------------------------------------- variant A
def thumb_a() -> Image.Image:
    base = Layer()
    # Phone character on its own layer so it can tumble
    PW, PH = 760, 900
    ph = Layer(PW, PH, transparent=True)
    x0, y0, x1, y1 = 180, 80, 580, 820
    # flailing arms and legs (behind the body)
    ph.line([(x0 + 10, 330), (95, 230), (40, 110)], INK, 18)
    ph.line([(x1 - 10, 330), (665, 250), (725, 130)], INK, 18)
    ph.line([(300, y1 - 10), (250, 870), (175, 885)], INK, 18)
    ph.line([(460, y1 - 10), (520, 865), (600, 870)], INK, 18)
    ph.rrect(x0, y0, x1, y1, 70, INK, 24, fill=BG)
    ph.line([(330, 125), (430, 125)], INK, 14)  # earpiece
    shocked_face(ph, 380, 360, 1.15)
    paste_rotated(base, ph, 470, 560, 14)
    # speed lines above the falling phone
    speed_lines(base, [300, 400, 520, 640], 150, [70, 120, 95, 60], 14)
    # giant orange zero: the sensor reading
    base.text("0", 1390, 590, 560, ACC, anchor="ms")
    # the question (kept above y 880 so the duration badge never covers it)
    base.text("FEELS", 1390, 735, 150, INK, anchor="ms")
    base.text("NOTHING?", 1390, 880, 150, INK, anchor="ms")
    return finish(base)


# ---------------------------------------------------------------- variant B
def thumb_b() -> Image.Image:
    base = Layer()
    # shocked stickman, left, both hands up after letting go
    sx, top = 300, 230
    hr = 95
    base.circle(sx, top + hr, hr, INK, 18, fill=BG)
    for s in (-1, 1):
        base.circle(sx + s * 36, top + hr - 10, 17, INK, 9, fill=BG)
        base.dot(sx + s * 36, top + hr - 7, 7)
        base.d.arc([S(sx + s * 36 - 22), S(top + hr - 62), S(sx + s * 36 + 22), S(top + hr - 36)],
                   200, 340, fill=INK, width=int(S(9)))
    base.d.ellipse([S(sx - 17), S(top + hr + 28), S(sx + 17), S(top + hr + 72)], fill=INK)
    neck = top + 2 * hr
    hip = neck + 330
    base.line([(sx, neck), (sx, hip)], INK, 20)
    base.line([(sx, neck + 50), (sx - 120, neck - 10), (sx - 150, neck - 120)], INK, 20)  # left arm up
    base.line([(sx, neck + 50), (sx + 130, neck + 5), (sx + 210, neck - 70)], INK, 20)   # right arm, just let go
    for s in (-1, 1):
        base.line([(sx, hip), (sx + s * 70, hip + 150), (sx + s * 95, hip + 290)], INK, 20)
    # "oops" marks near the open hand
    base.line([(sx + 250, neck - 150), (sx + 280, neck - 195)], INK, 12)
    base.line([(sx + 275, neck - 110), (sx + 330, neck - 130)], INK, 12)

    # phone mid-air, tumbling, dark screen = space, orange astronaut floating
    PW, PH = 640, 980
    ph = Layer(PW, PH, transparent=True)
    x0, y0, x1, y1 = 60, 40, 580, 940
    ph.rrect(x0, y0, x1, y1, 80, INK, 26, fill=BG)
    ph.rrect(x0 + 40, y0 + 80, x1 - 40, y1 - 60, 40, INK, 0, fill=INK)   # dark screen
    for (x, y, r) in [(150, 200, 16), (470, 260, 12), (430, 760, 18), (160, 820, 12), (480, 600, 10)]:
        star(ph, x, y, r, BG, 6)
    astronaut(ph, 300, 470, 1.40)
    paste_rotated(base, ph, 830, 570, -14, 0.86)
    speed_lines(base, [680, 790, 910], 110, [60, 85, 55], 13)

    # text, right column
    base.text("IN", 1535, 480, 230, INK, anchor="ms")
    base.text("SPACE?", 1535, 700, 175, INK, anchor="ms")
    return finish(base)


def save(img, path: Path):
    img.save(path, "PNG", optimize=True)
    print(path, path.stat().st_size, "bytes")


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    save(thumb_a(), out / "thumbnail-a.png")
    save(thumb_b(), out / "thumbnail-b.png")
