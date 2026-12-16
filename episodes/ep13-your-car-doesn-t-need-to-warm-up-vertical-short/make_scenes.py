"""Ep 13 scene generator: writes scenes.json + the reusable split-compare template (+ preview) and the cartoon car
drawings (car-cartoon.png, car-cartoon-engine.png, car-old-boxy.png) in channel/library/drawings/.

Run from the repo root:  python3 episodes/ep13-*/make_scenes.py [--previews]
Kept in the episode root (not work/) so it is committed and survives cleanup. No map crops: every background is
the library NASA image channel/library/photos/britain_snow_modis.jpg (public domain, "Image: NASA").

Times (`at`) are seconds after each paragraph's speech starts, from faster-whisper word timings of the FINAL
voice (words.json in this folder, approved preview 47.5 s, pauses 0.7 s / final 1.5 s). The ONE orange thing we
follow = the engine's warm glow inside the car's see-through hood (and "ROAD" in the p006 payoff caption, as the
script allows); exhaust is grey, clothes are not orange; the end card SUBSCRIBE button is the channel's standard
orange button. Layout: vertical 1080x1920; ground line y 1370, every caption / car / face / gauge above ~y 1380
(bottom 350 px = Shorts UI + subtitle band). No map pins.

The cartoon car is built from `poly` elements (no renderer change): car_parts() in local units of the car length
L (u = -0.5 rear .. +0.5 front, v = height above the ground line). Move a whole car with the same `move` "by"
steps on every part (car(..., move=...) does that).
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ["YT_VIDEO_SIZE"] = "1080x1920"
EP = Path(__file__).resolve().parent
ROOT = EP.parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from PIL import Image, ImageDraw  # noqa: E402
import stickman as sm  # noqa: E402

REL = EP.relative_to(ROOT)
LIB = Path("channel/library")
SNOW_UK = str(LIB / "photos/britain_snow_modis.jpg")
DRAW = ROOT / LIB / "drawings"

INK, WHITE, ORANGE, NAVY = "ink", "#FFFFFF", "accent", "#0B1426"
TEAL, TEAL_D = "#2A9DB0", "#1F7A8A"
GLASS = "#CFEAF7"
TYRE, HUB, SPOKE = "#2B2D30", "#D9DEE3", "#5A6168"
ROAD, SNOWBANK = "#5E6670", "#F4F7FA"
PUFF, PUFF_EDGE = "#D7DCE1", "#7F8891"
SEPIA = "#8A5A2B"
YOU = dict(shirt="#2E86DE", pants="#3D405B", scarf="#E74C3C", hat="beanie", hat_color="#C0392B")  # Ep 11/12 winter "you"
GRANDPA = dict(shirt="#7B6B5A", pants="#4A3F35", hat="cap", hat_color="#5C4A3A", skin="#E8C3A0")
G = 1370                      # ground line (wheels / feet)
CREDIT = "Image: NASA"


def R(v):
    return round(v, 1)


def ell(cx, cy, rx, ry, rot=0.0, n=40):
    return [[R(a), R(b)] for a, b in sm.ellipse_pts(cx, cy, rx, ry, n, rot=rot)[:-1]]


def rrect(x0, y0, x1, y1, r, n=6):
    """Rounded rectangle polygon; r = one radius or (tl, tr, br, bl)."""
    tl, tr, br, bl = (r,) * 4 if isinstance(r, (int, float)) else r
    pts = []
    for (cx, cy, rr, a0) in ((x0 + tl, y0 + tl, tl, 180), (x1 - tr, y0 + tr, tr, 270), (x1 - br, y1 - br, br, 0),
                             (x0 + bl, y1 - bl, bl, 90)):
        if rr <= 0:
            pts.append([R(cx), R(cy)])
            continue
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append([R(cx + rr * math.cos(a)), R(cy + rr * math.sin(a))])
    return pts


def bg(path=SNOW_UK, at=-0.05, tint=0.3, kb=None, color=NAVY, **kw):
    d = dict(type="image", path=path, fit="cover", tint={"color": color, "amount": tint}, credit=CREDIT,
             credit_pos="tr", at=at, dur=0.01)
    d["kenburns"] = kb or {"zoom": [1.05, 1.12], "focus": [[0.55, 0.45], [0.55, 0.42]]}
    d.update(kw)
    return d


def caption(text, y, at, size=110, color=WHITE, **kw):
    return dict(type="text", text=text, x=kw.pop("x", 540), y=y, size=size, color=color, font="sans", stroke=INK,
                stroke_width=kw.pop("stroke_width", max(5, round(size * 0.08))), at=at, dur=kw.pop("dur", 0.35), **kw)


def two_tone(words, y, size=118):
    """One caption line made of (text, colour, at) pieces, centred as a whole (Ep 12)."""
    ws = [sm.text_bbox(txt, 0, 0, size, "sans") for txt, _, _ in words]
    ws = [b[2] - b[0] for b in ws]
    space = size * 0.32
    x = 540 - (sum(ws) + space * (len(ws) - 1)) / 2
    out = []
    for (txt, col, t), w in zip(words, ws):
        out.append(caption(txt, y, t, size=size, color=col, x=R(x + w / 2)))
        x += w + space
    return out


def x_stamp(cx, cy, s, at, **kw):
    w = s * 0.07
    els = []
    for sgn in (1, -1):
        a = (cx - s / 2, cy - sgn * s / 2)
        b = (cx + s / 2, cy + sgn * s / 2)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / L * w, (b[0] - a[0]) / L * w
        els.append(dict(type="poly", points=[[R(a[0] + nx), R(a[1] + ny)], [R(b[0] + nx), R(b[1] + ny)],
                                             [R(b[0] - nx), R(b[1] - ny)], [R(a[0] - nx), R(a[1] - ny)]],
                        fill=WHITE, color=INK, width=7, at=at, dur=0.12, **kw))
    return els


def common(els, **kw):
    """Same timing / move on every part of a drawing (moves must be 'by' steps)."""
    kw = {k: v for k, v in kw.items() if v is not None}
    out = []
    for e in els:
        e = dict(e)
        for k, v in kw.items():
            if k in ("until", "fade_out") and k in e:      # a part's own (earlier) exit wins
                if k == "until":
                    e[k] = min(e[k], v)
                continue
            e[k] = v
        out.append(e)
    return out


def ground(at=-0.05, top=1300, bot=1470, road=ROAD, bank=SNOWBANK, **kw):
    """Flat cartoon snowy driveway strip (scenery, not layout-checked)."""
    wav = [[R(x), R(top - 14 + 10 * math.sin(x / 55.0))] for x in range(0, 1081, 30)]
    return common([
        dict(type="poly", points=[[0, top], [1080, top], [1080, bot], [0, bot]], fill=road, width=0),
        dict(type="poly", points=[[0, bot - 26], [1080, bot - 26], [1080, bot], [0, bot]], fill=bank, width=0),
        dict(type="poly", points=wav + [[1080, top + 16], [0, top + 16]], fill=bank, width=0),
    ], at=at, dur=0.01, **kw)


# ---------- the cartoon car ---------------------------------------------------------------------------------
MODERN = dict(
    body=[(-0.5, 0.08, 0.5, 0.34), (0.08, 0.1, 0.04, 0.04)],            # box (u0, v0, u1, v1), radii tl tr br bl
    cabin=[(-0.36, 0.34), (-0.29, 0.53), (-0.25, 0.555), (0.01, 0.555), (0.05, 0.535), (0.2, 0.34)],
    windows=[[(-0.315, 0.36), (-0.26, 0.51), (-0.095, 0.51), (-0.095, 0.36)],
             [(-0.065, 0.36), (-0.065, 0.51), (0.012, 0.51), (0.15, 0.36)]],
    hood=(0.185, 0.215, 0.45, 0.325), glow=(0.318, 0.27), wheels=(-0.31, 0.31), wr=0.1,
    head=(0.484, 0.245, 0.026), tail=(-0.5, 0.24, -0.478, 0.29), door=-0.08, pipe=(-0.53, 0.085, -0.48, 0.11),
    handle=0.3, bumper=False, whitewall=False, sharp=False)
OLD = dict(
    body=[(-0.5, 0.1, 0.5, 0.27), (0.015, 0.015, 0.01, 0.01)],
    cabin=[(-0.31, 0.27), (-0.28, 0.47), (0.05, 0.47), (0.11, 0.27)],
    windows=[[(-0.285, 0.29), (-0.262, 0.45), (-0.12, 0.45), (-0.12, 0.29)],
             [(-0.09, 0.29), (-0.09, 0.45), (0.037, 0.45), (0.083, 0.29)]],
    hood=(0.17, 0.14, 0.44, 0.255), glow=(0.3, 0.2), wheels=(-0.33, 0.33), wr=0.085,
    head=(0.485, 0.205, 0.03), tail=(-0.5, 0.19, -0.48, 0.24), door=-0.105, pipe=(-0.55, 0.1, -0.5, 0.125),
    handle=0.245,
    bumper=True, whitewall=True, sharp=True)


def car_geom(x, g, L, spec=MODERN, flip=False):
    sx = -1 if flip else 1

    def P(u, v):
        return [R(x + sx * u * L), R(g - v * L)]
    return P


def glow_layers(P, L, spec, steps, scale=1.0):
    """Orange engine glow (the thing we follow) as stacked translucent ellipses: steps = [(t, level 0-1), ...];
    each layer fades in linearly-ish until the next step so the glow RISES. Returns poly elements."""
    gx, gy = P(*spec["glow"])
    u0, v0, u1, v1 = spec["hood"]
    rx, ry = (u1 - u0) * L * 0.44 * scale, (v1 - v0) * L * 0.4 * scale
    out, prev = [], 0.0
    for i, (t, lvl) in enumerate(steps):
        nxt = steps[i + 1][0] if i + 1 < len(steps) else t + 0.4
        if lvl <= prev:
            continue
        a = 1 - (1 - lvl) / (1 - prev) if prev < 1 else 1
        # split a long rise into short layers so the cubic draw-in still looks like a steady climb
        n = max(1, int(round((nxt - t) / 0.35)))
        per = 1 - (1 - a) ** (1 / n)
        for j in range(n):
            tt = t + (nxt - t) * j / n
            out.append(dict(type="poly", points=ell(gx, gy, rx * 1.35, ry * 1.5), fill=ORANGE,
                            fill_opacity=R(per * 0.45 * 1000) / 1000, width=0, at=R(tt * 100) / 100, dur=0.35))
            out.append(dict(type="poly", points=ell(gx, gy, rx, ry), fill=ORANGE, fill_opacity=round(per, 3),
                            width=0, at=R(tt * 100) / 100, dur=0.35))
        prev = lvl
    return out


def car_parts(x, g, L, at=-0.05, spec=MODERN, body=TEAL, glass_alpha=0.92, driver=None, glow=None, spin=None,
              frost=None, ow=None, flip=False, engine=True):
    """Flat cartoon car, facing right (flip = left). x = centre, g = ground line, L = length.
    driver = list of elements drawn behind the glass (a seated cartoon_person); glow = [(t, level), ...];
    spin = rotate keyframes for the hub spokes (negative = clockwise = rolling right); frost = frost element kw."""
    P = car_geom(x, g, L, spec, flip)
    ow = ow or max(3.0, L * 0.008)
    E = []

    def poly(pts, fill, width=ow, color=INK, alpha=1.0, **kw):
        E.append(dict(type="poly", points=pts, fill=fill, fill_opacity=alpha, color=color, width=width, **kw))

    # ground shadow
    poly(ell(*P(0, 0.0), L * 0.5, L * 0.03), "#1B2430", width=0, alpha=0.28)
    # exhaust pipe
    pu0, pv0, pu1, pv1 = spec["pipe"]
    poly([P(pu0, pv0), P(pu1, pv0), P(pu1, pv1), P(pu0, pv1)], "#8E979F")
    if driver:
        E.extend(driver)
    # cabin ring (roof + pillars) with the two windows cut out (keyhole polygon), then the glass
    cab = [P(u, v) for u, v in spec["cabin"]]
    ring = list(cab) + [cab[0]]
    for w in spec["windows"]:
        hole = [P(u, v) for u, v in w]
        ring += [hole[0]] + hole[::-1][:-1] + [hole[0], cab[0]]
    poly(ring, body, width=0)
    E.append(dict(type="path", points=cab + [cab[0]], color=INK, width=ow, dur=0.01))
    for w in spec["windows"]:
        hole = [P(u, v) for u, v in w]
        poly(hole, GLASS, alpha=glass_alpha)
    if frost:
        for w in spec["windows"]:
            E.append(dict(type="frost", points=[P(u, v) for u, v in w], **frost))
    # lower body
    (u0, v0, u1, v1), rad = spec["body"]
    rad = tuple(r * L for r in rad)
    if flip:
        rad = (rad[1], rad[0], rad[3], rad[2])
    bx0, bx1 = sorted((P(u0, 0)[0], P(u1, 0)[0]))
    poly(rrect(bx0, g - v1 * L, bx1, g - v0 * L, rad), body)
    # door line + handle
    du = spec["door"]
    E.append(dict(type="path", points=[P(du, spec["body"][0][3] - 0.004), P(du, spec["body"][0][1] + 0.03)],
                  color=INK, width=ow * 0.8, dur=0.01))
    hx0, hx1 = sorted((P(du + 0.03, 0)[0], P(du + 0.08, 0)[0]))
    poly(rrect(hx0, g - (spec["handle"] + 0.017) * L, hx1, g - spec["handle"] * L, L * 0.006), "#E9EEF2", width=ow * 0.6)
    # see-through hood panel + glow + engine block lines
    hu0, hv0, hu1, hv1 = spec["hood"]
    hx0, hx1 = sorted((P(hu0, 0)[0], P(hu1, 0)[0]))
    poly(rrect(hx0, g - hv1 * L, hx1, g - hv0 * L, L * 0.02), "#EEF3F6" if not spec["sharp"] else "#3A3F44",
         alpha=0.95)
    if glow:
        E.extend(glow_layers(P, L, spec, glow))
    if engine and not spec["sharp"]:
        E.extend(engine_block(P, L, spec, ow))
    # lights
    hu, hv, hr = spec["head"]
    poly(ell(*P(hu, hv), hr * L, hr * L, n=24), "#FFE680")
    tu0, tv0, tu1, tv1 = spec["tail"]
    tx0, tx1 = sorted((P(tu0, 0)[0], P(tu1, 0)[0]))
    poly(rrect(tx0, g - tv1 * L, tx1, g - tv0 * L, L * 0.006), "#E04A3F", width=ow * 0.7)
    if spec["bumper"]:
        for a, b in ((-0.53, -0.46), (0.46, 0.53)):
            bx0, bx1 = sorted((P(a, 0)[0], P(b, 0)[0]))
            poly(rrect(bx0, g - 0.15 * L, bx1, g - 0.1 * L, L * 0.012), "#C8CCD0")
    # wheels
    r = spec["wr"] * L
    for wu in spec["wheels"]:
        cx, cy = P(wu, spec["wr"])
        poly(ell(cx, cy, r, r, n=40), TYRE)
        if spec["whitewall"]:
            poly(ell(cx, cy, r * 0.68, r * 0.68, n=32), "#F2F2EE", width=0)
        poly(ell(cx, cy, r * 0.48, r * 0.48, n=32), HUB, width=ow * 0.8)
        for ang in (0, 60, 120):
            a = math.radians(ang)
            dx, dy = math.cos(a) * r * 0.42, math.sin(a) * r * 0.42
            nx, ny = -math.sin(a) * r * 0.06, math.cos(a) * r * 0.06
            sp = dict(type="poly", points=[[R(cx - dx + nx), R(cy - dy + ny)], [R(cx + dx + nx), R(cy + dy + ny)],
                                           [R(cx + dx - nx), R(cy + dy - ny)], [R(cx - dx - nx), R(cy - dy - ny)]],
                      fill=SPOKE, width=0, fill_opacity=1.0)
            if spin:
                sp.update(rotate=spin, pivot=[R(cx), R(cy)])
            E.append(sp)
        poly(ell(cx, cy, r * 0.12, r * 0.12, n=16), SPOKE, width=0)
    for e in E:
        e.setdefault("at", at)
        e.setdefault("dur", 0.01)
    return E


def engine_block(P, L, spec, ow):
    """Ink-line engine block inside the see-through hood (drawn over the glow)."""
    out = []
    bx0, by0 = P(0.265, 0.29)                                                # block top-left
    bx1, by1 = P(0.395, 0.24)
    x0, x1 = sorted((bx0, bx1))
    out.append(dict(type="poly", points=rrect(x0, by0, x1, by1, L * 0.008), fill="#8D99A6", fill_opacity=0.12,
                    color=INK, width=ow * 0.8))
    for i in range(3):                                                       # cylinder caps
        cu = 0.276 + i * 0.04
        c0, c1 = sorted((P(cu, 0)[0], P(cu + 0.028, 0)[0]))
        out.append(dict(type="poly", points=rrect(c0, P(0, 0.305)[1], c1, by0, L * 0.004), fill="#B7C0C9",
                        fill_opacity=0.5, color=INK, width=ow * 0.6))
    px, py = P(0.235, 0.255)
    out.append(dict(type="poly", points=ell(px, py, L * 0.014, L * 0.014, n=18), fill="#B7C0C9", fill_opacity=0.6,
                    color=INK, width=ow * 0.6))
    out.append(dict(type="path", points=[[px, R(py - L * 0.014)], P(0.265, 0.285)], color=INK, width=ow * 0.5))
    return out


def car(x, g, L, at=-0.05, move=None, until=None, fade_out=None, offscreen_ok=None, **kw):
    return common(car_parts(x, g, L, at=at, **kw), move=move, until=until, fade_out=fade_out,
                  offscreen_ok=offscreen_ok)


def driver_for(x, g, L, look=YOU, at=-0.05, u=0.0, **kw):
    """Seated cartoon person whose head sits in the car's front window (legs hidden by the body)."""
    h = R(0.34 * L)
    hx, hy = car_geom(x, g, L)(u, 0.45)
    y = R(hy + 0.755 * h)
    d = dict(type="cartoon_person", x=hx, y=y, h=h, at=at, dur=kw.pop("dur", 0.01), mood=kw.pop("mood", "happy"),
             **look)
    d.update(kw)
    return d


def puff(x, y, at, s=1.0, dx=-90, dy=-150, life=1.8, color=PUFF, edge=PUFF_EDGE, alpha=0.92, **kw):
    """Grey exhaust puff: 3 overlapping blobs drifting up and fading."""
    out = []
    for ox, oy, r in ((0, 0, 26), (24, -14, 30), (48, 2, 22)):
        out.append(dict(type="poly", points=ell(x + (ox - 24) * s, y + oy * s, r * s, r * s * 0.85, n=24),
                        fill=color, fill_opacity=alpha, color=edge, width=3, at=R(at), dur=0.3,
                        move={"by": [R(dx * s), R(dy * s)], "at": R(at), "dur": life, "ease": "out"},
                        until=R(at + life), fade_out=life * 0.55, offscreen_ok=True))
    out = [dict(e, **kw) for e in out]
    return out


def exhaust(x, g, L, t0, t1, every=0.75, spec=MODERN, s=None, **kw):
    pu0, pv0, pu1, pv1 = spec["pipe"]
    px, py = car_geom(x, g, L, spec)(pu0, (pv0 + pv1) / 2)
    s = s or L / 640
    out, t = [], t0
    while t < t1:
        out += puff(px - 20 * s, py - 10 * s, t, s=s, **kw)
        t += every
    return out


def snowfall(at=-0.05, **kw):
    return dict(type="snow", xy=[40, 40, 1040, 1290], n=28, size=7, speed=60, seed=13, at=at, dur=0.01, **kw)


def ik(sx, sy, tx, ty, l1, l2, side="r"):
    """Arm angles (0 = down, 90 = right) putting the hand at (tx, ty)."""
    d = min(math.hypot(tx - sx, ty - sy), l1 + l2 - 1)
    base = math.degrees(math.atan2(tx - sx, ty - sy))
    a1 = math.degrees(math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    up = base - a1 if side == "r" else base + a1
    ex, ey = sm._pt((sx, sy), up, l1)
    return {side + "u": R(up), side + "l": R(math.degrees(math.atan2(tx - ex, ty - ey)))}


S = {}

# p001 Hook - first frame: snowy NASA backdrop (slow zoom-in), cartoon car idling on a snowy driveway (faint orange
# glow in the see-through hood, grey exhaust), the cold "you" waiting; "WARM UP YOUR CAR?" -> X on "Wrong" ->
# "30 SECONDS. THEN DRIVE."   car@0.32 right?@2.4 Wrong@3.18 30 seconds@3.82 drive@4.84 gently@5.24 (end 6.7)
C1 = (440, G, 640)
S["p001"] = {"elements": [
    bg(at=-0.6, tint=0.3, kb={"zoom": [1.0, 1.3], "focus": [[0.55, 0.5], [0.52, 0.56]], "ease": "inout"}),
    dict(snowfall(at=-0.6)),
    *ground(at=-0.6),
    *car(*C1, at=-0.6, glow=[(-0.6, 0.6)]),
    *exhaust(*C1, -0.6, 6.7),
    dict(type="cartoon_person", x=880, y=G, h=500, at=-0.6, dur=0.01, mood="cold", shiver=True, **YOU),
    caption("WARM UP\nYOUR CAR?", 400, -0.6, size=120, dur=0.01, until=3.85, fade_out=0.15),
    *x_stamp(540, 400, 300, 3.18, until=3.85, fade_out=0.15),
    caption("30 SECONDS.\nTHEN DRIVE.", 400, 3.86, size=115, dur=0.3),
]}

# p002 Cold engine - close-up of the same car's front: the see-through hood with the engine block in ink lines,
# a thermometer reading low (blue), the orange glow creeping up + a snail-speed warmth bar (a cut to the
# close-up instead of a camera push: a camera zoom crops the top-right NASA credit and costs 3x render time).
#   cold engine@0.12-0.4 warm up@1.48 but@2.4 standing still@2.54-2.92 slow way@3.7-4.02 (end 5.35)
C2 = (15, G, 1800)
P2 = car_geom(*C2)
BAR = (360, 738, 860, 792)
bar_steps = 26
bar_end = BAR[0] + (BAR[2] - BAR[0]) * 0.34                                # only a third of the way: slow
bar = [dict(type="poly", points=rrect(*BAR, 27), fill="#FFFFFF", fill_opacity=0.9, color=INK, width=6,
            at=0.3, dur=0.3)]
for i in range(bar_steps):
    a = BAR[0] + 8 + (bar_end - BAR[0] - 8) * i / bar_steps
    b = BAR[0] + 8 + (bar_end - BAR[0] - 8) * (i + 1) / bar_steps + 1
    pts = rrect(a, BAR[1] + 8, b, BAR[3] - 8, 0) if i else rrect(a, BAR[1] + 8, b, BAR[3] - 8, (19, 0, 0, 19))
    bar.append(dict(type="poly", points=pts, fill=ORANGE, width=0, at=R(0.6 + 4.6 * i / bar_steps), dur=0.15))


def snail(x, y, s, at, move=None):
    """Tiny grey-brown snail (x, y = foot front)."""
    body = rrect(x - 70 * s, y - 16 * s, x + 6 * s, y, (6 * s, 14 * s, 4 * s, 8 * s))
    els = [dict(type="poly", points=body, fill="#C9B79C", color=INK, width=4),
           dict(type="poly", points=ell(x - 40 * s, y - 38 * s, 28 * s, 26 * s, n=30), fill="#A47E5B", color=INK,
                width=4),
           dict(type="path", points=[[R(x - 40 * s + 18 * s * math.cos(a) * (1 - a / 14)), R(y - 38 * s + 18 * s * math.sin(a) * (1 - a / 14))]
                                     for a in [i * 0.5 for i in range(26)]], color=INK, width=4),
           dict(type="path", points=[[R(x), R(y - 14 * s)], [R(x + 6 * s), R(y - 36 * s)]], color=INK, width=4),
           dict(type="poly", points=ell(x + 6 * s, y - 38 * s, 4 * s, 4 * s, n=10), fill=INK, width=0)]
    return common(els, at=at, dur=0.3, move=move)


S["p002"] = {
    "elements": [
        bg(tint=0.32, kb={"zoom": [1.3, 1.36], "focus": [[0.52, 0.56], [0.52, 0.56]]}),
        *ground(),
        *car(*C2, glow=[(-0.05, 0.45), (0.6, 0.5), (2.5, 0.58), (4.6, 0.64)]),
        dict(type="thermometer", x=970, y=760, h=330, w=44, level=0.14, fill="#3D8BD9", at=0.15, dur=0.4),
        caption("IDLING =\nSLOW WARM-UP", 250, 2.5, size=100),
        caption("engine warmth", 676, 0.3, size=54),
        *bar,
        *snail(BAR[0] + 30, BAR[3] - 6, 0.9, 0.5,
               move={"by": [R(bar_end - BAR[0] - 20), 0], "at": 0.6, "dur": 4.6, "ease": "linear"}),
    ]}

# p003 Idling vs driving - SIGNATURE split frame (template split-compare.json): top = the car parked, idling,
# fuel gauge needle dropping, "IDLING = 0 MPG"; bottom = the same car driving left -> right on a snowy street,
# its glow filling faster, heater waves at the cabin; "DRIVING WARMS IT FASTER". No warm-up speed numbers.
#   idling@0.12 zero@1.12 miles per gallon@1.46-2.18 Driving@3.24 gently@3.74 warms@4.1 engine@4.82
#   faster@5.12 heater@6.34 (end 7.98)
TOP, BOT = (50, 60, 1030, 660), (50, 700, 1030, 1340)


def panel(xy, credit=True):
    d = dict(type="image", path=SNOW_UK, fit="cover", xy=list(xy), tint={"color": NAVY, "amount": 0.28},
             frame={"width": 8, "radius": 28, "color": "ink"}, radius=28, at=-0.05, dur=0.01,
             kenburns={"zoom": [1.6, 1.68], "focus": [[0.5, 0.55], [0.5, 0.55]]})
    if credit:
        d.update(credit=CREDIT, credit_pos="tr")
    return d


def panel_ground(xy, top):
    x0, _, x1, y1 = xy
    return [dict(type="poly", points=rrect(x0 + 4, top, x1 - 4, y1 - 4, (0, 0, 24, 24)), fill=ROAD, width=0,
                 at=-0.05, dur=0.01),
            dict(type="poly", points=[[x0 + 4, top - 10], [x1 - 4, top - 10], [x1 - 4, top + 8], [x0 + 4, top + 8]],
                 fill=SNOWBANK, width=0, at=-0.05, dur=0.01)]


def fuel_gauge(cx, cy, r, at):
    """Half-dial fuel gauge: red E zone on the left, needle (pivot cx, cy) turns from F (right) to E."""
    arc = [[R(cx + r * math.cos(math.radians(a))), R(cy - r * math.sin(math.radians(a)))] for a in range(0, 181, 6)]
    zone = [[R(cx + r * 0.86 * math.cos(math.radians(a))), R(cy - r * 0.86 * math.sin(math.radians(a)))]
            for a in range(180, 144, -4)]
    zone += [[R(cx + r * 0.62 * math.cos(math.radians(a))), R(cy - r * 0.62 * math.sin(math.radians(a)))]
             for a in range(144, 181, 4)]
    ticks = []
    for a in range(0, 181, 45):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        ticks.append(dict(type="path", points=[[R(cx + r * 0.88 * c), R(cy - r * 0.88 * s_)],
                                               [R(cx + r * 0.72 * c), R(cy - r * 0.72 * s_)]], color=INK, width=6,
                          at=at, dur=0.01))
    needle = [[cx, cy], [R(cx + 6), R(cy - 7)], [R(cx + r * 0.8), cy], [R(cx + 6), R(cy + 7)]]
    pump = [  # tiny fuel-pump glyph under the pivot
        dict(type="poly", points=rrect(cx - 16, cy - 58, cx + 10, cy - 24, 4), fill=INK, width=0, at=at, dur=0.01),
        dict(type="path", points=[[cx + 10, cy - 52], [cx + 22, cy - 46], [cx + 22, cy - 30]], color=INK, width=4,
             at=at, dur=0.01)]
    return [dict(type="poly", points=arc + [[R(cx - r), R(cy + 14)], [R(cx + r), R(cy + 14)]], fill="#FFFFFF",
                 fill_opacity=0.95, color=INK, width=7, at=at, dur=0.3),
            dict(type="poly", points=zone, fill="#E04A3F", width=0, at=at, dur=0.3),
            *ticks, *pump,
            dict(type="poly", points=needle, fill="#E04A3F", color=INK, width=3, at=at, dur=0.3,
                 rotate=[{"from": 12, "to": 120, "at": 1.1, "dur": 1.3, "ease": "inout"},
                         {"from": 120, "to": 168, "at": 2.4, "dur": 5.4, "ease": "out"}], pivot=[cx, cy]),
            dict(type="poly", points=ell(cx, cy, 13, 13, n=16), fill=INK, width=0, at=at, dur=0.3)]


CT = (330, 600, 420)                                                       # top car: x, ground, L
CB = (300, 1270, 420)                                                      # bottom car start
DRIVE_DX = 470
drive = [{"by": [DRIVE_DX, 0], "at": 3.24, "dur": 3.7, "ease": "inout"}]
spin = [{"from": 0, "to": -900, "at": 3.24, "dur": 3.7, "ease": "inout"}]
waves = []
for i, dx in enumerate((-60, -10, 40)):
    wx, wy = CB[0] + dx, CB[1] - 0.53 * CB[2] - 22
    pts = [[R(wx + 9 * math.sin(k / 2.0)), R(wy - k * 9)] for k in range(9)]
    waves.append(dict(type="path", points=pts, color=INK, width=13, at=R(6.2 + 0.08 * i), dur=0.4))
    waves.append(dict(type="path", points=pts, color=WHITE, width=6, at=R(6.2 + 0.08 * i), dur=0.4))
S["p003"] = {"elements": [
    bg(tint=0.55, kb={"zoom": [1.0, 1.0], "focus": [[0.5, 0.5], [0.5, 0.5]]}),
    panel(TOP, credit=False), panel(BOT, credit=False),
    *panel_ground(TOP, 600), *panel_ground(BOT, 1270),
    *car(*CT, glow=[(-0.05, 0.45), (2.0, 0.49), (7.0, 0.53)]),
    *exhaust(*CT, -0.05, 7.9, every=0.8, dx=-40, dy=-120),
    *fuel_gauge(800, 540, 130, -0.05),
    caption("IDLING = 0 MPG", 175, 1.1, size=100),
    *car(*CB, glow=[(-0.05, 0.45), (4.1, 0.7), (4.9, 0.88), (5.6, 1.0)], spin=spin, move=drive),
    *common(waves, move=drive),
    caption("DRIVING WARMS\nIT FASTER", 815, 3.24, size=92),
]}

# p004 The manual - owner's manual pops open ("ABOUT 30 SECONDS"), a round timer ticks 0 -> 30, "you" gets in,
# buckles up, and the car pulls away gently; small grey source footnote (on a tag) above the subtitle band.
#   carmakers@0.68-0.92 say@1.2 wait@2.0 about@2.32 30@2.6 seconds@3.04 then drive off@3.4-4.04 gently@4.34
C4 = (620, G, 560)
PULL = [{"by": [800, 0], "at": 3.45, "dur": 2.2, "ease": "in"}]
BK = (150, 400, 930, 775)


def book(at):
    x0, y0, x1, y1 = BK
    mid = (x0 + x1) / 2
    lp = [[x0 + 14, y0 + 22], [mid - 8, y0 + 10], [mid - 8, y1 - 18], [x0 + 14, y1 - 8]]
    rp = [[mid + 8, y0 + 10], [x1 - 14, y0 + 22], [x1 - 14, y1 - 8], [mid + 8, y1 - 18]]
    out = [dict(type="poly", points=rrect(x0, y0 + 8, x1, y1 + 10, 18), fill="#2C4A6E", color=INK, width=6),
           dict(type="poly", points=lp, fill="#FBF8F0", color=INK, width=5),
           dict(type="poly", points=rp, fill="#FBF8F0", color=INK, width=5),
           dict(type="path", points=[[mid, y0 + 12], [mid, y1 - 16]], color=INK, width=5)]
    for i in range(4):                                                     # grey text lines on the left page
        yy = 640 + i * 28
        out.append(dict(type="path", points=[[x0 + 60, yy], [mid - 60 - (i % 2) * 70, yy]], color="#B5BCC4", width=8))
    return common(out, at=at, dur=0.3)


TIMER = (900, 955, 92)
tick = []
for i in range(12):
    a0, a1 = 90 - i * 30, 90 - (i + 1) * 30
    pts = [[R(TIMER[0] + TIMER[2] * 0.78 * math.cos(math.radians(a))), R(TIMER[1] - TIMER[2] * 0.78 * math.sin(math.radians(a)))]
           for a in [a0 + (a1 - a0) * q / 5 for q in range(6)]]
    tick.append(dict(type="path", points=pts, color=TEAL_D, width=16, at=R(2.0 + 1.4 * i / 12), dur=0.1))
D4 = driver_for(*C4, at=1.95, dur=0.3, mood="happy")
belt_x0 = D4["x"] + D4["h"] * 0.12
S["p004"] = {"elements": [
    bg(tint=0.3, kb={"zoom": [1.05, 1.1], "focus": [[0.5, 0.5], [0.5, 0.48]]}),
    snowfall(),
    *ground(),
    *car(*C4, glow=[(-0.05, 0.6)], glass_alpha=0.5, driver=[D4,
         dict(type="path", points=[[R(belt_x0), R(D4["y"] - D4["h"] * 0.6)], [R(D4["x"] - D4["h"] * 0.12), R(D4["y"] - D4["h"] * 0.36)]],
              color="#2B2D30", width=9, at=2.35, dur=0.45)],
         spin=[{"from": 0, "to": -540, "at": 3.45, "dur": 2.2, "ease": "in"}], move=PULL, offscreen_ok=True),
    *exhaust(*C4, -0.05, 3.4, every=0.8),
    dict(type="cartoon_person", x=190, y=G, h=440, at=-0.05, dur=0.01, mood="happy", pose="walk", **YOU,
         move={"by": [190, 0], "at": 1.2, "dur": 0.75}, until=2.0, fade_out=0.25),
    *book(0.6),
    dict(type="text", text="OWNER'S\nMANUAL", x=345, y=520, size=52, color=INK, font="sans", at=0.75, dur=0.3),
    dict(type="text", text="ABOUT\n30 SECONDS", x=732, y=585, size=50, color=INK, font="sans", at=2.3, dur=0.3),
    dict(type="text", text="Source: fueleconomy.gov (US DOE)", x=540, y=812, size=34, color="#4E5A65", font="sans",
         plate=True, at=1.2, dur=0.3),
    dict(type="poly", points=ell(TIMER[0], TIMER[1], TIMER[2], TIMER[2], n=48), fill="#FFFFFF", color=INK, width=7,
         at=1.9, dur=0.3),
    dict(type="path", points=[[TIMER[0] - 16, TIMER[1] - TIMER[2] - 14], [TIMER[0] + 16, TIMER[1] - TIMER[2] - 14]],
         color=INK, width=10, at=1.9, dur=0.3),
    *tick,
    dict(type="counter", x=TIMER[0], y=TIMER[1] + 4, **{"from": 0}, to=30, suffix="s", size=58, color=INK,
         ease="linear", at=2.0, dur=1.4),
]}

# p005 TWIST - sepia flashback on the same driveway: an old boxy carburettor car (cut-away hood: the fuel mixer)
# with grandpa at the wheel coughs grey puffs, shakes, "STALL!" slams on, he taps the dash; then the sepia slides
# away to full colour: today's car starts first time, glow steady. Captions: "CARBURETTOR = OLD FUEL MIXER" ->
# "TODAY'S ENGINES: NO PROBLEM". No year on screen.
#   twist@0.42 habit@1.32 old@2.16 carburetor@2.36 cars@2.98 fuel mixer@4.18-4.46 could make@4.88
#   stall@6.18 Modern@7.12 engines@7.56 don't@8.04 (end 9.40)
C5 = (540, G, 640)
WIPE = 6.85
wipe = {"by": [1100, 0], "at": WIPE, "dur": 0.45, "ease": "in"}
shake = [{"by": [9, 0], "at": 4.9, "dur": 0.08}, {"by": [-18, 0], "at": 5.0, "dur": 0.1},
         {"by": [18, 0], "at": 5.4, "dur": 0.1}, {"by": [-18, 0], "at": 5.75, "dur": 0.1},
         {"by": [9, 0], "at": 6.1, "dur": 0.08}]
P5o = car_geom(*C5, OLD)
carb_x, carb_y = P5o(0.305, 0.2)


def carburettor(at):
    """Cut-away carburettor in the old car's open hood: air funnel on a mixer drum, fuel line + drip."""
    x, y = carb_x, carb_y
    s = C5[2] / 640
    out = [dict(type="poly", points=[[R(x - 44 * s), R(y - 58 * s)], [R(x + 44 * s), R(y - 58 * s)],
                                     [R(x + 24 * s), R(y - 30 * s)], [R(x - 24 * s), R(y - 30 * s)]],
                fill="#B0B7BE", color=INK, width=4),
           dict(type="poly", points=rrect(x - 30 * s, y - 30 * s, x + 30 * s, y + 18 * s, 6 * s), fill="#9AA3AB",
                color=INK, width=4),
           dict(type="path", points=[[R(x - 30 * s), R(y)], [R(x - 70 * s), R(y)], [R(x - 70 * s), R(y + 22 * s)]],
                color=INK, width=5),
           dict(type="poly", points=ell(x - 70 * s, y + 30 * s, 5 * s, 7 * s, n=12), fill="#D8C27A", width=0)]
    return common(out, at=at, dur=0.01)


grandpa = driver_for(*C5[:2], C5[2], look=GRANDPA, u=-0.03, mood="neutral", until=6.18)
grandpa_angry = dict(grandpa, mood="angry", at=6.18, arms={"ru": 115, "rl": 150}, scrub=28, hold_hand="right")
grandpa_angry.pop("until")
sepia_layer = [
    dict(type="image", path=SNOW_UK, fit="cover", xy=[0, 0, 1080, 1920], tint={"color": SEPIA, "amount": 0.6},
         credit=CREDIT, credit_pos="tr", at=-0.05, dur=0.01,
         kenburns={"zoom": [1.12, 1.12], "focus": [[0.55, 0.45], [0.55, 0.45]]}),
    *ground(road="#6B5640", bank="#E9DCC6"),
]
old_car = car_parts(*C5, spec=OLD, body="#C9A15B", glass_alpha=0.55, driver=[grandpa, grandpa_angry])
old_car += carburettor(-0.05)
coughs = []
for t in (4.9, 5.35, 5.75, 6.1):
    coughs += puff(C5[0] - 0.55 * C5[2] - 10, G - 0.11 * C5[2], t, s=1.25, dx=-70, dy=-160, color="#9AA1A8",
                   edge="#5D646B", life=1.6)
stall = [dict(type="poly", points=[[R(470 + c * 300 * math.cos(math.radians(8)) + d * 95 * math.sin(math.radians(8))),
                                    R(800 - c * 300 * math.sin(math.radians(8)) + d * 95 * math.cos(math.radians(8)))]
                                   for c, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              fill="#FFFFFF", fill_opacity=0.0, color=WHITE, width=14, at=6.18, dur=0.12),
         caption("STALL!", 800, 6.18, size=160, rotate=8, dur=0.12, x=470)]
arrow5 = dict(type="arrow", **{"from": [900, 470]}, to=[R(carb_x + 30), R(carb_y - 80)], color=WHITE, width=8,
              at=4.2, dur=0.4, until=WIPE + 0.05, fade_out=0.25)
coughs = [dict(e, until=min(e["until"], WIPE + 0.1), fade_out=min(e["fade_out"], max(0.2, min(e["until"], WIPE + 0.1) - e["at"] - 0.3)))
          for e in coughs]
sepia_els = [dict(e, until=WIPE + 0.5, offscreen_ok=True, move=e.get("move", wipe))
             for e in sepia_layer + common(old_car, move=shake + [wipe]) + stall] + coughs + [arrow5]
S["p005"] = {"elements": [
    # full-colour "today" layer underneath (revealed when the sepia slides away)
    bg(tint=0.3, kb={"zoom": [1.12, 1.12], "focus": [[0.55, 0.45], [0.55, 0.45]]}),
    *ground(),
    *car(*C5, glow=[(-0.05, 0.12), (7.3, 0.55), (7.9, 0.65)]),
    *exhaust(*C5, 7.35, 9.4, every=0.7),
    *sepia_els,
    caption("CARBURETTOR", 300, 2.3, size=104, until=WIPE + 0.05, fade_out=0.25),
    caption("= OLD FUEL MIXER", 410, 4.15, size=92, until=WIPE + 0.05, fade_out=0.25),
    caption("TODAY'S ENGINES:\nNO PROBLEM", 360, 7.1, size=92),
]}

# p006 Payoff - "you" scrapes the frosty windows (frost fades away), gets in, the car drives off; then on the
# snowy satellite map a small car follows a dashed white line, its glow going FULL orange; "IT WARMS UP ON THE
# ROAD" (ROAD orange) + small honest note "Electric car or extreme cold? Check your manual." (not spoken)
#   clear@0.2 icy windows@0.68-1.02 then go@1.54-1.9 engine@3.12 warms up@3.44 road@4.3 driveway@5.14 (end 6.61)
C6 = (500, G, 620)
P6 = car_geom(*C6)
YH, YX = 520, 330
sh = (YX + YH * 0.13, G - YH * 0.58 + YH * 0.03)
tx, ty = P6(0.03, 0.4)
ARMS6 = ik(*sh, tx + 10, ty, YH * 0.16, YH * 0.14, side="r")
D6 = driver_for(*C6, at=1.8, dur=0.3)
GO = {"by": [900, 0], "at": 1.95, "dur": 0.95, "ease": "inout"}
ROUTE = [(150, 1250), (400, 1190), (620, 1075), (860, 975), (1260, 880)]
SL = 210
seg_t = [2.8, 3.8, 4.8, 5.7, 6.6]
small_moves = [{"by": [ROUTE[i + 1][0] - ROUTE[i][0], ROUTE[i + 1][1] - ROUTE[i][1]], "at": seg_t[i],
                "dur": R(seg_t[i + 1] - seg_t[i]), "ease": "linear"} for i in range(len(ROUTE) - 1)]
PS = car_geom(ROUTE[0][0], ROUTE[0][1], SL)
gx, gy = PS(*MODERN["glow"])
route_pts = []
for (x0, y0), (x1, y1) in zip(ROUTE, ROUTE[1:]):
    for q in range(8):
        route_pts.append([R(x0 + (x1 - x0) * q / 8), R(y0 + (y1 - y0) * q / 8 + 10)])
route_pts.append([ROUTE[-1][0], ROUTE[-1][1] + 10])
S["p006"] = {"elements": [
    bg(tint=0.3, kb={"zoom": [1.12, 1.0], "focus": [[0.55, 0.5], [0.55, 0.5]], "ease": "inout"}),
    snowfall(until=2.9, fade_out=0.5),
    *ground(until=2.9, fade_out=0.5),
    *car(*C6, glow=[(-0.05, 0.55)], glass_alpha=0.6, driver=[D6], frost=dict(n=14, seed=7, haze=0.85, scale=0.8, until=1.55,
                                                                     fade_out=1.2),
         spin=[{"from": 0, "to": -540, "at": 1.95, "dur": 0.95, "ease": "inout"}], move=[GO], until=3.2,
         offscreen_ok=True),
    dict(type="cartoon_person", x=YX, y=G, h=YH, at=-0.05, dur=0.01, mood="cold", hold="scraper", hold_hand="right",
         scrub=26, arms=ARMS6, **YOU, until=1.85, fade_out=0.25),
    # map phase: dashed route + the small car with its glow going full orange
    dict(type="path", points=route_pts, color=WHITE, width=9, dash=[26, 18], march=40, at=2.6, dur=1.0),
    *car(ROUTE[0][0], ROUTE[0][1], SL, at=2.7, glow=[(2.7, 0.55), (4.3, 1.0)], move=small_moves, offscreen_ok=True,
         spin=[{"from": 0, "to": -1800, "at": 2.8, "dur": 3.8, "ease": "linear"}]),
    dict(type="heat", x=gx, y=gy, r=17, opacity=1.0, halo=True, pulse=True, at=4.3, dur=0.4, move=small_moves,
         offscreen_ok=True),
    caption("IT WARMS UP", 250, 3.4, size=118),
    *two_tone([("ON THE", WHITE, 4.0), ("ROAD", ORANGE, 4.28)], 380, size=118),
    caption("Electric car or extreme cold?\nCheck your manual.", 530, 4.4, size=50),
]}

# p007 End card (channel/library/scene-templates/end-cta.json) on the snowy map, retimed to this voice; the cartoon
# car parked under the buttons + "you" waving; credit top-right.  like@1.16 comment@1.76 subscribe@2.38
tpl = json.loads((ROOT / LIB / "scene-templates/end-cta.json").read_text())["end_cta"]["elements"]
W7 = {"like": 1.16, "comment": 1.76, "subscribe": 2.38}
end = []
for e in tpl:
    e = dict(e)
    if e["type"] == "image":
        e.update(path=SNOW_UK, at=-0.05, tint={"color": NAVY, "amount": 0.5}, credit=CREDIT, credit_pos="tr")
    elif e["type"] == "cartoon_person":
        continue
    elif e["type"] == "button":
        e["at"] = round(W7[e["text"].lower()] - 0.06, 2)
        e["y"] = e["y"] - 120
        if "press_at" in e:
            e["press_at"] = round(W7["subscribe"] + 0.6, 2)
    elif e["type"] == "icon":
        e.update(at=round(W7["subscribe"] + 0.6, 2), y=e["y"] - 120)
    end.append(e)
end += ground(top=1330, bot=1480)
end += car(450, G, 520, glow=[(-0.05, 0.75)])
end.append(dict(type="cartoon_person", x=880, y=G, h=340, at=-0.05, dur=0.3, pose="wave", mood="happy", **YOU))
S["p007"] = {"elements": end}


# ---------- library drawings + template
def render_png(els, out):
    ss = 2
    cv = sm.Canvas(ss=ss)
    cv.img = Image.new("RGBA", (sm.W * ss, sm.H * ss), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    for el in els:
        sm.draw_element(cv, el, 1.0, 0.0)
    bb = cv.img.getbbox()
    im = cv.img.crop(bb)
    im.resize((im.width // ss, im.height // ss), Image.LANCZOS).save(out)
    return bb


def make_pngs():
    """car-cartoon.png (no glow), car-cartoon-engine.png (same canvas: hood panel + glow + engine only, so it can
    be laid exactly over car-cartoon.png and faded), car-old-boxy.png (with grandpa-free cabin + carburettor)."""
    x, g, L = 540, 900, 800
    full = car_parts(x, g, L)
    full = [e for e in full if not (e["type"] == "poly" and e.get("fill") == "#1B2430")]   # no ground shadow
    bb = render_png(full, DRAW / "car-cartoon.png")                       # crop box, reused for the overlay
    P = car_geom(x, g, L)
    hu0, hv0, hu1, hv1 = MODERN["hood"]
    over = [dict(type="poly", points=rrect(P(hu0, 0)[0], g - hv1 * L, P(hu1, 0)[0], g - hv0 * L, L * 0.02),
                 fill="#EEF3F6", fill_opacity=0.95, color=INK, width=max(3.0, L * 0.008))]
    over += glow_layers(P, L, MODERN, [(0, 0.85)])
    over += engine_block(P, L, MODERN, max(3.0, L * 0.008))
    ss = 2
    cv = sm.Canvas(ss=ss)
    cv.img = Image.new("RGBA", (sm.W * ss, sm.H * ss), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    for el in over:
        sm.draw_element(cv, el, 1.0, 0.0)
    im = cv.img.crop(bb)                                                    # same crop box as car-cartoon.png
    im.resize((im.width // ss, im.height // ss), Image.LANCZOS).save(DRAW / "car-cartoon-engine.png")
    old = car_parts(x, g, L, spec=OLD, body="#C9A15B")
    old = [e for e in old if not (e["type"] == "poly" and e.get("fill") == "#1B2430")]
    s = L / C5[2]
    P_ = car_geom(x, g, L, OLD)
    cx_, cy_ = P_(0.305, 0.2)
    for e in carburettor(0):
        e = json.loads(json.dumps(e))
        for k in ("points",):
            if k in e:
                e[k] = [[R(cx_ + (a - carb_x) * s), R(cy_ + (b - carb_y) * s)] for a, b in e[k]]
        old.append(e)
    render_png(old, DRAW / "car-old-boxy.png")


def template():
    return {"split_compare": {
        "_note": ("Ep 13 'split compare' frame (vertical 1080x1920): two framed panels of the same NASA backdrop "
                  "(top y 60-660, bottom y 700-1340, both above the subtitle band), each with its own flat road strip. "
                  "TOP = the 'myth' side (car parked, idling, grey exhaust, a fuel gauge needle dropping, caption "
                  "'IDLING = 0 MPG'); BOTTOM = the 'truth' side (the same car driving left -> right with spinning "
                  "wheels, its orange glow filling faster, white heat waves at the cabin, caption 'DRIVING WARMS IT "
                  "FASTER'). Times are seconds after the line's speech starts. Swap the drawings in each panel for "
                  "any 'A vs B' myth. Cars are poly groups from car_parts() in "
                  f"{REL}/make_scenes.py (PNGs: drawings/car-cartoon.png + car-cartoon-engine.png). "
                  "Preview: split-compare-preview.png."),
        "elements": S["p003"]["elements"]}}


def previews():
    os.environ["YT_VIDEO_SIZE"] = "1080x1920"
    import render_scenes as rs
    seg = {"id": "p003", "start": 0, "speech_start": 0, "speech": 7.3, "duration": 8.0, "end": 8.0}
    im = rs.scene_frame(S["p003"], 6.9, seg, 18, 2)
    im.resize((540, 960), Image.LANCZOS).save(ROOT / LIB / "scene-templates/split-compare-preview.png")


if __name__ == "__main__":
    (EP / "scenes.json").write_text(json.dumps(S, indent=1))
    (ROOT / LIB / "scene-templates/split-compare.json").write_text(json.dumps(template(), indent=1))
    make_pngs()
    if "--previews" in sys.argv:
        previews()
    print("wrote", EP / "scenes.json", "+ split-compare.json, car-cartoon(.png, -engine.png), car-old-boxy.png")
