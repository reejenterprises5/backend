"""Realistic-illustration thumbnail for Episode 3 - Why the Tacoma Narrows Bridge collapsed.

A detailed editorial ILLUSTRATION drawn entirely in code (numpy + PIL): no photos,
no AI image generators, nothing downloaded. A simple 3D model of the 1940 bridge
(towers, cables, hangers, solid-girder deck, side spans) is projected through a
perspective camera and painted far-to-near with aerial haze, over a procedurally
painted sky, wooded hills and the water of the Narrows (with a soft reflection).

The centre span twists in the bridge's real 1940 torsion shape - one node at
mid-span, opposite twist in each half, maximum at the quarter spans (amplitude is
exaggerated for readability at phone size: deck drawn ~1.8x its real width and the
twist at 50 deg vs the ~28 deg usually reported). Camera/twist can be overridden with
env vars CAM, TGT, FOCAL, DW, TW for experiments; defaults produce the delivered file.
One orange accent: an energy glow at the near quarter span (point of max twist).

Usage:  python3 thumbnail_realistic_src.py [OUT.png]   (default: thumbnail-realistic.png next to this file)
Bottom-right corner is kept free of text for YouTube's duration badge.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "thumbnail-realistic.png"

W0, H0 = 1280, 720
SS = 2                       # supersampling factor
W, H = W0 * SS, H0 * SS
RNG = np.random.default_rng(1940)

ORANGE = (255, 122, 26)      # channel accent, same as thumbnail.png
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"

# --------------------------------------------------------------------------- bridge
L = 853.0                    # main span (m)
SIDE = 335.0                 # side spans
DECK_Z = 58.0                # roadway height above water at the towers
DECK_W = float(os.environ.get("DW", "22"))   # deck width (real 11.9 m; widened so the twist reads at phone size)
GIRD_UP, GIRD_DN = 0.9, -2.2 # side-girder plate above/below roadway (local frame)
TOWER_Z = 130.0
CABLE_LOW = DECK_Z + 5.0
TWIST = math.radians(float(os.environ.get("TW", "-50")))

def twist(x):
    """Single-node torsion: zero at the towers and at mid-span, max at quarter spans."""
    return TWIST * np.sin(2 * np.pi * np.clip(x, 0, L) / L) if np.ndim(x) else (
        TWIST * math.sin(2 * math.pi * x / L) if 0 <= x <= L else 0.0)

def deck_z(x):
    if 0 <= x <= L:
        return DECK_Z + 3.0 * math.sin(math.pi * x / L)          # slight camber
    if x < 0:
        return DECK_Z - 14.0 * (-x / SIDE)                        # side span down to shore
    return DECK_Z - 14.0 * ((x - L) / SIDE)

def deck_pt(x, yl, zl):
    """Point in the deck's local frame (y across, z up) rotated by the twist about the axis."""
    t = twist(x)
    c, s = math.cos(t), math.sin(t)
    return np.array([x, yl * c - zl * s, deck_z(x) + yl * s + zl * c])

# --------------------------------------------------------------------------- camera
import os
CAM = np.array(eval(os.environ.get("CAM", "[-330.0, -120.0, 84.0]")), float)
TGT = np.array(eval(os.environ.get("TGT", "[400.0, 25.0, 62.0]")), float)
FOCAL = float(os.environ.get("FOCAL", "1900")) * SS
_f = TGT - CAM; _f /= np.linalg.norm(_f)
_r = np.cross(_f, [0, 0, 1.0]); _r /= np.linalg.norm(_r)
_u = np.cross(_r, _f)
CX, CY = W * 0.5, H * 0.5

def proj(p):
    d = np.asarray(p, float) - CAM
    zc = d @ _f
    return np.stack([CX + FOCAL * (d @ _r) / zc, CY - FOCAL * (d @ _u) / zc], -1), zc

def dist(p):
    return float(np.linalg.norm(np.asarray(p) - CAM))

# horizon line (water plane at infinity)
_hz = CAM + 1e7 * np.array([_f[0], _f[1], 0]) / np.hypot(_f[0], _f[1])
_hz[2] = 0
HORIZON = float(proj(_hz)[0][1])

# --------------------------------------------------------------------------- palette / haze
HAZE = np.array([176, 186, 192], float)
LIGHT = np.array([-0.75, -0.45, 0.55]); LIGHT /= np.linalg.norm(LIGHT)

def fog(col, d, k=2600.0, amt=0.68):
    f = amt * (1 - math.exp(-d / k))
    return tuple(int(round(v)) for v in np.asarray(col, float) * (1 - f) + HAZE * f)

def shade(base, n, amb=0.58, dif=0.50):
    s = amb + dif * max(0.0, float(n @ LIGHT))
    return np.clip(np.asarray(base, float) * s, 0, 255)

# --------------------------------------------------------------------------- noise helpers
def value_noise(h, w, octaves=6, base=4, persistence=0.55, seed=0, stretch=(1, 1)):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        gh = max(2, int(base * 2 ** o / stretch[0])); gw = max(2, int(base * 2 ** o * 16 / 9 / stretch[1]))
        g = rng.random((gh, gw)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(img, np.float32) / 255; tot += amp; amp *= persistence
    return out / tot

def fbm1d(n, octaves=6, seed=0, base=3):
    rng = np.random.default_rng(seed); x = np.linspace(0, 1, n); out = np.zeros(n); amp = 1.0
    for o in range(octaves):
        k = base * 2 ** o; pts = rng.random(k + 2)
        out += amp * np.interp(x * (k + 1), np.arange(k + 2), pts); amp *= 0.5
    return out

# --------------------------------------------------------------------------- background
def paint_background():
    yy = np.arange(H, dtype=np.float32)[:, None] / H
    xx = np.arange(W, dtype=np.float32)[None, :] / W
    img = np.zeros((H, W, 3), np.float32)

    # sky: overcast grey-blue, darker at top, brighter toward the horizon / upper left (light side)
    top = np.array([92, 108, 124]); hor = np.array([186, 194, 198])
    t = np.clip(yy / (HORIZON / H), 0, 1) ** 0.85
    sky = top * (1 - t)[..., None] + hor * t[..., None]
    sky = sky + (1 - xx[..., None]) * 10 * (1 - t[..., None])
    clouds = value_noise(H, W, octaves=7, base=3, seed=3, stretch=(1.6, 0.7))
    clouds = (clouds - 0.5) * 2
    sky = sky + clouds[..., None] * np.array([20, 20, 21]) * (1 - 0.6 * t[..., None])
    # brighter cloud break upper-left
    glow = np.exp(-(((xx - 0.18) / 0.35) ** 2 + ((yy - 0.12) / 0.25) ** 2))
    sky = sky + glow[..., None] * np.array([26, 26, 24])
    img[:] = sky

    # water: ray-plane intersection per pixel -> world coords -> sum of sine waves
    rows = np.arange(int(HORIZON) + 1, H)
    py, px = np.meshgrid(rows.astype(np.float32), np.arange(W, dtype=np.float32), indexing="ij")
    dirs = (_f[None, None] * FOCAL + _r[None, None] * (px - CX)[..., None] - _u[None, None] * (py - CY)[..., None])
    tt = -CAM[2] / np.minimum(dirs[..., 2], -1e-6)
    wx = CAM[0] + tt * dirs[..., 0]; wy = CAM[1] + tt * dirs[..., 1]
    dd = tt * np.linalg.norm(dirs, axis=-1)
    rng = np.random.default_rng(7); h = np.zeros_like(wx)
    for i in range(26):
        ang = rng.normal(0.35, 0.45); k = 2 * np.pi / rng.uniform(4, 40)
        h += np.sin(k * (wx * math.cos(ang) + wy * math.sin(ang)) + rng.uniform(0, 6.28)) / (k ** 0.6)
    h = h / np.abs(h).max()
    # derivative-ish term (screen-space vertical gradient) gives lit/dark wave faces
    gy = np.gradient(h, axis=0)
    deep = np.array([38, 54, 52]); far = np.array([120, 134, 136])
    fw = 1 - np.exp(-dd / 1800.0)
    water = deep * (1 - fw)[..., None] + far * fw[..., None]
    detail = np.clip(1 - fw * 1.1, 0, 1)
    water = water + (h * 10 + np.clip(gy * 900, -14, 22))[..., None] * detail[..., None]
    # sky reflection brightening toward the horizon + soft broad light patch
    sheen = np.exp(-((px / W - 0.35) / 0.35) ** 2) * fw
    water = water + sheen[..., None] * 14
    img[rows[0]:] = water

    # wooded hills, hazy layers (far -> near)
    hz = int(HORIZON)
    layers = [  # (base height px@1280, amplitude, colour, seed, roughness)
        (48, 46, (150, 162, 166), 11, 4),
        (30, 34, (118, 132, 130), 12, 5),
        (16, 26, (84, 100, 92), 13, 7),
    ]
    for base, amp, col, seed, oc in layers:
        prof = fbm1d(W, octaves=oc, seed=seed, base=3)
        trees = value_noise(1, W, octaves=1, base=1, seed=seed).ravel() * 0  # placeholder
        fine = (np.random.default_rng(seed + 100).random(W // 3 + 2))
        fine = np.interp(np.arange(W) / 3, np.arange(len(fine)), fine)       # treeline bumps
        hpx = (base + amp * prof + 3 * fine) * SS
        # shoreline falls to water on far left and on the far-right point
        hpx *= np.clip(1.15 - np.abs(np.linspace(-0.3, 1.0, W) - 0.45) * 0.4, 0.4, 1.2)
        top_y = hz - hpx
        mask = (np.arange(H)[:, None] >= top_y[None, :]) & (np.arange(H)[:, None] <= hz + 1)
        tex = value_noise(H, W, octaves=4, base=40, seed=seed + 5)
        colarr = np.array(col, np.float32)[None, None] * (0.93 + 0.14 * tex[..., None])
        # lighter top edge (mist sits in the valleys: blend lower parts to haze)
        depth = np.clip((np.arange(H)[:, None] - top_y[None, :]) / (hpx[None, :] + 1), 0, 1)
        mist = (depth ** 1.5)[..., None] * 0.45
        colarr = colarr * (1 - mist) + HAZE * mist
        img[mask] = colarr[mask]
    # thin shoreline line
    img[hz - 1:hz + 2] = img[hz - 1:hz + 2] * 0.85 + np.array([150, 160, 160]) * 0.15
    return img

# --------------------------------------------------------------------------- geometry -> polygons
polys = []   # (depth, world pts, rgb, outline rgb or None, reflects?)
REFLECT = [True]   # only towers/piers go into the water reflection
lines = []   # (depth, [pts], width_m, rgb)

def add_quad(pts, base, d_override=None, k=2200.0, two_sided=True, back=None, amb=0.55, dif=0.55, depth='centroid', tint=1.0, ink=0.0):
    pts = [np.asarray(p, float) for p in pts]
    n = np.cross(pts[1] - pts[0], pts[3] - pts[0]); nn = np.linalg.norm(n)
    if nn == 0:
        return
    n /= nn
    c = sum(pts) / 4
    facing = n @ (CAM - c) > 0
    if not facing:
        if not two_sided:
            return
        n = -n
        if back is not None:
            base = back
    if d_override is not None:
        d = d_override
    elif depth == 'min':
        d = min(dist(p) for p in pts) - 0.5
    else:
        d = dist(c)
    col = fog(shade(base, n, amb, dif) * tint, d, k)
    out = None
    if ink > 0:   # darker inked outline, fading with distance like everything else
        out = fog(shade(base, n, amb, dif) * tint * (1 - ink), d, k)
    polys.append((d, pts, col, out, REFLECT[0]))
    return facing

def add_quad_split(pts, base, n, **kw):
    """Quad split into n strips along its 0->3 edge (better far-to-near sorting)."""
    p0, p1, p2, p3 = [np.asarray(p, float) for p in pts]
    for i in range(n):
        a, b = i / n, (i + 1) / n
        zf = kw.pop('zgrad', None)
        if zf is not None:
            zc = (p0[2] + (p3[2] - p0[2]) * (a + b) / 2)
            kw['tint'] = 0.78 + 0.30 * min(1.0, max(0.0, zc / TOWER_Z))
        add_quad([p0 + (p3 - p0) * a, p1 + (p2 - p1) * a, p1 + (p2 - p1) * b, p0 + (p3 - p0) * b], base, **kw)
        if zf is not None:
            kw['zgrad'] = zf

def add_box(c0, c1, half_y, half_x, base, taper=0.0):
    """Vertical-ish box between centres c0 (bottom) and c1 (top)."""
    c0 = np.asarray(c0, float); c1 = np.asarray(c1, float)
    def corners(c, s):
        hx, hy = half_x * s, half_y * s
        return [c + [-hx, -hy, 0], c + [hx, -hy, 0], c + [hx, hy, 0], c + [-hx, hy, 0]]
    b = corners(c0, 1.0); t = corners(c1, 1.0 - taper)
    n = max(1, int(np.linalg.norm(c1 - c0) / 5))
    for i in range(4):
        j = (i + 1) % 4
        add_quad_split([b[i], b[j], t[j], t[i]], base, n, two_sided=False, depth='min',
                       amb=0.40, dif=0.85, zgrad=True, ink=0.14)

def add_beam(p0, p1, thick, base):
    """Thin beam between two points, as a camera-facing ribbon (shaded by its own normal)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    ax = p1 - p0; ln = np.linalg.norm(ax); ax /= ln
    mid = (p0 + p1) / 2; v = CAM - mid
    side = np.cross(ax, v); side /= np.linalg.norm(side); side *= thick / 2
    add_quad_split([p0 - side, p0 + side, p1 + side, p1 - side], base, max(1, int(ln / 3)),
                   amb=0.62, dif=0.35, zgrad=True)

STEEL = (98, 110, 110)       # weathered grey-green steel
GIRDER = (78, 88, 90)
STEEL_DARK = (36, 41, 45)
ROAD = (186, 182, 170)
CONC = (150, 148, 140)

# towers
LEG_Y = DECK_W / 2 + 3.2
for tx in (0.0, L):
    for sy in (-1, 1):
        add_box([tx, sy * (LEG_Y + 1.2), 4], [tx, sy * LEG_Y, TOWER_Z], 1.6, 2.2, STEEL, taper=0.15)
    # pier
    add_box([tx, 0, -2], [tx, 0, 6], LEG_Y + 4, 6, CONC)
    # struts
    for z, th in ((TOWER_Z - 2.5, 4.5), (DECK_Z - 4.5, 3.0), (20, 2.5)):
        add_beam([tx, -LEG_Y, z], [tx, LEG_Y, z], th, STEEL)
    # cross bracing: X panels above deck, X below
    for z0, z1 in ((DECK_Z + 2, DECK_Z + 36), (DECK_Z + 36, TOWER_Z - 5), (22, DECK_Z - 6)):
        add_beam([tx + 0.3, -LEG_Y, z0], [tx + 0.3, LEG_Y, z1], 1.3, STEEL)
        add_beam([tx + 0.3, LEG_Y, z0], [tx + 0.3, -LEG_Y, z1], 1.3, STEEL)
    add_beam([tx, -LEG_Y, DECK_Z + 36], [tx, LEG_Y, DECK_Z + 36], 2.0, STEEL)
    # saddle caps
    for sy in (-1, 1):
        add_box([tx, sy * LEG_Y, TOWER_Z], [tx, sy * LEG_Y, TOWER_Z + 3], 2.0, 2.8, STEEL_DARK)

REFLECT[0] = False
# anchorages on shore
for ax_ in (-SIDE, L + SIDE):
    add_box([ax_, 0, 0], [ax_, 0, DECK_Z - 10], DECK_W / 2 + 5, 14, CONC)

# deck segments
def deck_segments(x0, x1, n):
    xs = np.linspace(x0, x1, n + 1)
    hw = DECK_W / 2
    for a, b in zip(xs[:-1], xs[1:]):
        # roadway slab (top = road, underside = dark steel)
        q = [deck_pt(a, -hw, 0), deck_pt(b, -hw, 0), deck_pt(b, hw, 0), deck_pt(a, hw, 0)]
        add_quad(q, ROAD, back=STEEL_DARK, amb=0.30, dif=0.95)
        # floor beams / stringers on the underside, only where the underside is turned to us
        nrm = np.cross(q[1] - q[0], q[3] - q[0])
        if nrm @ (CAM - sum(q) / 4) < 0:
            m = deck_pt((a + b) / 2, -hw, -0.2), deck_pt((a + b) / 2, hw, -0.2)
            dd = dist((m[0] + m[1]) / 2) - 0.4
            lines.append((dd, [m[0], m[1]], 0.35, (30, 34, 38)))
            for yy_ in (-hw * 0.5, 0, hw * 0.5):
                s0, s1 = deck_pt(a, yy_, -0.2), deck_pt(b, yy_, -0.2)
                lines.append((dist((s0 + s1) / 2) - 0.4, [s0, s1], 0.25, (36, 40, 44)))
        for sy in (-1, 1):
            g = [deck_pt(a, sy * hw, GIRD_DN), deck_pt(b, sy * hw, GIRD_DN),
                 deck_pt(b, sy * hw, GIRD_UP), deck_pt(a, sy * hw, GIRD_UP)]
            add_quad(g, GIRDER, amb=0.45, dif=0.7)
            # girder bottom flange
            f = [deck_pt(a, sy * hw - 0.6, GIRD_DN), deck_pt(b, sy * hw - 0.6, GIRD_DN),
                 deck_pt(b, sy * hw + 0.6, GIRD_DN), deck_pt(a, sy * hw + 0.6, GIRD_DN)]
            add_quad(f, STEEL_DARK)

REFLECT[0] = False
deck_segments(-SIDE, 0, 50)
deck_segments(0, L, 260)
deck_segments(L, L + SIDE, 40)

# cables
def cable_z(x):
    if 0 <= x <= L:
        u = (x - L / 2) / (L / 2)
        return CABLE_LOW + (TOWER_Z + 2 - CABLE_LOW) * u * u
    if x < 0:
        u = -x / SIDE
        return TOWER_Z + 2 - (TOWER_Z + 2 - (DECK_Z - 12)) * u + 18 * u * (1 - u) * -1
    u = (x - L) / SIDE
    return TOWER_Z + 2 - (TOWER_Z + 2 - (DECK_Z - 12)) * u - 18 * u * (1 - u)

for sy in (-1, 1):
    xs = np.linspace(-SIDE, L + SIDE, 600)
    pts = [np.array([x, sy * LEG_Y, cable_z(x)]) for x in xs]
    for a, b in zip(pts[:-1], pts[1:]):
        lines.append((dist((a + b) / 2), [a, b], 0.9, (60, 66, 70)))
    # hangers every ~15 m, to the twisting deck edge
    for x in np.arange(-SIDE + 10, L + SIDE - 10, 15.2):
        if abs(x) < 6 or abs(x - L) < 6:
            continue
        top = np.array([x, sy * LEG_Y, cable_z(x)])
        bot = deck_pt(x, sy * DECK_W / 2, GIRD_UP)
        top[1] = bot[1] * 0.3 + top[1] * 0.7
        nseg = max(1, int(np.linalg.norm(top - bot) / 6))
        for i in range(nseg):
            a = top + (bot - top) * i / nseg; b = top + (bot - top) * (i + 1) / nseg
            lines.append((dist((a + b) / 2) + 0.5, [a, b], 0.22, (70, 76, 80)))
# handrails & centre line on the road (thin lines on the deck)
hw = DECK_W / 2
for xa in np.linspace(-SIDE, L + SIDE, 700)[:-1]:
    xb = xa + (2 * SIDE + L) / 699
    for sy in (-1, 1):
        a = deck_pt(xa, sy * (hw - 0.3), GIRD_UP + 1.0); b = deck_pt(xb, sy * (hw - 0.3), GIRD_UP + 1.0)
        lines.append((dist((a + b) / 2) - 0.3, [a, b], 0.12, (80, 86, 90)))
        # light catching the top edge of each side girder - traces the twisting edges
        a = deck_pt(xa, sy * hw, GIRD_UP); b = deck_pt(xb, sy * hw, GIRD_UP)
        lines.append((dist((a + b) / 2) - 0.6, [a, b], 0.28, (206, 210, 206)))
    if int(xa / 6) % 2 == 0:
        a = deck_pt(xa, 0, 0.05); b = deck_pt(xb, 0, 0.05)
        lines.append((dist((a + b) / 2) - 0.2, [a, b], 0.25, (200, 196, 170)))

# --------------------------------------------------------------------------- render
def render(mirror=False):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    items = [(d, "p", pts, (col, out), None) for d, pts, col, out, rf in polys if not mirror or rf] + \
            ([] if mirror else [(d, "l", pts, col, wm) for d, pts, wm, col in lines])
    items.sort(key=lambda it: -it[0])
    for d, kind, pts, col, wm in items:
        P = [p * np.array([1, 1, -1]) if mirror else p for p in pts]
        xy, zc = proj(np.array(P))
        if np.any(zc <= 1):
            continue
        if kind == "p":
            fill, out = col
            dr.polygon([tuple(v) for v in xy], fill=fill + (255,), outline=None if out is None else out + (255,))
        else:
            wpx = max(1, int(round(FOCAL * wm / d)))
            a = 255 if FOCAL * wm / d >= 1 else int(255 * max(0.35, FOCAL * wm / d))
            dr.line([tuple(v) for v in xy], fill=fog(col, d) + (a,), width=wpx)
    return layer

def main():
    bg = paint_background()
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")

    # reflection of the bridge in the water: mirrored geometry, blurred, rippled, faint
    refl = render(mirror=True)
    ra = np.asarray(refl).astype(np.float32)
    shift = (np.sin(np.arange(H) * 0.9) * 3 * SS).astype(int)
    for yrow in range(int(HORIZON), H, 1):
        ra[yrow] = np.roll(ra[yrow], shift[yrow], axis=0)
    ra[: int(HORIZON) + 2, :, 3] = 0
    refl = Image.fromarray(ra.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2 * SS))
    rarr = np.asarray(refl).astype(np.float32); rarr[..., 3] *= float(os.environ.get("RA", "0.28"))
    img = Image.alpha_composite(img, Image.fromarray(rarr.astype(np.uint8)))

    # wind streaks (behind the bridge)
    wind = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(wind)
    rng = np.random.default_rng(5)
    for i in range(34):
        y0 = rng.uniform(0.08, 0.62) * H; x0 = rng.uniform(-0.2, 0.8) * W; ln = rng.uniform(0.12, 0.35) * W
        xs = np.linspace(x0, x0 + ln, 40)
        ys = y0 + np.sin((xs - x0) / ln * math.pi * rng.uniform(0.8, 1.6) + rng.uniform(0, 3)) * rng.uniform(4, 14) * SS \
            + (xs - x0) * 0.04
        a = int(rng.uniform(50, 100))
        wd.line(list(zip(xs, ys)), fill=(235, 240, 242, a), width=max(1, int(rng.uniform(1, 2.5) * SS)))
    img = Image.alpha_composite(img, wind.filter(ImageFilter.GaussianBlur(0.6 * SS)))

    # the bridge, with a little paint/print grain so it reads as illustration, not CAD
    br = np.asarray(render()).astype(np.float32)
    grain = 0.94 + 0.12 * value_noise(H, W, octaves=3, base=60, seed=21)
    br[..., :3] *= grain[..., None]
    img = Image.alpha_composite(img, Image.fromarray(np.clip(br, 0, 255).astype(np.uint8)))

    # a few wind streaks in front, very faint
    wind2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); wd2 = ImageDraw.Draw(wind2)
    for i in range(10):
        y0 = rng.uniform(0.25, 0.7) * H; x0 = rng.uniform(-0.1, 0.6) * W; ln = rng.uniform(0.15, 0.3) * W
        xs = np.linspace(x0, x0 + ln, 40)
        ys = y0 + np.sin((xs - x0) / ln * math.pi * 1.2 + rng.uniform(0, 3)) * 8 * SS + (xs - x0) * 0.05
        wd2.line(list(zip(xs, ys)), fill=(240, 244, 246, int(rng.uniform(45, 80))), width=SS)
    img = Image.alpha_composite(img, wind2.filter(ImageFilter.GaussianBlur(0.5 * SS)))

    # the orange spark: energy glow at the near quarter span (max twist), on the deck
    sp = deck_pt(L / 4, 0, 0.5)
    (sx, sy), _ = proj(sp[None])[0][0], None
    glow = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r2 = ((xx - sx) / 1.0) ** 2 + ((yy - sy) / 0.8) ** 2
    glow += 0.70 * np.exp(-r2 / (2 * (75 * SS) ** 2))
    glow += 0.55 * np.exp(-r2 / (2 * (18 * SS) ** 2))
    core = 0.9 * np.exp(-r2 / (2 * (4 * SS) ** 2))
    arr = np.asarray(img).astype(np.float32)
    arr[..., :3] = arr[..., :3] + glow[..., None] * np.array(ORANGE) * 0.9
    arr[..., :3] = arr[..., :3] * (1 - core[..., None]) + np.array([255, 236, 200]) * core[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    # energy running along both twisting deck edges, fading away from the max-twist point
    edge = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ed = ImageDraw.Draw(edge)
    xs = np.linspace(L / 4 - 150, L / 4 + 150, 160)
    for sgn in (-1, 1):
        pts, _ = proj(np.array([deck_pt(x, sgn * DECK_W / 2, GIRD_UP) for x in xs]))
        for i in range(len(xs) - 1):
            w_ = math.exp(-((xs[i] - L / 4) / 70) ** 2)
            ed.line([tuple(pts[i]), tuple(pts[i + 1])], fill=(255, 150, 60, int(235 * w_)), width=max(1, int(2.2 * SS)))
    img = Image.alpha_composite(img, edge.filter(ImageFilter.GaussianBlur(3 * SS)))
    img = Image.alpha_composite(img, edge.filter(ImageFilter.GaussianBlur(0.6 * SS)))
    # soft lens flare instead of cartoon rays: long thin horizontal streak + short vertical one
    flare = np.zeros((H, W), np.float32)
    flare += np.exp(-((xx - sx) / (150 * SS)) ** 2 - ((yy - sy) / (1.6 * SS)) ** 2)
    flare += 0.6 * np.exp(-((xx - sx) / (1.8 * SS)) ** 2 - ((yy - sy) / (38 * SS)) ** 2)
    arr = np.asarray(img).astype(np.float32)
    arr[..., :3] += flare[..., None] * np.array([255, 190, 120]) * 0.75
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    # subtle vignette + grain for an illustrated, printed feel
    arr = np.asarray(img).astype(np.float32)
    v = 1 - 0.22 * (((xx / W - 0.45) / 0.75) ** 2 + ((yy / H - 0.45) / 0.8) ** 2)
    arr[..., :3] *= np.clip(v, 0.7, 1)[..., None]
    arr[..., :3] += RNG.normal(0, 2.2, (H, W, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    img = text(img)
    img.convert("RGB").resize((W0, H0), Image.LANCZOS).save(OUT)
    print("saved", OUT)

def text(img):
    lines_ = [("IT", (255, 255, 255)), ("TWISTED", ORANGE), ("ITSELF", (255, 255, 255))]
    size = 112 * SS
    f = ImageFont.truetype(FONT, size)
    x0, y0, gap = 836 * SS, 70 * SS, 104 * SS   # right side, upper area; bottom-right left free
    widths = [f.getbbox(t)[2] for t, _ in lines_]
    right = W - 40 * SS
    # soft dark backing
    bx0 = right - max(widths) - 60 * SS
    gx = np.clip((np.arange(W, dtype=np.float32) - (bx0 - 120 * SS)) / (200 * SS), 0, 1) ** 1.3
    gy = np.clip(1 - (np.arange(H, dtype=np.float32) - (y0 + gap * 2 + 110 * SS)) / (140 * SS), 0, 1)
    alpha = (np.outer(gy, gx) * 120).astype(np.uint8)
    back = Image.new("RGBA", img.size, (10, 16, 22, 0)); back.putalpha(Image.fromarray(alpha))
    back = back.filter(ImageFilter.GaussianBlur(20 * SS))
    img = Image.alpha_composite(img.convert("RGBA"), back)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    fg = Image.new("RGBA", img.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(fg)
    for i, ((t, col), w) in enumerate(zip(lines_, widths)):
        x = right - w; y = y0 + i * gap
        sd.text((x + 4 * SS, y + 5 * SS), t, font=f, fill=(0, 0, 0, 200), anchor="lt")
        fd.text((x, y), t, font=f, fill=col + (255,), anchor="lt",
                stroke_width=0)
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(5 * SS)))
    return Image.alpha_composite(img, fg)

if __name__ == "__main__":
    main()
