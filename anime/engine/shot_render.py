"""Render one anime shot from a recipe (dict) to an MP4 (video only).

Background moves every frame (24 fps): 2.5D parallax from a depth map, ambient particles, cloud wisps.
Characters update 12 times a second ("on twos"): cut-out drawings with hair/cloth sway, breathing,
walk/run cycles, paths, shadows. Close-ups: portrait split into character + blurred background layers
(parallax), blinking, mouth flaps from the voice, hair sway.

Recipe keys (all optional except type/dur):
  type: "stage" | "close" | "insert" | "reuse" | "title"
  dur: seconds
  bg: path, depth: path, grade: {bright, sat, tint:[r,g,b], vignette}
  cam: [[t, pan_x, pan_y, zoom, dolly], ...]   (keyframes, eased)
  ambient: ["petals", "wind", ...]   clouds: true
  chars: [{frames:[paths], cycle_fps:12, path:[[t, x, y, height]], flip:false, sway:1.0, breathe:1.0,
           shadow:true, vanish:[t0, t1], glow:[r,g,b], pulse_wav: path}]
  portrait: folder (base.png, mouth.png, blink.png, boxes.json), voice: [[t_start, wav], ...]
  image: path (insert), glow: true
  clip: path, clip_in, clip_out (reuse)
  text: title text, sub: subtitle (title)
  fx: ["flash_in", "shake:t0:t1:amp", "desat_ramp", "glitch:t0:t1", "fade_out", "fade_in", "white_out"]
"""
import json, math, os, random, subprocess, sys, tempfile
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

sys.path.insert(0, os.path.dirname(__file__))
from parallax import Parallax, Ambient, sky_scroll          # noqa: E402
from portrait import mouth_track, blink_track               # noqa: E402
from flip_anim import cutout                                 # noqa: E402

W, H, FPS, DRAW_FPS = 1920, 1080, 24, 12
CACHE = os.path.expanduser("~/.cache/anime_cutouts")
os.makedirs(CACHE, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def keyed(keys, t, n):
    """Interpolate keyframes [[t, v1..vn]] with easing."""
    if not keys:
        return None
    if t <= keys[0][0]:
        return keys[0][1:1 + n]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
            return [a[i] + (b[i] - a[i]) * u for i in range(1, 1 + n)]
    return keys[-1][1:1 + n]


def grade(im, g):
    if not g:
        return im
    if "bright" in g:
        im = ImageEnhance.Brightness(im).enhance(g["bright"])
    if "sat" in g:
        im = ImageEnhance.Color(im).enhance(g["sat"])
    if "tint" in g:
        r, gg, b = im.split()
        tr, tg, tb = g["tint"]
        im = Image.merge("RGB", (r.point(lambda v: min(255, v * tr)), gg.point(lambda v: min(255, v * tg)),
                                 b.point(lambda v: min(255, v * tb))))
    if g.get("vignette"):
        im = vignette(im, g["vignette"])
    return im


_VIG = {}


def vignette(im, k):
    if k not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _VIG[k] = np.clip(1 - k * np.clip(r - .55, 0, None) ** 1.6, 0, 1)[..., None]
    return Image.fromarray((np.asarray(im, np.float32) * _VIG[k]).astype(np.uint8))


class Sprite:
    """A cut-out drawing with procedural secondary motion."""
    def __init__(self, path, height, flip=False):
        im = cutout(path, CACHE)
        k = height / im.height
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
        if flip:
            im = ImageOps.mirror(im)
        self.im = im
        a = np.asarray(im)[..., 3].astype(np.float32) / 255
        ys, xs = np.nonzero(a > .5)
        self.cx = float(xs.mean()) if len(xs) else im.width / 2
        self.arr = np.asarray(im)
        h, w = a.shape
        gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.gx, self.gy = gx, gy
        # sway weight: outer pixels (hair ends, skirt, jacket edges) move, the body core stays
        dx = np.abs(gx - self.cx) / max(1.0, w / 2)
        self.wsway = np.clip(dx * 1.4, 0, 1) ** 1.3 * (1 - gy / h * .35)

    def render(self, t, sway=1.0, breathe=1.0, seed=0):
        if sway <= 0 and breathe <= 0:
            return self.im
        h, w = self.gx.shape
        amp = 7.0 * sway * (h / 900)
        ph = seed * 1.7
        dx = amp * self.wsway * np.sin(t * 2.4 + self.gy / 70.0 + ph) + amp * .5 * self.wsway * np.sin(t * 5.1 + self.gy / 33.0)
        dy = amp * .25 * self.wsway * np.sin(t * 2.0 + self.gx / 80.0 + ph)
        b = 1 + .006 * breathe * math.sin(t * 2 * math.pi / 3.2 + ph)      # breathing: chest/shoulders rise
        sy = (self.gy - h) / b + h
        out = cv2.remap(self.arr, (self.gx - dx).astype(np.float32), (sy - dy).astype(np.float32),
                        cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        return Image.fromarray(out, "RGBA")


def shade_for_scene(sp_img, g):
    """Match a cut-out to the background's light (night = cooler and darker)."""
    if not g:
        return sp_img
    r, gg, b, a = sp_img.split()
    rgb = Image.merge("RGB", (r, gg, b))
    rgb = grade(rgb, {k: v for k, v in g.items() if k != "vignette"})
    out = rgb.convert("RGBA")
    out.putalpha(a)
    return out


class Shot:
    def __init__(self, R):
        self.R = R
        self.n = int(round(R["dur"] * FPS))
        self.rng = random.Random(R.get("seed", 1))

    # ---------- stage: background + characters ----------
    def setup_stage(self):
        R = self.R
        bg = Image.open(R["bg"])
        depth = Image.open(R["depth"]) if R.get("depth") and os.path.exists(R["depth"]) else None
        self.px = Parallax(bg, depth, overscan=R.get("overscan", 1.18))
        self.amb = [Ambient(k, seed=i + 3) for i, k in enumerate(R.get("ambient", []))]
        self.chars = []
        for c in R.get("chars", []):
            h0 = c["path"][0][3]
            sprites = [Sprite(f, h0, c.get("flip", False)) for f in c["frames"]]
            pulse = None
            if c.get("pulse_wav"):
                pulse = [(t0, mouth_track(w, FPS, 0)) for t0, w in c["pulse_wav"]]
            self.chars.append((c, sprites, h0, pulse))

    def stage_frame(self, i):
        R, t = self.R, i / FPS
        cam = keyed(R.get("cam"), t, 4) or [0, 0, 1, 0]
        fr = self.px.frame(pan=(cam[0], cam[1]), zoom=cam[2], dolly=cam[3], strength=R.get("parallax", 70))
        if R.get("bg_blur"):
            k = int(R["bg_blur"]) | 1
            fr = Image.fromarray(cv2.blur(np.asarray(fr), (k, 1)))
        if R.get("clouds"):
            fr = sky_scroll(fr, .35, t)
        fr = grade(fr, R.get("grade"))
        fr = fr.convert("RGBA")
        td = math.floor(t * DRAW_FPS) / DRAW_FPS            # characters on twos
        for k, (c, sprites, h0, pulse) in enumerate(self.chars):
            x, y, hgt = keyed(c["path"], td, 3)
            if not c.get("screen"):
                # camera moves characters too (they stand on the near-ish plane)
                x += -cam[0] * (1 + R.get("parallax", 70) / 100 * c.get("depth", .7)) * cam[2]
                y += -cam[1] * cam[2]
                x = W / 2 + (x - W / 2) * cam[2]
                y = H / 2 + (y - H / 2) * cam[2]
            idx = int(td * c.get("cycle_fps", DRAW_FPS)) % len(sprites) if len(sprites) > 1 else 0
            sp = sprites[idx]
            im = sp.render(td, c.get("sway", 1.0), c.get("breathe", 1.0), seed=k)
            s = hgt / h0 * cam[2]
            if abs(s - 1) > .01:
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            im = shade_for_scene(im, c.get("shade", R.get("char_grade")))
            if c.get("silhouette"):
                a_ = im.getchannel("A").filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * c.get("silhouette", .6)))
                im = Image.new("RGBA", im.size, tuple(c.get("sil_color", (40, 38, 55))) + (0,))
                im.putalpha(a_)
            if c.get("glow") is not None:
                g = 1.0
                if pulse:
                    for t0, tr in pulse:
                        j = int((t - t0) * FPS)
                        if 0 <= j < len(tr):
                            g = 1 + .45 * tr[j]
                glow = Image.new("RGBA", im.size, tuple(c["glow"]) + (0,))
                glow.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(25)).point(lambda v: int(min(255, v * .9 * g))))
                big = Image.new("RGBA", (im.width + 120, im.height + 120), (0, 0, 0, 0))
                big.alpha_composite(glow, (60, 60))
                big = big.filter(ImageFilter.GaussianBlur(20))
                fr.alpha_composite(big, (int(x - im.width / 2 - 60), int(y - im.height - 60)))
                if g > 1:
                    im = ImageEnhance.Brightness(im).enhance(g)
            alpha_mult = 1.0
            if c.get("vanish"):
                v0, v1 = c["vanish"]
                if t >= v1:
                    continue
                if t >= v0:
                    u = (t - v0) / (v1 - v0)
                    alpha_mult = (1 - u) * (1 if (i // 2) % 2 == 0 else .35)
                    shift = int(18 * u * math.sin(i * 2.3))
                    r_, g_, b_, a_ = im.split()
                    im = Image.merge("RGBA", (ImageChops_offset(r_, shift), g_, ImageChops_offset(b_, -shift), a_))
            if c.get("shadow", True):
                d = ImageDraw.Draw(fr, "RGBA")
                sw = im.width * .38
                d.ellipse((x - sw, y - 10, x + sw, y + 10), fill=(10, 10, 25, int(90 * alpha_mult)))
            if alpha_mult < 1:
                im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha_mult)))
            fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height)))
        fr = fr.convert("RGB")
        for a in self.amb:
            fr = a.draw(fr, t)
        return fr

    # ---------- close-up: portrait with blink, mouth, sway, parallax ----------
    def setup_close(self):
        R = self.R
        folder = R["portrait"]
        base = Image.open(os.path.join(folder, "base.png")).convert("RGB")
        k = max(W * 1.12 / base.width, H * 1.12 / base.height)
        size = (int(base.width * k), int(base.height * k))
        self.pbase = base.resize(size, Image.LANCZOS)
        boxes = json.load(open(os.path.join(folder, "boxes.json"))) if os.path.exists(os.path.join(folder, "boxes.json")) else {}
        self.variants = {}
        for key, fn in (("mouth", "mouth.png"), ("eyes", "blink.png")):
            p = os.path.join(folder, fn)
            if boxes.get(key) and os.path.exists(p):
                v = Image.open(p).convert("RGB").resize(size, Image.LANCZOS)
                x0, y0, x1, y1 = [c * k for c in boxes[key]]
                pad = .3 * max(x1 - x0, y1 - y0)
                m = Image.new("L", size, 0)
                ImageDraw.Draw(m).ellipse((x0 - pad, y0 - pad, x1 + pad, y1 + pad), fill=255)
                self.variants[key] = (v, m.filter(ImageFilter.GaussianBlur(pad * .4 + 2)))
        # character / background split for parallax
        cut = cutout(os.path.join(folder, "base.png"), CACHE + "/full")  # cropped; recompute full-size mask
        from rembg import new_session, remove
        mpath = os.path.join(CACHE, os.path.basename(folder.rstrip("/")) + "_mask.png")
        if not os.path.exists(mpath):
            remove(base, session=new_session("isnet-anime")).getchannel("A").save(mpath)
        mask = Image.open(mpath).resize(size).point(lambda v: 255 if v > 100 else 0).filter(ImageFilter.GaussianBlur(2))
        self.pmask = mask
        bgfill = cv2.inpaint(np.asarray(self.pbase), (np.asarray(mask.filter(ImageFilter.MaxFilter(15))) > 0).astype(np.uint8) * 255,
                             9, cv2.INPAINT_TELEA)
        self.pbg = Image.fromarray(bgfill).filter(ImageFilter.GaussianBlur(10))
        n_draw = int(math.ceil(R["dur"] * DRAW_FPS)) + 2
        self.mouth = np.zeros(n_draw, int)
        for t0, wav in R.get("voice", []):
            tr = mouth_track(wav, DRAW_FPS, t0, n_draw)
            self.mouth = np.maximum(self.mouth, tr)
        self.blink = blink_track(n_draw, DRAW_FPS, R.get("seed", 1)) if R.get("blink", True) else np.zeros(n_draw, int)
        a = np.asarray(mask, np.float32) / 255
        h, w = a.shape
        gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.cgx, self.cgy = gx, gy
        # hair sway weight: character pixels far from the face centre
        fx, fy = (np.mean(boxes["eyes"][0::2]) * k, np.mean(boxes["eyes"][1::2]) * k) if boxes.get("eyes") else (w / 2, h / 2.5)
        dist = np.sqrt(((gx - fx) / w) ** 2 + ((gy - fy) / h) ** 2)
        self.cw = np.clip((dist - .16) * 3, 0, 1)

    def close_frame(self, i):
        R, t = self.R, i / FPS
        j = int(t * DRAW_FPS)
        td = j / DRAW_FPS
        ch = self.pbase
        if self.mouth[j] and "mouth" in self.variants:
            v, m = self.variants["mouth"]
            ch = Image.composite(v, ch, m if self.mouth[j] == 2 else m.point(lambda x: x * .6))
        if self.blink[j] and "eyes" in self.variants:
            v, m = self.variants["eyes"]
            ch = Image.composite(v, ch, m)
        sway = R.get("sway", 1.0)
        amp = 6 * sway
        dx = amp * self.cw * np.sin(td * 2.2 + self.cgy / 60.0)
        dy = amp * .3 * self.cw * np.sin(td * 1.7 + self.cgx / 90.0)
        rgba = np.dstack([np.asarray(ch), np.asarray(self.pmask)])
        rgba = cv2.remap(rgba, (self.cgx - dx).astype(np.float32), (self.cgy - dy).astype(np.float32), cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_REFLECT)
        cam = keyed(R.get("cam"), t, 4) or [0, 0, 1, 0]
        bw, bh = self.pbase.size
        # background moves half as much as the character (depth), plus a slow drift
        def place(img, par):
            z = cam[2] * (1 + cam[3] * par)
            vw, vh = W / z, H / z
            cx = bw / 2 + cam[0] * par + math.sin(t * .5) * 6 * (1 - par)
            cy = bh / 2 + cam[1] * par
            box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
            return img.transform((W, H), Image.EXTENT, box, Image.BILINEAR)
        bg = place(self.pbg, .5).convert("RGBA")
        fg = place(Image.fromarray(rgba, "RGBA"), 1.0)
        bg.alpha_composite(fg)
        fr = grade(bg.convert("RGB"), R.get("grade"))
        for a in getattr(self, "amb", []):
            fr = a.draw(fr, t)
        return fr

    # ---------- insert: still image with glow pulse ----------
    def insert_frame(self, i):
        R, t = self.R, i / FPS
        if not hasattr(self, "ins"):
            src = Image.open(R["image"]).convert("RGB")
            if R.get("crop"):
                x0, y0, x1, y1 = R["crop"]
                src = src.crop((int(x0 * src.width), int(y0 * src.height), int(x1 * src.width), int(y1 * src.height)))
            if R.get("blur_region"):
                x0, y0, x1, y1 = R["blur_region"]
                m = Image.new("L", src.size, 0)
                ImageDraw.Draw(m).ellipse((x0 * src.width, y0 * src.height, x1 * src.width, y1 * src.height), fill=255)
                m = m.filter(ImageFilter.GaussianBlur(src.width * .03))
                src = Image.composite(src.filter(ImageFilter.GaussianBlur(src.width * .02)), src, m)
            if R.get("phone"):
                back = Image.open(R["phone"]).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(14))
                back = ImageEnhance.Brightness(back).enhance(.7)
                pw, ph = 560, 1000
                scr = src.resize((pw - 40, int((pw - 40) * src.height / src.width)))
                phone = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
                d = ImageDraw.Draw(phone)
                d.rounded_rectangle((0, 0, pw - 1, ph - 1), 60, fill=(20, 20, 26, 255))
                d.rounded_rectangle((20, 20, pw - 21, ph - 21), 44, fill=(235, 235, 240, 255))
                phone.paste(scr, (20, (ph - scr.height) // 2))
                fade = Image.new("L", scr.size, 0)          # photo edges fading
                fd = ImageDraw.Draw(fade)
                for k in range(30):
                    fd.rectangle((k * 3, k * 3, scr.width - k * 3, scr.height - k * 3), fill=int(255 * (1 - k / 30)))
                phone.paste(Image.new("RGB", scr.size, (235, 235, 240)), (20, (ph - scr.height) // 2), fade)
                back = back.convert("RGBA")
                back.alpha_composite(phone.rotate(-8, expand=True, resample=Image.BICUBIC), (W // 2 - 330, 20))
                src = back.convert("RGB")
            if R.get("chalk"):
                src = src.copy()
            self.ins = src
        cam = keyed(R.get("cam"), t, 4) or [0, 0, 1.0 + .06 * t / R["dur"], 0]
        z = cam[2]
        bw, bh = self.ins.size
        k = max(W / bw, H / bh)
        vw, vh = W / (k * z), H / (k * z)
        cx, cy = bw / 2 + cam[0], bh / 2 + cam[1]
        fr = self.ins.transform((W, H), Image.EXTENT, (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2), Image.BILINEAR)
        if R.get("glow"):
            g = .5 + .5 * math.sin(t * 5)
            hi = fr.point(lambda v: 255 if v > 200 else 0).convert("L").filter(ImageFilter.GaussianBlur(30))
            gold = Image.new("RGB", (W, H), (255, 200, 90))
            fr = Image.composite(gold, fr, hi.point(lambda v: int(v * (.35 + .4 * g))))
        if R.get("chalk"):                               # blackboard roster; one name crumbles away
            d = ImageDraw.Draw(fr, "RGBA")
            f = ImageFont.truetype(FONT, 64)
            d.text((W * .18, H * .2), R["chalk"]["title"], font=f, fill=(235, 240, 230, 230))
            for k, (name, vanish) in enumerate(R["chalk"]["names"]):
                a = 230
                y = H * .34 + k * 95
                if vanish is not None and t > vanish:
                    u = min(1, (t - vanish) / 1.2)
                    a = int(230 * (1 - u))
                    for _ in range(int(40 * u)):
                        px_, py_ = W * .22 + self.rng.uniform(0, 420), y + 30 + self.rng.uniform(0, 40) + 260 * u * self.rng.random()
                        d.ellipse((px_ - 2, py_ - 2, px_ + 2, py_ + 2), fill=(235, 240, 230, int(200 * (1 - u))))
                d.text((W * .22, y), name, font=f, fill=(235, 240, 230, a))
        fr = grade(fr, R.get("grade"))
        for a in getattr(self, "amb", []):
            fr = a.draw(fr, t)
        return fr

    def title_frame(self, i):
        R, t = self.R, i / FPS
        if not hasattr(self, "tbg"):
            self.tbg = Image.open(R["bg"]).convert("RGB").resize((W, H)) if R.get("bg") else Image.new("RGB", (W, H), (8, 8, 18))
            self.tbg = ImageEnhance.Brightness(self.tbg.filter(ImageFilter.GaussianBlur(6))).enhance(.45)
        fr = self.tbg.copy()
        d = ImageDraw.Draw(fr)
        a = ease(t / .6)
        f1 = ImageFont.truetype(FONT, 150)
        f2 = ImageFont.truetype(FONT, 46)
        txt = R.get("text", "")
        tw = d.textlength(txt, font=f1)
        spacing = 8 + 30 * (1 - a)
        x = W / 2 - (tw + spacing * (len(txt) - 1)) / 2
        for ch in txt:
            d.text((x, H / 2 - 110), ch, font=f1, fill=(int(255 * a), int(225 * a), int(160 * a)))
            x += d.textlength(ch, font=f1) + spacing
        if R.get("sub"):
            sw = d.textlength(R["sub"], font=f2)
            d.text((W / 2 - sw / 2, H / 2 + 70), R["sub"], font=f2, fill=(int(230 * a),) * 3)
        for am in getattr(self, "amb", []):
            fr = am.draw(fr, t)
        return fr

    def frames(self):
        R = self.R
        typ = R["type"]
        if typ == "stage":
            self.setup_stage()
            get = self.stage_frame
        elif typ == "close":
            self.setup_close()
            self.amb = [Ambient(k, seed=i + 5) for i, k in enumerate(R.get("ambient", []))]
            get = self.close_frame
        elif typ == "insert":
            self.amb = [Ambient(k, seed=i + 7) for i, k in enumerate(R.get("ambient", []))]
            get = self.insert_frame
        elif typ == "title":
            self.amb = [Ambient(k, seed=i + 9) for i, k in enumerate(R.get("ambient", []))]
            get = self.title_frame
        else:
            raise ValueError(typ)
        fx = R.get("fx", [])
        for i in range(self.n):
            fr = get(i)
            fr = apply_fx(fr, fx, i, self.n, self.rng)
            yield fr


def ImageChops_offset(ch, dx):
    from PIL import ImageChops
    return ImageChops.offset(ch, dx, 0)


def apply_fx(fr, fx, i, n, rng):
    t = i / FPS
    for f in fx:
        p = f.split(":")
        k = p[0]
        if k == "flash_in" and i < 6:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 1 - i / 6)
        elif k == "white_out" and i > n - 8:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), (i - (n - 8)) / 8)
        elif k == "fade_in" and i < 12:
            fr = Image.blend(Image.new("RGB", (W, H)), fr, i / 12)
        elif k == "fade_out" and i > n - 18:
            fr = Image.blend(fr, Image.new("RGB", (W, H)), (i - (n - 18)) / 18)
        elif k == "shake":
            t0, t1, amp = float(p[1]), float(p[2]), float(p[3])
            if t0 <= t <= t1:
                a = amp * (1 - (t - t0) / max(1e-6, t1 - t0))
                fr = ImageChops_offset(fr, int(rng.uniform(-a, a)))
        elif k == "speedlines":
            d = ImageDraw.Draw(fr, "RGBA")
            for _ in range(26):
                y = rng.uniform(0, H)
                if H * .3 < y < H * .75 and rng.random() < .7:
                    continue
                x = rng.uniform(-200, W)
                d.line((x, y, x + rng.uniform(200, 600), y), fill=(255, 255, 255, int(rng.uniform(60, 150))), width=rng.randint(1, 4))
        elif k == "goldthread":
            d = ImageDraw.Draw(fr, "RGBA")
            u = min(1, t / 2.5)
            x0, y0, x1, y1 = W * .1, H * .95, W * .1 + (W * .75) * u, H * .95 - (H * .6) * u
            for wdt, al in ((18, 40), (8, 110), (3, 255)):
                d.line((x0, y0, x1, y1), fill=(255, 210, 110, al), width=wdt)
        elif k == "desat_ramp":
            fr = ImageEnhance.Color(fr).enhance(1 - .7 * i / max(1, n - 1))
        elif k == "glitch":
            t0, t1 = float(p[1]), float(p[2])
            if t0 <= t <= t1 and i % 3 != 0:
                arr = np.asarray(fr).copy()
                for _ in range(6):
                    y = rng.randint(0, H - 40)
                    hh = rng.randint(6, 40)
                    arr[y:y + hh] = np.roll(arr[y:y + hh], rng.randint(-60, 60), axis=1)
                arr[..., 0] = np.roll(arr[..., 0], 8, axis=1)
                fr = Image.fromarray(arr)
    return fr


def render(R, out):
    sh = Shot(R)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fr in sh.frames():
        ff.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    ff.stdin.close()
    ff.wait()
    return sh.n


if __name__ == "__main__":
    R = json.load(open(sys.argv[1]))
    print(render(R, sys.argv[2]), "frames")
