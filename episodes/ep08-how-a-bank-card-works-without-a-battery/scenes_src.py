#!/usr/bin/env python3
"""Generates scenes.json for Episode 8 (one scene per paragraph id, from its Visual note).

    python3 scenes_src.py          # writes scenes.json next to this file

Times are seconds after the paragraph's speech starts; wd(pid, n) = the time of word n of that paragraph.
Wally = ink stickman with a cap. Rich clips: RC1 (p001-p002 shop), RC2 (p010, p012 dusk map), RC3 (p023 night street).
RC4 (phone and token) was dropped: flat W8 + A8 in p028-p029 (see the improvement log).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
import stickman  # noqa: E402,F401  (must come first)
from stickman_rich import hand_xy  # noqa: E402

script = json.loads((HERE / "script.json").read_text())
timing = json.loads((HERE / "work" / "timing.json").read_text())
WORDS = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}
SEG = {s["id"]: s for s in timing["segments"]}
LIGHT = "#F7F4EC"
INK = "#222222"
SKIN = "#F1E6CF"
FOOT = 860


def wd(pid, n):
    """seconds after speech start of word n"""
    return round(SEG[pid]["speech"] * n / WORDS[pid], 2)


def dur(pid):
    return SEG[pid]["duration"]


def el(type_, **kw):
    kw["type"] = type_
    return kw


def prop(kind, x, y, at=0, until=None, **kw):
    e = {"type": "prop", "kind": kind, "at": at}
    if x is not None:           # tags use xy instead of x,y
        e["x"], e["y"] = x, y
    if until is not None:
        e["until"] = until
    e.update(kw)
    return e


def wally(x, pose, at=0, until=None, h=360, y=FOOT, rich=False, props=("cap",), swap=True, **kw):
    e = {"type": "stickman", "x": x, "y": y, "h": h, "pose": pose, "props": list(props), "at": at, "shadow": rich}
    if rich:
        e["head_fill"] = SKIN
        e["big_eyes"] = True
    if swap and at:           # pose swaps should not re-run the draw-in pop
        e["dur"] = 0.01
    if until is not None:
        e["until"] = until
    e.update(kw)
    return e


def mv(to, at, d, smooth=False, ease="inout", **kw):
    m = {"to": list(to), "at": at, "dur": d, "ease": ease}
    if smooth:
        m["smooth"] = True
    m.update(kw)
    return m


def label(text, x, y, at=0, until=None, size=44, to=None, color="ink", **kw):
    e = {"type": "label", "text": text, "x": x, "y": y, "size": size, "at": at, "color": color}
    if to:
        e["to"] = list(to)
    if until is not None:
        e["until"] = until
    e.update(kw)
    return e


def text(t, x, y, at=0, until=None, size=64, color="ink", **kw):
    e = {"type": "text", "text": t, "x": x, "y": y, "size": size, "at": at, "color": color}
    if until is not None:
        e["until"] = until
    e.update(kw)
    return e


def path(points, at=0, until=None, color="ink", width=8, dur_=0.5, **kw):
    e = {"type": "path", "points": [list(p) for p in points], "color": color, "width": width, "at": at, "dur": dur_}
    if until is not None:
        e["until"] = until
    e.update(kw)
    return e


def counter(at=0, color="ink", flash=None, fill="#FCFAF5", pid=None, text_="batteries found: 0", out="ink", until=None):
    """The running gag plaque, top right. flash = (t0, t1): the plaque outline turns orange for a second."""
    base = {"type": "prop", "kind": "tag", "xy": [1440, 46, 1840, 108], "text": text_, "size": 38, "fill": fill, "color": color,
            "outline": out, "at": at, "allow_overlap": False}
    if until is not None:
        base["until"] = until
    if not flash:
        return [base]
    a, b = flash
    first = dict(base, until=a)
    mid = dict(base, outline="accent", width=8, at=a, until=b, dur=0.01, color="accent" if color == "ink" else color)
    last = dict(base, at=b, dur=0.01)
    if until is not None:
        last["until"] = until
    return [first, mid, last]


def wiggle_ring(x, y, r0, r1, at, d, until=None, color="muted", width=5):
    e = {"type": "circle", "x": x, "y": y, "r": r0, "color": color, "width": width, "at": at, "dur": 0.4,
         "move": {"to": [x, y], "at": at + 0.2, "dur": d, "r_to": r1, "ease": "out"}}
    if until is not None:
        e["until"] = until
    return e


def sfx(*cues):
    out = []
    for c in cues:
        out.append(c)
    return out


S = {}

# ============================================================== chapter 1
# ---- p001  RC1 part 1: shop, title card, Wally walks in, counter appears
pid = "p001"
S[pid] = {"elements": [
    el("scene_bg", preset="shop"),
    prop("cat", 1660, 540, at=0.3, r=62, clip_y=642, mood="smile"),
    prop("terminal", 1380, 652, at=0.3, w=190),
    wally(170, "stand", rich=True, until=2.2, at=0.3, swap=False),
    wally(170, "walk", at=2.2, until=5.2, rich=True, move=mv((1060, FOOT), 2.2, 3.0)),
    wally(1060, "stand", at=5.2, until=wd(pid, 25), rich=True),
    wally(1060, "think", at=wd(pid, 25), rich=True, mood="none"),
    el("title_card", text="THE CARD WITH NO\nBATTERY", highlight="BATTERY", x=960, y=250, size=88, at=0.7, until=3.4, dur=0.3),
    prop("bubble", 760, 360, at=wd(pid, 30), text="hidden battery?", size=40, tail=[1020, 490], fill="#FCFAF5"),
    *counter(at=wd(pid, 20), pid=pid),
], "sfx": [{"cue": "whoosh", "at": 2.2, "gain": -2}]}

# ---- p002  RC1 part 2: reach, tap, beep, smoke, caption, big eyes at the camera
pid = "p002"
WX = 1060
reach = {"x": WX, "y": FOOT, "h": 360, "pose": "reach"}
tapp = {"x": WX, "y": FOOT, "h": 360, "pose": "tap"}
hr = hand_xy(reach)
ht = hand_xy(tapp)
t_tap, t_beep = wd(pid, 13.5), wd(pid, 16)
S[pid] = {"elements": [
    el("scene_bg", preset="shop"),
    prop("cat", 1660, 540, r=62, clip_y=642, mood="smile", until=t_beep),
    prop("cat", 1660, 540, r=62, clip_y=642, mood="surprised", at=t_beep, dur=0.01),
    prop("terminal", 1380, 652, w=190, until=t_beep),
    prop("terminal", 1380, 652, w=190, screen="ok", at=t_beep, dur=0.01),
    wally(WX, "reach", rich=True, until=t_tap, at=0.01),
    prop("card", hr[0] + 18, hr[1] - 4, w=130, until=t_tap, loop=True),
    wally(WX, "tap", rich=True, at=t_tap, until=wd(pid, 22)),
    prop("card", ht[0] + 22, ht[1] + 2, w=130, at=t_tap, until=wd(pid, 22), loop=True, dur=0.01),
    wally(WX, "surprised", rich=True, at=wd(pid, 22), look="camera"),
    prop("tick", 1380, 420, at=t_beep + 0.1, r=34),
    el("smoke", x=1660, y=470, r=62, at=t_beep + 0.15, dur=1.4),
    el("caption_word", text="Beep.", x=1230, y=282, size=120, at=t_beep + 0.1, until=t_beep + 3.0, dur=0.3),
    *counter(pid=pid),
], "sfx": [{"cue": "tap", "at": t_tap}, {"cue": "beep", "at": t_beep, "gain": -2}, {"cue": "pop", "at": t_beep + 0.2}]}

# ---- p003  battery hunt, picture P1 (code-drawn), magnifier sweep, counter flash, shrug
pid = "p003"
WX = 800
reachA = {"x": WX, "y": FOOT, "h": 360, "pose": "reach"}
hh = hand_xy(reachA)
lens0 = (hh[0] - 100, hh[1] - 100)
sweep = [[60, -30], [150, -10], [60, -30], [0, 0]]
sw = {"via": [[WX + a, FOOT + b] for a, b in sweep], "at": wd(pid, 17), "dur": 8.0, "smooth": False}
lens_sw = {"via": [[lens0[0] + a, lens0[1] + b] for a, b in sweep], "at": wd(pid, 17), "dur": 8.0, "smooth": False}
S[pid] = {"elements": [
    wally(WX, "think", until=wd(pid, 17)),
    wally(WX, "reach", at=wd(pid, 17), until=wd(pid, 44), move=sw),
    wally(WX, "shrug", at=wd(pid, 44), mood="meh"),
    {"type": "image", "path": "work/images/card-xray.png", "x": 1390, "y": 430, "w": 720, "tone": "natural",
     "caption": "Inside a card: just a chip and a loop of wire", "at": wd(pid, 6), "dur": 0.8},
    prop("magnifier", lens0[0], lens0[1], r=62, at=wd(pid, 17), until=wd(pid, 44), move=lens_sw),
    {"type": "circle", "x": 1166, "y": 430, "r": 74, "color": "accent", "width": 8, "at": wd(pid, 31), "dur": 0.6},
    path([(1060, 233), (1720, 233), (1720, 627), (1060, 627), (1060, 233)], at=wd(pid, 37), color="accent", width=7, dur_=1.8),
    *counter(flash=(wd(pid, 46), wd(pid, 48.5)), pid=pid),
], "sfx": [{"cue": "scratch", "at": wd(pid, 27.5)}]}

# ---- p004  meet Zip
pid = "p004"
S[pid] = {"elements": [
    wally(330, "point_right", until=wd(pid, 22)),
    wally(330, "stand", at=wd(pid, 22)),
    prop("terminal", 760, 700, at=0.3, w=220),
    prop("card", 1560, 600, at=0.3, w=250, loop=True),
    label("terminal", 760, 770, at=0.6, size=40),
    label("card", 1560, 720, at=0.6, size=40),
    prop("zip", 760, 400, at=wd(pid, 22), w=150, move=mv((760, 320), wd(pid, 23), 0.5, ease="out")),
    path([(900, 480), (1080, 380), (1300, 380), (1440, 520)], at=wd(pid, 40), color="accent", width=6, dur_=1.5),
    path([(1440, 640), (1300, 700), (1080, 700), (920, 620)], at=wd(pid, 46), color="accent", width=6, dur_=1.5),
    *counter(pid=pid),
], "sfx": []}

# ---- p005  three icons: no plug, no thief, terminal glow
pid = "p005"
S[pid] = {"elements": [
    wally(330, "cheer"),
    prop("plug", 800, 480, at=wd(pid, 7), w=170),
    prop("cross", 880, 400, at=wd(pid, 11), r=44),
    {"type": "stickman", "x": 1180, "y": 700, "h": 300, "pose": "stand", "props": ["hoodie", "mask"], "head_fill": SKIN,
     "big_eyes": True, "at": wd(pid, 14)},
    prop("cross", 1290, 470, at=wd(pid, 19), r=44),
    prop("terminal", 1600, 700, at=wd(pid, 22), w=240),
    prop("terminal", 1600, 700, at=wd(pid, 27), w=240, glow=True, dur=0.4),
    *counter(pid=pid),
]}

# ============================================================== chapter 2
# ---- p006  A1: terminal cutaway, coil, alternating arrows, field rings
pid = "p006"
CX, CY = 1080, 470
S[pid] = {"elements": [
    wally(330, "stand"),
    prop("terminal", CX, 790, w=440, at=0.3),
    prop("coil", CX, 372, r=125, squash=0.3, at=wd(pid, 6), dur=0.8),
    el("arrow", **{"from": [CX - 200, 372], "to": [CX + 200, 372], "color": "accent", "width": 10, "at": wd(pid, 25), "until": wd(pid, 29)}),
    el("arrow", **{"from": [CX + 200, 372], "to": [CX - 200, 372], "color": "accent", "width": 10, "at": wd(pid, 29), "until": wd(pid, 33)}),
    wiggle_ring(CX, 372, 190, 300, wd(pid, 40), 1.6, until=wd(pid, 40) + 2.3),
    wiggle_ring(CX, 372, 190, 300, wd(pid, 43), 1.6, until=wd(pid, 43) + 2.3),
    wiggle_ring(CX, 372, 190, 300, wd(pid, 46), 1.6),
    label("13.56 million wiggles a second", CX, 850, at=wd(pid, 32), size=46),
    *counter(pid=pid),
], "sfx": [{"cue": "hum", "at": wd(pid, 14), "gain": -3}]}

# ---- p007  magnets in a thought bubble, then coil rings, Zip is born
pid = "p007"
S[pid] = {"elements": [
    wally(330, "think"),
    el("circle", x=980, y=430, r=230, color="muted", width=5, at=wd(pid, 2), until=wd(pid, 23)),
    prop("magnet", 880, 430, at=wd(pid, 3), until=wd(pid, 23), w=170, move=mv((850, 430), wd(pid, 8), 0.8)),
    prop("magnet", 1080, 430, at=wd(pid, 3), until=wd(pid, 23), w=170, flip=True, move=mv((1110, 430), wd(pid, 8), 0.8)),
    el("arrow", **{"from": [860, 520], "to": [800, 520], "color": "accent", "width": 8, "head": 24, "at": wd(pid, 8.5), "until": wd(pid, 23)}),
    el("arrow", **{"from": [1100, 520], "to": [1160, 520], "color": "accent", "width": 8, "head": 24, "at": wd(pid, 8.5), "until": wd(pid, 23)}),
    prop("terminal", 1200, 790, w=360, at=wd(pid, 23)),
    prop("coil", 1200, 520, r=100, squash=0.3, at=wd(pid, 23)),
    wiggle_ring(1200, 520, 150, 300, wd(pid, 25), 1.8, until=wd(pid, 25) + 2.4),
    wiggle_ring(1200, 520, 150, 300, wd(pid, 28), 1.8, until=wd(pid, 28) + 2.4),
    prop("zip", 1200, 520, at=wd(pid, 34), w=120, move=mv((1450, 500), wd(pid, 36), 2.2, smooth=True)),
    *counter(pid=pid),
]}

# ---- p008  Wi-Fi crossed out, 22 m wave vs a few cm, small rings remain
pid = "p008"
import math as _m
wave = [(560 + i * 20, 470 + 80 * _m.sin(i * 20 / 700 * 2 * _m.pi)) for i in range(0, 62)]
S[pid] = {"elements": [
    wally(330, "stand", until=wd(pid, 38)),
    prop("wifi", 1100, 520, r=170, at=wd(pid, 6), until=wd(pid, 16)),
    prop("cross", 1100, 380, at=wd(pid, 12), until=wd(pid, 16), r=70),
    path(wave, at=wd(pid, 16), until=wd(pid, 38), width=8, dur_=3.5),
    label("22 metres", 910, 320, at=wd(pid, 25), until=wd(pid, 38), size=46),
    prop("card", 1560, 690, at=wd(pid, 30), until=wd(pid, 38), w=140),
    path([(1480, 770), (1480, 790), (1640, 790), (1640, 770)], at=wd(pid, 33), until=wd(pid, 38), width=6),
    label("a few centimetres", 1560, 850, at=wd(pid, 33), until=wd(pid, 38), size=36),
    wally(900, "think", at=wd(pid, 38), flip=False),
    prop("terminal", 1400, 700, at=wd(pid, 38), w=220),
    el("circle", x=1400, y=520, r=120, color="muted", width=5, at=wd(pid, 39)),
    el("circle", x=1400, y=520, r=190, color="muted", width=5, at=wd(pid, 40)),
    el("circle", x=1400, y=520, r=260, color="muted", width=5, at=wd(pid, 41)),
    *counter(pid=pid),
]}

# ---- p009  W3: hand over the terminal, hair shivers, tick; Ep1 power-plant callback
pid = "p009"
S[pid] = {"elements": [
    wally(880, "reach", props=("hair",), shiver=True),
    prop("terminal", 1220, 800, w=250, at=0.3),
    wiggle_ring(1220, 610, 100, 190, wd(pid, 6), 1.4, until=wd(pid, 6) + 2.0),
    wiggle_ring(1220, 610, 100, 190, wd(pid, 9), 1.4, until=wd(pid, 9) + 2.0),
    wiggle_ring(1220, 610, 100, 190, wd(pid, 12), 1.4, until=wd(pid, 12) + 2.0),
    prop("tick", 740, 360, at=wd(pid, 15), r=40),
    prop("plant", 1650, 480, at=wd(pid, 30), until=wd(pid, 47), w=260),
    label("Episode 1: power plants", 1650, 570, at=wd(pid, 30), until=wd(pid, 47), size=34),
    *counter(pid=pid),
]}

# ============================================================== chapter 3
# ---- p010  RC2 part 1: dusk map, city ring road, electron figures, Zip crosses the gap, "induction"
pid = "p010"
RING = [(330, 280), (1330, 280), (1330, 760), (330, 760)]
RING_IN = RING
S[pid] = {"elements": [
    el("scene_bg", preset="dusk_map"),
    path(RING + [RING[0]], width=40, color="#9AA7C6", at=0.2, dur_=0.3),
    path(RING + [RING[0]], width=4, color=LIGHT, at=0.2, dur_=0.3),
    prop("house", 830, 700, w=300, at=0.3),
    {"type": "orbit", "points": RING_IN, "n": 6, "r": 30, "speed": 0, "fig": True, "at": 0.4, "until": wd(pid, 28)},
    {"type": "orbit", "points": RING_IN, "n": 6, "r": 30, "speed": 360, "fig": True, "at": wd(pid, 28), "dur": 0.01},
    prop("terminal", 170, 700, w=140, at=0.3, glow=True),
    prop("zip", 200, 520, at=wd(pid, 2), w=140, move=mv((560, 520), wd(pid, 3), 1.2, ease="out"), until=wd(pid, 28)),
    prop("zip", 560, 520, at=wd(pid, 28), w=140, dur=0.01, move=mv((830, 520), wd(pid, 30), 1.0)),
    wally(1740, "think", rich=True, h=320),
    el("title_card", text="FOUR CENTIMETRES", highlight="CENTIMETRES", x=960, y=140, size=80, at=0.6, until=3.5, dur=0.3, dark=True),
    label("induction", 830, 845, at=wd(pid, 50), size=52, color=LIGHT),
    *counter(color=LIGHT, fill="#2E3850", out="#F7F4EC", pid=pid),
], "sfx": []}

# ---- p011  A3 part 1: back-and-forth dots, one-way gate flips them
pid = "p011"
LOOP = [(600, 520), (1700, 520), (1700, 740), (600, 740)]
S[pid] = {"elements": [
    wally(330, "point_right"),
    path([(600, 520), (1090, 520)], width=7, at=0.3),
    path([(1090, 470), (1090, 570), (1190, 520), (1090, 470)], width=7, at=wd(pid, 22)),
    path([(1200, 470), (1200, 570)], width=7, at=wd(pid, 22)),
    path([(1200, 520), (1700, 520), (1700, 740), (600, 740), (600, 520)], width=7, at=0.3),
    {"type": "orbit", "points": LOOP, "n": 6, "r": 13, "osc": True, "rate": 1.1, "at": 0.6, "until": wd(pid, 32)},
    {"type": "orbit", "points": LOOP, "n": 7, "r": 13, "speed": 300, "at": wd(pid, 32), "dur": 0.01},
    label("one-way gate", 1145, 400, at=wd(pid, 26), size=42, to=(1145, 460)),
    *counter(pid=pid),
]}

# ---- p012  RC2 part 2: bucket fills, chip wakes, smoke, "Zap."
pid = "p012"
t_wake = wd(pid, 34)
S[pid] = {"elements": [
    el("scene_bg", preset="dusk_map"),
    path(RING + [RING[0]], width=40, color="#9AA7C6", at=0),
    path(RING + [RING[0]], width=4, color=LIGHT, at=0),
    prop("house", 830, 700, w=300, until=t_wake),
    prop("house", 830, 700, w=300, lit=True, at=t_wake, dur=0.3),
    {"type": "orbit", "points": RING_IN, "n": 6, "r": 30, "speed": 360, "fig": True, "at": 0},
    {"type": "bar", "xy": [1440, 330, 1530, 640], "f0": 0.0, "f1": 1.0, "at": wd(pid, 12), "dur": wd(pid, 30) - wd(pid, 12)},
    label("capacitor", 1485, 700, at=wd(pid, 8), size=42, color=LIGHT),
    wally(1740, "surprised", rich=True, h=320, at=t_wake, until=None),
    wally(1740, "think", rich=True, h=320, until=t_wake, swap=False),
    el("smoke", x=925, y=372, r=50, at=wd(pid, 36), dur=1.6),
    el("caption_word", text="Zap.", x=1620, y=215, size=130, at=wd(pid, 36), until=wd(pid, 36) + 3.2, dur=0.3),
    *counter(color=LIGHT, fill="#2E3850", out="#F7F4EC", pid=pid),
], "sfx": [{"cue": "chargeup", "at": wd(pid, 18), "gain": -2}, {"cue": "ding", "at": t_wake}]}

# ---- p013  P3 picture (code-drawn charger coil) + phone-on-pad icon
pid = "p013"
S[pid] = {"elements": [
    wally(330, "point_right"),
    {"type": "image", "path": "work/images/charger-coil.png", "x": 1120, "y": 440, "w": 640, "tone": "natural",
     "caption": "Same trick: a coil in a charger", "at": wd(pid, 3), "dur": 0.8},
    prop("phone", 1690, 330, at=wd(pid, 16), w=130, move=mv((1690, 470), wd(pid, 16) + 0.5, 1.0, ease="out")),
    *counter(pid=pid),
]}

# ---- p014  W4 + A4: slide the card in, lamp lights, pull away, strength bar
pid = "p014"
TX, TB = 1300, 780
XA, XB = 460, 840
ph = {"x": XA, "y": FOOT, "h": 360, "pose": "reach"}
hh = hand_xy(ph)
dx_ = XB - XA
t0, t1 = wd(pid, 29), wd(pid, 29) + 2.4
t2, t3 = wd(pid, 38), wd(pid, 38) + 2.4


def carrier(x, at, until, move_to=None, mat=None, md=2.4, lamp_on=False):
    pe = wally(x, "reach", at=at, until=until, swap=bool(at))
    hx, hy = hand_xy(dict(ph, x=x))
    ce = prop("card", hx + 20, hy - 4, w=130, at=at, until=until, loop=True, dur=0.01 if at else 0.5)
    le = prop("lamp", hx + 20, hy - 112, at=at, until=until, r=26, on=lamp_on, dur=0.01 if at else 0.5)
    if move_to is not None:
        for e_ in (pe, ce, le):
            e_["move"] = mv((e_["x"] + move_to - x, e_["y"]), mat, md)
    return [pe, ce, le]


S[pid] = {"elements": [
    prop("terminal", TX, TB, w=250, at=0.3),
    el("circle", x=TX, y=TB - 235, r=300, color="muted", width=5, at=wd(pid, 11), dur=0.8),
    *carrier(XA, 0, t0 + 0.02),
    *carrier(XA, t0, t1 + 0.02, move_to=XB, mat=t0 + 0.01),
    *carrier(XB, t1, t2 + 0.02, lamp_on=True),
    *carrier(XB, t2, t3 + 0.02, move_to=XA, mat=t2 + 0.01),
    *carrier(XA, t3, None),
    {"type": "bar", "xy": [1720, 300, 1780, 640], "f0": 1.0, "f1": 0.1, "at": wd(pid, 11), "dur": 9.0},
    label("field strength", 1750, 700, at=wd(pid, 11), size=34),
    label("about 4 cm", 840, 330, at=wd(pid, 19), size=44, to=(1005, 470)),
    *counter(pid=pid),
], "sfx": [{"cue": "bzzt", "at": t2 + 0.8, "gain": -2}]}

# ============================================================== chapter 4
# ---- p015  the card cannot talk
pid = "p015"
WX = 520
rA = {"x": WX, "y": FOOT, "h": 360, "pose": "reach"}
hh = hand_xy(rA)
S[pid] = {"elements": [
    wally(WX, "reach", mood="meh"),
    prop("card", hh[0] + 90, hh[1] - 10, w=250, face=True, at=0.4),
    prop("bubble", 1000, 330, text="...", size=64, tail=[hh[0] + 100, hh[1] - 80], at=wd(pid, 17)),
    prop("terminal", 1560, 760, w=230, at=wd(pid, 22)),
    prop("zip", 1560, 400, at=wd(pid, 24), w=130, mood="smile"),
    path([(hh[0] + 260, hh[1] - 10), (1200, 560), (1420, 440)], at=wd(pid, 27), color="accent", width=6, dur_=1.4),
    *counter(pid=pid),
]}

# ---- p016  A5 load modulation: toggling switch, reader bar dips, Zip squeezed
pid = "p016"
T_COIL, C_COIL = (640, 450), (1340, 450)
iv = []
t = wd(pid, 10)
while t + 1.2 < dur(pid) - 1.0 and len(iv) < 7:
    iv.append((round(t, 2), round(t + 1.2, 2)))
    t += 2.4
els = [
    wally(250, "stand", h=320),
    prop("coil", T_COIL[0], T_COIL[1], r=130, squash=0.8, at=0.3),
    prop("coil", C_COIL[0], C_COIL[1], r=130, squash=0.8, at=0.3),
    label("terminal", T_COIL[0], 270, at=0.6, size=40),
    label("card", C_COIL[0], 270, at=0.6, size=40),
    path([(1220, 640), (1300, 640)], width=7, at=wd(pid, 8)), path([(1380, 640), (1460, 640)], width=7, at=wd(pid, 8)),
    label("load", 1340, 770, at=wd(pid, 34), size=44),
]
gaps = [(0, iv[0][0])] + [(iv[i][1], iv[i + 1][0]) for i in range(len(iv) - 1)] + [(iv[-1][1], None)]
for a, b in gaps:             # switch open, bar full, Zip normal
    kw = {"at": a, "dur": 0.01 if a else 0.5}
    if b is not None:
        kw["until"] = b
    els.append(path([(1300, 640), (1370, 590)], width=7, **{"at": max(a, wd(pid, 8)), **({"until": b} if b is not None else {})}))
    els.append({"type": "bar", "xy": [570, 600, 630, 800], "f0": 0.85, "f1": 0.85, **kw})
    els.append(prop("zip", 990, 450, w=130, **kw))
for a, b in iv:               # switch closed, bar dips, Zip squeezed
    kw = {"at": a, "until": b, "dur": 0.01}
    els.append(path([(1300, 640), (1380, 640)], width=7, **kw))
    els.append({"type": "bar", "xy": [570, 600, 630, 800], "f0": 0.78, "f1": 0.78, **kw})
    els.append(prop("zip", 990, 450, w=130, squeeze=0.55, mood="surprised", **kw))
els.append(label("reader strength", 600, 850, at=wd(pid, 22), size=34))
els += counter(pid=pid)
S[pid] = {"elements": els, "sfx": [{"cue": "warble", "at": iv[0][0]}]}

# ---- p017  W5 swing
pid = "p017"
S[pid] = {"elements": [
    wally(780, "reach", until=wd(pid, 30)),
    wally(780, "smug", at=wd(pid, 30)),
    prop("swing", 1330, 300, at=0.3, len=330, amp=22),
    label("terminal", 780, 440, at=wd(pid, 34), size=44),
    label("card", 1330, 220, at=wd(pid, 39), size=44),
    el("arrow", **{"from": [1180, 560], "to": [1070, 560], "color": "accent", "width": 9, "head": 26, "at": wd(pid, 21), "until": wd(pid, 34)}),
    *counter(pid=pid),
], "sfx": [{"cue": "sproing", "at": wd(pid, 21), "gain": -2}]}

# ---- p018  A5 bits: tug pattern
pid = "p018"
bits = "TNTTNNTN"
pts = []
x0 = 700
for i, b in enumerate(bits):
    yy = 700 if b == "T" else 620
    pts += [(x0 + i * 100, yy), (x0 + i * 100 + 100, yy)]
S[pid] = {"elements": [
    wally(330, "point_right"),
    prop("terminal", 330, 440, w=190, at=0.3),
    prop("card", 1560, 300, w=230, at=0.3, loop=True),
    path(pts, at=wd(pid, 1), color="accent", width=9, dur_=5.5),
    prop("bubble", 960, 230, text="which payment app are you?", size=40, tail=[1450, 290], at=wd(pid, 22)),
    label("tug = dip", 1100, 790, at=wd(pid, 12), size=40),
    *counter(pid=pid),
]}

# ---- p019  powers / asks / listens
pid = "p019"
S[pid] = {"elements": [
    wally(330, "think"),
    prop("terminal", 1000, 760, w=300, at=0.3),
    prop("terminal", 1000, 760, w=300, glow=True, at=wd(pid, 29), dur=0.4),
    label("powers", 1500, 380, at=wd(pid, 6), size=48, to=(1170, 520)),
    label("asks", 1500, 500, at=wd(pid, 8), size=48, to=(1170, 560)),
    label("listens", 1500, 620, at=wd(pid, 11), size=48, to=(1170, 600)),
    *counter(pid=pid),
]}

# ============================================================== chapter 5
# ---- p020  the twist question
pid = "p020"
S[pid] = {"elements": [
    wally(330, "stand", until=wd(pid, 31)),
    wally(330, "surprised", at=wd(pid, 31), big_eyes=True),
    {"type": "stickman", "x": 1500, "y": 760, "h": 240, "pose": "reach", "flip": True, "props": ["hoodie", "mask"],
     "head_fill": SKIN, "big_eyes": True, "at": wd(pid, 14)},
    path([(1390, 640), (1100, 700), (700, 700)], at=wd(pid, 22), color="muted", width=5, dur_=1.5),
    text("?", 1000, 470, at=wd(pid, 16), size=300),
    el("arrow", **{"from": [850, 330], "to": [1150, 600], "color": "accent", "width": 16, "head": 1, "at": wd(pid, 33), "dur": 0.3}),
    text("no secret number", 1000, 190, at=wd(pid, 35), size=72, color="accent", dur=0.3),
    *counter(pid=pid),
], "sfx": [{"cue": "scratch", "at": wd(pid, 31)}]}

# ---- p021  A6 handshake
pid = "p021"
S[pid] = {"elements": [
    wally(210, "stand", h=300),
    prop("terminal", 560, 720, w=170, at=0.3),
    prop("bubble", 560, 220, text="amount + random number", size=36, tail=[620, 400], at=wd(pid, 5)),
    el("arrow", **{"from": [680, 600], "to": [820, 600], "color": "ink", "width": 8, "at": wd(pid, 9)}),
    el("box", xy=[830, 300, 1430, 730], color="ink", width=8, at=wd(pid, 14), dur=1.0),
    prop("tag", None, None, xy=[870, 340, 1090, 400], text="counter +1", size=34, at=wd(pid, 22)),
    prop("keybox", 960, 600, at=wd(pid, 32), w=130),
    {"type": "circle", "x": 1260, "y": 470, "r": 80, "color": "accent", "width": 8, "label": "mix", "size": 40, "at": wd(pid, 18)},
    el("arrow", **{"from": [1340, 470], "to": [1500, 440], "color": "accent", "width": 8, "at": wd(pid, 40)}),
    prop("bubble", 1640, 400, text="one-time\ncode", size=38, at=wd(pid, 41), fill="#FFF1E3"),
    *counter(pid=pid),
], "sfx": [{"cue": "lockclick", "at": wd(pid, 36)}]}

# ---- p022  A7 bank desk: same sum, codes match
pid = "p022"
s1 = wd(pid, 20)
S[pid] = {"elements": [
    wally(330, "stand"),
    prop("bank", 1680, 720, w=300, at=0.3),
    prop("keybox", 1680, 810, w=90, at=wd(pid, 12)),
    prop("tag", None, None, xy=[720, 430, 880, 490], text="7F3K", size=40, at=wd(pid, 4), move=mv((780, 430), wd(pid, 22), 0.8)),
    prop("tag", None, None, xy=[1330, 430, 1490, 490], text="7F3K", size=40, at=wd(pid, 8), move=mv((1070, 430), wd(pid, 22), 0.8)),
    prop("tick", 1005, 460, at=wd(pid, 25), r=40),
    label("match", 1005, 580, at=wd(pid, 25), size=46),
    label("same key", 1180, 800, at=wd(pid, 12), size=40),
    *counter(pid=pid),
], "sfx": [{"cue": "ding", "at": wd(pid, 25)}]}

# ---- p023  RC3: night street, the thief, a denied tap
pid = "p023"
TH_X0, TH_X1 = 780, 1400
th = {"x": TH_X0, "y": FOOT, "h": 360, "pose": "reach", "flip": True}
hth = hand_xy(th)
tt = {"x": TH_X1, "y": FOOT, "h": 360, "pose": "tap"}
htt = hand_xy(tt)
t_copy, t_run, t_tap, t_deny = wd(pid, 6), wd(pid, 12), wd(pid, 17), wd(pid, 18)
t_smoke = wd(pid, 32)


def thief(x, pose, at, until, **kw):
    e = {"type": "stickman", "x": x, "y": FOOT, "h": 360, "pose": pose, "props": ["hoodie", "mask"], "head_fill": SKIN,
         "big_eyes": True, "shadow": True, "at": at, "dur": 0.01 if at else 0.5}
    if until is not None:
        e["until"] = until
    e.update(kw)
    return e


S[pid] = {"elements": [
    el("scene_bg", preset="night"),
    wally(500, "stand", rich=True, until=wd(pid, 36), swap=False),
    wally(500, "shrug", rich=True, at=wd(pid, 36), mood="smug"),
    thief(TH_X0, "reach", 0.3, t_run, flip=True),
    prop("phone", hth[0] - 22, hth[1] - 10, w=70, at=0.3, until=t_run, screen_fill="#FFE2C2"),
    prop("tag", None, None, xy=[500, 560, 640, 610], text="7F3K", size=34, at=t_copy, until=t_run, allow_overlap=True, move=mv((590, 520), t_copy, 0.8)),
    thief(TH_X0, "walk", t_run, t_run + 3.0, move=mv((TH_X1, FOOT), t_run, 3.0)),
    thief(TH_X1, "tap", t_run + 3.0, t_smoke),
    prop("phone", htt[0] + 18, htt[1] - 4, w=70, at=t_run + 3.0, until=t_smoke, screen_fill="#FFE2C2", dur=0.01),
    prop("terminal", 1660, 700, w=200, at=0.3, until=t_deny),
    prop("terminal", 1660, 700, w=200, screen="no", at=t_deny, dur=0.01),
    prop("cross", 1660, 440, at=t_deny + 0.1, r=38),
    prop("tag", None, None, xy=[1580, 270, 1740, 330], text="7F3K", size=40, at=t_deny + 0.2, fill="#FFF1E3"),
    prop("stamp", 1660, 300, at=wd(pid, 20.5), text="USED", size=64, dur=0.35, allow_overlap=True),
    el("smoke", x=TH_X1, y=620, r=80, at=t_smoke, dur=1.8),
    el("caption_word", text="Denied.", x=1160, y=300, size=120, at=t_deny + 0.1, until=t_deny + 3.2, dur=0.3),
    el("title_card", text="THE ONE-TIME CODE", highlight="CODE", x=960, y=190, size=80, at=0.6, until=3.6, dur=0.3, dark=True),
    *counter(color=LIGHT, fill="#232A3C", out="#F7F4EC", pid=pid),
], "sfx": [{"cue": "stamp", "at": wd(pid, 20.5)}, {"cue": "bzzt", "at": t_deny, "gain": -3}]}

# ---- p024  relay attack, "copy it later: no"
pid = "p024"
S[pid] = {"elements": [
    wally(330, "shrug", mood="meh", h=340),
    prop("terminal", 800, 600, w=190, at=wd(pid, 12)),
    prop("terminal", 1600, 600, w=190, at=wd(pid, 14)),
    path([(910, 430), (1490, 430)], at=wd(pid, 23), color="muted", width=6, dur_=1.5),
    {"type": "circle", "x": 1200, "y": 430, "r": 36, "color": "ink", "width": 6, "fill": "#F7F4EC", "at": wd(pid, 28)},
    path([(1200, 430), (1200, 408)], at=wd(pid, 28), width=5), path([(1200, 430), (1216, 440)], at=wd(pid, 28), width=5),
    label("relay attack", 1200, 330, at=wd(pid, 22), size=46),
    prop("card", 1200, 570, w=120, at=wd(pid, 42), loop=True),
    prop("stamp", 1200, 780, at=wd(pid, 47), text="copy it later: no", size=52, angle=-6, dur=0.35),
    *counter(pid=pid),
]}

# ---- p025  chip wakes, Zip hops in
pid = "p025"
S[pid] = {"elements": [
    wally(1650, "cheer", h=340),
    prop("chip", 960, 450, w=330, at=0.3, awake=False, until=wd(pid, 22)),
    prop("chip", 960, 450, w=330, at=wd(pid, 22), face=True, awake=True, dur=0.3),
    prop("zip", 300, 480, at=wd(pid, 20), w=130, move=mv((660, 430), wd(pid, 22), 1.6, smooth=True)),
    *counter(pid=pid),
], "sfx": []}

# ============================================================== chapter 6
# ---- p026  W7 shop scene: coffee tap, big shopping, PIN
pid = "p026"
WX = 1010
cx_ = {"x": WX, "y": FOOT, "h": 360, "pose": "reach"}
hr = hand_xy(cx_)
t_coffee, t_pile, t_surp, t_relief = wd(pid, 5), wd(pid, 14), wd(pid, 18), wd(pid, 70)
dots = [(wd(pid, 62), 1), (wd(pid, 64), 2), (wd(pid, 66), 3), (wd(pid, 68), 4)]
els = [
    {"type": "stickman", "x": 1690, "y": 780, "h": 300, "pose": "stand", "props": ["apron"], "at": 0.3, "mood": "smile"},
    prop("desk", 1470, 860, w=560, at=0.3),
    prop("terminal", 1300, 672, w=170, at=0.3, until=t_coffee + 0.4),
    prop("terminal", 1300, 672, w=170, screen="ok", at=t_coffee + 0.4, until=t_pile, dur=0.01),
    prop("terminal", 1300, 672, w=170, at=t_pile, until=wd(pid, 28), dur=0.01),
    prop("coffee", 1450, 668, at=0.8, until=t_pile, w=90),
    wally(WX, "reach", until=t_surp, props=("cap",)),
    prop("card", hr[0] + 18, hr[1] - 4, w=120, until=t_pile, loop=True),
    prop("tick", 1300, 440, at=t_coffee + 0.5, until=t_pile, r=34),
    prop("pile", 1500, 380, at=t_pile, w=230, move=mv((1500, 668), t_pile, 0.5, ease="out")),
    wally(WX, "surprised", at=t_surp, until=t_relief),
    wally(WX, "smile" if False else "stand", at=t_relief),
    prop("terminal", 1300, 672, w=170, screen="pin", dots=0, at=wd(pid, 28), until=dots[0][0], dur=0.01),
]
for i, (a, n) in enumerate(dots):
    b = dots[i + 1][0] if i + 1 < len(dots) else t_relief
    els.append(prop("terminal", 1300, 672, w=170, screen="pin", dots=n, at=a, until=b, dur=0.01))
els.append(prop("terminal", 1300, 672, w=170, screen="ok", at=t_relief, dur=0.01))
els.append(prop("tick", 1300, 440, at=t_relief + 0.1, r=34))
els += counter(pid=pid)
S[pid] = {"elements": els, "sfx": [{"cue": "beep", "at": t_coffee + 0.4, "gain": -2}]}

# ---- p027  short range bubble, BLOCKED stamp
pid = "p027"
WX = 640
rr = {"x": WX, "y": FOOT, "h": 360, "pose": "reach"}
hh = hand_xy(rr)
tb = wd(pid, 30)
S[pid] = {"elements": [
    wally(WX, "reach", until=tb),
    prop("card", hh[0] + 18, hh[1] - 4, w=130, loop=True, until=tb),
    el("circle", x=hh[0] + 18, y=hh[1] - 4, r=210, color="accent", width=6, at=wd(pid, 12), until=tb),
    label("about 4 cm", hh[0] + 18, 330, at=wd(pid, 13), until=tb, size=46),
    {"type": "stickman", "x": 1500, "y": FOOT, "h": 340, "pose": "shrug", "mood": "meh", "at": wd(pid, 18), "until": tb},
    wally(WX, "stand", at=tb),
    prop("card", 1250, 520, w=360, at=tb, loop=True),
    prop("stamp", 1250, 540, at=wd(pid, 39), text="BLOCKED", size=84, dur=0.35, allow_overlap=True),
    *counter(pid=pid),
], "sfx": [{"cue": "stamp", "at": wd(pid, 39)}]}

# ---- p028  W8: tap a phone, then the number is covered by the token (flat version, RC4 dropped)
pid = "p028"
WX = 330
rp = {"x": WX, "y": FOOT, "h": 360, "pose": "reach"}
hp = hand_xy(rp)
tA = wd(pid, 17)
S[pid] = {"elements": [
    wally(WX, "reach", until=tA),
    prop("phone", hp[0] + 22, hp[1] - 6, w=100, until=tA),
    prop("terminal", 640, 780, w=210, until=tA, at=0.3),
    prop("tick", 640, 540, at=wd(pid, 9), until=tA, r=34),
    wally(WX, "point_right", at=tA),
    prop("phone", 1150, 470, w=270, at=tA, text="5421 8870", size=30, dur=0.5),
    prop("tag", None, None, xy=[1030, 250, 1270, 320], text="TOKEN", size=44, at=wd(pid, 25), fill="#FF7A1A", color="#FFFFFF",
         outline="#222222", allow_overlap=True, move=mv((1030, 440), wd(pid, 26), 1.0, ease="out")),
    prop("chip", 1150, 640, w=90, at=wd(pid, 39)),
    label("secure chip", 1560, 640, at=wd(pid, 40), size=42, to=(1215, 640)),
    *counter(pid=pid),
]}

# ---- p029  A8: token goes to the shop, the real number stays at the bank
pid = "p029"
S[pid] = {"elements": [
    wally(330, "stand"),
    prop("phone", 780, 520, w=170, at=0.3),
    prop("tag", None, None, xy=[700, 470, 860, 520], text="token", size=36, at=wd(pid, 5), fill="#FF7A1A", color="#FFFFFF", allow_overlap=True),
    prop("terminal", 1200, 700, w=210, at=wd(pid, 3)),
    el("arrow", **{"from": [900, 500], "to": [1090, 500], "color": "accent", "width": 8, "at": wd(pid, 6)}),
    label("token + one-time code", 1100, 410, at=wd(pid, 8), size=36),
    prop("bank", 1660, 760, w=300, at=wd(pid, 14)),
    prop("tag", None, None, xy=[1540, 640, 1780, 700], text="real number", size=34, at=wd(pid, 15), allow_overlap=True),
    prop("keybox", 1660, 390, w=90, at=wd(pid, 16)),
    *counter(pid=pid),
]}

# ============================================================== chapter 7
# ---- p030  replay montage, three panels
pid = "p030"
P = [(100, 250, 600, 700), (640, 250, 1140, 700), (1180, 250, 1680, 700)]
S[pid] = {"elements": [
    wally(1790, "stand", h=260),
    el("box", xy=list(P[0]), width=6, at=wd(pid, 4)),
    prop("coil", 350, 560, r=120, squash=0.35, at=wd(pid, 5)),
    prop("zip", 350, 400, at=wd(pid, 10), w=120, move=mv((350, 360), wd(pid, 11), 0.6, ease="out")),
    text("one", 350, 770, at=wd(pid, 5), size=56),
    el("box", xy=list(P[1]), width=6, at=wd(pid, 16)),
    prop("coil", 700, 560, r=55, squash=0.4, at=wd(pid, 16)),
    path([(930, 470), (1090, 470), (1090, 600), (930, 600), (930, 470)], at=wd(pid, 17), width=6),
    {"type": "orbit", "points": [(930, 470), (1090, 470), (1090, 600), (930, 600)], "n": 4, "r": 13, "speed": 260, "at": wd(pid, 21)},
    prop("zip", 760, 400, at=wd(pid, 16), w=110, move=mv((930, 400), wd(pid, 17), 1.6, ease="out")),
    text("two", 890, 770, at=wd(pid, 17), size=56),
    el("box", xy=list(P[2]), width=6, at=wd(pid, 30)),
    prop("coil", 1290, 560, r=55, squash=0.4, at=wd(pid, 30)),
    path([(1440, 470), (1600, 470), (1600, 600), (1440, 600), (1440, 470)], at=wd(pid, 30), width=6),
    prop("zip", 1370, 420, at=wd(pid, 31), w=110, squeeze=0.55, mood="surprised"),
    text("three", 1430, 770, at=wd(pid, 31), size=56),
    *counter(pid=pid),
], "sfx": []}

# ---- p031  payoff: final tap, counter flips
pid = "p031"
WX = 840
tp = {"x": WX, "y": FOOT, "h": 360, "pose": "tap"}
htp = hand_xy(tp)
t_flip = wd(pid, 12)
S[pid] = {"elements": [
    wally(WX, "tap"),
    prop("card", htp[0] + 22, htp[1] + 2, w=130, loop=True),
    prop("terminal", 1130, 700, w=240, at=0.3, until=t_flip),
    prop("terminal", 1130, 700, w=240, glow=True, screen="ok", at=t_flip, dur=0.4),
    prop("zip", 1550, 520, at=wd(pid, 14), w=150),
    *counter(until=t_flip),
    *counter(at=t_flip, text_="reader found: 1", color="accent", out="accent"),
], "sfx": [{"cue": "tap", "at": 0.4}, {"cue": "ding", "at": t_flip}]}

# ---- p032  goodbye, next-episode teaser
pid = "p032"
w1 = [(1000 + i * 12, 520 + 55 * _m.sin(i / 25 * 2 * _m.pi * 2)) for i in range(0, 41)]
w2 = [(x, 1040 - y) for x, y in w1]
S[pid] = {"elements": [
    wally(450, "wave", h=380),
    prop("headphones", 1250, 360, w=300, at=wd(pid, 12)),
    path(w1, at=wd(pid, 14), width=7, dur_=0.8),
    path(w2, at=wd(pid, 15), width=7, color="muted", dur_=0.8),
    path([(1000, 520), (1480, 520)], at=wd(pid, 16.5), width=9, color="accent", dur_=0.6),
    text("Next time: how can adding sound make things quieter?", 960, 150, at=wd(pid, 6), size=46),
], "sfx": []}

# ---- finish
order = [s["id"] for s in timing["segments"]]
missing = [p for p in order if p not in S]
assert not missing, missing
(HERE / "scenes.json").write_text(json.dumps({k: S[k] for k in order}, indent=1))
cues = sum(len(S[k].get("sfx", [])) for k in order)
print(f"wrote scenes.json: {len(order)} scenes, {cues} sfx cues")
