"""Motion-manga compositor: turns still anime images into an animated scene
sequence - camera pans/zooms, glow pulses, floating sparks, flash cuts,
camera shake, burned-in subtitles and a title card - then muxes the voice.

    pipeline/heavy.sh python3 anime/engine/motion_manga.py SPEC.json OUT.mp4

SPEC.json:
{
  "fps": 24, "size": [1280, 720],
  "scenes": [
    {"image": "s1.jpg", "start": 0, "end": 8,
     "zoom": [1.0, 1.12], "focus": [[0.5, 0.5], [0.4, 0.5]],
     "glow": [0.5, 0.11], "sparks": 40, "flash_in": false, "shake": 0}
  ],
  "voice": [{"file": "l1.wav", "at": 0.8}],
  "subs": [{"text": "...", "start": 0.8, "end": 6.9}],
  "title": {"start": 19, "end": 22, "main": "HOSHINO", "sub": "Episode 1"},
  "fade": 0.6
}
Paths are relative to the spec file.
"""
import json
import math
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


class Sparks:
    def __init__(self, n, seed):
        r = random.Random(seed)
        self.p = [(r.random(), r.random(), r.uniform(0.02, 0.07), r.uniform(1.5, 4.0), r.uniform(0, 6.28), r.uniform(-0.02, 0.02))
                  for _ in range(n)]

    def draw(self, img, t, color=(255, 210, 120)):
        w, h = img.size
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for x0, y0, vy, r, ph, vx in self.p:
            x = ((x0 + vx * t + 0.01 * math.sin(t * 1.3 + ph)) % 1.0) * w
            y = ((y0 - vy * t) % 1.0) * h
            a = int(140 + 115 * math.sin(t * 5 + ph))
            d.ellipse([x - r * 2.5, y - r * 2.5, x + r * 2.5, y + r * 2.5], fill=color + (a // 5,))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 210, a))
        img.alpha_composite(layer)


def glow(img, cx, cy, t, radius):
    pulse = 0.6 + 0.4 * math.sin(t * 4.0)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k in range(6, 0, -1):
        r = radius * k / 6 * (0.85 + 0.3 * pulse)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 205, 110, int(22 * pulse)))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius / 4)))


def subtitle(img, text):
    w, h = img.size
    f = ImageFont.truetype(FONT_BOLD, int(h * 0.045))
    d = ImageDraw.Draw(img)
    tw = d.textlength(text, font=f)
    x, y = (w - tw) / 2, h * 0.86
    d.text((x, y), text, font=f, fill=(255, 255, 255), stroke_width=max(2, h // 240), stroke_fill=(10, 10, 20))


def title_card(size, t, main, sub):
    w, h = size
    img = Image.new("RGBA", size, (6, 8, 18, 255))
    d = ImageDraw.Draw(img)
    a = int(255 * ease(t / 0.8))
    f1 = ImageFont.truetype(FONT_SERIF, int(h * 0.13))
    f2 = ImageFont.truetype(FONT_BOLD, int(h * 0.04))
    tw = d.textlength(main, font=f1)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text(((w - tw) / 2, h * 0.36), main, font=f1, fill=(255, 214, 130, a))
    tw2 = ld.textlength(sub, font=f2)
    ld.text(((w - tw2) / 2, h * 0.58), sub, font=f2, fill=(220, 225, 240, a))
    ld.line([(w * 0.35, h * 0.55), (w * 0.65, h * 0.55)], fill=(255, 214, 130, a // 2), width=2)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.5)))
    return img


def render(spec_path, out):
    base = os.path.dirname(os.path.abspath(spec_path))
    spec = json.load(open(spec_path))
    fps = spec.get("fps", 24)
    W, H = spec.get("size", [1280, 720])
    scenes = spec["scenes"]
    title = spec.get("title")
    total = max([s["end"] for s in scenes] + ([title["end"]] if title else []))
    fade = spec.get("fade", 0.6)
    images = {s["image"]: Image.open(os.path.join(base, s["image"])).convert("RGB") for s in scenes}
    sparks = [Sparks(s.get("sparks", 0), i) for i, s in enumerate(scenes)]

    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, "video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                           "-crf", "18", silent], stdin=subprocess.PIPE)
    for i in range(int(round(total * fps))):
        t = i / fps
        frame = None
        for si, s in enumerate(scenes):
            if s["start"] <= t < s["end"]:
                src = images[s["image"]]
                lt = (t - s["start"]) / (s["end"] - s["start"])
                e = ease(lt) * 0.7 + lt * 0.3
                z = lerp(s["zoom"][0], s["zoom"][1], e)
                (fx0, fy0), (fx1, fy1) = s["focus"]
                fx, fy = lerp(fx0, fx1, e), lerp(fy0, fy1, e)
                sw, sh = src.size
                cw, ch = sw / z, sh / z
                if s.get("shake"):
                    amp = s["shake"] * max(0.0, 1 - (t - s["start"]) / 0.6)
                    fx += amp * math.sin(t * 90) / z
                    fy += amp * math.cos(t * 75) / z
                x0 = min(max(fx * sw - cw / 2, 0), sw - cw)
                y0 = min(max(fy * sh - ch / 2, 0), sh - ch)
                frame = src.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
                if s.get("glow"):
                    gx, gy = s["glow"]
                    glow(frame, (gx * sw - x0) / cw * W, (gy * sh - y0) / ch * H, t, H * 0.09 * z)
                if s.get("sparks"):
                    sparks[si].draw(frame, t)
                if s.get("flash_in") and t - s["start"] < 0.25:
                    k = 1 - (t - s["start"]) / 0.25
                    frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), k)
                # fade from/to black at the start and end of the whole sequence
                if t < fade:
                    frame = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), frame, t / fade)
                break
        if frame is None and title and title["start"] <= t < title["end"]:
            frame = title_card((W, H), t - title["start"], title["main"], title["sub"])
            left = title["end"] - t
            if left < fade:
                frame = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), frame, left / fade)
        if frame is None:
            frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        for sub in spec.get("subs", []):
            if sub["start"] <= t < sub["end"]:
                subtitle(frame, sub["text"])
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("video encode failed")

    # audio: voices at their times + quiet wind ambience + low drone, then loudness-normalise
    inputs, filters, labels = [], [], []
    for k, v in enumerate(spec.get("voice", [])):
        inputs += ["-i", os.path.join(base, v["file"])]
        ms = int(v["at"] * 1000)
        filters.append(f"[{k + 1}:a]aresample=44100,adelay={ms}|{ms},aformat=channel_layouts=stereo[v{k}]")
        labels.append(f"[v{k}]")
    n = len(labels)
    filters.append(f"anoisesrc=c=pink:a=0.06:d={total},lowpass=f=500,aformat=channel_layouts=stereo,volume=0.5[wind]")
    filters.append(f"sine=f=55:d={total},volume=0.05,aformat=channel_layouts=stereo[drone]")
    filters.append(f"{''.join(labels)}[wind][drone]amix=inputs={n + 2}:normalize=0,"
                   f"afade=t=out:st={total - 1}:d=1,loudnorm=I=-16:TP=-1.5[aout]")
    cmd = (["ffmpeg", "-y", "-loglevel", "error", "-i", silent] + inputs +
           ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", out])
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
