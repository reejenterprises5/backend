"""Detailed Akari backflip: a 7-shot anime action sequence at 1080p built from key drawings.

Shots: 1 wide ready - 2 close-up "Watch this." - 3 wide crouch/push/take-off (cut on action) -
4 low angle against the moon, the spin (alternating tuck drawings so it doesn't look stiff) -
5 wide landing with impact frames - 6 close-up smirk "Hmph. Too easy." - 7 wide recovery.

  python3 backflip_detailed.py --keys DIR --extra DIR --out OUT.mp4
keys:  p01_ready ... p10_recover (+ *_alt variants) key drawings (upright, side view)
extra: bg_rooftop.png, bg_moon.png, cu_determined.png, cu_smirk.png, p03b_push.png, line_watch.wav, line_easy.wav
"""
import argparse, math, os, random, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(__file__))
from flip_anim import cutout, prep, rotated, ease  # noqa: E402

W, H, FPS = 1920, 1080, 24
M = 1.15                                   # world is 15% bigger than the frame so the camera can move
WW, WH = int(W * M), int(H * M)
rng = random.Random(5)


def cover(im, w, h):
    k = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def place(world, p, cx, cy, ang=0.0, smear_from=None, dark=1.0):
    if smear_from is None or abs(ang - smear_from) < 4:
        im, px, py = rotated(p, ang)
    else:
        layers = []
        for k in range(7):
            a = smear_from + (ang - smear_from) * (k + 1) / 7
            im_k, px, py = rotated(p, a)
            layers.append(np.asarray(im_k, np.float32))
        st = np.stack(layers)
        al = st[..., 3:4] / 255
        col = (st[..., :3] * al).sum(0) / np.maximum(al.sum(0), 1e-3)
        im = Image.fromarray(np.concatenate([col, al.mean(0) * 255], -1).clip(0, 255).astype(np.uint8), "RGBA")
        sharp = layers[-1].copy()
        sharp[..., 3] *= .55
        im.alpha_composite(Image.fromarray(sharp.astype(np.uint8), "RGBA"))
    if dark != 1.0:
        r, g, b, a = im.split()
        im = Image.merge("RGBA", (r.point(lambda v: v * dark), g.point(lambda v: v * dark),
                                  b.point(lambda v: min(255, v * dark * 1.15)), a))
    world.alpha_composite(im, (int(cx - px), int(cy - py)))


def trail(d, cx, cy, ang, r, alpha, width=5):
    for k, rr in enumerate((r * .85, r, r * 1.12)):
        for s in range(16):
            aa = -ang - 10 + k * 6 + s * 9
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), aa, aa + 9,
                  fill=(235, 242, 255, int(alpha * (1 - s / 16))), width=max(1, width - k))


def camera(world, cx, cy, zoom, shake=0.0):
    vw, vh = W / zoom, H / zoom
    cx += rng.uniform(-shake, shake)
    cy += rng.uniform(-shake, shake)
    cx = min(max(cx, vw / 2), world.width - vw / 2)
    cy = min(max(cy, vh / 2), world.height - vh / 2)
    box = (int(cx - vw / 2), int(cy - vh / 2), int(cx - vw / 2 + vw), int(cy - vh / 2 + vh))
    return world.crop(box).resize((W, H), Image.LANCZOS), box


class Wind:
    """Drifting specks / streaks over every shot so the frame is never dead still."""
    def __init__(self, n=70):
        self.p = [[rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 16), rng.uniform(1, 3), rng.uniform(40, 120)]
                  for _ in range(n)]

    def draw(self, fr, speed=1.0):
        d = ImageDraw.Draw(fr, "RGBA")
        for q in self.p:
            q[0] -= q[2] * speed
            q[1] += math.sin(q[0] / 90) * .8
            if q[0] < -40:
                q[0], q[1] = W + 40, rng.uniform(0, H)
            d.line((q[0], q[1], q[0] + q[2] * 2.2 * speed, q[1]), fill=(225, 235, 255, int(q[4])), width=int(q[3]))
        return fr


def night(img):
    """Pull a bright close-up toward the night-time wide shots."""
    img = ImageEnhance.Brightness(img).enhance(.82)
    r, g, b = img.split()
    return Image.merge("RGB", (r.point(lambda v: v * .9), g.point(lambda v: v * .94), b.point(lambda v: min(255, v * 1.06))))


def ken_burns(img, n, z0, z1, dx=0.0, dy=0.0):
    base = cover(night(img), WW, WH)
    out = []
    for f in range(n):
        t = ease(f / max(1, n - 1))
        z = z0 + (z1 - z0) * t
        fr, _ = camera(base, WW / 2 + dx * t, WH / 2 + dy * t, z)
        out.append(fr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", required=True)
    ap.add_argument("--extra", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ground", type=float, default=0.86, help="floor line in the rooftop background (0-1 of height)")
    ap.add_argument("--fix", default="p02_crouch=0.85,p03_takeoff=1.1,p03b_push=1.0,p04_arch=1.1,p05_tuck_in=1.1,"
                                      "p07_untuck=1.1,p09_land=0.85")
    o = ap.parse_args()
    cache = tempfile.mkdtemp()
    X = lambda n: os.path.join(o.extra, n)
    keys = {}
    for f in sorted(os.listdir(o.keys)):
        if f.startswith("p") and f.endswith(".png"):
            keys[f[:-4]] = os.path.join(o.keys, f)
    keys["p03b_push"] = X("p03b_push.png")
    raw = {n: cutout(pth, cache) for n, pth in keys.items()}
    fix = dict(kv.split("=") for kv in o.fix.split(",") if kv)
    fx = lambda n: float(fix.get(n.replace("_alt", ""), 1))
    std = 560 / raw["p01_ready"].height                     # standing height in the wide shots
    P = {n: prep(raw[n], std * fx(n)) for n in raw}
    Pbig = {n: prep(raw[n], std * 1.45 * fx(n)) for n in raw if n.startswith(("p05", "p06", "p07"))}

    room = cover(Image.open(X("bg_rooftop.png")).convert("RGB"), WW, WH).convert("RGBA")
    moon = cover(Image.open(X("bg_moon.png")).convert("RGB"), WW, WH).convert("RGBA")
    G = int(WH * o.ground)
    wind = Wind()
    frames, marks = [], {}

    def gc(p, x):                                            # centroid for a pose standing on the floor
        return x, G - (p["h"] - p["cy"])

    def wide(seq, cam_x, cam_y, zoom, shake_from=None, dust_from=None, impact=None):
        """seq: list of (pose, cx, cy, ang, smear_from, airborne)."""
        dust = [(rng.uniform(-1, 1), rng.uniform(.3, 1), rng.uniform(20, 44)) for _ in range(14)]
        for i, (pose, cx, cy, ang, sm, air) in enumerate(seq):
            world = room.copy()
            d = ImageDraw.Draw(world, "RGBA")
            p = P[pose]
            hgt = max(0.0, G - (cy + p["h"] - p["cy"])) if air else 0.0
            sw = 170 / (1 + hgt / 220)
            d.ellipse((cx - sw, G - 12, cx + sw, G + 12), fill=(8, 10, 28, int(130 / (1 + hgt / 250))))
            if air:
                trail(d, cx, cy, ang, P["p06_tuck"]["h"] * .8, 150)
            place(world, p, cx, cy, ang, sm)
            if dust_from is not None and i >= dust_from:
                t = (i - dust_from) / 16
                if t < 1:
                    for ddx, up, sz in dust:
                        x = cx + ddx * 300 * ease(min(1, t * 1.6))
                        y = G - up * 55 * t
                        r = sz * (0.4 + .7 * t)
                        d.ellipse((x - r, y - r * .45, x + r, y + r * .45), fill=(185, 190, 215, int(26 * (1 - t))))
            sh = 0.0
            z = zoom(i) if callable(zoom) else zoom
            if shake_from is not None and i >= shake_from:
                sh = 22 * math.exp(-(i - shake_from) / 4)
            fr, box = camera(world, cam_x(i) if callable(cam_x) else cam_x, cam_y(i) if callable(cam_y) else cam_y, z, sh)
            if impact is not None and i == impact:          # black silhouette on white + burst lines
                sil = Image.new("RGBA", (WW, WH), (0, 0, 0, 0))
                place(sil, p, cx, cy, ang)
                m = sil.crop(box).resize((W, H)).getchannel("A")
                fr = Image.composite(Image.new("RGB", (W, H), (12, 8, 20)), Image.new("RGB", (W, H), (255, 252, 245)), m)
                dd = ImageDraw.Draw(fr)
                ox, oy = (cx - box[0]) * W / (box[2] - box[0]), H * .8
                for _ in range(46):
                    a = rng.uniform(0, math.tau)
                    r1 = rng.uniform(380, 520)
                    dd.line((ox + r1 * math.cos(a), oy + r1 * math.sin(a), ox + 2200 * math.cos(a), oy + 2200 * math.sin(a)),
                            fill=(12, 8, 20), width=rng.randint(3, 10))
            elif impact is not None and i == impact + 1:
                fr = ImageOps.invert(fr.convert("RGB"))
            frames.append(wind.draw(fr.convert("RGB"), 2.2 if air else 1.0))

    X0 = WW * .62
    # 1 - wide, ready (wind, slow push in)
    marks["s1"] = len(frames)
    cx, cy = gc(P["p01_ready"], X0)
    wide([("p01_ready", cx, cy + (2 if (i // 8) % 2 else 0), 0, None, False) for i in range(22)],
         lambda i: X0 - 120, G - 330, lambda i: 1.0 + .03 * i / 21)
    # 2 - close-up, "Watch this."
    marks["s2"] = len(frames)
    frames += [wind.draw(f) for f in ken_burns(Image.open(X("cu_determined.png")).convert("RGB"), 30, 1.0, 1.07, -30, 10)]
    marks["watch"] = marks["s2"] + 5
    # 3 - wide: crouch, push, take-off, arch (cut on the rise)
    marks["s3"] = len(frames)
    seq = []
    for i in range(12):
        cx, cy = gc(P["p02_crouch"], X0 + 12)
        seq.append(("p02_crouch", cx, cy + 10 * ease(min(1, i / 5)), 0, None, False))
    for i in range(3):
        cx, cy = gc(P["p03b_push"], X0 + 6)
        seq.append(("p03b_push", cx, cy - 6 * i, 0, None, False))
    cx, cy = gc(P["p03_takeoff"], X0)
    for i in range(3):
        seq.append(("p03_takeoff", cx - 10 * i, cy - 30 - 40 * i, 4 * i, None, i > 0))
    for i in range(4):
        ang = 12 + 13 * (i + 1)
        seq.append(("p04_arch" if i < 2 else "p04_arch_alt", cx - 30 - 14 * i, cy - 150 - 70 * i, ang, ang - 13, True))
    marks["takeoff"] = marks["s3"] + 13
    wide(seq, lambda i: X0 - 100 - 4 * max(0, i - 15), lambda i: G - 330 - 22 * max(0, i - 14),
         lambda i: 1.04 if i < 12 else 1.0)
    # 4 - low angle against the moon: the spin, big, backlit, alternating drawings
    marks["s4"] = len(frames)
    n4 = 26
    for i in range(n4):
        t = i / (n4 - 1)
        ang = 64 + 236 * (0.3 * t + 0.7 * ease(t))
        prev = 64 + 236 * (0.3 * max(0, t - 1 / n4) + 0.7 * ease(max(0, t - 1 / n4)))
        if ang < 112:
            pose = "p05_tuck_in" if i % 4 < 2 else "p05_tuck_in_alt"
        elif ang < 262:
            pose = "p06_tuck" if (i // 2) % 2 == 0 else "p06_tuck_alt"
        else:
            pose = "p07_untuck" if i % 4 < 2 else "p07_untuck_alt"
        world = moon.copy()
        d = ImageDraw.Draw(world, "RGBA")
        cx = WW * .5 - 120 * t
        cy = WH * .52 - 60 * math.sin(math.pi * t)
        p = Pbig[pose]
        trail(d, cx, cy, ang, p["h"] * .75, 170, 7)
        place(world, p, cx, cy, ang, prev, dark=.62)
        fr, _ = camera(world, WW / 2 - 40 * t, WH / 2 + 20 * t, 1.0 + .05 * t)
        if i in (0, 1):                                      # cut flash
            fr = Image.blend(fr.convert("RGB"), Image.new("RGB", (W, H), (255, 255, 255)), .5 - .25 * i)
        frames.append(wind.draw(fr.convert("RGB"), 3.0))
    # 5 - wide: open out, drop, land (impact frames), dust, shake
    marks["s5"] = len(frames)
    land_x = X0 - 300
    seq = []
    for i in range(6):
        p = P["p08_open" if i % 3 != 2 else "p08_open_alt"]
        ang = 310 + 50 * ease((i + 1) / 6)
        _, gy = gc(p, land_x)
        seq.append(("p08_open" if i % 3 != 2 else "p08_open_alt", land_x + 30 * (1 - i / 5), gy - 260 * (1 - (i + 1) / 6) ** 1.6 - 20,
                    ang, ang - 9, True))
    for i in range(18):
        cx, cy = gc(P["p09_land"], land_x - 10)
        settle = 12 * math.exp(-i / 3) * math.cos(i / 1.6) if i < 12 else 0
        seq.append(("p09_land", cx, cy + settle, 0, None, False))
    marks["impact"] = marks["s5"] + 6
    wide(seq, lambda i: land_x + 60, lambda i: G - 300, lambda i: 1.0 + (.1 * math.exp(-(i - 6) / 6) if i >= 6 else 0),
         shake_from=6, dust_from=6, impact=6)
    # 6 - close-up smirk, "Hmph. Too easy."
    marks["s6"] = len(frames)
    frames += [wind.draw(f) for f in ken_burns(Image.open(X("cu_smirk.png")).convert("RGB"), 58, 1.06, 1.0, 20, -10)]
    marks["easy"] = marks["s6"] + 6
    # 7 - wide recovery, slow pull out
    marks["s7"] = len(frames)
    cx, cy = gc(P["p10_recover"], land_x)
    wide([("p10_recover", cx, cy + (2 if (i // 10) % 2 else 0), 0, None, False) for i in range(36)],
         lambda i: land_x + 120, G - 340, lambda i: 1.06 - .06 * ease(i / 35))

    total = len(frames) / FPS
    tmp = tempfile.mkdtemp()
    vid = os.path.join(tmp, "v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-pix_fmt", "yuv420p",
                           "-crf", "17", vid], stdin=subprocess.PIPE)
    for f in frames:
        ff.stdin.write(np.asarray(f).tobytes())
    ff.stdin.close()
    ff.wait()
    ms = lambda k: int(marks[k] / FPS * 1000)
    tk, s4, im = ms("takeoff"), ms("s4"), ms("impact")
    fc = (f"anoisesrc=c=pink:a=0.06:d={total},lowpass=f=700,aformat=channel_layouts=stereo[wind];"
          f"[1:a]adelay={ms('watch')}|{ms('watch')},aformat=channel_layouts=stereo,volume=1.6[v1];"
          f"[2:a]adelay={ms('easy')}|{ms('easy')},aformat=channel_layouts=stereo,volume=1.6[v2];"
          f"anoisesrc=c=brown:a=0.5:d=0.2,afade=t=out:d=0.2,adelay={tk}|{tk},aformat=channel_layouts=stereo[kick];"
          f"anoisesrc=c=white:a=0.55:d=1.4,highpass=f=250,lowpass=f=2400,afade=t=in:d=0.6,afade=t=out:st=0.7:d=0.7,"
          f"adelay={s4}|{s4},aformat=channel_layouts=stereo[whoosh];"
          f"sine=f=110:d=1.1,volume=0.25,afade=t=in:d=0.3,afade=t=out:st=0.5:d=0.6,adelay={s4}|{s4},aformat=channel_layouts=stereo[hum];"
          f"sine=f=52:d=0.55,volume=1.8,afade=t=out:st=0.03:d=0.52,adelay={im}|{im},aformat=channel_layouts=stereo[thump];"
          f"anoisesrc=c=brown:a=0.9:d=0.35,afade=t=out:d=0.35,adelay={im}|{im},aformat=channel_layouts=stereo[crunch];"
          f"[wind][v1][v2][kick][whoosh][hum][thump][crunch]amix=inputs=8:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", X("line_watch.wav"), "-i", X("line_easy.wav"),
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total}", o.out], check=True)
    print(f"{o.out}: {total:.2f} s, {len(frames)} frames, shots at {[marks[k] for k in marks if k.startswith('s')]}")


if __name__ == "__main__":
    main()
