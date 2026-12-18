"""Animate Akari's backflip from a handful of key drawings (cut-out + keyframe animation).

Key drawings (one per pose: a_ready, b_crouch, c_takeoff, d_tuck, e_open, f_land) are drawn
upright; this script cuts them out (rembg isnet-anime), then animates them over a background:
the flip rotation and the jump arc are done here, so the drawings stay on-model.
Anime tricks: ground poses held on twos, flight on ones with rotational smear, rotation
trails, impact frames (black silhouette on white + inverted frame), camera shake, dust,
moonlight rim light, and whoosh / impact / wind sound.

  python3 flip_anim.py --keys DIR --bg bg.png --out flip.mp4
"""
import argparse, math, os, random, subprocess, tempfile
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

W, H, FPS = 1280, 720, 24
PAD_X, PAD_Y = 192, 108                  # world canvas is bigger than the frame so the camera can move
WW, WH = W + 2 * PAD_X, H + 2 * PAD_Y
GROUND = PAD_Y + 610                     # world y of the rooftop floor


def cutout(path, cache):
    out = os.path.join(cache, os.path.basename(path).rsplit(".", 1)[0] + "_cut.png")
    if os.path.exists(out):
        return Image.open(out).convert("RGBA")
    im = Image.open(path).convert("RGBA")
    if im.getextrema()[3][0] == 255:     # no transparency yet -> remove the background
        from rembg import new_session, remove
        im = remove(im.convert("RGB"), session=new_session("isnet-anime"))
        a = im.getchannel("A").point(lambda v: 0 if v < 40 else (255 if v > 200 else v))
        im.putalpha(a)
        # keep only the character: drop loose sparkles / stars / effect strokes not touching her
        from scipy import ndimage
        m = np.asarray(a) > 60
        lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=3))
        if n > 1:
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            keep = lab == (int(np.argmax(sizes)) + 1)
            im.putalpha(Image.fromarray((np.asarray(a) * keep).astype(np.uint8)))
    im = im.crop(im.getchannel("A").getbbox())
    im.save(out)
    return im


def prep(im, scale):
    im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    r, g, b, a = im.split()                       # night grade + moonlight rim from the upper left
    r, g, b = r.point(lambda v: v * .86), g.point(lambda v: v * .9), b.point(lambda v: min(255, v * 1.0 + 6))
    rim = ImageChops.subtract(a, ImageChops.offset(a, 4, 3)).filter(ImageFilter.GaussianBlur(1.2))
    base = Image.merge("RGBA", (r, g, b, a))
    glow = Image.new("RGBA", im.size, (205, 225, 255, 0))
    glow.putalpha(ImageChops.multiply(rim, a).point(lambda v: v * .85))
    base.alpha_composite(glow)
    arr = np.asarray(a, dtype=np.float32)
    ys, xs = np.nonzero(arr > 128)
    return {"img": base, "cx": float(xs.mean()), "cy": float(ys.mean()), "h": im.height}


def rotated(p, angle):
    """Rotate a cut-out around its centroid; returns image and centroid position inside it."""
    im = p["img"]
    big = Image.new("RGBA", (im.width * 2 + 40, im.height * 2 + 40), (0, 0, 0, 0))
    ox, oy = big.width // 2 - int(p["cx"]), big.height // 2 - int(p["cy"])
    big.paste(im, (ox, oy))
    return big.rotate(angle, resample=Image.BICUBIC, center=(big.width / 2, big.height / 2)), big.width / 2, big.height / 2


def place(canvas, p, cx, cy, angle=0.0, smear_from=None):
    if smear_from is None or abs(angle - smear_from) < 4:
        im, px, py = rotated(p, angle)
    else:                                          # rotational smear: average of sub-steps, sharp copy on top
        n = 7
        acc = np.zeros((1,), np.float32)
        layers = []
        for k in range(n):
            a = smear_from + (angle - smear_from) * (k + 1) / n
            im_k, px, py = rotated(p, a)
            layers.append(np.asarray(im_k, np.float32))
        stack = np.stack(layers)
        al = stack[..., 3:4] / 255
        col = (stack[..., :3] * al).sum(0) / np.maximum(al.sum(0), 1e-3)
        alpha = al.mean(0) * 255
        acc = np.concatenate([col, alpha], -1).clip(0, 255).astype(np.uint8)
        im = Image.fromarray(acc, "RGBA")
        sharp = layers[-1].copy()
        sharp[..., 3] *= .55
        im.alpha_composite(Image.fromarray(sharp.astype(np.uint8), "RGBA"))
    canvas.alpha_composite(im, (int(cx - px), int(cy - py)))


def ground_centroid(p, foot_x, ground=GROUND):
    """Centroid position for an upright pose standing with its lowest pixel on the ground."""
    return foot_x, ground - (p["h"] - p["cy"])


def ease(t):
    return t * t * (3 - 2 * t)


# (pose, frames, kind, angle_from, angle_to). kind: ground | lift | air | land (first ground pose after the flight)
SEQ_V1 = [("a_ready", 20, "ground", 0, 0), ("b_crouch", 14, "ground", 0, 0), ("c_takeoff", 6, "lift", 0, 14),
          ("d_tuck", 18, "air", 14, 330), ("e_open", 6, "air", 330, 360), ("f_land", 44, "land", 0, 0)]
SEQ_V2 = [("p01_ready", 18, "ground", 0, 0), ("p02_crouch", 12, "ground", 0, 0), ("p03_takeoff", 5, "lift", 0, 12),
          ("p04_arch", 4, "air", 12, 62), ("p05_tuck_in", 3, "air", 62, 112), ("p06_tuck", 9, "air", 112, 252),
          ("p07_untuck", 3, "air", 252, 302), ("p08_open", 5, "air", 302, 360), ("p09_land", 28, "land", 0, 0),
          ("p10_recover", 30, "ground", 0, 0)]


def build_track(P, seq):
    """Per-frame (pose, cx, cy, angle, airborne). Angles: positive = counter-clockwise = backward for a right-facing girl."""
    T = []
    x0 = PAD_X + 760
    land_x = x0 - 190
    landed = False
    air = [s for s in seq if s[2] == "air"]
    n_air = sum(s[1] for s in air)
    last_air = P[air[-1][0]]
    end_cy = GROUND - (last_air["h"] - last_air["cy"]) - 25
    peak = GROUND - 470
    f_air = 0
    for k, (pose, n, kind, a0, a1) in enumerate(seq):
        p = P[pose]
        for f in range(n):
            t = f / max(1, n - 1)
            if kind in ("ground", "land"):
                if kind == "land":
                    landed = True
                x = land_x - 10 if landed else x0 + (10 if "crouch" in pose else 0)
                cx, cy = ground_centroid(p, x)
                if "ready" in pose:
                    cy += 1.5 if (f // 8) % 2 else 0
                if "crouch" in pose:
                    cy += 8 * ease(min(1, f / 6))
                if kind == "land":
                    cy += 10 * math.exp(-f / 3) * math.cos(f / 1.6) if f < 12 else 0
                T.append((pose, cx, cy, 0, False))
            elif kind == "lift":
                cx, cy = ground_centroid(p, x0)
                T.append((pose, cx - 18 * t, cy - 55 * t * t, a0 + (a1 - a0) * t * t, f >= n // 2))
                sx, sy = T[-1][1], T[-1][2]
            else:
                f_air += 1
                u = f_air / n_air
                x = sx + (land_x - sx) * u
                tp = .42
                m = np.array([[0, 0, 1], [tp * tp, tp, 1], [1, 1, 1]], float)
                c2, c1, c0 = np.linalg.solve(m, [sy, peak, end_cy])
                y = c2 * u * u + c1 * u + c0
                ang = a0 + (a1 - a0) * (f + 1) / n
                T.append((pose, x, y, ang, True))
    return T


def speed_trail(d, cx, cy, ang, r, alpha):
    for k, rr in enumerate((r * .85, r, r * 1.12)):
        a1 = -ang - 10 + k * 6
        for s in range(14):                      # fading arc behind the rotation
            aa = a1 + s * 9
            al = int(alpha * (1 - s / 14))
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), aa, aa + 9, fill=(235, 242, 255, al), width=4 - k)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", required=True)
    ap.add_argument("--bg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--height", type=float, default=430, help="standing height in pixels")
    ap.add_argument("--version", type=int, default=2, help="1 = 6 poses, 2 = 10 poses")
    ap.add_argument("--fix", default="", help="per-pose size fixes, e.g. e_open=0.7,c_takeoff=1.2")
    o = ap.parse_args()
    cache = tempfile.mkdtemp()
    seq = SEQ_V2 if o.version == 2 else SEQ_V1
    POSES = [x[0] for x in seq]
    raw = {n: cutout(os.path.join(o.keys, n + ".png"), cache) for n in POSES}
    scale = o.height / raw[POSES[0]].height
    # the image model drew each pose at a slightly different zoom: match head sizes to a_ready
    fix = dict(kv.split("=") for kv in o.fix.split(",") if kv)
    P = {n: prep(raw[n], scale * float(fix.get(n, 1))) for n in POSES}

    bg = Image.open(o.bg).convert("RGB")
    k = max(WW / bg.width, WH / bg.height)
    bg = bg.resize((int(bg.width * k) + 1, int(bg.height * k) + 1), Image.LANCZOS)
    bg = bg.crop(((bg.width - WW) // 2, (bg.height - WH) // 2, (bg.width - WW) // 2 + WW, (bg.height - WH) // 2 + WH))
    bg = bg.convert("RGBA")

    T = build_track(P, seq)
    land_f = next(i for i, t in enumerate(T) if t[0] == [x[0] for x in seq if x[2] == "land"][0])
    take_f = next(i for i, t in enumerate(T) if t[0] == [x[0] for x in seq if x[2] == "lift"][0])
    rng = random.Random(3)
    dust = [(rng.uniform(-1, 1), rng.uniform(.3, 1), rng.uniform(14, 30)) for _ in range(16)]
    camx, camy = T[0][1], T[0][2] - 40
    frames = []
    held = None
    for i, (pose, cx, cy, ang, air) in enumerate(T):
        # held on twos on the ground (anime timing), ones in the air
        if not air and held is not None and i % 2 == 1 and held[0] == pose:
            pose, cx, cy, ang = held[:4]
        held = (pose, cx, cy, ang)
        world = bg.copy()
        d = ImageDraw.Draw(world, "RGBA")
        p = P[pose]
        hgt = max(0.0, GROUND - (cy + p["h"] - p["cy"])) if air else 0.0
        sw = 120 / (1 + hgt / 160)
        d.ellipse((cx - sw, GROUND - 9, cx + sw, GROUND + 9), fill=(10, 12, 30, int(120 / (1 + hgt / 200))))
        if air:
            speed_trail(d, cx, cy, ang, min(q["h"] for q in P.values()) * .75, 150)
            prev = T[i - 1][3] if i else ang
            place(world, p, cx, cy, ang, smear_from=prev)
        else:
            place(world, p, cx, cy, ang)
        if i >= land_f:                               # landing dust
            t = (i - land_f) / 16
            if t < 1:
                for dx, up, sz in dust:
                    x = cx + dx * 210 * ease(min(1, t * 1.6))
                    y = GROUND - up * 40 * t
                    r = sz * (0.4 + .7 * t)
                    d.ellipse((x - r, y - r * .5, x + r, y + r * .5), fill=(190, 195, 220, int(22 * (1 - t))))
        # camera: follow with lag, look up when she is high, punch in on landing
        camx += (cx - camx) * .18
        camy += ((cy - 40) - camy) * .14
        zoom = 1.0 + (0.1 * math.exp(-(i - land_f) / 6) if i >= land_f else 0) + (0.04 if "crouch" in pose else 0)
        sh = 14 * math.exp(-(i - land_f) / 4) if i >= land_f else 0
        jx, jy = rng.uniform(-sh, sh), rng.uniform(-sh, sh)
        vw, vh = W / zoom, H / zoom
        ccx = min(max(camx + jx, vw / 2), WW - vw / 2)
        ccy = min(max(camy + jy, vh / 2), WH - vh / 2)
        fr = world.crop((int(ccx - vw / 2), int(ccy - vh / 2), int(ccx - vw / 2 + vw), int(ccy - vh / 2 + vh)))
        fr = fr.resize((W, H), Image.LANCZOS).convert("RGB")
        if i == land_f:                                # impact frame: black silhouette on white
            sil = Image.new("RGBA", (WW, WH), (0, 0, 0, 0))
            place(sil, p, cx, cy, ang)
            m = sil.crop((int(ccx - vw / 2), int(ccy - vh / 2), int(ccx - vw / 2 + vw), int(ccy - vh / 2 + vh)))
            m = m.resize((W, H)).getchannel("A")
            fr = Image.composite(Image.new("RGB", (W, H), (12, 8, 20)), Image.new("RGB", (W, H), (255, 252, 245)), m)
            dd = ImageDraw.Draw(fr)
            ox, oy = W / 2 + (cx - camx), H * .78
            for k2 in range(40):
                a = rng.uniform(0, math.tau)
                r1, r2 = rng.uniform(260, 360), 1200
                dd.line((ox + r1 * math.cos(a), oy + r1 * math.sin(a), ox + r2 * math.cos(a), oy + r2 * math.sin(a)),
                        fill=(12, 8, 20), width=rng.randint(2, 7))
        elif i == land_f + 1:
            fr = ImageOps.invert(fr)
        frames.append(np.asarray(fr))

    total = len(frames) / FPS
    tmp = tempfile.mkdtemp()
    vid = os.path.join(tmp, "v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", vid],
                          stdin=subprocess.PIPE)
    for f in frames:
        ff.stdin.write(f.tobytes())
    ff.stdin.close()
    ff.wait()
    wd, im = int((take_f / FPS - .05) * 1000), int(land_f / FPS * 1000)
    fc = (f"anoisesrc=c=pink:a=0.05:d={total},lowpass=f=600,aformat=channel_layouts=stereo[wind];"
          f"anoisesrc=c=white:a=0.6:d=1.1,highpass=f=300,lowpass=f=2600,afade=t=in:d=0.5,afade=t=out:st=0.5:d=0.6,"
          f"adelay={wd}|{wd},aformat=channel_layouts=stereo[whoosh];"
          f"sine=f=55:d=0.5,volume=1.7,afade=t=out:st=0.03:d=0.47,adelay={im}|{im},aformat=channel_layouts=stereo[thump];"
          f"anoisesrc=c=brown:a=0.8:d=0.3,afade=t=out:d=0.3,adelay={im}|{im},aformat=channel_layouts=stereo[crunch];"
          f"[wind][whoosh][thump][crunch]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total}", o.out], check=True)
    print(f"{o.out}: {total:.2f} s, {len(frames)} frames (take-off {take_f}, landing {land_f})")


if __name__ == "__main__":
    main()
