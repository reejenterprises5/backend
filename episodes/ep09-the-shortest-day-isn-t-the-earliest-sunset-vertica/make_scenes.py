"""Ep 9 scene generator: writes scenes.json (and the globe backgrounds in work/assets/ if missing).

Run from the repo root:  python3 episodes/ep09-*/make_scenes.py
Kept in the episode root (not work/) so it is committed and survives cleanup (Ep 8 lost its generator).

Times (`at`) are seconds after each paragraph's speech starts, taken from faster-whisper word timings of the
FINAL voice (work/words.json). Sun times come from globe.py (NOAA formulas), checked against the fact-check:
NYC sunset 4:28 pm on 8 Dec, 4:32 pm on 21 Dec, latest sunrise 7:20 am ~4 Jan; London 3:51 pm 12 Dec, 8:06 am 30 Dec.
"""
from __future__ import annotations

import json
import os
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP))
from globe import LONDON, NYC, project, render_globe, rise_set, sun_pos  # noqa: E402

REL = EP.relative_to(EP.parent.parent)          # episodes/ep09-...
LIB = Path("channel/library/photos")
DAY_MAP = Path(os.environ.get("EP9_DAY_MAP", LIB / "nasa_blue_marble_world_day.jpg"))  # env = layout tests only
NIGHT_MAP = Path(os.environ.get("EP9_NIGHT_MAP", LIB / "nasa_black_marble_world_night.jpg"))
ASSETS = REL / "work" / "assets"

INK, WHITE = "ink", "#FFFFFF"
YOU = dict(shirt="#2E86DE", pants="#3D405B", hat="beanie", hat_color="#C0392B", scarf="#E74C3C")  # Ep 6 winter "you"
FEET = 1385          # characters' feet: above the raised subtitles (~y 1420-1520) and the Shorts UI (bottom 350 px)
CREDIT = "Image: NASA"

# ---------- globe views: (lat0, lon0, cx, cy, R) in frame px
VIEW_A = (30.0, -68.0, 540, 1000, 950)     # hook: New York near the middle, day/night line through it
VIEW_B = (40.0, -38.0, 540, 1060, 760)     # New York + London


def utc(y, mo, d, h, mi):
    return datetime(y, mo, d, h, mi, tzinfo=timezone.utc)


GLOBES = {  # name: (view, UTC time)
    "g_a_dec8_1628": (VIEW_A, utc(2026, 12, 8, 21, 28)),     # NYC sunset 4:28 pm EST
    "g_b_dec8_1628": (VIEW_B, utc(2026, 12, 8, 21, 28)),
    "g_b_dec8_1705": (VIEW_B, utc(2026, 12, 8, 22, 5)),      # night creeping over NYC
    "g_b_dec21_1628": (VIEW_B, utc(2026, 12, 21, 21, 28)),   # same clock time, sun still up (sets 4:32)
    "g_b_jan4_0720": (VIEW_B, utc(2027, 1, 4, 12, 20)),      # NYC sunrise 7:20 am EST
}


def globe(name):
    path = ASSETS / f"{name}.jpg"
    if not path.exists():
        (view, when) = GLOBES[name]
        path.parent.mkdir(parents=True, exist_ok=True)
        render_globe(DAY_MAP, NIGHT_MAP, path, when, *view)
        print("globe", path)
    return str(path)


def at_view(view, place):
    x, y, vis = project(view[0], view[1], view[2], view[3], view[4], *place)
    assert vis
    return round(x), round(y)


def terminator(view, when, dusk=True):
    """Dashed day/night line (sunset side if dusk) as frame points, clipped to the visible globe and frame."""
    dec, slon = sun_pos(when)
    pts = []
    for i in range(0, 161):
        lat = -80 + i
        c = -math.tan(math.radians(lat)) * math.tan(math.radians(dec))
        if abs(c) > 1:
            continue
        lon = slon + (1 if dusk else -1) * math.degrees(math.acos(c))
        lon = (lon + 180) % 360 - 180
        x, y, vis = project(view[0], view[1], view[2], view[3], view[4], lat, lon)
        if vis and 0 <= x <= 1080 and 30 <= y <= 1560:
            pts.append([round(x, 1), round(y, 1)])
    return pts[::-1]  # north first


def bg(name, at=-0.05, dur=0.01, credit=True, **kw):
    d = dict(type="image", path=globe(name), fit="cover", at=at, dur=dur, **kw)
    if credit:  # not on a globe that cross-fades over another (its tag would show half-faded)
        d.update(credit=CREDIT, credit_pos="tr")
    return d


def full(fill, opacity, at=-0.05, dur=0.01, **kw):
    return dict(type="poly", points=[[0, 0], [1080, 0], [1080, 1920], [0, 1920]], fill=fill, fill_opacity=opacity,
                at=at, dur=dur, **kw)


def caption(text, y, at, size=92, **kw):
    return dict(type="text", text=text, x=540, y=y, size=size, color=WHITE, font="sans", stroke=INK,
                stroke_width=kw.pop("stroke_width", max(5, round(size * 0.08))), at=at, dur=kw.pop("dur", 0.35), **kw)


def person(x, at, **kw):
    d = dict(type="cartoon_person", x=x, y=FEET, h=kw.pop("h", 420), at=at, dur=kw.pop("dur", 0.4), **YOU)
    d.update(kw)
    return d


def pin(x, y, at, **kw):
    d = dict(type="pin", x=x, y=y, size=kw.pop("size", 96), color=WHITE, label_size=kw.pop("label_size", 56), at=at,
             dur=kw.pop("dur", 0.5))
    d.update(kw)
    return d


def x_stamp(cx, cy, s, at):
    """Big white X (two ink-outlined bars) that stamps in."""
    w = s * 0.07
    els = []
    for sgn in (1, -1):
        a = (cx - s / 2, cy - sgn * s / 2)
        b = (cx + s / 2, cy + sgn * s / 2)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / L * w, (b[0] - a[0]) / L * w
        els.append(dict(type="poly", points=[[round(a[0] + nx, 1), round(a[1] + ny, 1)], [round(b[0] + nx, 1), round(b[1] + ny, 1)],
                                             [round(b[0] - nx, 1), round(b[1] - ny, 1)], [round(a[0] - nx, 1), round(a[1] - ny, 1)]],
                        fill=WHITE, color=INK, width=7, at=at, dur=0.12))
    return els


def window(x0, y0, x1, y1, at):
    """Cartoon window with a sunset sky, setting sun and a city skyline (the 'you' watches the sunset)."""
    els = []
    sky = ["#1D2B53", "#3B3F78", "#6A4C8C", "#B2617F", "#E98A6B", "#F6B26B"]
    hgt = (y1 - y0) / len(sky)
    for i, c in enumerate(sky):
        els.append(dict(type="poly", points=[[x0, y0 + i * hgt], [x1, y0 + i * hgt], [x1, y1], [x0, y1]], fill=c, at=at, dur=0.01))
    hy = y1 - 60
    els.append(dict(type="sun", x=x0 + (x1 - x0) * 0.62, y=hy, r=52, rays=0, spin=0, at=at, dur=0.01))
    sky_pts = [[x0, y1], [x0, hy - 30], [x0 + 50, hy - 30], [x0 + 50, hy - 75], [x0 + 105, hy - 75], [x0 + 105, hy - 20],
               [x0 + 150, hy - 20], [x0 + 150, hy - 110], [x0 + 200, hy - 110], [x0 + 200, hy - 10],
               [x1 - 120, hy - 10], [x1 - 120, hy - 55], [x1 - 60, hy - 55], [x1 - 60, hy - 25], [x1, hy - 25], [x1, y1]]
    els.append(dict(type="poly", points=sky_pts, fill="#1A1A2E", at=at, dur=0.01))
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    els.append(dict(type="path", points=[[mx, y0], [mx, y1]], color="#F7F4EC", width=12, at=at, dur=0.01))
    els.append(dict(type="path", points=[[x0, my], [x1, my]], color="#F7F4EC", width=12, at=at, dur=0.01))
    els.append(dict(type="path", points=[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], color="#F7F4EC", width=18, at=at, dur=0.01))
    return els


def door(x0, ground, at, home=False):
    """Flat building front with an open, lit doorway (office; home = brick + roof + blue door)."""
    wall = "#C8775A" if home else "#AEB8C6"
    leaf = "#2E86DE" if home else "#6D4C41"
    x1, top = x0 + 330, ground - 440
    dx0, dx1, dtop = x0 + 85, x0 + 255, ground - 330
    els = [dict(type="poly", points=[[x0, top], [x1, top], [x1, ground], [x0, ground]], fill=wall, color=INK, width=6, at=at, dur=0.01)]
    if home:
        els.append(dict(type="poly", points=[[x0 - 25, top], [x0 + 165, top - 120], [x1 + 25, top]], fill="#7B3F2B", color=INK, width=6, at=at, dur=0.01))
        for bx in range(0, 4):  # a few bricks
            els.append(dict(type="path", points=[[x0 + 20 + bx * 80, top + 60], [x0 + 70 + bx * 80, top + 60]], color="#9E5440", width=6, at=at, dur=0.01))
    else:
        els.append(dict(type="poly", points=[[x0 + 115, top + 25], [x0 + 225, top + 25], [x0 + 225, top + 75], [x0 + 115, top + 75]], fill="#F7F4EC", color=INK, width=4, at=at, dur=0.01))
    els.append(dict(type="poly", points=[[dx0, dtop], [dx1, dtop], [dx1, ground], [dx0, ground]], fill="#FBE3A0", color=INK, width=6, at=at, dur=0.01))
    els.append(dict(type="poly", points=[[dx0, dtop], [dx0 - 55, dtop + 25], [dx0 - 55, ground - 15], [dx0, ground]], fill=leaf, color=INK, width=6, at=at, dur=0.01))
    els.append(dict(type="path", points=[[x0 - 20, ground], [x1 + 60, ground]], color=INK, width=8, at=at, dur=0.01))
    return els


# ---------- sun data (NYC, EST) for the clock
def nyc_day(y, mo, d):
    r, s = rise_set(*NYC, datetime(y, mo, d))
    return dict(date=f"{d} {['Jan', 'Dec'][mo == 12]}", rise=round(r, 4), set=round(s, 4))


def days(start, n):
    out, d = [], start
    for _ in range(n):
        out.append(nyc_day(d.year, d.month, d.day))
        d += timedelta(days=1)
    return out


DEC1, DEC8, DEC21, JAN4 = nyc_day(2026, 12, 1), nyc_day(2026, 12, 8), nyc_day(2026, 12, 21), nyc_day(2027, 1, 4)
D_DEC1_21 = days(datetime(2026, 12, 1), 21)
D_DEC8_21 = days(datetime(2026, 12, 8), 14)
D_DEC21_JAN4 = days(datetime(2026, 12, 21), 15)
D_DEC8_JAN4 = days(datetime(2026, 12, 8), 28)
ghost = lambda d: [d["rise"], d["set"]]  # noqa: E731

S = {}

# ---------- p001 Hook (speech starts 0.5 s in; first frame shows the topic)
A = VIEW_A
nyc_a = at_view(A, NYC)
S["p001"] = {"elements": [
    bg("g_a_dec8_1628", at=-0.6),
    dict(type="path", points=terminator(A, GLOBES["g_a_dec8_1628"][1]), color=WHITE, width=6, dash=[26, 18], march=30, at=-0.6, dur=0.01),
    *window(600, 1010, 990, 1345, -0.6),
    person(395, -0.6, dur=0.01, mood="happy", until=6.1),
    person(395, 6.1, dur=0.01, mood="surprised", pose="think", until=9.6),
    person(395, 9.6, dur=0.01, mood="surprised", pose="shrug"),
    pin(*nyc_a, -0.6, dur=0.01, icon="clock", hands=DEC8["set"], size=110, label="4:28 pm", label_size=68),
    caption("EARLIEST\nSUNSET?", 300, -0.6, size=110, dur=0.01, until=6.1, fade_out=0.25),
    caption("the shortest\nday?", 300, 6.15, size=110),
    pin(nyc_a[0] + 300, nyc_a[1] + 10, 6.3, icon="calendar", size=110, label="21 Dec", label_size=68),
    *x_stamp(nyc_a[0] + 300, nyc_a[1] - 110, 300, 9.62),
]}

# ---------- p002 Earliest sunset (Leaving 0, New York .76, sunset 2.48, December 3.38, at 4.4, 4:28 4.52)
B = VIEW_B
nyc_b, lon_b = at_view(B, NYC), at_view(B, LONDON)
S["p002"] = {"elements": [
    bg("g_b_dec8_1628", credit=False),
    bg("g_b_dec8_1705", at=1.0, dur=4.0, credit=False),
    # one steady credit tag for the cross-fade (an image's own tag would be covered / half-faded)
    dict(type="text", text=CREDIT, x=955, y=62, size=22, color=INK, font="sans", plate=True, at=-0.05, dur=0.01),
    *door(30, FEET, -0.05),
    person(215, -0.05, dur=0.01, pose="walk", hold="bag", hold_hand="right", until=2.1,
           move={"to": [560, FEET], "at": 0.1, "dur": 2.0, "ease": "linear"}),
    person(560, 2.1, dur=0.01, hold="bag", hold_hand="right", mood="happy"),
    pin(*nyc_b, 0.76, icon="clock", hands=DEC8["set"], label="New York", label_size=52, until=4.4),
    pin(*nyc_b, 4.4, dur=0.01, icon="clock", hands=DEC8["set"], label="New York\n4:28 pm", label_size=52),
    dict(type="clock", x=880, y=240, r=140, rise=DEC8["rise"], set=DEC8["set"], hands=DEC8["set"], at=2.48, dur=0.45),
    caption("EARLIEST: ~8 Dec", 480, 3.38, size=88),
    caption("dates vary by place", 570, 3.9, size=46, stroke_width=5),
    pin(*lon_b, 4.95, size=70, icon="clock", hands=15.85, label="London\n3:51 pm, 12 Dec", label_size=40, label_pos="below"),
]}

# ---------- p003 The puzzle (shortest day .28, sunset 1.24, later 2.66, why 3.82, shorter 4.66; ends 6.82)
S["p003"] = {"elements": [
    bg("g_b_dec21_1628"),
    *door(30, FEET, -0.05),
    person(560, -0.05, dur=0.01, hold="bag", hold_hand="right", mood="happy", until=3.8),
    person(560, 3.8, dur=0.01, pose="shrug", mood="surprised"),
    pin(*nyc_b, -0.05, dur=0.01, icon="clock", hands=DEC8["set"], until=1.24),
    pin(*nyc_b, 1.24, dur=0.01, icon="clock", hands=DEC21["set"]),
    dict(type="text", text="4:28 pm", x=nyc_b[0], y=nyc_b[1] - 200, size=60, color=WHITE, font="serif", stroke=INK,
         stroke_width=6, at=-0.05, dur=0.01, until=1.24),
    dict(type="counter", x=nyc_b[0], y=nyc_b[1] - 200, size=60, prefix="4:", suffix=" pm", **{"from": 28, "to": 32},
         color=WHITE, font="serif", stroke=INK, stroke_width=6, at=1.24, dur=1.4, ease="linear"),
    pin(nyc_b[0] + 210, nyc_b[1] + 40, -0.05, dur=0.01, icon="calendar", label="8 Dec", label_size=52, until=0.3),
    pin(nyc_b[0] + 210, nyc_b[1] + 40, 0.3, icon="calendar", label="21 Dec", label_size=52),
    dict(type="clock", x=880, y=240, r=140, rise=DEC8["rise"], set=DEC8["set"], hands=DEC8["set"], at=-0.05, dur=0.01,
         until=0.3),
    dict(type="clock", x=880, y=240, r=140, ghost=ghost(DEC8), hands=DEC21["set"], days=D_DEC8_21, show_date=False,
         at=0.3, dur=1.6, until=5.5),
    caption("LATER sunset...", 480, 2.66, size=84, until=5.75, fade_out=0.3),
    caption("SHORTER day?", 575, 4.48, size=84, until=5.75, fade_out=0.3),
    full("#0B1426", 0.55, at=5.5, dur=0.8),
    dict(type="clock", x=880, y=240, r=140, rise=DEC21["rise"], set=DEC21["set"], ghost=ghost(DEC8), at=5.5, dur=0.01,
         scale={"from": 1.0, "to": 400 / 140, "at": 5.5, "dur": 1.2}, move={"to": [540, 860], "at": 5.5, "dur": 1.2}),
]}

# ---------- p004 Shrinks and slides (bar .82, December 2.4, shrinks 2.98, slides 3.96, later 4.48)
BIG = dict(x=540, y=860, r=400, noon=True, noon_label="Sun highest", noon_size=44)
S["p004"] = {"elements": [
    bg("g_b_dec21_1628"),
    full("#0B1426", 0.55),
    dict(type="clock", **BIG, rise=DEC1["rise"], set=DEC1["set"], date="1 Dec", at=-0.05, dur=0.01, until=2.3),
    dict(type="clock", **BIG, ghost=ghost(DEC1), days=D_DEC1_21, at=2.3, dur=2.6),
    caption("Daylight =\nthe orange bar", 220, 0.2, size=80, until=2.9, fade_out=0.25),
    caption("shrinks +\nslides later", 220, 2.98, size=88),
]}

# ---------- p005 Twist (twist .42, mornings 1.18, darker 2.14, latest sunrise 3.26-3.5, New Year 4.74-4.98)
S["p005"] = {"elements": [
    bg("g_b_dec21_1628"),
    full("#0B1426", 0.55),
    dict(type="clock", **BIG, rise=DEC21["rise"], set=DEC21["set"], date="21 Dec", ghost=ghost(DEC1), at=-0.05, dur=0.01, until=1.1),
    dict(type="clock", **BIG, ghost=ghost(DEC1), days=D_DEC21_JAN4, at=1.1, dur=1.8, until=3.15),
    caption("THE TWIST:", 200, -0.05, size=84, dur=0.01, until=3.15),
    caption("darker mornings", 300, 1.18, size=84, until=3.15),
    bg("g_b_jan4_0720", at=3.1, dur=0.3),
    *door(30, FEET, 3.1, home=True),
    person(215, 3.1, dur=0.01, pose="walk", mood="cold", until=5.2,
           move={"to": [560, FEET], "at": 3.2, "dur": 2.0, "ease": "linear"}),
    person(560, 5.2, dur=0.01, mood="cold", shiver=True),
    pin(*nyc_b, 3.5, icon="clock", hands=JAN4["rise"], label="7:20 am", label_size=56),
    caption("NYC LATEST SUNRISE:\n~4 Jan", 300, 3.3, size=80),
    pin(*lon_b, 4.74, size=70, icon="clock", hands=8.1, label="London latest sunrise:\n8:06 am, 30 Dec", label_size=38,
        label_pos="below"),
]}

# ---------- p006 Payoff (shortest day .14-.46, earliest sunset 1.18-1.48, daylight 2.54, shrinks 2.86, slides 3.6)
PY = 1140
S["p006"] = {"elements": [
    bg("g_a_dec8_1628"),
    full("#0B1426", 0.5),
    caption("Shortest day ≠\nearliest sunset", 215, -0.05, size=84, dur=0.3),
    dict(type="clock", x=540, y=640, r=220, ghost=ghost(DEC8), rise=DEC8["rise"], set=DEC8["set"], at=0.2, dur=0.45, until=2.54),
    dict(type="clock", x=540, y=640, r=220, ghost=ghost(DEC8), days=D_DEC8_JAN4, at=2.54, dur=1.8),
    dict(type="path", points=[[90, PY - 34], [990, PY - 34]], color=WHITE, width=7, dash=[28, 20], march=40, at=0.1, dur=0.8),
    pin(540, PY, 0.2, icon="calendar", size=84, label="21 Dec\nshortest day", label_size=44, label_pos="below"),
    pin(200, PY, 1.18, icon="calendar", size=84, label="8 Dec\nearliest sunset", label_size=44, label_pos="below"),
    pin(880, PY, 2.0, icon="calendar", size=84, label="~4 Jan\nlatest sunrise", label_size=44, label_pos="below"),
]}
# "Daylight shrinks + slides" with "slides" in orange (two texts side by side)
sys.path.insert(0, "pipeline")
import os  # noqa: E402
os.environ.setdefault("YT_VIDEO_SIZE", "1080x1920")
from stickman import text_bbox  # noqa: E402
SZ, LY = 64, 1345
a_txt, b_txt = "Daylight shrinks + ", "slides"
wa = text_bbox(a_txt.strip(), 0, 0, SZ, "sans")[2] - text_bbox(a_txt.strip(), 0, 0, SZ, "sans")[0]
wb = text_bbox(b_txt, 0, 0, SZ, "sans")[2] - text_bbox(b_txt, 0, 0, SZ, "sans")[0]
gap = SZ * 0.3
left = 540 - (wa + gap + wb) / 2
S["p006"]["elements"] += [
    dict(type="text", text=a_txt.strip(), x=round(left + wa / 2), y=LY, size=SZ, color=WHITE, font="sans", stroke=INK, stroke_width=6, at=2.54, dur=0.35),
    dict(type="text", text=b_txt, x=round(left + wa + gap + wb / 2), y=LY, size=SZ, color="accent", font="sans", stroke=INK, stroke_width=6, at=3.6, dur=0.3, allow_overlap=True),
]

# ---------- p007 Subscribe: end card from channel/library/scene-templates/end-cta.json, retimed + raised
cta = json.load(open("channel/library/scene-templates/end-cta.json"))["end_cta"]["elements"]
words = {"like": 1.16, "comment": 1.76, "subscribe": 2.38}  # faster-whisper, this voice
els = []
for e in cta:
    e = dict(e)
    if e["type"] == "image":
        e.update(path=globe("g_a_dec8_1628"), tint={"color": "#0B1426", "amount": 0.45}, credit=CREDIT, credit_pos="tr", at=-0.05)
    elif e["type"] == "cartoon_person":
        e = person(540, -0.05, dur=0.3, h=330, pose="wave", mood="happy")
    elif e["type"] == "button":
        e["y"] -= 100
        key = e["text"].lower()
        e["at"] = round(words[key] - 0.06, 2)
        if "press_at" in e:
            e["press_at"] = round(words["subscribe"] + 0.6, 2)
    elif e["type"] == "icon":
        e["y"] -= 100
        e["at"] = round(words["subscribe"] + 0.6, 2)
    els.append(e)
S["p007"] = {"elements": els}

out = EP / "scenes.json"
out.write_text(json.dumps(S, indent=1, ensure_ascii=False) + "\n")
print("wrote", out, {k: len(v["elements"]) for k, v in S.items()})
