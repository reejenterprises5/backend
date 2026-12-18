"""Moving backgrounds: 2.5D parallax camera moves from one painting + its depth map, plus ambient layers.

depth: 8/16-bit grey image, white = near (Depth Anything convention). A camera move shifts near pixels more
than far ones, so a single still background pans/dollies like a layered anime background.
"""
import math, random
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter


class Parallax:
    def __init__(self, img, depth, size=(1920, 1080), overscan=1.18):
        self.W, self.H = size
        self.os = overscan
        w, h = int(self.W * overscan), int(self.H * overscan)
        img = img.convert("RGB")
        k = max(w / img.width, h / img.height)
        img = img.resize((int(img.width * k) + 1, int(img.height * k) + 1), Image.LANCZOS)
        x0, y0 = (img.width - w) // 2, (img.height - h) // 2
        self.img = np.asarray(img.crop((x0, y0, x0 + w, y0 + h)))
        if depth is None:                                  # fallback: bottom of the frame is nearer
            d = np.tile(np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None] ** 1.5, (1, w))
        else:
            d = np.asarray(depth.convert("F").resize((img.width, img.height), Image.BILINEAR))[y0:y0 + h, x0:x0 + w]
            d = (d - d.min()) / max(1e-6, d.max() - d.min())
        self.depth = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 6)    # soft so edges stretch instead of tear
        gy, gx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.gx, self.gy = gx, gy

    def frame(self, pan=(0.0, 0.0), zoom=1.0, dolly=0.0, strength=60.0):
        """pan: camera shift in px (x, y) for the FAR plane; near planes move up to (1 + strength/100)x more.
        zoom: plain zoom. dolly: extra zoom that grows with nearness (push-in feel)."""
        h, w = self.depth.shape
        cx, cy = w / 2, h / 2
        # map output pixel -> source pixel
        u = (self.gx - self.W / 2) / zoom
        v = (self.gy - self.H / 2) / zoom
        sx = cx + u
        sy = cy + v
        d = cv2.remap(self.depth, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        par = 1.0 + strength / 100.0 * d
        dz = 1.0 + dolly * d
        sx = cx + u / dz + pan[0] * par
        sy = cy + v / dz + pan[1] * par
        out = cv2.remap(self.img, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_REFLECT)
        return Image.fromarray(out)


class Ambient:
    """Particles drawn over a background: petals, dust, embers, fireflies, rain, snow-like motes, streaks."""
    def __init__(self, kind, size=(1920, 1080), n=None, seed=1):
        self.kind, (self.W, self.H) = kind, size
        r = self.r = random.Random(seed)
        n = n or {"petals": 45, "dust": 70, "fireflies": 40, "wind": 60, "rain": 260, "lights": 50, "talismans": 18}.get(kind, 40)
        self.p = [[r.uniform(0, self.W), r.uniform(0, self.H), r.uniform(.5, 1.5), r.uniform(0, math.tau), r.uniform(.4, 1)]
                  for _ in range(n)]

    def draw(self, fr, t):
        d = ImageDraw.Draw(fr, "RGBA")
        W, H = self.W, self.H
        for q in self.p:
            x, y, s, ph, a = q
            if self.kind == "petals":
                q[0] -= 3.2 * s; q[1] += 1.6 * s + math.sin(t * 2 + ph) * 1.2
                rx, ry = 9 * s, 5 * s * abs(math.sin(t * 3 + ph)) + 1.5
                d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(255, 190, 210, int(200 * a)))
            elif self.kind == "dust":
                q[0] -= .6 * s; q[1] -= .25 * s + math.sin(t + ph) * .3
                d.ellipse((x - 2 * s, y - 2 * s, x + 2 * s, y + 2 * s), fill=(255, 240, 210, int(90 * a)))
            elif self.kind == "fireflies":
                q[0] += math.sin(t * .8 + ph) * .9; q[1] += math.cos(t * .6 + ph) * .6
                g = .5 + .5 * math.sin(t * 3 + ph * 5)
                for rr, al in ((10 * s, 35), (4 * s, 140)):
                    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(170, 210, 255, int(al * g * a)))
            elif self.kind == "wind":
                q[0] -= 14 * s; q[1] += math.sin(x / 90) * .8
                d.line((x, y, x + 30 * s, y), fill=(225, 235, 255, int(90 * a)), width=max(1, int(2 * s)))
            elif self.kind == "rain":
                q[0] -= 4 * s; q[1] += 38 * s
                d.line((x, y, x + 5 * s, y - 26 * s), fill=(190, 205, 235, int(110 * a)), width=1)
            elif self.kind == "lights":            # twinkling city lights / stars: stay put, flicker
                g = .5 + .5 * math.sin(t * (2 + 3 * a) + ph * 7)
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 235, 190, int(160 * g * a)))
                continue
            elif self.kind == "talismans":          # paper slips drifting up (spirit)
                q[1] -= 1.6 * s; q[0] += math.sin(t * 1.5 + ph) * 1.2
                w2, h2 = 10 * s, 26 * s
                ang = math.sin(t * 2 + ph) * .5
                pts = [(x + c * math.cos(ang) - e * math.sin(ang), y + c * math.sin(ang) + e * math.cos(ang))
                       for c, e in ((-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2))]
                d.polygon(pts, fill=(225, 235, 255, int(150 * a)))
            if q[0] < -60: q[0] = W + 60
            if q[0] > W + 60: q[0] = -60
            if q[1] > H + 60: q[1] = -60
            if q[1] < -60: q[1] = H + 60
        return fr


def sky_scroll(fr, mask_top, t, speed=6, alpha=.18, seed=3):
    """Soft cloud wisps scrolling across the upper part of the frame."""
    r = random.Random(seed)
    W, H = fr.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(9):
        y = r.uniform(.02, mask_top) * H
        x = (r.uniform(0, W * 1.5) - t * speed * (0.6 + i * .08)) % (W * 1.5) - W * .25
        d.ellipse((x - 260, y - 40, x + 260, y + 40), fill=(220, 230, 255, int(255 * alpha)))
    layer = layer.filter(ImageFilter.GaussianBlur(28))
    fr = fr.convert("RGBA")
    fr.alpha_composite(layer)
    return fr.convert("RGB")
