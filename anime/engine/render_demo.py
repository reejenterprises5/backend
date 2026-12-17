"""Render a short demo clip of a procedural anime character.

    pipeline/heavy.sh python3 anime/engine/render_demo.py OUT.mp4 [--seconds 6] [--still frame.png]

No audio yet: the mouth follows a simulated talking pattern. Later versions
lip-sync to the voice track.
"""
import argparse
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from character import DEFAULT, S, draw_character  # noqa: E402

W, H, FPS = 1280, 720, 24


def background(t):
    img = Image.new("RGB", (W * S, H * S))
    d = ImageDraw.Draw(img)
    top, bot = (120, 170, 235), (255, 214, 200)
    for y in range(H * S):
        k = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    # drifting clouds
    for i, (x0, y0, r) in enumerate([(200, 140, 60), (980, 110, 80), (620, 70, 45)]):
        x = (x0 + t * (8 + 4 * i)) % (W + 300) - 150
        for dx, dy, rr in [(0, 0, r), (r * 0.8, 10, r * 0.8), (-r * 0.8, 12, r * 0.7)]:
            d.ellipse([((x + dx - rr) * S, (y0 + dy - rr * 0.6) * S),
                       ((x + dx + rr) * S, (y0 + dy + rr * 0.6) * S)], fill=(255, 255, 255))
    # distant hills / rooftops silhouette
    d.polygon([(0, 560 * S), (300 * S, 500 * S), (650 * S, 540 * S), (1000 * S, 490 * S),
               (W * S, 530 * S), (W * S, H * S), (0, H * S)], fill=(150, 130, 190))
    return img.filter(ImageFilter.GaussianBlur(3 * S))  # soft depth-of-field


def blink_at(t, times=(1.1, 3.4, 4.9)):
    for b in times:
        dt = t - b
        if 0 <= dt < 0.16:
            return 1.0 - abs(dt - 0.08) / 0.08 * 0.6
    return 0.0


def mouth_at(t, rng_table):
    # speak from 0.8 s to 4.2 s, simulated syllables ~7 per second
    if not (0.8 <= t <= 4.2):
        return 0.0
    i = int(t * 7)
    phase = (t * 7) % 1
    return rng_table[i % len(rng_table)] * math.sin(phase * math.pi)


def frame(t, ch, rng_table):
    img = background(t)
    st = {
        "blink": blink_at(t),
        "mouth": mouth_at(t, rng_table),
        "sway": math.sin(t * 1.6),
        "breathe": math.sin(t * 2.2),
        "tilt": math.sin(t * 0.7) * 0.6,
        "look": 0.6 if 2.0 < t < 3.0 else 0.0,
        "brow": 1.0 if 4.4 < t else 0.0,
    }
    draw_character(img, ch, 640, 300, st)
    # slow push-in camera
    z = 1.0 + 0.05 * (t / 6.0)
    cw, chh = int(W * S / z), int(H * S / z)
    x0, y0 = (W * S - cw) // 2, (H * S - chh) // 2 - int(20 * S * (z - 1) * 10)
    img = img.crop((x0, max(0, y0), x0 + cw, max(0, y0) + chh))
    return img.resize((W, H), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seconds", type=float, default=6.0)
    ap.add_argument("--still", help="also save the frame at t=2.5 s as PNG")
    a = ap.parse_args()
    rng = random.Random(7)
    table = [0.4 + 0.6 * rng.random() for _ in range(64)]
    ch = DEFAULT
    if a.still:
        frame(2.5, ch, table).save(a.still)
    n = int(a.seconds * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-crf", "20", a.out], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i / FPS, ch, table).tobytes())
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    main()
