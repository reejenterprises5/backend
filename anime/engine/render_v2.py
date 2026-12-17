"""Prototype v2 - full-body anime character in three shots on a school rooftop.

    pipeline/heavy.sh python3 anime/engine/render_v2.py OUT.mp4 [--stills DIR]

Anime timing: the camera moves on ones (every frame), the character is drawn
on twos (each drawing held 2 frames, 12 drawings/s), mouths and blinks use a
few fixed shapes, and poses snap between key poses with short in-betweens.
"""
import argparse
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from character2 import DEFAULT, S, Xf, draw_character  # noqa: E402

W, H, FPS = 1280, 720, 24
BW, BH = W + 240, H + 420  # background canvas (1x units), larger for camera moves


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- background
def cloud(d, x, y, r):
    puffs = [(0, 0, 1.0), (0.9, 0.15, 0.8), (-0.9, 0.2, 0.75), (0.4, -0.45, 0.7), (-0.4, -0.35, 0.6), (1.6, 0.35, 0.55)]
    for dx, dy, rr in puffs:
        d.ellipse([((x + dx * r - rr * r) * S, (y + dy * r - rr * r) * S),
                   ((x + dx * r + rr * r) * S, (y + dy * r + rr * r) * S)], fill=(255, 255, 255))
    for dx, dy, rr in puffs[:3]:  # shaded underside
        d.ellipse([((x + dx * r - rr * r * 0.9) * S, (y + dy * r + rr * r * 0.25) * S),
                   ((x + dx * r + rr * r * 0.9) * S, (y + dy * r + rr * r * 1.0) * S)], fill=(214, 226, 246))


def build_background():
    img = Image.new("RGB", (BW * S, BH * S))
    d = ImageDraw.Draw(img)
    horizon = 640
    top, mid = (70, 135, 225), (190, 220, 250)
    for y in range(horizon * S):
        k = (y / (horizon * S)) ** 1.4
        d.line([(0, y), (BW * S, y)], fill=tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3)))
    for x, y, r in [(180, 170, 70), (1150, 120, 95), (700, 300, 55), (1380, 380, 60), (420, 430, 45)]:
        cloud(d, x, y, r)
    # distant city
    rng = random.Random(3)
    x = 0
    while x < BW:
        bw, bh = rng.randint(40, 110), rng.randint(60, 200)
        c = (150 + rng.randint(-10, 10), 165 + rng.randint(-10, 10), 200)
        d.rectangle([(x * S, (horizon - bh) * S), ((x + bw) * S, horizon * S)], fill=c)
        for wy in range(horizon - bh + 10, horizon - 8, 16):
            for wx in range(x + 8, x + bw - 8, 14):
                if rng.random() < 0.6:
                    d.rectangle([(wx * S, wy * S), ((wx + 6) * S, (wy + 8) * S)], fill=(205, 220, 240))
        x += bw + rng.randint(0, 20)
    # rooftop floor
    floor_top = horizon + 20
    d.rectangle([(0, floor_top * S), (BW * S, BH * S)], fill=(190, 188, 196))
    for y in range(floor_top, BH, 38):
        d.line([(0, y * S), (BW * S, y * S)], fill=(168, 166, 176), width=2 * S)
    cx = BW / 2
    for i in range(-14, 15):
        d.line([((cx + i * 40) * S, floor_top * S), ((cx + i * 140) * S, BH * S)], fill=(168, 166, 176), width=2 * S)
    # chain-link fence
    ft, fb = horizon - 250, floor_top + 4
    link = (110, 140, 120)
    for x in range(-300, BW + 300, 22):
        d.line([(x * S, ft * S), ((x + (fb - ft)) * S, fb * S)], fill=link, width=S)
        d.line([(x * S, ft * S), ((x - (fb - ft)) * S, fb * S)], fill=link, width=S)
    for y, w in [(ft, 7), (ft + 120, 4), (fb - 2, 6)]:
        d.line([(0, y * S), (BW * S, y * S)], fill=(80, 110, 92), width=w * S)
    for x in range(30, BW, 240):
        d.rectangle([(x * S, (ft - 6) * S), ((x + 9) * S, fb * S)], fill=(70, 100, 82))
    d.rectangle([(0, (fb - 4) * S), (BW * S, (fb + 10) * S)], fill=(150, 148, 158))
    sharp = img
    soft = img.filter(ImageFilter.GaussianBlur(5 * S))
    return sharp, soft


def vignette():
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([(-W * 0.15, -H * 0.25), (W * 1.15, H * 1.25)], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(120))
    base = Image.new("RGB", (W, H), (205, 200, 220))
    return Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), base, v)


# ---------------------------------------------------------------- timeline
SHOTS = [  # (start, end, name)
    (0.0, 3.0, "tilt"),
    (3.0, 5.75, "wide"),
    (5.75, 9.25, "close"),
]
DURATION = SHOTS[-1][1]


def blink_state(t, times):
    for b in times:
        n = int(round((t - b) * 12))  # drawings since blink start
        if n in (0, 3):
            return 1
        if n in (1, 2):
            return 2
    return 0


def talk(t, start, end, seq):
    if not (start <= t < end):
        return 0
    return seq[int((t - start) * 8) % len(seq)]  # a new mouth shape every 3 frames


def wind_at(t):
    return 0.55 + 0.45 * math.sin(t * 2.1) * math.sin(t * 0.7 + 1)


def pose_at(t, seq):
    st = {"wind": wind_at(t), "breath": 0.5 + 0.5 * math.sin(t * 2.0)}
    if t < 3.0:
        st["blink"] = blink_state(t, [2.3])
    elif t < 5.75:
        lt = t - 3.0
        st["blink"] = blink_state(t, [3.25, 5.2])
        # key poses: rest -> raise (4 drawings) -> wave x3 -> hold -> lower
        if lt < 0.35:
            st["armR"] = (10, -6)
        elif lt < 0.70:
            k = ease((lt - 0.35) / 0.35)
            st["armR"] = (10 + 125 * k, -6 + 36 * k)
        elif lt < 2.1:
            n = int((lt - 0.70) / 0.25)  # swap wave drawing every 6 frames
            st["armR"] = (135, 30) if n % 2 == 0 else (128, 62)
        elif lt < 2.45:
            k = ease((lt - 2.1) / 0.35)
            st["armR"] = (135 - 125 * k, 30 - 36 * k)
        else:
            st["armR"] = (10, -6)
        st["mouth"] = talk(t, 3.75, 4.5, [2, 1, 2, 2, 1, 0])
        if 3.7 < t < 5.0:
            st["brow"] = 1
    else:
        st["blink"] = blink_state(t, [6.2, 8.35])
        st["mouth"] = talk(t, 6.6, 8.1, seq)
        st["look"] = 0.7 if 7.15 < t < 7.7 else 0.0
        st["wind"] *= 0.6
    return st


def frame(t, bgs, vign, seq):
    sharp, soft = bgs
    tq = math.floor(t * 12) / 12  # character on twos
    st = pose_at(tq, seq)
    if t < 3.0:
        k = ease(t / 3.0)
        ox, oy, sc = 640, 640 + (1300 - 640) * k, 1.5
        by = int(420 - 330 * k)  # background tilts up with parallax
        bx, bg = 120, sharp
    elif t < 5.75:
        lt = (t - 3.0) / 2.75
        ox, oy, sc = 640, 690, 0.82
        bx, by, bg = int(100 + 40 * lt), 250, sharp
    else:
        lt = (t - 5.75) / 3.5
        sc = 2.45 + 0.12 * ease(lt)
        ox, oy = 640, 300 + 694 * sc
        bx, by, bg = int(150 - 50 * lt), 150, soft
    img = bg.crop((bx * S, by * S, (bx + W) * S, (by + H) * S))
    draw_character(img, DEFAULT, Xf(ox, oy, sc), st)
    out = img.resize((W, H), Image.LANCZOS)
    return ImageChops.multiply(out, vign)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--stills", help="save one still per shot into this folder")
    a = ap.parse_args()
    bgs = build_background()
    vign = vignette()
    rng = random.Random(11)
    seq, last = [], 0
    for _ in range(40):
        m = rng.choice([v for v in (0, 1, 2) if v != last])
        seq.append(m)
        last = m
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for name, t in [("1-tilt", 2.9), ("2-wave", 4.0), ("3-closeup", 7.4)]:
            frame(t, bgs, vign, seq).save(os.path.join(a.stills, f"{name}.png"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-crf", "19", a.out], stdin=subprocess.PIPE)
    for i in range(int(DURATION * FPS)):
        t = i / FPS
        ff.stdin.write(frame(t, bgs, vign, seq).tobytes())
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    main()
