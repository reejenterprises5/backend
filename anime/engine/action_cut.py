"""Cut a 3-shot anime action beat (take-off / mid-air / landing) into one clip,
with anime editing tricks: spin rotation + radial speed lines + smear on the
mid-air shot, a white impact flash and camera shake on the landing, a held
final pose, and whoosh / impact / wind sound made with ffmpeg.

    pipeline/heavy.sh python3 anime/engine/action_cut.py A.mp4 B.mp4 C.mp4 OUT.mp4 [--spin 300]
"""
import argparse
import math
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H, FPS = 1280, 720, 24


def read_frames(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}:flags=lanczos",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
    return [Image.fromarray(f) for f in a]


def speed_lines(seed, strength):
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2
    for _ in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(0.32, 0.5) * W
        r1 = W * 0.9
        w = rng.uniform(1.5, 5)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               fill=(255, 255, 255, int(170 * strength)), width=int(w))
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a"), ap.add_argument("b"), ap.add_argument("c"), ap.add_argument("out")
    ap.add_argument("--spin", type=float, default=300, help="degrees of rotation added to the mid-air shot")
    ap.add_argument("--hold", type=float, default=0.6, help="seconds to hold the final pose")
    o = ap.parse_args()
    A, B, C = read_frames(o.a), read_frames(o.b), read_frames(o.c)
    out = []
    # A: take-off, speed up the last third (anime "snap" into the jump)
    n = len(A)
    keep = list(range(0, int(n * 0.66))) + list(range(int(n * 0.66), n, 2))
    out += [A[i] for i in keep]
    t_whoosh = len(out) / FPS - 0.15
    # B: mid-air - rotate through the spin, zoom to hide corners, smear + speed lines
    prev = None
    nb = len(B)
    for i, f in enumerate(B):
        k = i / max(1, nb - 1)
        ang = -o.spin / 2 + o.spin * (k * k * (3 - 2 * k))
        z = 1.45
        g = f.resize((int(W * z), int(H * z)), Image.LANCZOS).convert("RGBA").rotate(ang, resample=Image.BICUBIC)
        x0, y0 = (g.width - W) // 2, (g.height - H) // 2
        g = g.crop((x0, y0, x0 + W, y0 + H))
        # fill the corners the rotation uncovers with a blurred, enlarged copy of the frame
        bz = f.resize((int(W * 2.4), int(H * 2.4)), Image.BILINEAR)
        bx, by = (bz.width - W) // 2, (bz.height - H) // 2
        bg = bz.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(18)).convert("RGBA")
        bg.alpha_composite(g)
        g = bg.convert("RGB")
        if prev is not None:
            g = Image.blend(g, prev, 0.45)  # smear frame
        prev = g
        rgba = g.convert("RGBA")
        rgba.alpha_composite(speed_lines(i // 2, 0.9))
        out.append(rgba.convert("RGB"))
    t_impact = len(out) / FPS
    # C: landing - white flash, then camera shake that dies out
    for i, f in enumerate(C):
        if i < 2:
            f = Image.blend(f, Image.new("RGB", (W, H), (255, 255, 255)), 0.85 - 0.4 * i)
        if i < 10:
            amp = 18 * (1 - i / 10)
            dx, dy = int(amp * math.sin(i * 2.7)), int(amp * math.cos(i * 3.1))
            z = f.resize((int(W * 1.06), int(H * 1.06)), Image.LANCZOS)
            x0, y0 = (z.width - W) // 2 + dx, (z.height - H) // 2 + dy
            f = z.crop((x0, y0, x0 + W, y0 + H))
        out.append(f)
    out += [C[-1]] * int(o.hold * FPS)
    total = len(out) / FPS

    tmp = tempfile.mkdtemp()
    vid = os.path.join(tmp, "v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", vid],
                          stdin=subprocess.PIPE)
    for f in out:
        ff.stdin.write(f.tobytes())
    ff.stdin.close()
    ff.wait()
    wd, im = int(t_whoosh * 1000), int(t_impact * 1000)
    fc = (f"anoisesrc=c=pink:a=0.05:d={total},lowpass=f=600,aformat=channel_layouts=stereo[wind];"
          f"anoisesrc=c=white:a=0.6:d=0.7,highpass=f=300,lowpass=f=3000,afade=t=in:d=0.35,afade=t=out:st=0.35:d=0.35,"
          f"adelay={wd}|{wd},aformat=channel_layouts=stereo[whoosh];"
          f"sine=f=55:d=0.45,volume=1.6,afade=t=out:st=0.03:d=0.42,adelay={im}|{im},aformat=channel_layouts=stereo[thump];"
          f"anoisesrc=c=brown:a=0.8:d=0.25,afade=t=out:d=0.25,adelay={im}|{im},aformat=channel_layouts=stereo[crunch];"
          f"[wind][whoosh][thump][crunch]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total}", o.out], check=True)
    print(f"{o.out}: {total:.2f} s, {len(out)} frames")


if __name__ == "__main__":
    main()
