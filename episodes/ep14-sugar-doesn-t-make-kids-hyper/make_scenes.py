"""Ep 14 scene generator: writes scenes.json + reusable library items:
  channel/library/drawings/cupcake.png (+ cupcake-base.png / cupcake-frosting.png: the frosting on its own layer,
  same canvas, so it can be laid over the base and tinted), kids-party.png (3 cartoon kids in party hats),
  mom-and-son.png (+ mom.png / son.png, separable), and the template scene-templates/blind-test.json (+ preview).

Run from the repo root:  python3 episodes/ep14-*/make_scenes.py [--previews]
Kept in the episode root (not work/) so it is committed and survives cleanup. Every background is the library NASA
image channel/library/photos/black_marble_americas_night.jpg (public domain, "Image: NASA"), cropped portrait on
the lit-up USA (focus ~0.47, 0.35; zoom <= 1.3 = upscale <= 1.3x).

Times (`at`) are seconds after each paragraph's speech starts, from faster-whisper word timings of the FINAL voice
(words.json in this folder; approved preview 45.0 s, lead-in 0.5 s, pauses 0.7 s / final 1.5 s). The ONE orange
thing we follow = the cupcake's frosting (and the matching orange sugar swirl on the SUGAR cup in p002); party hats
and clothes are teal / purple / yellow; the end card SUBSCRIBE button is the channel's standard orange button.
Layout: vertical 1080x1920; table top y 1180, every caption / face / cup / clipboard above ~y 1380 (bottom 350 px =
Shorts UI + subtitle band). No map pins. Every scene keeps moving (Ken Burns + bouncing / bobbing characters).

Drawings are `poly` / `path` groups (no renderer change): cupcake(), cup(), kid(), mom(), thought_cloud().
Move a whole drawing with the same `move` "by" steps on every part (common(..., move=...)).
"""
from __future__ import annotations

import json
import math
import os
import random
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
NIGHT = str(LIB / "photos/black_marble_americas_night.jpg")
DRAW = ROOT / LIB / "drawings"
CREDIT = "Image: NASA"

INK, WHITE, ORANGE, NAVY = "ink", "#FFFFFF", "accent", "#0B1426"
TEAL, PURPLE, YELLOW = "#1FB5A8", "#8E5BD8", "#F4C542"
GREY, GREY_D = "#AEB6BF", "#6F7A85"
WRAP, WRAP_D = "#7FD1D9", "#4FA9B3"
CLOTH, CLOTH_TOP = "#6A4BB5", "#E9E2F5"
HAIR = "#4A2E22"
SKINS = ("#F2C9A0", "#C68B59", "#8D5A3B")
TABLE = 1180                                   # table top line (cupcake / cups stand on it)
BLUE_TINT = {"color": "#2B4FB0", "amount": 0.3}

W = {  # faster-whisper word starts (s after speech start), FINAL voice
    "p001": dict(sugar=0.0, hyper=0.9, holiday=2.26, party=2.6, right=3.54, wrong=4.32, studies=4.94, no=5.54,
                 effect=6.04, end=6.68),
    "p002": dict(tested=0.44, kids=1.66, sugar=2.2, free=3.06, fake=3.62, nobody=4.16, which=4.98, end=5.59),
    "p003": dict(review=0.38, n16=0.88, papers=1.2, found=1.78, no=2.44, change=3.02, behaved=4.18, end=4.99),
    "p004": dict(twist=0.42, test=1.44, mothers=1.96, told=2.46, sons=2.82, had_sugar=3.14, boys=4.46, none=5.1,
                 end=5.63),
    "p005": dict(mothers=0.4, rated=0.78, more_hyper=2.14, anyway=2.66, saw=3.94, expected=4.6, end=5.44),
    "p006": dict(wild=0.3, kids=0.6, party=1.24, mostly=2.5, party2=3.02, cupcake=3.8, sugar=4.68, teeth=6.0,
                 end=6.83),
    "p007": dict(like=1.16, comment=1.76, subscribe=2.38, end=3.69),
}
DUR = {"p001": 7.38, "p002": 6.29, "p003": 5.69, "p004": 6.33, "p005": 6.14, "p006": 7.53, "p007": 5.19}


def R(v):
    return round(v, 1)


def ell(cx, cy, rx, ry, rot=0.0, n=40):
    return [[R(a), R(b)] for a, b in sm.ellipse_pts(cx, cy, rx, ry, n, rot=rot)[:-1]]


def rrect(x0, y0, x1, y1, r, n=6):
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


def rot_pts(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [[R(cx + (x - cx) * c + (y - cy) * s), R(cy - (x - cx) * s + (y - cy) * c)] for x, y in pts]


def common(els, **kw):
    """Same timing / move on every part of a drawing (moves must be 'by' steps). A part's own earlier exit wins."""
    kw = {k: v for k, v in kw.items() if v is not None}
    out = []
    for e in els:
        e = dict(e)
        for k, v in kw.items():
            if k in ("until", "fade_out") and k in e:
                if k == "until":
                    e[k] = min(e[k], v)
                continue
            if k == "at" and "at" in e and e.get("_own_at"):
                continue
            e[k] = v
        e.pop("_own_at", None)
        out.append(e)
    return out


def bg(at=-0.05, kb=None, tint=None, **kw):
    d = dict(type="image", path=NIGHT, fit="cover", tint=tint or BLUE_TINT, credit=CREDIT, credit_pos="tr", at=at,
             dur=0.01)
    d["kenburns"] = kb or {"zoom": [1.12, 1.2], "focus": [[0.47, 0.36], [0.47, 0.33]]}
    d.update(kw)
    return d


def caption(text, y, at, size=110, color=WHITE, **kw):
    return dict(type="text", text=text, x=kw.pop("x", 540), y=y, size=size, color=color, font="sans", stroke=INK,
                stroke_width=kw.pop("stroke_width", max(5, round(size * 0.08))), at=at, dur=kw.pop("dur", 0.35), **kw)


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


def stamp_frame(cx, cy, w, h, deg, at, **kw):
    """White rubber-stamp border (rotated rectangle outline) for a stamp caption."""
    pts = rot_pts(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 22), cx, cy, deg)
    return [dict(type="path", points=pts + [pts[0]], color=INK, width=22, at=at, dur=0.01, **kw),
            dict(type="path", points=pts + [pts[0]], color=WHITE, width=12, at=at, dur=0.01, **kw)]


def ik(sx, sy, tx, ty, l1, l2, side="r"):
    """Arm angles (0 = down, 90 = right) putting the hand at (tx, ty)."""
    d = min(math.hypot(tx - sx, ty - sy), l1 + l2 - 1)
    base = math.degrees(math.atan2(tx - sx, ty - sy))
    a1 = math.degrees(math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    up = base - a1 if side == "r" else base + a1
    ex, ey = sm._pt((sx, sy), up, l1)
    return {side + "u": R(up), side + "l": R(math.degrees(math.atan2(tx - ex, ty - ey)))}


def arm_to(x, y, h, tx, ty, side):
    sx = x + (1 if side == "r" else -1) * h * 0.13
    sy = y - h * 0.58 + h * 0.03
    return ik(sx, sy, tx, ty, h * 0.16, h * 0.14, side)


def bounce(t0, t1, amp, period, ease_up="out"):
    """Up-down hop moves (net zero) from t0 to t1."""
    mv, t = [], t0
    while t + period <= t1 + 1e-6:
        mv.append({"by": [0, -amp], "at": R(t * 100) / 100, "dur": R(period / 2 * 100) / 100, "ease": ease_up})
        mv.append({"by": [0, amp], "at": R((t + period / 2) * 100) / 100, "dur": R(period / 2 * 100) / 100,
                   "ease": "in"})
        t += period
    return mv


def wobble(t0, t1, amp, period, start=None, center=0.0):
    """Rotate keyframes rocking center +- amp degrees."""
    st, t, a = [], t0, center if start is None else start
    sgn = 1
    while t < t1:
        b = center + sgn * amp
        st.append({"from": a, "to": b, "at": R(t * 100) / 100, "dur": R(period / 2 * 100) / 100, "ease": "inout"})
        a, sgn, t = b, -sgn, t + period / 2
    return st


# ---------- drawings ----------------------------------------------------------------------------------------------
def cupcake_parts(cx, base, s=1.0, frosting=ORANGE, sprinkles=True):
    """Cartoon cupcake standing on (cx, base); about 220*s wide, 285*s tall. Returns (base_parts, frosting_parts)."""
    ow = max(3.0, 5 * s)
    wb, wt, wh = 72 * s, 98 * s, 112 * s                    # wrapper half-widths (bottom/top), height
    top = base - wh
    wrap = [dict(type="poly", points=[[R(cx - wb), R(base)], [R(cx + wb), R(base)], [R(cx + wt), R(top)],
                                      [R(cx - wt), R(top)]], fill=WRAP, color=INK, width=ow)]
    for i in range(1, 6):                                    # pleats
        f = i / 6
        wrap.append(dict(type="path", points=[[R(cx - wb + 2 * wb * f), R(base - 4 * s)],
                                              [R(cx - wt + 2 * wt * f), R(top + 6 * s)]], color=WRAP_D,
                         width=max(2.5, 4 * s)))
    fr = []
    tiers = [(0, 112, 44), (-42, 88, 38), (-78, 60, 32), (-106, 30, 24)]   # (dy above wrapper top, rx, ry)
    for dy, rx, ry in tiers:
        fr.append(dict(type="poly", points=ell(cx, top + dy * s - 6 * s, rx * s, ry * s, n=36), fill=frosting,
                       color=INK, width=ow))
    tip = [[R(cx - 10 * s), R(top - 120 * s)], [R(cx + 4 * s), R(top - 152 * s)], [R(cx + 14 * s), R(top - 118 * s)]]
    fr.append(dict(type="poly", points=tip, fill=frosting, color=INK, width=ow))
    fr.append(dict(type="poly", points=ell(cx, top - 112 * s, 20 * s, 12 * s, n=20), fill=frosting, width=0))
    for dy, rx in ((-10, 80), (-50, 58), (-84, 36)):        # soft highlights on each swirl tier
        fr.append(dict(type="path", points=[[R(cx - rx * s * 0.7 + i * rx * s * 0.12), R(top + dy * s - 18 * s - 6 * s * math.sin(i / 2))]
                                            for i in range(6)], color="#FFFFFF", width=max(2.5, 5 * s)))
    if sprinkles:
        rnd = random.Random(14)
        cols = (WHITE, TEAL, YELLOW, PURPLE)
        for i, (px, py) in enumerate(((-60, -8), (-20, -30), (30, -12), (66, -4), (-38, -58), (18, -66), (46, -48),
                                      (-8, -92), (14, -100))):
            a = rnd.uniform(-60, 60)
            x0, y0 = cx + px * s, top + py * s
            pts = rot_pts(rrect(x0 - 9 * s, y0 - 3 * s, x0 + 9 * s, y0 + 3 * s, 3 * s, n=2), x0, y0, a)
            fr.append(dict(type="poly", points=pts, fill=cols[i % 4], color=INK, width=max(1.5, 2 * s)))
    return wrap, fr


def cupcake(cx, base, s=1.0, at=-0.05, dur=0.01, frosting=ORANGE, **kw):
    a, b = cupcake_parts(cx, base, s, frosting)
    return common(a + b, at=at, dur=dur, **kw)


def candy_cane(x, base, h, flip=False, at=-0.05, **kw):
    sx = -1 if flip else 1
    pts = [[R(x), R(base)], [R(x), R(base - h * 0.72)]]
    for i in range(1, 9):
        a = math.radians(180 * i / 8)
        pts.append([R(x + sx * (h * 0.13 - h * 0.13 * math.cos(a))), R(base - h * 0.72 - h * 0.13 * math.sin(a))])
    pts.append([R(x + sx * h * 0.26), R(base - h * 0.62)])
    return common([dict(type="path", points=pts, color=INK, width=R(h * 0.09 + 8)),
                   dict(type="path", points=pts, color=WHITE, width=R(h * 0.09)),
                   dict(type="path", points=pts, color="#D62F3A", width=R(h * 0.09), dash=[R(h * 0.06), R(h * 0.06)])],
                  at=at, dur=0.01, **kw)


def cup(cx, base, s=1.0, swirl=ORANGE, body="#F5F7FA", ws=1.0, at=-0.05, dur=0.01, **kw):
    """Paper party cup with a swirl logo; ws = horizontal squash (0-1) for a flip-around."""
    ow = max(3.0, 5 * s)
    h, bt, bb = 230 * s, 92 * s * ws, 70 * s * ws
    top = base - h
    els = [dict(type="poly", points=[[R(cx - bb), R(base)], [R(cx + bb), R(base)], [R(cx + bt), R(top)],
                                     [R(cx - bt), R(top)]], fill=body, color=INK, width=ow),
           dict(type="poly", points=ell(cx, top, bt, 14 * s, n=30), fill="#DCE2E8", color=INK, width=ow)]
    if swirl and ws > 0.25:
        pts = []
        for i in range(34):
            a = i * 0.42
            r = (6 + i * 1.45) * s
            pts.append([R(cx + r * math.cos(a) * ws), R(base - h * 0.5 + r * math.sin(a))])
        els.append(dict(type="path", points=pts, color=swirl, width=R(9 * s)))
    return common(els, at=at, dur=dur, **kw)


def head_geom(x, y, h):
    r = h * 0.19
    return x, y - h * 0.58 - r * 0.92, r


def party_hat(x, y, h, color, at=-0.05, **kw):
    hx, hy, r = head_geom(x, y, h)
    by, hw, ay = hy - r * 0.6, r * 0.66, hy - r * 0.6 - r * 1.45
    els = [dict(type="poly", points=[[R(hx - hw), R(by)], [R(hx + hw), R(by)], [R(hx), R(ay)]], fill=color, color=INK,
                width=max(3, h * 0.012))]
    for fx, fy in ((-0.25, 0.25), (0.2, 0.45), (-0.05, 0.7)):
        px, py = hx + fx * hw, by - (by - ay) * fy
        els.append(dict(type="poly", points=ell(px, py, r * 0.09, r * 0.09, n=12), fill=WHITE, width=0))
    els.append(dict(type="poly", points=ell(hx, ay, r * 0.17, r * 0.17, n=16), fill=WHITE, color=INK,
                    width=max(2.5, h * 0.01)))
    return common(els, at=at, dur=0.01, **kw)


def motion_lines(x, y, h, at, until=None, color=WHITE, **kw):
    """')(' speed marks beside a bouncing kid, rocking so they never sit still."""
    els = []
    for side in (-1, 1):
        for i, yy in enumerate((0.88, 0.7, 0.52)):
            cy = y - h * yy
            px = x + side * h * (0.36 + 0.03 * (i % 2))
            pts = [[R(px), R(cy - h * 0.06)], [R(px + side * h * 0.05), R(cy)], [R(px), R(cy + h * 0.06)]]
            for col, wd in ((INK, R(h * 0.03 + 6)), (color, R(h * 0.03))):
                d = dict(type="path", points=pts, color=col, width=wd, at=at, dur=0.2,
                         rotate=wobble(at, (until or 12), 14, 0.36), pivot=[R(px), R(cy)])
                if until is not None:
                    d.update(until=until, fade_out=0.25)
                els.append(d)
    return common(els, **kw)


KIDS = [dict(shirt=TEAL, pants="#34405E", skin=SKINS[0], hat_color=PURPLE),
        dict(shirt=PURPLE, pants="#34405E", skin=SKINS[1], hat_color=YELLOW),
        dict(shirt=YELLOW, pants="#34405E", skin=SKINS[2], hat_color=TEAL)]


def kid(x, y, h, look, at=-0.05, dur=0.01, pose="cheer", mood="happy", move=None, flip=False, hat=True, until=None,
        fade_out=None, **kw):
    look = dict(look)
    hc = look.pop("hat_color") if hat else None
    p = dict(type="cartoon_person", x=x, y=y, h=h, pose=pose, mood=mood, at=at, dur=dur, flip=flip, **look)
    p.update(kw)
    els = [p] + (party_hat(x, y, h, hc, at=at) if hat else [])
    return common(els, move=move, until=until, fade_out=fade_out)


SON = dict(shirt=TEAL, pants="#34405E", skin=SKINS[0], hat="cap", hat_color=YELLOW)
MOM = dict(shirt=PURPLE, pants="#2E3A59", skin=SKINS[0])


def mom(x, y, h, at=-0.05, dur=0.01, mood="neutral", move=None, **kw):
    """Cartoon mother: cartoon_person + dark shoulder-length hair (back layer before, fringe cap after)."""
    hx, hy, r = head_geom(x, y, h)
    back = dict(type="poly", points=rrect(hx - r * 1.12, hy - r * 1.05, hx + r * 1.12, hy + r * 1.25,
                                          (r * 1.1, r * 1.1, r * 0.3, r * 0.3)), fill=HAIR, color=INK,
                width=max(2.5, h * 0.012))
    p = dict(type="cartoon_person", x=x, y=y, h=h, mood=mood, at=at, dur=dur, **MOM)
    p.update(kw)
    fringe = dict(type="poly", points=[[R(a), R(b)] for a, b in sm.ellipse_pts(hx, hy - r * 0.3, r * 1.04, r * 0.78,
                                                                                 30, 180, 360)],
                  fill=HAIR, color=INK, width=max(2.5, h * 0.012))
    return common([back, p, fringe], at=at, dur=dur, move=move)


def thought_cloud(cx, cy, rx, ry, tail, at, grow=1.0, steps=6, until=None):
    """White thought cloud (lobed) with trailing dots to tail=(x, y); grows over `grow` s (stepped sizes)."""
    lobes = [(0, 0, 0.62, 0.62)] + [(math.cos(a) * 0.55, math.sin(a) * 0.5, 0.36, 0.42)
                                    for a in [math.radians(d) for d in range(0, 360, 45)]]
    out = []
    for k in range(steps):
        f = 0.35 + 0.65 * (k + 1) / steps
        t0 = at + grow * k / steps
        t1 = at + grow * (k + 1) / steps if k < steps - 1 else until
        layer = []
        for ox, oy, lx, ly in lobes:
            layer.append(dict(type="poly", points=ell(cx + ox * rx * f, cy + oy * ry * f, lx * rx * f + 6, ly * ry * f + 6,
                                                      n=30), fill=INK, width=0))
        for ox, oy, lx, ly in lobes:
            layer.append(dict(type="poly", points=ell(cx + ox * rx * f, cy + oy * ry * f, lx * rx * f, ly * ry * f,
                                                      n=30), fill=WHITE, width=0))
        for e in layer:
            e.update(at=R(t0 * 100) / 100, dur=0.01 if k else 0.15)
            if t1 is not None:
                e["until"] = R(t1 * 100) / 100
        out += layer
    # trailing dots (cloud -> head)
    tx, ty = tail
    for i, f in enumerate((0.25, 0.5, 0.75)):
        dx, dy = cx + (tx - cx) * (0.55 + f * 0.45), cy + (ty - cy) * (0.55 + f * 0.45)
        rr = ry * (0.16 - 0.04 * i)
        d = dict(type="poly", points=ell(dx, dy, rr, rr, n=20), fill=WHITE, color=INK, width=6, at=R(at + 0.05 * i),
                 dur=0.15)
        if until is not None:
            d["until"] = until
        out.append(d)
    return out


def table(at=-0.05, x0=-10, x1=1090, top=TABLE, bot=1372):
    """Party table: lilac top + purple cloth with a scalloped hem (scenery, not layout-checked)."""
    hem = []
    n = 12
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / n
        hem.append([R(xx), bot])
        if i < n:
            for q in range(1, 6):
                a = math.radians(180 * q / 6)
                hem.append([R(xx + (x1 - x0) / n * q / 6), R(bot + 18 * math.sin(a))])
    els = [dict(type="poly", points=[[x0, top + 16]] + [[x1, top + 16]] + hem[::-1], fill=CLOTH, color=INK, width=6),
           dict(type="poly", points=rrect(x0, top - 22, x1, top + 22, 18), fill=CLOTH_TOP, color=INK, width=6)]
    for i in range(1, 6):
        xx = x0 + (x1 - x0) * i / 6
        els.append(dict(type="path", points=[[R(xx), top + 30], [R(xx), bot - 6]], color="#5A3E9E", width=5))
    return common(els, at=at, dur=0.01)


def dark_band(y0=640, y1=1400, at=-0.05, alpha=0.5, soft=160, steps=8):
    """Navy haze band behind the drawing, with soft (stepped-alpha) top and bottom edges."""
    a = 1 - (1 - alpha) ** (1 / (steps + 1))              # per-layer alpha so the core reaches `alpha`
    out = []
    for k in range(steps + 1):
        f = k / steps
        top, bot = y0 - soft * (1 - f), y1 + soft * (1 - f) * 0.6
        out.append(dict(type="poly", points=[[0, R(top)], [1080, R(top)], [1080, R(bot)], [0, R(bot)]], fill=NAVY,
                        fill_opacity=round(a, 3), width=0, at=at, dur=0.01))
    return out


def balloon(x, y, color, at, rise=500, t_rise=1.2, string=140, sway=True, until=None):
    els = [dict(type="path", points=[[R(x + 6 * math.sin(i / 2.0)), R(y + 62 + i * string / 10)] for i in range(11)],
                color="#DDE3EA", width=4),
           dict(type="poly", points=ell(x, y, 52, 64, n=36), fill=color, color=INK, width=5),
           dict(type="poly", points=[[x - 9, y + 70], [x + 9, y + 70], [x, y + 58]], fill=color, color=INK, width=4),
           dict(type="path", points=[[R(x - 24), R(y - 26)], [R(x - 30), R(y - 4)]], color=WHITE, width=7)]
    mv = [{"by": [0, -rise], "at": at, "dur": t_rise, "ease": "out"}]
    els = common(els, at=at, dur=0.2, move=mv, until=until)
    if sway:
        for e in els:
            e["rotate"] = wobble(at, 9, 5, 1.6)
            e["pivot"] = [x, y + 62 + string]
    return els


def present(x, base, w, h, color, ribbon, at, **kw):
    els = [dict(type="poly", points=rrect(x - w / 2, base - h, x + w / 2, base, 6), fill=color, color=INK, width=5),
           dict(type="poly", points=rrect(x - w / 2 - 6, base - h - 4, x + w / 2 + 6, base - h + 22, 6), fill=color,
                color=INK, width=5),
           dict(type="poly", points=[[R(x - 9), R(base - h)], [R(x + 9), R(base - h)], [R(x + 9), base],
                                     [R(x - 9), base]], fill=ribbon, width=0),
           dict(type="poly", points=ell(x - 20, base - h - 14, 20, 12, n=20), fill=ribbon, color=INK, width=4),
           dict(type="poly", points=ell(x + 20, base - h - 14, 20, 12, n=20), fill=ribbon, color=INK, width=4)]
    return common(els, at=at, dur=0.2, **kw)


def note(x, y, at, life=1.6, dx=40, dy=-220, s=1.0):
    """Floating music note (eighth note) that drifts up and fades."""
    els = [dict(type="poly", points=ell(x, y, 17 * s, 13 * s, rot=-20, n=20), fill=WHITE, color=INK, width=4),
           dict(type="path", points=[[R(x + 15 * s), R(y - 2 * s)], [R(x + 15 * s), R(y - 64 * s)],
                                     [R(x + 36 * s), R(y - 44 * s)]], color=INK, width=12),
           dict(type="path", points=[[R(x + 15 * s), R(y - 2 * s)], [R(x + 15 * s), R(y - 64 * s)],
                                     [R(x + 36 * s), R(y - 44 * s)]], color=WHITE, width=6)]
    return common(els, at=R(at * 100) / 100, dur=0.25, until=R((at + life) * 100) / 100, fade_out=life * 0.5,
                  move={"by": [dx, dy], "at": R(at * 100) / 100, "dur": life, "ease": "out"}, offscreen_ok=True)


def tooth(x, base, s, at):
    w, h = 120 * s, 140 * s
    pts = [[R(x - w / 2), R(base - h * 0.55)]]
    pts += [[R(a), R(b)] for a, b in sm.ellipse_pts(x - w * 0.25, base - h * 0.75, w * 0.25, h * 0.25, 14, 180, 300)]
    pts += [[R(a), R(b)] for a, b in sm.ellipse_pts(x + w * 0.25, base - h * 0.75, w * 0.25, h * 0.25, 14, 240, 360)]
    pts += [[R(x + w / 2), R(base - h * 0.55)], [R(x + w * 0.38), R(base)], [R(x + w * 0.16), R(base)],
            [R(x), R(base - h * 0.3)], [R(x - w * 0.16), R(base)], [R(x - w * 0.38), R(base)]]
    cyf = base - h * 0.62
    els = [dict(type="poly", points=pts, fill="#FDFCF7", color=INK, width=6),
           dict(type="poly", points=ell(x - w * 0.16, cyf, 6 * s, 8 * s, n=12), fill=INK, width=0),
           dict(type="poly", points=ell(x + w * 0.16, cyf, 6 * s, 8 * s, n=12), fill=INK, width=0),
           dict(type="path", points=[[R(x - w * 0.18 + w * 0.36 * i / 8), R(cyf + 30 * s - 10 * s * math.sin(math.pi * i / 8))]
                                     for i in range(9)], color=INK, width=6)]
    return common(els, at=at, dur=0.25, rotate=wobble(at + 0.3, 9, 6, 0.7), pivot=[x, base])


def rect_card(cx, cy, w, h, at, **kw):
    return dict(type="poly", points=rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 26), fill=WHITE, color=INK,
                width=7, at=at, dur=0.15, **kw)


S = {}

# p001 Hook - first frame: Black Marble night lights (slow zoom-in from frame 0), dark band behind a party table,
# the orange-frosted cupcake centre + candy canes, two party kids bouncing with motion lines, "SUGAR = HYPER?"
# from frame 0 -> X on "Wrong." -> "STUDIES: NO CLEAR EFFECT" on "studies".
w = W["p001"]
T1 = DUR["p001"]
S["p001"] = {"elements": [
    bg(at=-0.6, kb={"zoom": [1.0, 1.3], "focus": [[0.47, 0.4], [0.47, 0.34]], "ease": "inout"}),
    *dark_band(at=-0.6),
    *kid(185, 1300, 470, KIDS[0], at=-0.6, move=bounce(-0.55, T1, 34, 0.5)),
    *motion_lines(185, 1300, 470, -0.6, move=bounce(-0.55, T1, 34, 0.5)),
    *kid(895, 1300, 470, KIDS[1], at=-0.6, move=bounce(-0.3, T1, 30, 0.46)),
    *motion_lines(895, 1300, 470, -0.6, move=bounce(-0.3, T1, 30, 0.46)),
    *table(at=-0.6),
    *candy_cane(398, TABLE + 6, 170, flip=True, at=-0.6, rotate=wobble(-0.6, T1, 4, 1.4), pivot=[398, TABLE]),
    *candy_cane(682, TABLE + 6, 170, at=-0.6, rotate=wobble(-0.4, T1, 4, 1.4), pivot=[682, TABLE]),
    *cupcake(540, TABLE + 4, 1.05, at=-0.6, rotate=wobble(-0.6, T1, 3, 0.9), pivot=[540, TABLE]),
    caption("SUGAR =\nHYPER?", 380, -0.6, size=140, dur=0.01, until=w["studies"] + 0.05, fade_out=0.15),
    *x_stamp(540, 380, 330, w["wrong"], until=w["studies"] + 0.05, fade_out=0.15),
    caption("STUDIES:\nNO CLEAR\nEFFECT", 400, w["studies"] + 0.08, size=118, dur=0.3),
]}

# p002 The test (template blind-test.json): two identical cups slide in from left/right within 0.5 s ("SUGAR" with
# the orange swirl, "SUGAR-FREE" grey), the scientist in a white coat writes on a clipboard; on "nobody" two "?"
# cards drop over the cups, which then shuffle (swap places, then swap back).
w = W["p002"]
T2 = DUR["p002"]
CL, CR = 195, 895
SCI = (540, 1355, 700)
sx, sy, sh = SCI
ck = sh / 560
clip_c = (R(sx + sh * 0.04), R(sy - sh * 0.43))
arms_sci = {**arm_to(sx, sy, sh, clip_c[0] + 30, clip_c[1] + 40, "r"), **arm_to(sx, sy, sh, clip_c[0] - 20, clip_c[1] - 10, "l")}
clipboard = common([
    dict(type="poly", points=rot_pts(rrect(clip_c[0] - 66 * ck, clip_c[1] - 82 * ck, clip_c[0] + 66 * ck, clip_c[1] + 82 * ck, 10),
                                     *clip_c, -8), fill="#A8743F", color=INK, width=6),
    dict(type="poly", points=rot_pts(rrect(clip_c[0] - 52 * ck, clip_c[1] - 64 * ck, clip_c[0] + 52 * ck, clip_c[1] + 72 * ck, 4),
                                     *clip_c, -8), fill="#FBFBF8", color=INK, width=3),
    dict(type="poly", points=rot_pts(rrect(clip_c[0] - 26 * ck, clip_c[1] - 92 * ck, clip_c[0] + 26 * ck, clip_c[1] - 70 * ck, 6),
                                     *clip_c, -8), fill="#B9C1C9", color=INK, width=4),
    *[dict(type="path", points=rot_pts([[clip_c[0] - 36 * ck, clip_c[1] - 34 * ck + i * 26 * ck], [clip_c[0] + 36 * ck - (i % 2) * 22,
                                                                                   clip_c[1] - 34 * ck + i * 26 * ck]], *clip_c, -8),
           color="#9AA4AE", width=6, at=R(0.6 + 0.9 * i), dur=0.6, _own_at=True) for i in range(4)],
], at=-0.05, dur=0.01)
shx, shy, shr = head_geom(sx, sy, sh)
glasses = []
for gx_ in (shx - shr * 0.36, shx + shr * 0.36):
    glasses.append(dict(type="path", points=ell(gx_, shy + shr * 0.02, shr * 0.25, shr * 0.25, n=24)
                        + [ell(gx_, shy + shr * 0.02, shr * 0.25, shr * 0.25, n=24)[0]], color=INK, width=6))
glasses.append(dict(type="path", points=[[R(shx - shr * 0.11), R(shy)], [R(shx + shr * 0.11), R(shy)]], color=INK,
                    width=6))
glasses.append(dict(type="poly", points=[[R(a), R(b)] for a, b in sm.ellipse_pts(shx, shy - shr * 0.35, shr * 1.02,
                                                                                    shr * 0.72, 30, 180, 360)],
                    fill="#3B3B3B", color=INK, width=5))
DROP = w["nobody"]
SW1, SW2 = DROP + 0.75, DROP + 1.55          # shuffle swaps (4.91, 5.71)


def shuffle(sign):
    d = CR - CL
    return [{"by": [sign * d / 2, -110 if sign > 0 else 70], "at": SW1, "dur": 0.2, "ease": "in"},
            {"by": [sign * d / 2, 110 if sign > 0 else -70], "at": R(SW1 + 0.2), "dur": 0.2, "ease": "out"},
            {"by": [-sign * d / 2, 70 if sign > 0 else -110], "at": SW2, "dur": 0.2, "ease": "in"},
            {"by": [-sign * d / 2, -70 if sign > 0 else 110], "at": R(SW2 + 0.2), "dur": 0.2, "ease": "out"}]


def blind_cup(cx, swirl, sign):
    start_dx = -600 if sign > 0 else 600
    mv = [{"by": [-start_dx, 0], "at": -0.05, "dur": 0.5, "ease": "out"}] + shuffle(sign)
    els = cup(cx + start_dx, TABLE + 4, 1.0, swirl=swirl, move=mv)
    card = [rect_card(cx, TABLE - 150, 250, 330, DROP),
            dict(type="text", text="?", x=cx, y=TABLE - 150, size=190, color=INK, font="sans", at=DROP, dur=0.15)]
    card = common(card, move=[{"by": [0, -900], "at": DROP - 0.01, "dur": 0.01}, {"by": [0, 900], "at": DROP,
                                                                                  "dur": 0.35, "ease": "out"}]
                  + shuffle(sign), offscreen_ok=True)
    return els, card


cup_l, card_l = blind_cup(CL, ORANGE, 1)
cup_r, card_r = blind_cup(CR, GREY, -1)
S["p002"] = {"elements": [
    bg(kb={"zoom": [1.12, 1.2], "focus": [[0.47, 0.36], [0.5, 0.34]]}),
    *dark_band(y0=600),
    dict(type="cartoon_person", x=sx, y=sy, h=sh, shirt="#F4F6F8", pants="#4A4E69", skin=SKINS[1], mood="neutral",
         arms=arms_sci, scrub=12, hold_hand="left", at=-0.05, dur=0.01,
         move=bounce(0.2, T2, 6, 1.2, ease_up="inout")),
    *common(clipboard + common(glasses, at=-0.05, dur=0.01), move=bounce(0.2, T2, 6, 1.2, ease_up="inout")),
    *table(),
    *cup_l, *cup_r,
    caption("SUGAR", 850, 0.5, size=64, until=DROP - 0.05, fade_out=0.2, x=CL),
    caption("SUGAR-\nFREE", 820, w["free"], size=64, until=DROP - 0.05, fade_out=0.2, x=CR),
    *card_l, *card_r,
]}

# p003 The review (big-counter look): a navy panel with "0 -> 16 PAPERS" in white, 16 study papers drop one by one
# onto a pile in step with the counter, "NO CLEAR CHANGE" stamp slams onto the pile on "no clear change", the
# cupcake beside it; small grey source chip "JAMA, 1995" above the subtitle band.
w = W["p003"]
T3 = DUR["p003"]
rnd = random.Random(3)
papers = []
C0, C1 = 0.35, 1.75                                      # counter run (papers land in step)
for i in range(16):
    t = C0 + (C1 - C0) * i / 16
    px, py = 350 + rnd.uniform(-30, 30), 990 - i * 7
    a = rnd.uniform(-7, 7)
    pts = rot_pts(rrect(px - 150, py - 185, px + 150, py + 185, 10), px, py, a)
    lines = [dict(type="path", points=rot_pts([[px - 104, py - 120 + k * 46], [px + 104 - (k % 3) * 40, py - 120 + k * 46]],
                                              px, py, a), color="#B5BCC4", width=8) for k in range(6)]
    papers += common([dict(type="poly", points=pts, fill="#FBFBF8", color=INK, width=5)] + lines,
                     at=R(t - 0.02), dur=0.01,
                     move=[{"by": [0, -1100], "at": R(t - 0.03), "dur": 0.01},
                           {"by": [0, 1100], "at": R(t - 0.02), "dur": 0.26, "ease": "in"}], offscreen_ok=True)
STAMP_T = w["no"]
S["p003"] = {"elements": [
    bg(kb={"zoom": [1.15, 1.25], "focus": [[0.5, 0.36], [0.47, 0.33]]}),
    *dark_band(y0=560),
    *table(),
    *papers,
    dict(type="poly", points=rrect(130, 150, 950, 380, 30), fill=NAVY, fill_opacity=0.9, color=WHITE, width=5,
         at=0.1, dur=0.25),
    dict(type="counter", x=540, y=265, **{"from": 0}, to=16, suffix=" PAPERS", size=130, color=WHITE, font="sans",
         stroke=INK, ease="linear", at=C0, dur=C1 - C0 + 0.05),
    *cupcake(860, TABLE + 4, 1.0, rotate=wobble(0.0, T3, 3, 1.0), pivot=[860, TABLE]),
    *stamp_frame(360, 860, 540, 280, 8, STAMP_T),
    caption("NO CLEAR\nCHANGE", 860, STAMP_T, size=100, dur=0.1, rotate=8, x=360),
    dict(type="text", text="JAMA, 1995", x=540, y=1300, size=42, color="#4E5A65", font="sans", plate=True,
         at=w["review"], dur=0.3),
]}

# p004 TWIST: mother (left) and son at a small table; her thought cloud grows from frame 0 and fills with the orange
# cupcake; whisper bubble "HE HAD SUGAR" pops on "told"; on "The boys had none" the son's cup flips round to show
# "SUGAR-FREE" (grey, no orange) and a small "1994" tag pops top-left.
w = W["p004"]
T4 = DUR["p004"]
MX, MY, MH = 290, 1330, 620
mhx, mhy, mr = head_geom(MX, MY, MH)
SX, SY, SH = 690, 1330, 400
CUPX, CUPB = 920, 1132
FLIP = w["boys"] + 0.32
small_table = common([
    dict(type="poly", points=[[560, 1150], [580, 1150], [580, 1330], [560, 1330]], fill="#8A5A36", color=INK, width=5),
    dict(type="poly", points=[[990, 1150], [1010, 1150], [1010, 1330], [990, 1330]], fill="#8A5A36", color=INK,
         width=5),
    dict(type="poly", points=rrect(500, 1128, 1060, 1158, 10), fill="#B07A4F", color=INK, width=6),
], at=-0.05, dur=0.01)
flip_cups = []
for k, (ws, t0, t1, face) in enumerate([(1.0, -0.05, FLIP, "front"), (0.6, FLIP, FLIP + 0.05, "front"),
                                        (0.2, FLIP + 0.05, FLIP + 0.1, "front"), (0.2, FLIP + 0.1, FLIP + 0.15, "back"),
                                        (0.6, FLIP + 0.15, FLIP + 0.2, "back"), (1.0, FLIP + 0.2, None, "back")]):
    kw = dict(until=R(t1 * 100) / 100) if t1 is not None else {}
    flip_cups += cup(CUPX, CUPB, 1.0, swirl=None, ws=ws,
                     body="#F5F7FA" if face == "front" else "#C9D0D7", at=R(t0 * 100) / 100, **kw)
cloud_c = (740, 470)
S["p004"] = {"elements": [
    bg(kb={"zoom": [1.2, 1.28], "focus": [[0.45, 0.34], [0.48, 0.34]]}),
    *dark_band(y0=700, alpha=0.45),
    *mom(MX, MY, MH, mood="neutral", move=bounce(0.3, T4, 5, 1.4, ease_up="inout")),
    *thought_cloud(*cloud_c, 250, 190, (mhx + 60, mhy - 120), at=-0.05, grow=0.9),
    *cupcake(cloud_c[0], cloud_c[1] + 140, 0.88, at=0.75, dur=0.35, rotate=wobble(1.1, T4, 4, 1.0),
             pivot=[cloud_c[0], cloud_c[1] + 140]),
    dict(type="cartoon_person", x=SX, y=SY, h=SH, pose="stand", mood="happy", at=-0.05, dur=0.01, flip=True, **SON,
         move=bounce(0.1, T4, 8, 0.9, ease_up="inout")),
    *small_table,
    *flip_cups,
    dict(type="text", text="?", x=CUPX, y=CUPB - 115, size=100, color=GREY_D, font="sans", at=0.4, dur=0.3,
         until=FLIP),
    dict(type="text", text="SUGAR-\nFREE", x=CUPX, y=CUPB - 112, size=36, color="#4E5A65", font="sans",
         at=FLIP + 0.2, dur=0.15),
    # whisper bubble at the mother's ear
    dict(type="poly", points=rrect(55, 330, 455, 540, 40) , fill=WHITE, color=INK, width=7, at=w["told"] - 0.1,
         dur=0.15),
    dict(type="poly", points=[[300, 532], [372, 532], [mhx - mr * 0.6, mhy - mr * 0.6]], fill=WHITE, color=INK,
         width=7, at=w["told"] - 0.1, dur=0.15),
    dict(type="poly", points=[[300, 524], [372, 524], [R(mhx - mr * 0.6 + 4), R(mhy - mr * 0.6 - 12)]], fill=WHITE,
         width=0, at=w["told"] - 0.1, dur=0.15),
    dict(type="text", text="HE HAD\nSUGAR", x=255, y=435, size=70, color=INK, font="sans", at=w["told"],
         dur=0.2),
    dict(type="text", text="1994", x=150, y=150, size=52, color=INK, font="sans", plate=True, at=w["none"], dur=0.2),
]}

# p005 Expectation - split frame (split-compare template): TOP "WHAT MOM SAW": mom with a clipboard dial whose
# needle swings to the red end, the son bouncing wildly with motion lines, "HYPER!" stamp, her thought bubble still
# holding the orange cupcake. BOTTOM "WHAT HE HAD": the same boy calmly stacking blocks next to the grey
# sugar-free cup (no claim about behaviour), gently moving.
w = W["p005"]
T5 = DUR["p005"]
TOP, BOT = (50, 60, 1030, 700), (50, 740, 1030, 1370)


def panel(xy, credit=False):
    d = dict(type="image", path=NIGHT, fit="cover", xy=list(xy), tint={"color": "#2B4FB0", "amount": 0.38},
             frame={"width": 8, "radius": 28, "color": "ink"}, radius=28, at=-0.05, dur=0.01,
             kenburns={"zoom": [1.5, 1.58], "focus": [[0.47, 0.34], [0.49, 0.33]]})
    if credit:
        d.update(credit=CREDIT, credit_pos="tr")
    return d


def floor(xy, top):
    x0, _, x1, y1 = xy
    return dict(type="poly", points=rrect(x0 + 4, top, x1 - 4, y1 - 4, (0, 0, 24, 24)), fill=NAVY, fill_opacity=0.55,
                width=0, at=-0.05, dur=0.01)


M5 = (215, 676, 400)
m5hx, m5hy, m5r = head_geom(*M5)
clip5 = (322, 520)
arms5 = {**arm_to(*M5, clip5[0] - 10, clip5[1] + 30, "r"), **arm_to(*M5, clip5[0] - 60, clip5[1] + 40, "l")}
DIAL = (clip5[0], clip5[1] + 22, 52)
dial = [dict(type="poly", points=rrect(clip5[0] - 78, clip5[1] - 96, clip5[0] + 78, clip5[1] + 96, 10), fill="#A8743F",
             color=INK, width=6),
        dict(type="poly", points=rrect(clip5[0] - 64, clip5[1] - 80, clip5[0] + 64, clip5[1] + 84, 4), fill="#FBFBF8",
             color=INK, width=3),
        dict(type="poly", points=rrect(clip5[0] - 28, clip5[1] - 106, clip5[0] + 28, clip5[1] - 84, 6),
             fill="#B9C1C9", color=INK, width=4),
        dict(type="poly", points=[[R(DIAL[0] + DIAL[2] * math.cos(math.radians(a))), R(DIAL[1] - DIAL[2] * math.sin(math.radians(a)))]
                                  for a in range(180, -1, -10)] + [[DIAL[0], DIAL[1]]], fill="#E8EEF3", color=INK,
             width=4),
        dict(type="poly", points=[[R(DIAL[0] + DIAL[2] * math.cos(math.radians(a))), R(DIAL[1] - DIAL[2] * math.sin(math.radians(a)))]
                                  for a in range(50, -1, -10)] + [[DIAL[0], DIAL[1]]], fill="#E04A3F", width=0),
        dict(type="path", points=[[DIAL[0] - 46, DIAL[1] - 54], [DIAL[0] + 40, DIAL[1] - 54]], color="#9AA4AE",
             width=6)]
needle = dict(type="poly", points=[[DIAL[0] - 4, DIAL[1] + 4], [DIAL[0] - 4, DIAL[1] - 4],
                                   [DIAL[0] - DIAL[2] * 0.9, DIAL[1]]], fill=INK, color=INK, width=3,
              rotate=[{"from": -8, "to": -60, "at": w["rated"], "dur": 0.6, "ease": "inout"},
                      {"from": -60, "to": -165, "at": R(w["rated"] + 0.6), "dur": 0.9, "ease": "out"},
                      *wobble(w["more_hyper"] + 0.2, T5, 6, 0.4, center=-165)], pivot=[DIAL[0], DIAL[1]])
B5 = (720, 676, 330)
wild = bounce(-0.05, T5, 36, 0.36)
B6 = (400, 1335, 390)
calm = bounce(0.2, T5, 5, 1.6, ease_up="inout")
blocks = []
for i, (bx, col) in enumerate(((560, TEAL), (630, YELLOW))):
    blocks.append(dict(type="poly", points=rrect(bx - 32, 1271, bx + 32, 1335, 6), fill=col, color=INK, width=5,
                       at=-0.05, dur=0.01))
blocks.append(dict(type="poly", points=rrect(563, 1207, 627, 1271, 6), fill=PURPLE, color=INK, width=5,
                   at=-0.05, dur=0.01,
                   move=[{"by": [-30, -110], "at": 0.6, "dur": 0.6, "ease": "out"},
                         {"by": [30, 110], "at": 1.6, "dur": 0.6, "ease": "inout"},
                         {"by": [-30, -110], "at": 3.0, "dur": 0.6, "ease": "out"},
                         {"by": [30, 110], "at": 4.0, "dur": 0.6, "ease": "inout"}],
                   rotate=wobble(0.6, T5, 8, 1.4)))
arms6 = {"ru": 50, "rl": 80}
stool = common([dict(type="poly", points=[[800, 1250], [814, 1250], [814, 1335], [800, 1335]], fill="#8A5A36", color=INK,
                     width=4),
                dict(type="poly", points=[[886, 1250], [900, 1250], [900, 1335], [886, 1335]], fill="#8A5A36", color=INK,
                     width=4),
                dict(type="poly", points=rrect(780, 1236, 920, 1258, 8), fill="#B07A4F", color=INK, width=5)],
               at=-0.05, dur=0.01)
S["p005"] = {"elements": [
    bg(kb={"zoom": [1.2, 1.24], "focus": [[0.47, 0.34], [0.47, 0.34]]}, tint={"color": NAVY, "amount": 0.55}),
    panel(TOP), panel(BOT),
    floor(TOP, 560), floor(BOT, 1230),
    caption("WHAT MOM SAW", 130, -0.05, size=80, dur=0.01),
    *mom(*M5, mood="surprised", arms=arms5),
    *common(dial, at=-0.05, dur=0.01),
    needle,
    *thought_cloud(470, 270, 120, 90, (m5hx + 50, m5hy - 60), at=-0.05, grow=0.01, steps=1),
    *cupcake(470, 325, 0.42, rotate=wobble(0.0, T5, 5, 0.8), pivot=[470, 325]),
    *kid(B5[0], B5[1], B5[2], SON, hat=False, pose="cheer", move=wild, flip=True),
    *motion_lines(*B5, -0.05, move=wild),
    *stamp_frame(810, 262, 360, 140, -8, w["more_hyper"]),
    caption("HYPER!", 262, w["more_hyper"], size=96, dur=0.1, rotate=-8, x=810, allow_overlap=True),
    caption("WHAT HE HAD", 815, -0.05, size=80, dur=0.01),
    *stool,
    *cup(850, 1240, 0.62, swirl=GREY, body="#C9D0D7"),
    dict(type="cartoon_person", x=B6[0], y=B6[1], h=B6[2], pose="stand", mood="happy", at=-0.05, dur=0.01,
         arms=arms6, scrub=10, hold_hand="right", move=calm, **SON),
    *blocks,
]}

# p006 Payoff - back to the party: friends, balloons, presents and music notes pour in; kids bounce (the motion
# lines move from the cupcake to the party around it); the cupcake sits still, frosting orange. "IT'S MOSTLY THE
# PARTY" -> on "teeth" a frowning tooth pops beside the cupcake and the caption swaps to "STILL BAD FOR TEETH".
w = W["p006"]
T6 = DUR["p006"]
notes = []
for i, t in enumerate([x * 0.55 + 1.2 for x in range(11)]):
    x0 = (150, 930, 330, 760, 540)[i % 5]
    notes += note(x0, 760 + (i % 3) * 30, t, dx=(-40 if x0 > 540 else 40))
S["p006"] = {"elements": [
    bg(kb={"zoom": [1.3, 1.18], "focus": [[0.47, 0.34], [0.47, 0.37]], "ease": "inout"}),
    *dark_band(y0=620),
    *balloon(130, 1060, TEAL, 0.9, rise=430),
    *balloon(260, 1120, YELLOW, 1.3, rise=430),
    *balloon(820, 1080, PURPLE, 1.1, rise=430),
    *balloon(950, 1130, TEAL, 1.5, rise=430),
    *kid(175, 1290, 400, KIDS[0], move=bounce(1.0, T6, 34, 0.5)),
    *motion_lines(175, 1290, 400, 1.2, move=bounce(1.0, T6, 34, 0.5)),
    *kid(915, 1290, 400, KIDS[1], move=bounce(1.1, T6, 30, 0.46)),
    *motion_lines(915, 1290, 400, 1.3, move=bounce(1.1, T6, 30, 0.46)),
    *kid(700, 1250, 350, KIDS[2], at=0.5, pose="walk",
         move=[{"by": [560, 0], "at": 0.45, "dur": 0.01}, {"by": [-560, 0], "at": 0.5, "dur": 1.1, "ease": "out"}]
         + bounce(1.7, T6, 26, 0.42)),
    *motion_lines(700, 1250, 350, 1.7, move=bounce(1.7, T6, 26, 0.42)),
    *table(),
    *present(320, TABLE + 4, 120, 100, TEAL, YELLOW, 1.0,
             move=[{"by": [-520, 0], "at": 0.95, "dur": 0.01}, {"by": [520, 0], "at": 1.0, "dur": 0.5, "ease": "out"}]),
    *present(870, TABLE + 4, 110, 90, YELLOW, PURPLE, 1.4),
    *cupcake(540, TABLE + 4, 1.05),
    *motion_lines(540, TABLE + 20, 330, -0.05, until=1.3),
    *notes,
    caption("IT'S MOSTLY\nTHE PARTY", 360, w["mostly"] - 0.1, size=124, until=w["teeth"] - 0.05, fade_out=0.15),
    caption("STILL BAD\nFOR TEETH", 360, w["teeth"], size=124, dur=0.25),
    *tooth(720, TABLE + 4, 1.0, w["teeth"] - 0.15),
]}

# p007 End card (end-cta template) on the Black Marble night, retimed to this voice; the cupcake under the
# buttons with two waving party kids; credit top-right.
w = W["p007"]
tpl = json.loads((ROOT / LIB / "scene-templates/end-cta.json").read_text())["end_cta"]["elements"]
end = []
for e in tpl:
    e = dict(e)
    if e["type"] == "image":
        e.update(path=NIGHT, at=-0.05, tint={"color": NAVY, "amount": 0.45}, credit=CREDIT, credit_pos="tr",
                 kenburns={"zoom": [1.1, 1.2], "focus": [[0.47, 0.36], [0.47, 0.33]]})
    elif e["type"] == "cartoon_person":
        continue
    elif e["type"] == "button":
        e["at"] = round(w[e["text"].lower()] - 0.06, 2)
        e["y"] = e["y"] - 160
        if "press_at" in e:
            e["press_at"] = round(w["subscribe"] + 0.6, 2)
    elif e["type"] == "icon":
        e.update(at=round(w["subscribe"] + 0.6, 2), y=e["y"] - 160)
    end.append(e)
end += dark_band(y0=1000, y1=1400, alpha=0.4)
end += kid(165, 1330, 340, KIDS[0], pose="wave", move=bounce(0.0, DUR["p007"], 14, 0.8))
end += kid(915, 1330, 340, KIDS[2], pose="wave", flip=True, move=bounce(0.3, DUR["p007"], 14, 0.8))
end += table(top=1250, x0=300, x1=780, bot=1380)
end += cupcake(540, 1254, 0.95, rotate=wobble(0.0, DUR["p007"], 3, 1.0), pivot=[540, 1254])
S["p007"] = {"elements": end}


# ---------- library drawings + template ---------------------------------------------------------------------------
def render_png(els, out, crop=None):
    ss = 2
    cv = sm.Canvas(ss=ss)
    cv.img = Image.new("RGBA", (sm.W * ss, sm.H * ss), (0, 0, 0, 0))
    cv.d = ImageDraw.Draw(cv.img)
    for el in els:
        el = {k: v for k, v in el.items() if k not in ("move", "rotate", "pivot", "until", "fade_out")}
        sm.draw_element(cv, el, 1.0, 0.0)
    bb = crop or cv.img.getbbox()
    im = cv.img.crop(bb)
    im.resize((im.width // ss, im.height // ss), Image.LANCZOS).save(out)
    return bb


def make_pngs():
    base, fr = cupcake_parts(540, 900, 2.0)
    bb = render_png(base + fr, DRAW / "cupcake.png")
    render_png(base, DRAW / "cupcake-base.png", crop=bb)
    render_png(fr, DRAW / "cupcake-frosting.png", crop=bb)
    kids = (kid(230, 1300, 420, KIDS[0]) + kid(540, 1300, 420, KIDS[1]) + kid(850, 1300, 420, KIDS[2]))
    render_png(kids, DRAW / "kids-party.png")
    m = mom(330, 1300, 620)
    s = [dict(type="cartoon_person", x=720, y=1300, h=400, pose="stand", mood="happy", flip=True, **SON)]
    render_png(m + s, DRAW / "mom-and-son.png")
    render_png(m, DRAW / "mom.png")
    render_png(s, DRAW / "son.png")


def template():
    return {"blind_test": {
        "_note": ("Ep 14 'blind test' frame (vertical 1080x1920): NASA night backdrop with a dark band, a scientist in a "
                  "white coat writing on a clipboard behind a party table; two identical paper cups slide in from "
                  "left/right in 0.5 s - left with the orange swirl (the real thing, label 'SUGAR'), right grey "
                  "('SUGAR-FREE'); the labels fade and two '?' cards drop over the cups, which then swap places and "
                  "swap back (nobody knows which is which). Times are seconds after the line's speech starts ('nobody' "
                  f"at {DROP}). Swap the cup swirl / labels for any blind or placebo test. Generator: "
                  f"{REL}/make_scenes.py (cup(), blind_cup()). Preview: blind-test-preview.png."),
        "elements": S["p002"]["elements"]}}


def previews():
    import render_scenes as rs
    seg = {"id": "p002", "start": 0, "speech_start": 0, "speech": 5.59, "duration": 6.29, "end": 6.29}
    a = rs.scene_frame(S["p002"], 2.6, seg, 16, 2).resize((540, 960), Image.LANCZOS)
    b = rs.scene_frame(S["p002"], 5.0, seg, 16, 2).resize((540, 960), Image.LANCZOS)
    sheet = Image.new("RGB", (1080, 960), "white")
    sheet.paste(a, (0, 0))
    sheet.paste(b, (540, 0))
    sheet.save(ROOT / LIB / "scene-templates/blind-test-preview.png")


if __name__ == "__main__":
    (EP / "scenes.json").write_text(json.dumps(S, indent=1))
    (ROOT / LIB / "scene-templates/blind-test.json").write_text(json.dumps(template(), indent=1))
    make_pngs()
    if "--previews" in sys.argv:
        previews()
    print("wrote", EP / "scenes.json", "+ blind-test.json, cupcake(.png, -base, -frosting), kids-party.png,"
          " mom-and-son.png (+ mom.png, son.png)")
