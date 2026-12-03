#!/usr/bin/env python3
"""Episode 6 scene generator: writes ../scenes.json (one scene per paragraph id).
Run:  python3 scenes-src/build_scenes.py
Times in seconds are measured from the start of each paragraph's speech (see pipeline/render_scenes.py).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa: F401,F403,E402
import kit as K  # noqa: E402

S = {}


def scene(pid, els, sfx=None):
    flat = []

    def add(x):
        if isinstance(x, list):
            for y in x:
                add(y)
        elif x is not None:
            flat.append(x)
    add(els)
    d = {"elements": flat}
    if sfx:
        d["sfx"] = sfx
    S[pid] = d


# ------------------------------------------------------------------ INTRO
def p001():
    title1 = text("Why Your Phone Obeys a Sausage", 960, 330, 86, at=0.3, dur=1.0)
    title2 = text("but Ignores Your Gloves", 960, 450, 86, at=1.2, dur=1.0)
    g = gerald(200, 560, 1.7, "up", arms=True, at=0.5)
    gm(g, [(300, 0)], at=0.6, dur=1.0, ease="out")
    body, hat = sausage(1740, 900, 1.6, at=0.5)
    sb = body + hat
    gm(sb, [(-300, 0)], at=0.6, dur=1.0, ease="out")
    scene("p001", [title1, title2, g, sb], sfx=[{"cue": "whoosh", "at": 0.6}])


def p002():
    sx, sy, sh = 560, 840, 420
    hx, hy = K.hand_pos(sx, sy, sh, "point_right")
    ph = phone(850, 520, 300, 520, at=0.3)
    man = stick(sx, sy, sh, "point_right", at=0.3)
    d1 = spark(hx + 6, hy + 4, 24, at=2.4, until="80%")
    ripple = circle(hx + 6, hy + 4, 44, at=2.4, until=3.6, dur=0.6, color="accent", width=4)
    tapman = stick(sx, sy, sh, "point_right", at=0.3)
    pr = text("PRESSURE", 1400, 250, 72, at="55%")
    spr = spring(1400, 310, 520, at="58%", dur=0.8)
    myth = box(1250, 580, 1550, 680, "MYTH", 64, at="70%", dur=0.5)
    xo = cross_out(1290, 330, 1510, 560, at="76%", width=12)
    q = text("?", 850, 520, 300, color="accent", at="84%", dur=0.5)
    scene("p002", [ph, man, d1, ripple, pr, spr, myth, xo, q], sfx=[{"cue": "tap", "at": 2.4}])


def p003():
    gl = slab(300, 1620, 720, 800, at=0.2)
    ger = gerald(620, 470, 1.5, "down", mood="annoyed", at=1.0)
    gm(ger, press(250, 6, 12), at=1.6, dur=2.0, ease="linear")  # pushes down onto the glass, trembling
    no = text("nothing", 900, 560, 52, at=3.6, dur=0.4, color="muted")
    gm([no], [(0, -90)], at=3.7, dur=1.2, ease="out")
    body, hat = sausage(1250, 520, 1.5, at=1.0)
    sb = body + hat
    gm(sb, [(0, 200)], at=4.5, dur=0.35, ease="out")
    blip = spark(1250, 760, 34, at=4.9, dur=0.2)
    scene("p003", [gl, ger, no, sb, blip],
          sfx=[{"cue": "bzzt", "at": 3.4, "gain": -3}, {"cue": "ding", "at": 4.85}])


def p004():
    g = gerald(480, 360, 1.15, "up", mood="annoyed", arms=True, at=0.3)
    huff = [circle(740, 380, 16, at=3.0, width=5), circle(775, 355, 22, at=3.15, width=5), circle(822, 335, 28, at=3.3, width=5),
            text("hmph", 780, 450, 44, color="muted", at=3.6)]
    p = pip(1000, 520, 70, at=6.6, until=10.4, move=dict(via=[[1000, 498], [1000, 520], [1000, 498], [1000, 520]], at=7.4, dur=2.4))
    lab = label("Pip", 1000, 360, (1000, 440), 56, at=7.0, until=10.4, allow_overlap=True)
    gl, _, _ = grid(1180, 230, 1720, 650, 4, 5, at=10.6, step=0.1, col="#CFCBC0", width=4)
    q = pip(1000, 520, 70, at=10.34, dur=0.02, move=dict(to=[1190, 240], at=10.4, dur=1.6, r_to=46))
    scene("p004", [g, huff, p, lab, gl, q], sfx=[{"cue": "pop", "at": 6.6}])

def p005():
    xs = [480, 960, 1440]
    els = []
    names = ["old", "glass", "finger"]
    for i, (x, n) in enumerate(zip(xs, names)):
        t = [3.4, 6.2, 10.0][i]
        els.append(path([(x, 820), (x, 640)], at=t, width=8))
        els.append(box(x - 130, 560, x + 130, 650, n, 52, at=t + 0.2, dur=0.5))
    chip_els, info = chip(1740, 850, 300, "hold", flip=True, at=13.2)
    # Pip hops sign to sign
    hop = lambda a, b: [(a + (b - a) * f / 8, 470 - 140 * 4 * (f / 8) * (1 - f / 8)) for f in range(1, 9)]
    p1 = pip(480, 470, 46, at=3.8, until=7.0, move=dict(via=[[r1(x), r1(y)] for x, y in hop(480, 960)], at=6.2, dur=0.9))
    p2 = pip(960, 470, 46, at=6.94, dur=0.02, until=10.9, move=dict(via=[[r1(x), r1(y)] for x, y in hop(960, 1440)], at=10.0, dur=0.9))
    p3 = pip(1440, 470, 46, at=10.84, dur=0.02)
    scene("p005", [els, p1, p2, p3, chip_els])


# ------------------------------------------------------------------ THE OLD WAY
def layers(x0, x1, ytop, ybot, dip=None, at=None, until=None, depth=0.0, dx=0):
    """Two thin layers of a resistive screen (side view). dip = x of the press; depth 0..1 how far the top layer sags."""
    top = [(x0, ytop), (x1, ytop)]
    if dip is not None and depth > 0:
        top = [(x0, ytop)]
        for f in range(0, 21):
            x = x0 + (x1 - x0) * f / 20
            k = max(0.0, 1 - abs(x - dip) / 170)
            top.append((x, ytop + (ybot - 6 - ytop) * depth * (k * k * (3 - 2 * k))))
    return [path(top, at=at, until=until, width=9, dur=0.5), ]


def p006():
    x0, x1, yt, yb = 560, 1360, 520, 610
    bottom = path([(x0, yb), (x1, yb)], at=1.0, width=9)
    posts = [path([(x0, yt), (x0, yb)], at=2.4, width=7, color="muted"), path([(x1, yt), (x1, yb)], at=2.4, width=7, color="muted")]
    lab = text("a resistive screen", 480, 300, 60, at=0.5)
    flat1 = layers(x0, x1, yt, yb, at=2.0, until=7.6)
    ts = [7.6, 7.85, 8.1]
    states = [layers(x0, x1, yt, yb, dip=960, depth=d, at=ts[i], until=(ts[i + 1] if i < 2 else 11.0))
              for i, d in enumerate([0.4, 0.75, 1.0])]
    flat2 = layers(x0, x1, yt, yb, at=11.0)
    f1 = finger(960, 380, at=7.0, until=10.95)
    gm(f1, [(0, 190)], at=7.55, dur=0.6)
    f2 = finger(960, 570, at=10.9, dur=0.02)
    gm(f2, [(0, -190)], at=11.0, dur=0.7)
    dotc = spark(960, yb - 22, 24, at=8.4, until=11.0)
    scene("p006", [bottom, posts, lab, flat1, states, flat2, f1, f2, dotc])

def p007():
    x0, x1, yt, yb = 160, 940, 560, 640
    gl = [path([(x0, yb), (x1, yb)], at=0.3, width=9)]
    flat = layers(x0, x1, yt, yb, at=0.3, until=1.6)
    pressed = layers(x0, x1, yt, yb, dip=550, depth=1.0, at=1.6)
    ger = gerald(550, 470, 0.95, "down", mood="annoyed", at=0.4)
    gm(ger, [(0, 118)], at=1.0, dur=0.6)
    tick = path([(520, 440), (550, 475), (620, 395)], at=3.2, dur=0.5, width=12)
    # sponge wobble lines either side of the press
    wob1 = path(wave(250, 700, 450, 700, 2.5, 12), at=8.4, dur=0.7, width=6, color="muted")
    wob2 = path(wave(660, 700, 860, 700, 2.5, 12), at=8.6, dur=0.7, width=6, color="muted")
    st = stick(1470, 830, 380, "wave", mood="surprised", at=10.8)
    hx, hy = K.hand_pos(1470, 830, 380, "wave")
    sign = box(1220, 230, 1720, 340, "Is it broken?", 54, at=11.2, dur=0.6)
    pole = path([(hx, hy), (hx, 340)], at=11.0, width=7)
    scene("p007", [gl, flat, pressed, ger, tick, wob1, wob2, st, pole, sign])


def p008():
    # picture: sun + hills, then the layers sit over it and it dims
    def picture(col, at, until=None):
        return [path([(220, 640), (400, 430), (520, 540), (680, 380), (840, 640)], at=at, until=until, width=8, color=col),
                path(ellipse(360, 300, 46, 46, 0, 360, 20), at=at, until=until, width=8, color=col),
                path(rrect(180, 220, 880, 680, 16, 3), closed=True, at=at, until=until, width=8, color=col)]
    bright = picture("ink", 0.4, until=3.6)
    dim = picture("#B9B5AB", 3.5)
    lay = [path([(150, 200), (910, 200)], at=3.0, width=7), path([(150, 244), (910, 244)], at=3.3, width=7)]
    # layers sit over the picture: two thin sheets in front
    lay = [path(rrect(160, 205, 900, 700, 10, 3), closed=True, at=3.0, width=6, color="muted"),
           path(rrect(148, 193, 912, 712, 10, 3), closed=True, at=3.3, width=6, color="muted")]
    # kiosk (left) and old handheld (right)
    kiosk = [path(rrect(1010, 260, 1240, 640, 14, 3), closed=True, fill=BG, width=8, at=8.4),
             path(rrect(1050, 300, 1200, 420, 8, 3), closed=True, width=6, at=8.8),
             path([(1125, 640), (1125, 760)], width=8, at=9.0), path([(1055, 760), (1195, 760)], width=8, at=9.2),
             path(wave(1060, 500, 1190, 500, 2, 6), width=4, at=9.4, color="muted")]
    hand = [path(rrect(1380, 380, 1570, 700, 22, 4), closed=True, fill=BG, width=8, at=9.8),
            path(rrect(1405, 410, 1545, 520, 8, 3), closed=True, width=6, at=10.1),
            dot(1440, 600, 14, at=10.4), dot(1480, 600, 14, at=10.5), dot(1520, 600, 14, at=10.6),
            path([(1470, 670), (1470, 700)], width=1, at=9.8)]
    lb = label("still around, just older", 1300, 190, (1300, 340), 50, at=13.2)
    scene("p008", [bright, dim, lay, kiosk, hand, lb], sfx=[])


def p009():
    sx, sy, sh = 560, 840, 420
    hx, hy = K.hand_pos(sx, sy, sh, "point_right")
    ph = phone(850, 520, 300, 520, at=0.3)
    lay = [path([(716, 460), (984, 460)], at=1.0, width=8), path([(716, 500), (984, 500)], at=1.3, width=8)]
    cr = cross_out(700, 300, 1000, 740, at=4.4, until=7.6, width=22)
    nope = bubble("nope", 1080, 300, 1300, 390, at=6.0, until=7.6)
    # stickman presses harder, then softer: the dot stays the same size
    pushing = stick(sx, sy, sh, "point_right", at=7.0,
                    move=dict(via=[[sx + 30, sy], [sx - 10, sy], [sx + 40, sy], [sx, sy]], at=8.4, dur=3.4, ease="linear"))
    dotc = spark(hx + 36, hy + 4, 26, at=8.0)
    lb = label("same size", 1400, 640, (hx + 70, hy + 40), 54, at=10.8)
    scene("p009", [ph, lay, cr, nope, pushing, dotc, lb], sfx=[{"cue": "scratch", "at": 4.45}])




# ------------------------------------------------------------------ GLASS WITH A SECRET GRID
def p010():
    gl = path(rrect(150, 150, 820, 720, 28, 6), closed=True, width=9, at=0.5, dur=0.7)
    g, ys, xs = grid(210, 210, 760, 660, 5, 6, at=3.6, step=0.25, width=5)
    mag = circle(g_x := xs[2], g_y := ys[2], 70, at=11.4, color="accent", width=6)
    cx, cy = 1380, 440
    row = path([(1060, cy), (1290, cy)], at=11.8, width=10)
    col = path([(1470, 230), (1470, 650)], at=12.1, width=10)
    l1 = label("row", 1170, 340, (1170, 420), 50, at=12.4)
    l2 = label("column", 1470, 170, (1470, 240), 50, at=12.8)
    l3 = label("gap", 1380, 580, (1380, 465), 50, at=13.3)
    scene("p010", [gl, g, mag, row, col, l1, l2, l3], sfx=[])


def base_crossing(**kw):
    return Crossing(980, 540, 1.0, **kw)


def p011():
    cr = base_crossing()
    w = cr.wires(at=0.2)
    hop = cr.run_hop(9.6, 3.0, hop_dur=0.9, t0=2.0, until=14.7)
    land = cr.land_pos()
    slide = pip(land[0], land[1], 45, at=14.64, dur=0.02, move=dict(to=[land[0], land[1] + 70], at=14.8, dur=0.9))
    ta = text("row wire", 520, 650, 46, color="muted", at=4.0)
    tb = text("column wire", 1180, 810, 46, color="muted", at=4.4)
    scene("p011", [w, hop, slide, ta, tb],
          sfx=[{"cue": "boing", "at": 13.75, "gain": -4}, {"cue": "boop", "at": 14.65}])

def p012():
    cr = base_crossing()
    land = cr.land_pos()
    w = cr.wires(at=0.1, dur=0.3)
    pp = pip(land[0], land[1] + 70, 45, at=0.0, dur=0.02)
    gm([pp], [(0, 0), (0, 20), (0, -4), (0, 0)], at=2.4, dur=1.2)   # showy bow
    arcs = cr.arcs(at=5.6, step=0.35, upper=(70, 130, 190), lower=(70, 130))
    lab = label("electric field", 980, 270, (980, 345), 52, at=8.4)
    scene("p012", [w, pp, arcs, lab])


def p013():
    cr = Crossing(1000, 520, 1.0, row_len=600, col_up=320, col_down=290)
    rows = (-220, 0, 220)
    w = cr.wires(at=0.2, rows=rows)
    t1 = text("projected capacitive", 960, 110, 56, color="muted", at=0.6, until=4.0)
    t2 = text("the grid trick", 960, 110, 72, at=4.2)
    chip_els, info = chip(1480, 820, 330, "hold", at=5.0)
    els = [w, t1, t2, chip_els]
    for i, (dy, t) in enumerate(zip(rows, (6.0, 9.2, 12.4))):
        hop = cr.run_hop(t, 1.3, hop_dur=0.7, dy=dy, r=42, hop_h=60, t0=t - 0.4, until=t + 2.0 + 0.7)
        x, y = cr.land_pos(dy)
        ball = spark(x, y, 20, at=t + 1.95, until=t + 3.2, dur=0.02)
        ball["move"] = dict(to=[1370, 700], at=t + 2.0, dur=1.0)
        els += [hop, ball]
    scene("p013", els)


def p014():
    cr = Crossing(760, 520, 1.0, row_len=500, col_up=300, col_down=230)
    w = cr.wires(at=0.2)
    chip_els, info = chip(1400, 840, 400, "hold", mood="none", at=0.8)
    nod = None
    hop = cr.run_hop(6.8, 1.4, hop_dur=0.8, r=44, t0=6.0, until=None)
    ball = spark(*cr.land_pos(), 22, at=9.0, dur=0.02)
    ball["move"] = dict(to=[1230, 640], at=9.0, dur=0.9)
    ball["until"] = 10.2
    num = clip_text(info, "Pip:\n10", 40, at=10.3)
    lab = label("the Chip", 1580, 330, (1480, 470), 54, at=4.6)
    scene("p014", [w, chip_els, hop, ball, num, lab], sfx=[])


# ------------------------------------------------------------------ THE TAP
def p015():
    cr = base_crossing()
    w = cr.wires(at=0.2, dur=0.4)
    arcs = cr.arcs(at=0.6, step=0.2, upper=(70,), lower=(70, 130, 190))
    up_arcs = cr.arcs(at=0.8, step=0.3, upper=(130, 190), lower=(), until=8.6)
    fing = finger(980, 150, at=3.0)
    gm(fing, [(0, 210)], at=3.2, dur=2.0)
    bent = cr.bent_arcs((980, 360), at=8.6, n=2, step=0.3)
    lab = label("pulled away", 1400, 330, (1030, 400), 52, at=9.4)
    hop = cr.run_hop(8.6, 1.3, hop_dur=0.8, r=46, r_land=26, t0=0.4)
    scene("p015", [w, arcs, up_arcs, fing, bent, lab, hop])


def p016():
    sl = slab(300, 1620, 700, 770, at=0.2)
    fe = [path(smooth_closed([(640, 400), (668, 460), (676, 530), (660, 590), (640, 640), (622, 590), (606, 530), (614, 460)], 6), closed=True, fill=BG, width=7),
          path([(640, 400), (640, 640)], width=5)]
    tm(fe, 0.6)
    gm(fe, [(0, 60)], at=4.0, dur=1.6, ease="out")
    ha = [path(rrect(1170, 480, 1350, 560, 8, 3), closed=True, fill=INK, width=6), path([(1260, 480), (1260, 260)], width=14)]
    tm(ha, 0.9)
    gm(ha, [(0, 140)], at=6.6, dur=0.3, ease="out")
    d1 = spark(640, 735, 24, at=5.7, dur=0.2)
    d2 = spark(1260, 735, 24, at=6.9, dur=0.2)
    ch, _ = chip(960, 700, 330, "shrug", at=8.5, mood="none")
    lb = text("close enough", 960, 170, 76, color="accent", at=12.4)
    scene("p016", [sl, fe, ha, d1, d2, ch, lb])


def clip_board_big(x, y, w, h, lines, at, steps, size=56):
    out = [path(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, 3), closed=True, fill=BG, width=8, at=at),
           path([(x - 40, y - h / 2 - 10), (x + 40, y - h / 2 - 10)], width=12, at=at)]
    n = len(lines)
    for i, (ln, t) in enumerate(zip(lines, steps)):
        yy = y - h / 2 + 60 + i * (h - 90) / max(1, n - 1)
        out.append(text(ln, x, yy, size, at=t, dur=0.2, allow_overlap=True))
    return out


GX = dict(x0=180, y0=180, x1=960, y1=720, nr=5, nc=6)


def main_grid(at=0.2, col="ink", step=0.1):
    return grid(GX["x0"], GX["y0"], GX["x1"], GX["y1"], GX["nr"], GX["nc"], at=at, step=step, col=col, width=5)


def p017():
    g, ys, xs = main_grid(0.2, step=0.06)
    ch, _ = chip(1600, 850, 380, "point_left", at=0.6, mood="none")
    cb = clip_board_big(1290, 500, 250, 360, ["10", "10", "10", "9"], 0.8, [2.8, 3.6, 4.4, 5.2])
    ring9 = circle(1290, 500 - 360 / 2 + 60 + 3 * (360 - 90) / 3, 40, at=6.0, color="accent", width=7, allow_overlap=True)
    eb = brow(1600, 850, 380, at=6.6)
    ring = circle(xs[2], ys[2], 50, at=7.2, color="accent", width=8)
    scene("p017", [g, ch, cb, ring9, eb, ring], sfx=[{"cue": "blip", "at": 6.1}])


def p018():
    g, ys, xs = main_grid(0.2, step=0.05)
    ch, info = chip(1450, 840, 380, "hold", at=0.6)
    sweeps = []
    plan = [(3.0, 3.0), (6.2, 1.8), (8.2, 1.2), (9.6, 0.8)]
    for i, (t, d) in enumerate(plan):
        sw = path([(GX["x0"] - 10, ys[0]), (GX["x1"] + 10, ys[0])], at=t, until=(plan[i + 1][0] if i < 3 else t + d + 0.05), dur=0.1,
                  width=30, color=SOFT)
        sw["move"] = dict(via=[[GX["x0"] - 10, ys[-1]]], at=t + 0.1, dur=d, ease="linear")
        sweeps.append(sw)
    nums = [clip_text(info, f"row\n{i + 1}", 36, at=t, until=t + 0.9) for i, t in enumerate([8.1, 9.0, 9.9])]
    nums = [dict(n, text=n["text"].replace("\\n", "\n")) for n in nums]
    dipd = spark(xs[2], ys[2], 40, at=10.6)
    cp = cup(1000, 800, 0.9, at=11.2)
    cx = path([(960, 740), (1040, 830)], width=10, at=11.9, dur=0.2)
    scene("p018", [g, ch, sweeps, nums, dipd, cp, cx])
    for e in S["p018"]["elements"]:
        if e["type"] == "text":
            e["text"] = e["text"].replace("\\n", "\n")


def p019():
    rows = [330, 570]; cols = [520, 760]
    els = [path([(300, y), (980, y)], at=0.2 + i * 0.2, width=5) for i, y in enumerate(rows)]
    els += [path([(x, 200), (x, 700)], at=0.6 + i * 0.2, width=5) for i, x in enumerate(cols)]
    ov = path(ellipse(630, 440, 190, 170, 0, 360, 30), closed=True, color="muted", width=5, at=1.8)
    dips = [circle(520, 330, 52, at=3.6, color="accent", width=8, fill="#FFD9BD"), circle(760, 330, 32, at=4.4, color="accent", width=8, fill="#FFD9BD"),
            circle(520, 570, 38, at=5.2, color="accent", width=8, fill="#FFD9BD"), circle(760, 570, 20, at=6.0, color="accent", width=8, fill="#FFD9BD")]
    ch, _ = chip(1420, 850, 380, "point_left", at=7.4, mood="none")
    hx, hy = K.hand_pos(1420, 850, 380, "point_left", which="l")
    pen = path([(hx, hy), (hx - 330, hy - 150), (hx - 440, hy - 175)], at=7.8, width=8)
    pen[ "points"] = [[hx, hy], [hx - 300, hy - 110]]
    dt = dot(595, 395, 18, col="accent", at=10.7, dur=0.2)
    dt["move"] = dict(via=[[595, 395]], at=10.7, dur=0.1)
    scene("p019", [els, ov, dips, ch, pen, dt])


def p020():
    g, ys, xs = main_grid(0.1, step=0.05)
    spots = [(xs[1], ys[1]), (xs[3], ys[2]), (xs[4], ys[3])]
    els = [g]
    for i, ((x, y), t) in enumerate(zip(spots, (1.0, 2.0, 3.0))):
        f = finger(x, y - 20, at=t - 0.4)
        gm(f, [(0, 20)] if False else [(0, 0)], at=t, dur=0.01)
        f = finger(x, y - 220, at=t - 0.3)
        gm(f, [(0, 200)], at=t, dur=0.5, ease="out")
        els += [f, circle(x, y, 34, at=t + 0.5, color="accent", width=8, fill="#FFD9BD")]
    ch1, _ = chip(1450, 850, 380, "cheer", mood="surprised", at=4.6, until=7.2)
    gm(ch1, shake(10, 8, 0), at=5.0, dur=2.0, ease="linear")
    ch2, _ = chip(1450, 850, 380, "hold", at=7.2)
    pz = text("pinch to zoom", 570, 810, 56, at=8.6)
    scene("p020", [els, ch1, ch2, pz], sfx=[{"cue": "tap", "at": 1.0, "gain": -3}])


# ------------------------------------------------------------------ THE TWIST
def p021():
    g, ys, xs = grid(180, 380, 900, 780, 5, 6, at=0.0, step=0.01, col=PALE, width=5)
    ch, _ = chip(1700, 800, 340, "hold", at=0.0)
    for e in ch:
        e["color"] = PALE
    pp = pip(1100, 560, 40, at=0.0, pulse=False, spin=0)
    ttl = text("THE TWIST", 960, 250, 170, at=0.5, dur=0.15)
    gm([ttl], [(0, 0)], at=0.5, dur=0.01)
    ttl["y"] = 150
    ttl["move"] = dict(to=[960, 270], at=0.5, dur=0.25, ease="out")
    st = stick(1300, 860, 400, "think", mood="surprised", at=1.6)
    scene("p021", [g, ch, ttl, st], sfx=[{"cue": "scratch", "at": 0.35}])
    S["p021"]["elements"] = [e for e in S["p021"]["elements"] if e["type"] != "pip"]


def p022():
    cr = Crossing(1400, 560, 0.7, row_len=500, col_up=300, col_down=230)
    w = cr.wires(at=0.2, dur=0.4)
    arcs = cr.arcs(at=0.6, step=0.2, upper=(70,), lower=(70, 130, 190), dur=0) if False else cr.arcs(at=0.6, step=0.2, upper=(70,), lower=(70, 130))
    up_arcs = cr.arcs(at=0.9, step=0.3, upper=(130, 190), lower=(), until=3.4)
    fing = finger(1400, 90, at=1.4)
    gm(fing, [(0, 210)], at=1.6, dur=1.4, ease="out")
    bent = cr.bent_arcs((1400, 300), at=3.4, n=2, step=0.3)
    sx, sy, sh = 380, 860, 420
    st = stick(sx, sy, sh, "point_right", at=5.6, until=10.0)
    hx, hy = K.hand_pos(sx, sy, sh, "point_right")
    wv = path(wave(sx, hy, hx, hy, 4, 11), at=6.4, dur=1.2, width=5, until=10.0)
    lab = label("salty water", 560, 400, (520, hy - 10), 56, at=7.0, until=10.0, allow_overlap=True)
    sp = spring(520, 280, 560, at=10.2, dur=0.7)
    pr = text("pressure", 520, 650, 60, at=10.3)
    xo = cross_out(380, 260, 660, 600, at=11.2, width=12)
    scene("p022", [w, arcs, up_arcs, fing, bent, st, wv, lab, sp, pr, xo])


def p023():
    cr = base_crossing()
    w = cr.wires(at=0.2, dur=0.4)
    arcs = cr.arcs(at=0.6, step=0.2, upper=(70, 130, 190), lower=(70, 130, 190))
    ger = gerald(980, 330, 1.3, "down", mood="annoyed", at=2.4)
    gm(ger, press(14, 4, 6), at=3.4, dur=3.0)
    ger2 = gerald(980, 330, 1.3, "down", mood="strain", at=8.8)
    gm(ger2, shake(7, 14, 2), at=9.0, dur=4.4, ease="linear")
    ger2 = [dict(e, until=14.6) for e in ger2]
    for e in ger:
        e["until"] = 8.8
    hop = cr.run_hop(9.6, 1.5, hop_dur=0.8, r=46, t0=8.6)
    ch, info = chip(1560, 860, 340, "shrug", at=11.8)
    n10 = text("10", 1560, 560, 56, at=12.4)
    ger3 = gerald(560, 520, 1.3, "up", mood="sigh", at=14.8)
    sweat = [circle(1100 + i * 18, 380 + i * 10, 8, at=9.4 + i * 0.5, until=13.5, color="muted", width=5) for i in range(3)]
    for i, e in enumerate(sweat):
        gm([e], [(0, 90)], at=e["at"], dur=0.8, ease="out")
    scene("p023", [w, arcs, ger, ger2, hop, ch, sweat, ger3], sfx=[{"cue": "bzzt", "at": 12.7, "gain": -3}])
    S["p023"]["elements"] = [e for e in S["p023"]["elements"] if e.get("text") != "10"]


def p024():
    sl = slab(300, 1620, 760, 830, at=0.2)
    dome = [path(ellipse(960, 760, rx, ry, 180, 360, 24), at=0.6 + i * 0.3, dur=0.6, color=FIELD, width=5) for i, (rx, ry) in enumerate([(130, 100), (210, 160), (290, 220)])]
    ger = gerald(960, 330, 1.3, "down", mood="annoyed", at=4.8)
    gm(ger, [(0, 0)], at=5.0, dur=0.1)
    ger = [dict(e, until=11.0) for e in ger]
    gap = arrow((1170, 330), (1170, 520), at=7.0, until=11.0, width=5, color="muted")
    thin = finger(960, 150, w=60, at=11.0)
    gm(thin, [(0, 520)], at=11.2, dur=1.4, ease="out")
    tick = path([(1130, 640), (1170, 690), (1260, 580)], at=12.7, dur=0.5, width=12)
    lb = text("thick = fail, thin = maybe", 960, 120, 62, at=14.2)
    scene("p024", [sl, dome, ger, thin, tick, lb])


def p025():
    sl = slab(300, 1620, 700, 770, at=0.2)
    dome = [path(ellipse(960, 700, rx, ry, 180, 360, 24), at=0.4 + i * 0.2, dur=0.5, color=FIELD, width=5) for i, (rx, ry) in enumerate([(130, 100), (210, 160)])]
    body, hat = sausage(960, 330, 1.6, at=1.5)
    sb = body + hat
    gm(sb, [(0, 370)], at=5.8, dur=0.4, ease="out")
    dip = spark(960, 735, 36, at=6.2, dur=0.2)
    lb = text("wet + salty + held by a hand", 960, 830, 52, at=8.0)
    ge = gerald(460, 355, 1.3, "up", mood="sigh", at=11.6)
    sg = text("*sigh*", 640, 440, 44, color="muted", at=12.2)
    scene("p025", [sl, dome, sb, dip, lb, ge, sg], sfx=[{"cue": "ding", "at": 6.2}])


def p026():
    sl = slab(300, 1620, 700, 770, at=0.2)
    st = [path([(500, 330), (500, 690)], width=14, at=0.6), spark(500, 692, 12, at=0.7, dur=0.01)]
    st[1] = circle(500, 690, 12, at=0.7, dur=0.01, color="accent", width=2, fill="accent")
    gm(st, [(0, 0), (0, 0)], at=1.0, dur=0.1)
    pen = [path([(900, 300), (900, 690)], width=14, at=0.6)]
    pen += [path([(886, 300), (914, 300)], width=10, at=0.6)]
    gm(st, [(0, -60), (0, 0)], at=1.8, dur=0.8)
    gm(pen, [(0, -60), (0, 0)], at=4.8, dur=0.8)
    d1 = spark(500, 735, 32, at=2.5, dur=0.2)
    n1 = text("nothing", 900, 820, 48, color="muted", at=5.6)
    fg = finger(1340, 580, w=60, at=8.2)
    d2 = spark(1340, 735, 16, at=8.9, dur=0.3, pulse=True)
    lb = label("some phones only", 1100, 230, (1320, 480), 50, at=9.4)
    ch, _ = chip(1700, 700, 300, "wave", flip=True, at=11.4)
    sp = text("I felt that.", 1700, 330, 48, at=12.4)
    scene("p026", [sl, st, pen, d1, n1, fg, d2, lb, ch, sp])


def p027():
    sl = slab(300, 1620, 700, 770, at=0.2)
    dome = [path(ellipse(700, 700, rx, ry, 180, 360, 24), at=1.0 + i * 0.3, dur=0.5, color=FIELD, width=5) for i, (rx, ry) in enumerate([(160, 120), (260, 190), (360, 260)])]
    ger = gerald(700, 330, 1.5, "down", mood="annoyed", headband=True, at=0.6)
    lb = label("glove mode", 360, 250, (560, 350), 52, at=2.6)
    thread = path(zigzag(670, 440, 730, 440, 6, 8), at=7.0, dur=1.0, color="accent", width=7)
    sp1 = spark(660, 430, 18, at=7.6, dur=0.2)
    sp2 = spark(740, 460, 14, at=8.0, dur=0.2)
    gm(ger, [(0, 0)], at=0.7, dur=0.1)
    ger = [dict(e) for e in ger]
    # tap down on the glass
    allg = ger
    gm(allg, [(0, 0), (0, 0)], at=0.7, dur=0.1)
    ger2 = gerald(700, 330, 1.5, "down", mood="smug", headband=True, at=10.7)
    gm(ger2, [(0, 270)], at=11.0, dur=0.4, ease="out")
    for e in ger:
        e["until"] = 10.8
    dip = spark(700, 735, 34, at=11.4, dur=0.2)
    bb = bubble("Fine. I'll wear the sparkly thread.", 1000, 330, 1700, 430, at=12.8, size=40)
    scene("p027", [sl, dome, ger, lb, thread, sp1, sp2, ger2, dip, bb])


# ------------------------------------------------------------------ WHEN THE SCREEN IS FOOLED
def p028():
    cr = base_crossing()
    w = cr.wires(at=0.2, dur=0.4)
    arcs = cr.arcs(at=0.6, step=0.2, upper=(70,), lower=(70, 130, 190))
    up_arcs = cr.arcs(at=0.8, step=0.3, upper=(130, 190), lower=(), until=9.0)
    one = text("one catch", 960, 130, 76, at=0.6, until=7.6)
    dr = drop(980, 150, 1.5, at=7.6)
    gm(dr, [(0, 215)], at=7.8, dur=1.0, ease="out")
    bent = cr.bent_arcs((980, 380), at=9.0, n=2, step=0.3)
    lab = label("water conducts too", 1400, 280, (1030, 400), 52, at=10.0)
    scene("p028", [w, arcs, up_arcs, one, dr, bent, lab], sfx=[{"cue": "plop", "at": 8.7}])


def p029():
    g, ys, xs = main_grid(0.1, step=0.05)
    ch, info = chip(1500, 850, 400, "hold", at=0.4, until=9.4)
    cp, info = chip(1500, 850, 400, "cheer", mood="surprised", at=9.4)
    gm(cp, shake(14, 12, 0), at=9.8, dur=3.0, ease="linear")
    els = [g, ch, cp]
    drops = [(xs[1], ys[1], 0.8), (xs[3], ys[2], 7.8), (xs[2], ys[3], 8.5), (xs[4], ys[1], 9.2)]
    for (x, y, t) in drops:
        d = drop(x, y - 120, 1.1, at=t - 0.1)
        gm(d, [(0, 80)], at=t, dur=0.7, ease="out")
        d = [dict(e, until=t + 0.85) for e in d]
        els += [d, circle(x, y, 32, at=t + 0.8, color="accent", width=8, fill="#FFD9BD")]
    els += [bubble("A touch!", 1130, 200, 1380, 280, at=2.4, until=5.0, size=44), bubble("No, it's a drop.", 1090, 200, 1420, 280, at=5.2, until=7.6, size=40)]
    ghosts = [(xs[0], ys[3]), (xs[5], ys[0]), (xs[3], ys[4]), (xs[1], ys[0])]
    for (x, y), t in zip(ghosts, (11.0, 11.5, 12.0, 12.4)):
        els.append(circle(x, y, 28, at=t, color="accent", width=8, fill="#FFD9BD"))
    scene("p029", els, sfx=[{"cue": "plop", "at": 8.2, "gain": -3}, {"cue": "bzzt", "at": 10.6, "gain": -4}])


def p030():
    g, ys, xs = main_grid(0.1, step=0.05)
    puddle = path(smooth_closed([(300, 330), (440, 280), (620, 310), (700, 440), (640, 560), (470, 590), (330, 520)], 6), closed=True, color="muted", width=5, at=2.0, until=12.4)
    fg = finger(500, 440, at=0.8, until=12.4)
    dips = [circle(x, y, r, at=4.2 + i * 0.3, until=12.4, color="accent", width=8, fill="#FFD9BD") for i, (x, y, r) in
            enumerate([(xs[1], ys[1], 30), (xs[2], ys[1], 36), (xs[1], ys[2], 34), (xs[2], ys[2], 38), (xs[3], ys[2], 20)])]
    ch, info = chip(1500, 850, 400, "hold", mood="none", at=7.0)
    bad = clip_text(info, "?\n?\n??", 40, at=7.6, until=12.8)
    tow = [path(rrect(150, 200, 270, 700, 14, 3), closed=True, fill="#EEE9DD", width=7, at=11.8, until=13.4)]
    gm(tow, [(750, 0)], at=12.0, dur=1.2)
    good = circle(xs[2], ys[2], 34, at=13.0, color="accent", width=8, fill="#FFD9BD")
    nums = clip_text(info, "10\n10\n9", 40, at=13.0)
    scene("p030", [g, puddle, fg, dips, ch, bad, tow, good, nums])
    for e in S["p030"]["elements"]:
        if e["type"] == "text":
            e["text"] = e["text"].replace("\\n", "\n")


def p031():
    g, ys, xs = main_grid(0.1, step=0.05)
    ch, info = chip(1500, 850, 400, "hold", glasses=True, at=0.8)
    sw = path([(xs[0], ys[0] - 0), (xs[0], ys[-1])], at=2.4, until=7.0, dur=0.1, width=30, color=SOFT)
    sw["move"] = dict(via=[[xs[-1], ys[0] - 0]], at=2.5, dur=2.2, ease="linear")
    sw2 = path([(xs[0], ys[0]), (xs[0], ys[-1])], at=4.8, until=7.0, dur=0.1, width=30, color=SOFT)
    sw2["move"] = dict(via=[[xs[-1], ys[0]]], at=4.9, dur=1.4, ease="linear")
    lock_body = path(rrect(540, 330, 600, 390, 6, 3), closed=True, fill=INK, width=6)
    lk = [path(rrect(450, 380, 690, 560, 14, 4), closed=True, fill=INK, width=8),
          path(ellipse(570, 380, 70, 80, 180, 360, 20), width=22),
          dot(570, 450, 20, col=BG), path([(570, 460), (570, 510)], width=14, color=BG)]
    tm(lk, 7.6)
    gm(lk, [(0, 60)], at=7.6, dur=0.4, ease="out")
    for e in lk:
        e["y" if "y" in e else "y"] = e.get("y")
    lb = text("same rule, different trouble", 960, 790, 60, at=11.2)
    scene("p031", [g, ch, sw, sw2, lk, lb])
    for e in lk:
        pass


# ------------------------------------------------------------------ PAYOFF
def p032():
    cl = Crossing(520, 520, 0.55, row_len=520, col_up=280, col_down=260)
    cr = Crossing(1400, 520, 0.55, row_len=520, col_up=280, col_down=260)
    w1, w2 = cl.wires(at=0.4, dur=0.4), cr.wires(at=0.4, dur=0.4)
    h1 = cl.run_hop(3.6, 1.0, hop_dur=0.7, r=48, t0=1.0)
    c1 = [path(rrect(420, 700, 620, 830, 10, 3), closed=True, fill=BG, width=7, at=6.0), text("10", 520, 765, 64, at=6.3)]
    fing = finger(1400, 100, at=8.0)
    gm(fing, [(0, 330)], at=8.2, dur=1.0, ease="out")
    h2 = cr.run_hop(9.6, 0.9, hop_dur=0.7, r=48, r_land=26, t0=1.0)
    c2 = [path(rrect(1300, 700, 1500, 830, 10, 3), closed=True, fill=BG, width=7, at=11.0), text("9", 1400, 765, 64, at=11.3, allow_overlap=True),
          circle(1400, 765, 52, at=11.8, color="accent", width=8, allow_overlap=True)]
    scene("p032", [w1, w2, h1, h2, c1, fing, c2], sfx=[{"cue": "boop", "at": 4.7}, {"cue": "boop", "at": 10.75}])


def p033():
    bt = battery(500, 480, at=0.6)
    sparks = [spark(400 + (i % 5) * 50, 430 + (i // 5) * 50, 14, at=5.6 + i * 0.1, dur=0.2, pulse=False, spin=0) for i in range(10)]
    la = text("a lot", 500, 300, 64, at=7.6)
    pp = pip(1400, 480, 80, at=10.4)
    lb = text("a little", 1400, 300, 64, at=11.4)
    gm([pp], [(0, -18), (0, 0), (0, -18), (0, 0)], at=12.0, dur=1.4)
    scene("p033", [bt, sparks, la, pp, lb])


def p034():
    t1 = text("Your screen doesn't feel your touch.", 960, 260, 76, at=0.4)
    t2 = text("It feels you", 960, 420, 84, at=3.8)
    t3 = text("disturbing its electric field", 960, 540, 84, at=4.6, underline=True)
    bt = battery(300, 780, 200, 120, at=8.0)
    pp = pip(1560, 760, 56, at=9.4)
    gm(bt, [(0, -16), (0, 0), (0, -16), (0, 0)], at=9.0, dur=2.0)
    gm([pp], [(0, -16), (0, 0), (0, -16), (0, 0)], at=10.0, dur=2.0)
    scene("p034", [t1, t2, t3, bt, pp], sfx=[{"cue": "ding", "at": 4.7}])


def p035():
    sl = slab(300, 1620, 700, 770, at=0.2)
    ger = gerald(560, 330, 1.5, "down", mood="strain", at=0.6)
    gm(ger, press(250, 6, 12), at=1.0, dur=3.2, ease="linear")
    body, hat = sausage(1000, 330, 1.5, at=0.6)
    sb = body
    gm(sb, [(0, 360)], at=4.8, dur=0.4, ease="out")
    gm(hat, [(0, 360)], at=4.8, dur=0.4, ease="out")
    dip = spark(1000, 735, 34, at=5.2, dur=0.2)
    ch, _ = chip(1500, 700, 330, "shrug", at=8.0)
    bb = bubble("Told you.", 1050, 140, 1350, 230, at=11.3, size=52)
    scene("p035", [sl, ger, sb, hat, dip, ch, bb])


def p036():
    ge = gerald(300, 360, 1.2, "up", mood="smug", at=0.4)
    gm(ge, [(0, -14), (0, 0), (0, -14), (0, 0)], at=2.6, dur=2.4)
    body, hat = sausage(620, 560, 1.2, at=0.8)
    sb = body + hat
    gm(sb, [(0, -14), (0, 0), (0, -14), (0, 0)], at=3.0, dur=2.4)
    pp = pip(1000, 470, 70, at=1.2)
    gm([pp], [(0, -20), (0, 0), (0, -20), (0, 0)], at=2.8, dur=2.4)
    ch, _ = chip(1360, 600, 280, "wave", at=1.6)
    btn = box(540, 690, 940, 790, "SUBSCRIBE", 50, at=8.0, dur=0.5)
    gm([btn], [(0, 8), (0, 0)], at=9.4, dur=0.4)
    rip = circle(740, 740, 30, at=9.4, until=10.4, dur=0.8, color="accent", width=5)
    th = [path(rrect(1130, 730, 1230, 800, 10, 3), closed=True, fill=BG, width=8, at=10.8),
          path([(1150, 730), (1155, 680), (1180, 640), (1200, 650), (1195, 690), (1230, 700)], width=8, at=10.8)]
    # teaser phone tilting with a question mark
    import math

    def tilted(a, at, until):
        c = math.cos(math.radians(a)); s_ = math.sin(math.radians(a))
        pts_ = [(-70, -120), (70, -120), (70, 120), (-70, 120)]
        pp_ = [(1620 + x * c - y * s_, 700 + x * s_ + y * c) for x, y in pts_]
        return [path(pp_, closed=True, fill=BG, width=8, at=at, until=until, dur=0.05)]
    tl = tilted(0, 14.8, 15.9) + tilted(-14, 15.8, 16.6) + tilted(14, 16.5, 17.3) + tilted(0, 17.2, None)
    for e in tl[1:]:
        e["dur"] = 0.02
    q = text("?", 1620, 700, 120, color="accent", at=15.4)
    scene("p036", [ge, sb, pp, ch, btn, rip, th, tl, q], sfx=[{"cue": "pop", "at": 10.9}])
    # put the thumbs-up and teaser clear of the end-card line-up
    S["p036"]["elements"] = [e for e in S["p036"]["elements"] if e is not None]


if __name__ == "__main__":
    for fn in sorted([v for k, v in list(globals().items()) if k.startswith("p0") and callable(v)], key=lambda f: f.__name__):
        fn()
    out = Path(__file__).resolve().parent.parent / "scenes.json"
    out.write_text(json.dumps(S, indent=1))
    print(f"{len(S)} scenes -> {out}")
