"""Talking close-ups: swap mouth-open / eyes-closed patches onto a portrait, driven by the voice.

Variants come from the Kaggle portrait job: base.png, mouth.png (mouth open), blink.png (eyes closed) and
boxes.json {"mouth": [x0,y0,x1,y1], "eyes": [x0,y0,x1,y1]} in base-image pixels. Only the boxed regions are
taken from the variants (feathered), so the rest of the picture never flickers.
"""
import json, math, os, random
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter


def mouth_track(wav, fps=12, offset=0.0, length=None, thresh=0.12):
    """Per-frame 0/1/2 mouth state (closed / half / open) from the voice loudness, at `fps` (anime: on twos)."""
    a, sr = sf.read(wav, always_2d=True)
    a = a.mean(1)
    hop = sr / fps
    n = int(math.ceil(len(a) / hop))
    rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(n)])
    rms /= max(1e-6, np.percentile(rms, 95))
    st = np.where(rms > .55, 2, np.where(rms > thresh, 1, 0))
    # never hold the same open shape for long: real anime flaps alternate
    for i in range(1, len(st)):
        if st[i] == 2 and st[i - 1] == 2:
            st[i] = 1
    lead = int(round(offset * fps))
    st = np.concatenate([np.zeros(max(0, lead), int), st])
    if length is not None:
        st = np.concatenate([st, np.zeros(max(0, length - len(st)), int)])[:length]
    return st


def blink_track(n, fps=12, seed=1):
    r = random.Random(seed)
    out = np.zeros(n, int)
    i = int(r.uniform(.6, 1.6) * fps)
    while i < n:
        out[i:i + 2] = 1                       # eyes closed for 2 drawings (~0.17 s)
        i += int(r.uniform(2.2, 4.2) * fps)
    return out


class Portrait:
    def __init__(self, folder):
        self.base = Image.open(os.path.join(folder, "base.png")).convert("RGB")
        boxes = json.load(open(os.path.join(folder, "boxes.json")))
        self.layers = {}
        for key, fn in (("mouth", "mouth.png"), ("eyes", "blink.png")):
            p = os.path.join(folder, fn)
            if key in boxes and boxes[key] and os.path.exists(p):
                v = Image.open(p).convert("RGB").resize(self.base.size)
                x0, y0, x1, y1 = [int(c) for c in boxes[key]]
                pad = int(.25 * max(x1 - x0, y1 - y0))
                m = Image.new("L", self.base.size, 0)
                ImageDraw.Draw(m).ellipse((x0 - pad, y0 - pad, x1 + pad, y1 + pad), fill=255)
                m = m.filter(ImageFilter.GaussianBlur(pad * .45 + 2))
                self.layers[key] = (v, m)

    def frame(self, mouth=0, blink=0):
        im = self.base
        if mouth and "mouth" in self.layers:
            v, m = self.layers["mouth"]
            if mouth == 1:                          # half open: blend
                m = m.point(lambda x: x * .55)
            im = Image.composite(v, im, m)
        if blink and "eyes" in self.layers:
            v, m = self.layers["eyes"]
            im = Image.composite(v, im, m)
        return im
