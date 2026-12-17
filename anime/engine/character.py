"""Procedural anime-style character drawn in code (no AI model, no art files).

A character is a dict of traits (colors, hair style numbers). draw_character()
paints one frame given an animation state (blink, mouth, sway, breathe).
Everything is drawn at 2x and downscaled by the renderer for smooth edges.
"""
import math
from PIL import Image, ImageDraw

S = 2  # supersampling factor


def P(x, y):
    return (x * S, y * S)


def bezier(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 3
        b = 3 * (1 - t) ** 2 * t
        c = 3 * (1 - t) * t ** 2
        d = t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


def ellipse_pts(cx, cy, rx, ry, a0=0, a1=360, n=48):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def scaled(pts):
    return [P(x, y) for x, y in pts]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


DEFAULT = {
    "name": "Placeholder",
    "skin": (255, 230, 216),
    "hair": (58, 66, 140),
    "eyes": (200, 52, 78),
    "outfit": (38, 40, 54),
    "collar": (245, 245, 250),
    "accent": (255, 140, 40),
    "bangs": 9,
}


def draw_character(img, ch, cx, cy, st):
    """cx, cy: head centre (1x coordinates). st: dict with
    blink (0 open..1 closed), mouth (0..1 open), sway (-1..1), breathe (-1..1),
    look (-1..1 eye direction)."""
    d = ImageDraw.Draw(img, "RGBA")
    ink = (30, 24, 36)
    lw = 3 * S
    hair, skin = ch["hair"], ch["skin"]
    sway = st.get("sway", 0.0)
    br = st.get("breathe", 0.0) * 3
    tilt = st.get("tilt", 0.0) * 6  # head x-offset

    hx = cx + tilt
    hy = cy

    # ---- back hair (long, behind everything) ----
    back = (ellipse_pts(hx, hy - 10, 150, 160, 180, 360) +
            bezier((hx + 150, hy - 10), (hx + 175 + sway * 6, hy + 120),
                   (hx + 160 + sway * 10, hy + 220), (hx + 125 + sway * 12, hy + 300)) +
            [(hx + 60, hy + 250), (hx - 60, hy + 250)] +
            bezier((hx - 125 + sway * 12, hy + 300), (hx - 160 + sway * 10, hy + 220),
                   (hx - 175 + sway * 6, hy + 120), (hx - 150, hy - 10)))
    d.polygon(scaled(back), fill=shade(hair, 0.8), outline=ink, width=lw)

    # ---- body ----
    by = cy + 150 + br
    body = ([(cx - 40, by - 20)] +
            bezier((cx - 40, by - 5), (cx - 120, by + 10), (cx - 185, by + 60), (cx - 205, by + 420)) +
            [] +
            bezier((cx + 205, by + 420), (cx + 185, by + 60), (cx + 120, by + 10), (cx + 40, by - 5)) + [(cx + 40, by - 20)])
    d.polygon(scaled(body), fill=ch["outfit"], outline=ink, width=lw)
    # neck
    d.polygon(scaled([(cx - 26, cy + 90), (cx + 26, cy + 90), (cx + 30, by + 8), (cx - 30, by + 8)]),
              fill=shade(skin, 0.9), outline=ink, width=lw)
    # collar (sailor style)
    col = [(cx - 40, by - 4), (cx - 110, by + 18), (cx - 20, by + 80), (cx, by + 40),
           (cx + 20, by + 80), (cx + 110, by + 18), (cx + 40, by - 4), (cx, by + 30)]
    d.polygon(scaled(col), fill=ch["collar"], outline=ink, width=lw)
    # ribbon in accent colour
    d.polygon(scaled([(cx, by + 48), (cx - 34, by + 30), (cx - 30, by + 70)]), fill=ch["accent"], outline=ink, width=lw)
    d.polygon(scaled([(cx, by + 48), (cx + 34, by + 30), (cx + 30, by + 70)]), fill=ch["accent"], outline=ink, width=lw)
    d.ellipse([P(cx - 9, by + 40), P(cx + 9, by + 58)], fill=shade(ch["accent"], 0.8), outline=ink, width=lw)

    # ---- face ----
    face = (ellipse_pts(hx, hy - 10, 118, 120, 180, 360) +
            bezier((hx + 118, hy - 10), (hx + 118, hy + 60), (hx + 50, hy + 120), (hx, hy + 132)) +
            bezier((hx, hy + 132), (hx - 50, hy + 120), (hx - 118, hy + 60), (hx - 118, hy - 10)))
    d.polygon(scaled(face), fill=skin, outline=ink, width=lw)

    # blush
    for sx in (-1, 1):
        d.ellipse([P(hx + sx * 62 - 22, hy + 52), P(hx + sx * 62 + 22, hy + 64)], fill=(255, 120, 130, 90))

    # ---- eyes ----
    blink = st.get("blink", 0.0)
    look = st.get("look", 0.0) * 6
    for sx in (-1, 1):
        ex, ey = hx + sx * 50, hy + 22
        w, h = 34, 40
        open_ = max(0.0, 1.0 - blink)
        if open_ < 0.18:
            # closed: a happy curved lash line
            line = bezier((ex - w, ey + 6), (ex - w / 2, ey + 16), (ex + w / 2, ey + 16), (ex + w, ey + 6), 16)
            d.line(scaled(line), fill=ink, width=4 * S, joint="curve")
            continue
        top = ey - h * open_
        mask = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(mask)
        white = (bezier((ex - w, ey + 4), (ex - w, top), (ex + w, top), (ex + w, ey + 4), 20) +
                 bezier((ex + w, ey + 4), (ex + w * 0.6, ey + h * 0.95), (ex - w * 0.6, ey + h * 0.95), (ex - w, ey + 4), 20))
        md.polygon(scaled(white), fill=255)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.polygon(scaled(white), fill=(255, 255, 255, 255))
        ix = ex + look
        ld.ellipse([P(ix - 22, ey - 30), P(ix + 22, ey + 34)], fill=shade(ch["eyes"], 0.55))
        ld.ellipse([P(ix - 19, ey - 20), P(ix + 19, ey + 31)], fill=ch["eyes"])
        ld.ellipse([P(ix - 15, ey + 6), P(ix + 15, ey + 29)], fill=shade(ch["eyes"], 1.35))
        ld.ellipse([P(ix - 9, ey - 8), P(ix + 9, ey + 14)], fill=ink)
        ld.ellipse([P(ix - 15 + sx * 2, ey - 22), P(ix - 1 + sx * 2, ey - 6)], fill=(255, 255, 255, 255))
        ld.ellipse([P(ix + 6, ey + 14), P(ix + 13, ey + 21)], fill=(255, 255, 255, 230))
        img.paste(layer, (0, 0), mask)
        # thick upper lash
        lash = bezier((ex - w - 6, ey + 8), (ex - w, top - 4), (ex + w, top - 4), (ex + w + 8, ey + 2), 20)
        d.line(scaled(lash), fill=ink, width=7 * S, joint="curve")
        d.line(scaled([lash[-1], (ex + w + 16 if sx > 0 else ex + w + 8, ey - 4)]), fill=ink, width=4 * S)
        # brows
        bry = hy - 34 - 4 * st.get("brow", 0.0)
        brow = bezier((ex - 30, bry + 4), (ex - 10, bry - 6), (ex + 10, bry - 6), (ex + 30, bry + 2), 12)
        d.line(scaled(brow), fill=shade(hair, 0.6), width=4 * S, joint="curve")

    # nose
    d.line(scaled([(hx + 2, hy + 62), (hx - 3, hy + 72)]), fill=shade(skin, 0.7), width=3 * S)

    # ---- mouth ----
    m = st.get("mouth", 0.0)
    my = hy + 92
    if m < 0.12:
        smile = bezier((hx - 14, my - 2), (hx - 6, my + 5), (hx + 6, my + 5), (hx + 14, my - 2), 10)
        d.line(scaled(smile), fill=ink, width=3 * S, joint="curve")
    else:
        mh = 4 + 16 * m
        mw = 12 + 4 * m
        shape = (bezier((hx - mw, my - 2), (hx - mw / 2, my - 4), (hx + mw / 2, my - 4), (hx + mw, my - 2), 10) +
                 bezier((hx + mw, my - 2), (hx + mw * 0.7, my + mh), (hx - mw * 0.7, my + mh), (hx - mw, my - 2), 10))
        d.polygon(scaled(shape), fill=(150, 40, 60), outline=ink, width=3 * S)
        d.ellipse([P(hx - mw * 0.5, my + mh * 0.45), P(hx + mw * 0.5, my + mh * 0.9)], fill=(240, 120, 130))

    # ---- front hair: crown + bangs ----
    crown = ellipse_pts(hx, hy - 18, 134, 138, 180, 360)
    crown = crown + [(hx + 134, hy - 18), (hx + 120, hy - 50), (hx - 120, hy - 50)]
    d.polygon(scaled(crown), fill=hair, outline=ink, width=lw)
    n = ch.get("bangs", 9)
    for i in range(n):
        t = i / (n - 1)
        bx0 = hx - 100 + 200 * t
        width = 46
        a = bx0 - width / 2
        b = bx0 + width / 2
        length = 70 + 30 * math.sin(t * math.pi) * (0.6 if i % 2 else 1.0)
        tipx = bx0 + (t - 0.5) * 40 + sway * 5 * (1 - abs(t - 0.5))
        tipy = hy - 60 + length
        y0 = hy - 70 - 30 * math.sin(t * math.pi)
        spike = (bezier((a, y0), (a, y0 + length * 0.5), (tipx - 6, tipy - 20), (tipx, tipy), 12) +
                 bezier((tipx, tipy), (tipx + 4, tipy - 24), (b, y0 + length * 0.4), (b, y0), 12))
        d.polygon(scaled(spike), fill=hair, outline=ink, width=lw)
    # cover inner outline joins with a hair fill band, then a shine arc
    d.polygon(scaled(ellipse_pts(hx, hy - 30, 118, 112, 200, 340)), fill=hair)
    shine = ellipse_pts(hx, hy - 50, 96, 70, 205, 335, 30)
    d.line(scaled(shine), fill=shade(hair, 1.7) + (200,), width=9 * S, joint="curve")
    # side locks in front of the face
    for sx in (-1, 1):
        lx = hx + sx * 112
        lock = (bezier((lx, hy - 20), (lx + sx * 14, hy + 40), (lx + sx * 4 + sway * 6, hy + 120), (lx - sx * 10 + sway * 10, hy + 190), 16) +
                bezier((lx - sx * 10 + sway * 10, hy + 190), (lx - sx * 22 + sway * 6, hy + 110), (lx - sx * 24, hy + 30), (lx - sx * 16, hy - 30), 16))
        d.polygon(scaled(lock), fill=hair, outline=ink, width=lw)
