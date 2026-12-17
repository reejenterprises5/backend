"""Procedural anime character v2 - full body, cel-shaded, drawn in code.

Coordinates are in "body units": feet at y=0, top of the head near y=-760,
x=0 is the centre line. An Xf transform maps body units to the supersampled
canvas, so the same character draws as a wide shot or a close-up.

Pose (all keys optional):
  blink  0 open, 1 half, 2 closed        (discrete, like anime cels)
  mouth  0 closed, 1 small, 2 open       (discrete mouth shapes)
  look   -1..1 eye direction
  brow   0 neutral, 1 raised
  wind   -1..1 wind push on hair, skirt and ribbon
  breath 0..1
  armL / armR  (upper-arm angle, forearm bend) in degrees; 0 = hanging down,
               positive = away from the body
"""
import math
from PIL import Image, ImageChops, ImageDraw

S = 2
INK = (34, 26, 40)

DEFAULT = {
    "name": "Placeholder",
    "skin": (255, 232, 220),
    "hair": (62, 70, 150),
    "eyes": (205, 50, 80),
    "shirt": (250, 250, 253),
    "navy": (42, 50, 92),
    "accent": (235, 70, 60),
    "socks": (36, 36, 48),
    "shoes": (92, 56, 44),
}


# ---------------------------------------------------------------- geometry
def bez(p0, p1, p2, p3, n=16):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def ell(cx, cy, rx, ry, a0=0, a1=360, n=40, rot=0.0):
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return pts


def mirror(pts):
    return [(-x, y) for x, y in pts]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


class Xf:
    """Maps local units to supersampled canvas pixels."""

    def __init__(self, ox, oy, k):
        self.ox, self.oy, self.k = ox, oy, k

    def __call__(self, pts):
        return [((self.ox + x * self.k) * S, (self.oy + y * self.k) * S) for x, y in pts]

    def sub(self, cx, cy, s):
        return Xf(self.ox + cx * self.k, self.oy + cy * self.k, self.k * s)

    def w(self, px):
        return max(1, int(round(px * self.k * S)))


# ---------------------------------------------------------------- painting
def part(img, pts, color, xf, line=2.4, depth=7.0, shadow_k=0.82, light=(-0.55, -0.85), ink=INK):
    """Fill a shape with a hard cel shadow on the side away from the light,
    then outline it. pts are local units; depth is shadow width in local units."""
    sp = xf(pts)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon(sp, fill=color)
    if depth:
        dx, dy = -light[0] * depth * xf.k * S, -light[1] * depth * xf.k * S
        xs, ys = [p[0] for p in sp], [p[1] for p in sp]
        x0, y0 = int(min(xs)) - 2, int(min(ys)) - 2
        x1, y1 = int(max(xs)) + 3, int(max(ys)) + 3
        x0c, y0c = max(0, x0), max(0, y0)
        x1c, y1c = min(img.size[0], x1), min(img.size[1], y1)
        if x1c > x0c and y1c > y0c:
            a = Image.new("L", (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(a).polygon([(x - x0, y - y0) for x, y in sp], fill=255)
            b = Image.new("L", (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(b).polygon([(x - x0 - dx, y - y0 - dy) for x, y in sp], fill=255)
            m = ImageChops.subtract(a, b).crop((x0c - x0, y0c - y0, x1c - x0, y1c - y0))
            img.paste(shade(color, shadow_k), (x0c, y0c, x1c, y1c), m)
    if line:
        d.polygon(sp, outline=ink, width=xf.w(line))


def stroke(img, pts, xf, w=2.0, color=INK):
    ImageDraw.Draw(img, "RGBA").line(xf(pts), fill=color, width=xf.w(w), joint="curve")


def blob(img, pts, xf, color):
    ImageDraw.Draw(img, "RGBA").polygon(xf(pts), fill=color)


# ---------------------------------------------------------------- body parts
LEG_Y = [-445, -330, -240, -175, -110, -42]
LEG_OUT = [46, 41, 34, 38, 31, 23]
LEG_IN = [1, 3, 7, 9, 11, 12]


def _interp(y, ys, vs):
    for i in range(len(ys) - 1):
        if ys[i] <= y <= ys[i + 1]:
            t = (y - ys[i]) / (ys[i + 1] - ys[i])
            t = (1 - math.cos(t * math.pi)) / 2
            return vs[i] + (vs[i + 1] - vs[i]) * t
    return vs[0] if y < ys[0] else vs[-1]


def leg_shape(side, ya, yb, n=18):
    ys = [ya + (yb - ya) * i / n for i in range(n + 1)]
    outer = [(side * _interp(y, LEG_Y, LEG_OUT), y) for y in ys]
    inner = [(side * _interp(y, LEG_Y, LEG_IN), y) for y in reversed(ys)]
    return outer + inner


def limb(img, p, q, wp, wq, color, xf, line=2.2):
    dx, dy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    quad = [(p[0] + nx * wp, p[1] + ny * wp), (q[0] + nx * wq, q[1] + ny * wq),
            (q[0] - nx * wq, q[1] - ny * wq), (p[0] - nx * wp, p[1] - ny * wp)]
    blob(img, ell(q[0], q[1], wq, wq, n=20), xf, color)
    part(img, quad, color, xf, line=0, depth=5)
    stroke(img, [quad[0], quad[1]], xf, line)
    stroke(img, [quad[3], quad[2]], xf, line)


def arm(img, ch, xf, side, a1, a2, wind):
    sh = (side * 54, -598)
    r1, r2 = math.radians(a1), math.radians(a1 + a2)
    el = (sh[0] + side * 108 * math.sin(r1), sh[1] + 108 * math.cos(r1))
    wr = (el[0] + side * 98 * math.sin(r2), el[1] + 98 * math.cos(r2))
    cuff = (wr[0] - side * 16 * math.sin(r2), wr[1] - 16 * math.cos(r2))
    blob(img, ell(sh[0], sh[1], 17, 17, n=20), xf, ch["shirt"])
    limb(img, sh, el, 17, 14, ch["shirt"], xf)
    limb(img, el, cuff, 14, 12.5, ch["shirt"], xf)
    limb(img, cuff, wr, 12.5, 12, ch["navy"], xf)
    stroke(img, [(cuff[0] - 6, cuff[1] - 1), (cuff[0] + 6, cuff[1] + 1)], xf, 1.2, (240, 240, 250))
    # hand: palm + thumb, oriented along the forearm
    ang = math.degrees(math.atan2(math.cos(r2), side * math.sin(r2)))
    hx, hy = wr[0] + side * 13 * math.sin(r2), wr[1] + 13 * math.cos(r2)
    part(img, ell(hx, hy, 16, 11.5, rot=ang), ch["skin"], xf, line=2, depth=3)
    tx, ty = hx + 9 * math.cos(math.radians(ang + 70 * side)), hy + 9 * math.sin(math.radians(ang + 70 * side))
    part(img, ell(tx, ty, 7, 4.5, rot=ang + 40 * side), ch["skin"], xf, line=1.8, depth=0)
    # finger separation lines
    for f in (-3.5, 0, 3.5):
        fx = hx + 9 * math.cos(math.radians(ang)) + f * math.cos(math.radians(ang + 90))
        fy = hy + 9 * math.sin(math.radians(ang)) + f * math.sin(math.radians(ang + 90))
        stroke(img, [(fx, fy), (fx + 4 * math.cos(math.radians(ang)), fy + 4 * math.sin(math.radians(ang)))],
               xf, 1.0, shade(ch["skin"], 0.6))


def back_hair(img, ch, xf, wind):
    w = wind * 14
    tips = []
    n = 9
    for i in range(n + 1):
        t = i / n
        x = 92 - 184 * t
        y = -425 - (14 if i % 2 else 0) - 30 * math.sin(t * math.pi) * 0.3
        tips.append((x + w * (0.6 + 0.4 * math.sin(t * 9)), y + abs(w) * 0.2))
    right = bez((72, -702), (88, -640), (100 + w * 0.4, -520), tips[0], 14)
    left = bez(tips[-1], (-100 + w * 0.4, -520), (-88, -640), (-72, -702), 14)
    pts = ell(0, -702, 72, 70, 180, 360, 30) + right + tips[1:-1] + left
    part(img, pts, shade(ch["hair"], 0.85), xf, line=2.4, depth=10, shadow_k=0.78)
    # strand lines
    for sx in (-60, -30, 30, 60):
        stroke(img, bez((sx * 0.8, -640), (sx * 1.1, -580), (sx * 1.2 + w * 0.5, -500), (sx * 1.25 + w, -450), 10),
               xf, 1.2, shade(ch["hair"], 0.55))


def legs(img, ch, xf):
    for side in (-1, 1):
        part(img, leg_shape(side, -445, -42), ch["skin"], xf, depth=6)
        # knee line
        stroke(img, bez((side * 14, -238), (side * 18, -233), (side * 24, -233), (side * 28, -238), 6), xf, 1.1,
               shade(ch["skin"], 0.7))
        part(img, leg_shape(side, -205, -40), ch["socks"], xf, depth=5, shadow_k=0.7)
        stroke(img, [(side * 12, -203), (side * 34, -203)], xf, 1.4, (90, 90, 110))
        # loafer seen from the front
        cx = side * 19
        shoe = (bez((cx - 15, -46), (cx - 26, -30), (cx - 26, 2), (cx - 6, 3), 10) +
                bez((cx - 6, 3), (cx + 8, 4), (cx + 26 * 1.0, 2), (cx + 17, -46), 10))
        part(img, shoe, ch["shoes"], xf, depth=6, shadow_k=0.7)
        stroke(img, bez((cx - 15, -26), (cx - 6, -21), (cx + 6, -21), (cx + 15, -26), 8), xf, 1.2, shade(ch["shoes"], 0.55))
        blob(img, ell(cx - 6, -10, 5, 2.5), xf, (255, 255, 255, 90))


def skirt(img, ch, xf, wind):
    w = wind * 10
    n = 12
    hem = []
    for i in range(n + 1):
        t = i / n
        x = -94 + 188 * t + w * (0.5 + 0.5 * math.sin(t * math.pi))
        y = -318 + (5 if i % 2 else 0) - abs(w) * 0.6 * math.sin(t * math.pi * 2 + 1)
        hem.append((x, y))
    left = bez((-46, -448), (-68, -410), (-88, -360), hem[0], 10)
    right = bez(hem[-1], (88 + w * 0.3, -360), (68, -410), (46, -448), 10)
    pts = left + hem[1:-1] + right
    part(img, pts, ch["navy"], xf, depth=12, shadow_k=0.7)
    for i in range(1, n):
        t = i / n
        top = (-44 + 88 * t, -446)
        col = shade(ch["navy"], 0.55 if i % 2 else 1.35)
        stroke(img, [top, hem[i]], xf, 1.1 if i % 2 else 0.9, col)
    # waistband
    part(img, [(-47, -452), (47, -452), (46, -440), (-46, -440)], shade(ch["navy"], 0.9), xf, line=1.6, depth=0)


def torso(img, ch, xf, breath):
    b = breath * 1.5
    half = (bez((-13, -624), (-30, -616), (-52, -612), (-62, -598 + b * 0.3), 8) +
            bez((-62, -598), (-60, -570), (-54, -540), (-52, -520 - b), 8) +
            bez((-52, -520), (-50, -490), (-43, -470), (-42, -446), 8))
    pts = half + [(42, -446)] + list(reversed(mirror(half)))
    part(img, pts, ch["shirt"], xf, depth=10, shadow_k=0.86)
    # shirt folds
    for sx in (-1, 1):
        stroke(img, bez((sx * 34, -500), (sx * 30, -485), (sx * 26, -470), (sx * 22, -452), 6), xf, 1.1, (190, 192, 214))
    stroke(img, bez((-30, -522), (-16, -514), (16, -514), (30, -522), 8), xf, 1.0, (200, 202, 222))


def neck(img, ch, xf):
    part(img, [(-11, -656), (11, -656), (13, -612), (-13, -612)], ch["skin"], xf, depth=4)
    blob(img, bez((-11, -650), (-4, -630), (4, -630), (11, -650), 8) + [(11, -656), (-11, -656)], xf, shade(ch["skin"], 0.82))


def collar(img, ch, xf, wind):
    half = [(-13, -626), (-61, -604), (-59, -586), (0, -524), (-3, -548), (-12, -603)]
    for pts in (half, mirror(half)):
        part(img, pts, ch["navy"], xf, depth=5, shadow_k=0.72)
    for sx in (-1, 1):
        stroke(img, [(sx * 55, -596), (sx * 5, -541)], xf, 1.3, (240, 240, 250))
        stroke(img, [(sx * 51, -603), (sx * 13, -612)], xf, 1.1, (240, 240, 250))
    # bow
    w = wind * 6
    for sx in (-1, 1):
        loop = bez((0, -528), (sx * 20, -546), (sx * 32, -532), (sx * 26, -516), 8) + [(0, -522)]
        part(img, loop, ch["accent"], xf, line=1.8, depth=3, shadow_k=0.75)
        tail = [(sx * 3, -522), (sx * 14 + w, -488), (sx * 6 + w, -482), (sx * 1, -500)]
        part(img, tail, ch["accent"], xf, line=1.8, depth=2, shadow_k=0.75)
    part(img, ell(0, -526, 6, 7, n=16), shade(ch["accent"], 0.85), xf, line=1.8, depth=0)


# ---------------------------------------------------------------- head (head units, centre 0,0)
def head(img, ch, xf, st):
    skin, hair = ch["skin"], ch["hair"]
    wind = st.get("wind", 0.0)
    w = wind * 10

    face = (ell(0, -10, 116, 118, 180, 360, 30) +
            bez((116, -10), (116, 62), (52, 120), (0, 132), 12) +
            bez((0, 132), (-52, 120), (-116, 62), (-116, -10), 12))
    part(img, face, skin, xf, line=3, depth=10, shadow_k=0.9)
    # ears hidden by side locks; shadow cast by the bangs
    shadow = (bez((-112, -18), (-60, 6), (-20, -10), (0, 6), 10) +
              bez((0, 6), (30, -12), (70, 8), (112, -18), 10) + [(104, -62), (-104, -62)])
    blob(img, shadow, xf, shade(skin, 0.88))
    for sx in (-1, 1):
        blob(img, ell(sx * 64, 60, 24, 7), xf, (255, 120, 130, 80))
        for k in range(3):
            stroke(img, [(sx * 54 + k * 7, 56), (sx * 50 + k * 7, 64)], xf, 1.2, (240, 110, 120, 150))

    # eyes
    blink = st.get("blink", 0)
    look = st.get("look", 0.0) * 6
    for sx in (-1, 1):
        ex, ey, ew, eh = sx * 48, 24, 36, 44
        if blink == 2:
            stroke(img, bez((ex - ew, ey + 4), (ex - ew / 2, ey + 14), (ex + ew / 2, ey + 14), (ex + ew, ey + 4), 12), xf, 4.5)
            stroke(img, [(ex + sx * ew, ey + 4), (ex + sx * (ew + 9), ey - 2)], xf, 3)
            continue
        op = 1.0 if blink == 0 else 0.45
        top = ey - eh * op
        white = (bez((ex - ew, ey + 6), (ex - ew, top), (ex + ew, top), (ex + ew, ey + 6), 16) +
                 bez((ex + ew, ey + 6), (ex + ew * 0.6, ey + eh * 0.98), (ex - ew * 0.6, ey + eh * 0.98), (ex - ew, ey + 6), 16))
        sw = xf(white)
        xs, ys = [p[0] for p in sw], [p[1] for p in sw]
        x0, y0, x1, y1 = int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 3, int(max(ys)) + 3
        lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        mask = Image.new("L", lay.size, 0)
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in sw], fill=255)
        ld = ImageDraw.Draw(lay)
        loc = Xf(xf.ox - x0 / S, xf.oy - y0 / S, xf.k)

        def E(pts, c):
            ld.polygon(loc(pts), fill=c)
        E(white, (255, 255, 255))
        E(ell(ex, top + 4, ew, 10), (215, 220, 240))  # lid shadow on the white
        ix = ex + look
        iris = ch["eyes"]
        E(ell(ix, ey + 2, 24, 33), shade(iris, 0.45))
        E(ell(ix, ey + 5, 21, 29), shade(iris, 0.75))
        E(ell(ix, ey + 10, 19, 23), iris)
        E(ell(ix, ey + 18, 15, 13), shade(iris, 1.35))
        E(ell(ix, ey + 4, 9, 13), shade(iris, 0.3))
        E(ell(ix, ey - 8, 22, 9), shade(iris, 0.4) + (160,))
        E(ell(ix - 9 * sx * 0 - 8, ey - 10, 8, 9), (255, 255, 255))
        E(ell(ix + 9, ey + 18, 4, 4), (255, 255, 255, 230))
        E(ell(ix + 2, ey + 26, 7, 2.5), (255, 255, 255, 140))
        img.paste(lay, (x0, y0), ImageChops.multiply(mask, lay.split()[3]))
        # upper lash with outer wing, lower lash, crease
        lash = bez((ex - ew - 5, ey + 8), (ex - ew, top - 6), (ex + ew, top - 6), (ex + ew + 6, ey + 2), 16)
        stroke(img, lash, xf, 7)
        stroke(img, [lash[-1] if sx > 0 else lash[0], (ex + sx * (ew + 15), ey - 8)], xf, 4)
        stroke(img, [lash[-1] if sx > 0 else lash[0], (ex + sx * (ew + 12), ey + 6)], xf, 2.5)
        stroke(img, bez((ex - ew * 0.5, ey + eh * 0.93), (ex - 4, ey + eh), (ex + 6, ey + eh), (ex + ew * 0.55 * sx, ey + eh * 0.9), 8)
               if sx > 0 else bez((ex - ew * 0.55, ey + eh * 0.9), (ex - 6, ey + eh), (ex + 4, ey + eh), (ex + ew * 0.5, ey + eh * 0.93), 8),
               xf, 1.6)
        stroke(img, bez((ex - ew * 0.7, top - 14), (ex - 10, top - 20), (ex + 10, top - 20), (ex + ew * 0.8, top - 12), 10), xf, 1.4)
        # brows (half hidden by bangs)
        by = -38 - 6 * st.get("brow", 0)
        stroke(img, bez((ex - 28, by + 4), (ex - 8, by - 5), (ex + 10, by - 5), (ex + 30, by + 1), 10), xf, 3.5, shade(hair, 0.55))

    # nose and mouth
    stroke(img, [(3, 64), (-2, 74)], xf, 2.2, shade(skin, 0.62))
    m = st.get("mouth", 0)
    my = 94
    if m == 0:
        stroke(img, bez((-13, my - 2), (-5, my + 5), (5, my + 5), (13, my - 2), 10), xf, 2.6)
    else:
        mh, mw = (8, 11) if m == 1 else (20, 15)
        shape = (bez((-mw, my - 3), (-mw / 2, my - 5), (mw / 2, my - 5), (mw, my - 3), 8) +
                 bez((mw, my - 3), (mw * 0.75, my + mh), (-mw * 0.75, my + mh), (-mw, my - 3), 8))
        part(img, shape, (140, 36, 56), xf, line=2.6, depth=0)
        if m == 2:
            blob(img, ell(0, my + mh * 0.62, mw * 0.55, mh * 0.3), xf, (236, 112, 124))
            blob(img, [(-mw * 0.8, my - 2), (mw * 0.8, my - 2), (mw * 0.6, my + 2), (-mw * 0.6, my + 2)], xf, (255, 255, 255))

    # crown
    crown = ell(0, -16, 134, 140, 180, 360, 34) + [(134, -16), (112, -40), (-112, -40)]
    part(img, crown, hair, xf, line=3, depth=12, shadow_k=0.82)
    # bangs: long and short strands alternating, tapering to sharp tips
    n = 11
    for i in range(n):
        t = i / (n - 1)
        bx = -104 + 208 * t
        wdt = 40 if i % 2 else 50
        ln = (88 if i % 2 == 0 else 62) + 26 * math.sin(t * math.pi)
        if i in (4, 6):
            ln += 18
        tipx = bx + (t - 0.5) * 34 + w * (1 - abs(t - 0.5))
        y0 = -76 - 34 * math.sin(t * math.pi)
        tipy = y0 + ln + 40
        spike = (bez((bx - wdt / 2, y0), (bx - wdt / 2, y0 + ln * 0.55), (tipx - 5, tipy - 24), (tipx, tipy), 10) +
                 bez((tipx, tipy), (tipx + 4, tipy - 26), (bx + wdt / 2, y0 + ln * 0.45), (bx + wdt / 2, y0), 10))
        part(img, spike, hair if i % 2 == 0 else shade(hair, 0.93), xf, line=2.6, depth=6, shadow_k=0.8)
    blob(img, ell(0, -36, 120, 112, 196, 344, 30), xf, hair)
    # inner strand lines
    for sx in (-70, -35, 0, 35, 70):
        stroke(img, bez((sx * 0.6, -128), (sx * 0.8, -100), (sx, -70), (sx * 1.05, -46), 8), xf, 1.4, shade(hair, 0.6))
    # angel-ring shine: a zig-zag band
    ring = []
    for i in range(15):
        a = 208 + (332 - 208) * i / 14
        r = 94 if i % 2 else 88
        ring.append((r * math.cos(math.radians(a)), -60 + r * 0.75 * math.sin(math.radians(a))))
    inner = [(x * 0.9, y * 0.93 - 3) for x, y in reversed(ring)]
    blob(img, ring + inner, xf, shade(hair, 1.55) + (170,))
    # hair clip
    part(img, [(64, -88), (98, -104), (102, -94), (68, -78)], ch["accent"], xf, line=2, depth=2)
    part(img, [(78, -108), (90, -110), (92, -74), (80, -72)], (255, 214, 90), xf, line=2, depth=0)
    # side locks framing the face, down to the chest
    for sx in (-1, 1):
        lx = sx * 110
        tip = (lx - sx * 6 + w * 1.4, 300)
        lock = (bez((lx - sx * 2, -30), (lx + sx * 16, 60), (lx + sx * 10 + w * 0.6, 200), tip, 16) +
                bez(tip, (lx - sx * 24 + w, 200), (lx - sx * 30, 60), (lx - sx * 18, -40), 16))
        part(img, lock, hair, xf, line=2.6, depth=7, shadow_k=0.8)
        stroke(img, bez((lx, 0), (lx + sx * 2, 80), (lx - sx * 2 + w * 0.5, 180), (lx - sx * 6 + w, 260), 10), xf, 1.2, shade(hair, 0.6))


HEAD_Y = -694
HEAD_S = 0.42


def draw_character(img, ch, xf, st):
    """xf maps body units -> canvas (feet at body (0,0))."""
    wind = st.get("wind", 0.0)
    back_hair(img, ch, xf, wind)
    legs(img, ch, xf)
    skirt(img, ch, xf, wind)
    torso(img, ch, xf, st.get("breath", 0.0))
    neck(img, ch, xf)
    collar(img, ch, xf, wind)
    la = st.get("armL", (10, -6))
    ra = st.get("armR", (10, -6))
    arm(img, ch, xf, -1, la[0], la[1], wind)
    arm(img, ch, xf, 1, ra[0], ra[1], wind)
    head(img, ch, xf.sub(0, HEAD_Y + st.get("breath", 0.0) * -1.0, HEAD_S), st)
