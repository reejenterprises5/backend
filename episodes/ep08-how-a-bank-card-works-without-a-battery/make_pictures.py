#!/usr/bin/env python3
"""Code-drawn stand-ins for the two Commons photos (the download host was blocked by the agent proxy, HTTP 403).
Drawn by us with PIL, so no credit is needed. Run: python3 make_pictures.py  ->  work/images/*.png"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / "work" / "images"
OUT.mkdir(parents=True, exist_ok=True)
S = 2


def card_xray():
    W, H = 1280 * S, 806 * S
    im = Image.new("RGB", (W, H), "#1F2A3A")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30 * S, 30 * S, W - 30 * S, H - 30 * S], radius=50 * S, fill="#2B3A52", outline="#7FA6D6", width=5 * S)
    # antenna: 5 turns of a rectangle round the edge
    for i in range(5):
        m = (60 + i * 16) * S
        d.rounded_rectangle([m, m, W - m, H - m], radius=(40 - i * 4) * S, outline="#CFE3F7", width=4 * S)
    # chip
    cx, cy, cw, ch = 250 * S, 400 * S, 190 * S, 150 * S
    d.rounded_rectangle([cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2], radius=14 * S, fill="#E4C06A", outline="#7A5E1E", width=5 * S)
    for k in (-1, 0, 1):
        d.line([cx - cw // 2, cy + k * 40 * S, cx + cw // 2, cy + k * 40 * S], fill="#7A5E1E", width=3 * S)
    d.line([cx, cy - ch // 2, cx, cy + ch // 2], fill="#7A5E1E", width=3 * S)
    # leads from the chip to the loop
    d.line([cx - cw // 2, cy - 20 * S, 60 * S + 4 * S, cy - 20 * S], fill="#CFE3F7", width=4 * S)
    d.line([cx - cw // 2, cy + 20 * S, 92 * S, cy + 20 * S], fill="#CFE3F7", width=4 * S)
    im = im.filter(ImageFilter.GaussianBlur(0.6 * S)).resize((1280, 806), Image.LANCZOS)
    im.save(OUT / "card-xray.png")


def charger():
    W, H = 1280 * S, 806 * S
    im = Image.new("RGB", (W, H), "#2C2F36")
    d = ImageDraw.Draw(im)
    d.ellipse([140 * S, 60 * S, 1140 * S, 760 * S], fill="#3A3E48", outline="#8A93A6", width=6 * S)
    cx, cy = 640 * S, 410 * S
    pts = []
    for i in range(0, 360 * 7, 4):
        a = math.radians(i)
        r = (70 + 250 * i / (360 * 7)) * S
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.82))
    d.line(pts, fill="#D98B3A", width=9 * S, joint="curve")
    d.ellipse([cx - 40 * S, cy - 33 * S, cx + 40 * S, cy + 33 * S], fill="#2C2F36")
    im = im.filter(ImageFilter.GaussianBlur(0.6 * S)).resize((1280, 806), Image.LANCZOS)
    im.save(OUT / "charger-coil.png")


if __name__ == "__main__":
    card_xray()
    charger()
    print("wrote", OUT)
