"""Day 0: The Light Goes Out (p001-p005)."""
from lib import *

SUN = "#FFE9A0"


def dayscene():
    return [full(DAY), hills("#5C7DAE"), field(700, True)]


# ---- p001
s = S("p001")
t1, t2, t3, t4 = s.w("survive without"), s.w("Most people"), s.w("but the reality"), s.w("completely")
s.add(dayscene(), glow(1340, 240, 420, SUN, 0.6), dot(1340, 240, 92, SUN), you(700, 800, 400, "stand", "smile"))
s.add(full(NIGHT), dur=0.7, at=t1).add(stars(0, 0, 1920, 640, 120, 5), at=t1 + 0.4)
s.add([hills(), field()], at=t1, dur=0.7).add(darksun(1340, 240, 92), you(700, 800, 400, "stand", "scared"), at=t1, dur=0.01)
s.shot(t2, night(), you(960, 800, 400, "shiver", [["pained", t2], ["surprised", t4]]))
jag = [(960, 330), (930, 420), (985, 500), (940, 590), (990, 680), (950, 760), (965, 822)]
left, right = [(740, 350), (780, 322)] + jag + [(735, 822)], jag + [(1190, 822), (1180, 345), (1130, 318)]
s.add(mv([poly(left, [ICE, "#6FA3D6"], color="#E3F1FC", width=6, opacity=0.62)], (-230, 0), t4, t4 + 0.8))
s.add(mv([poly(right, [ICE, "#6FA3D6"], color="#E3F1FC", width=6, opacity=0.62)], (230, 0), t4, t4 + 0.8))
s.add(line(jag, "#FFFFFF", 9), at=t3, until=t4, dur=0.5)
s.add({"type": "box", "xy": [1480, 380, 1800, 520], "label": "MYTH", "size": 92, "color": "#F27C93", "width": 10}, at=t3)

# ---- p002
s = S("p002")
s.add(dayscene(), glow(320, 330, 330, SUN, 0.5), dot(320, 330, 66, SUN), house(860, 790, 1.15, False, day=True))
sweep = [((-26, 0), 0.4 + i * 1.2, 1.0 + i * 1.2) if j == 0 else ((26, 0), 1.0 + i * 1.2, 1.6 + i * 1.2) for i in range(8) for j in (0, 1)]
s.add(legs(broom(1204, 690, 1150, 800), *sweep), you(1330, 800, 260, "lean", "smile", flip=True))
t = s.w("The sun has already")
e = s.w("to reach you", 0.6)
s.shot(t, space(), darksun(300, 430, 130), earth(1610, 430, 105))
band = [arc(300, 430, r, -24, 24, SUN, w, opacity=o) for r, w, o in ((190, 10, 0.4), (225, 16, 0.7), (262, 26, 1))]
s.add(mv(band, (900, 0), t + 0.3, e + 1.0, False))
s.add(text("8 min 20 s", 960, 720, 84), at=s.w("about eight"))
s.day(("DAY 0", 0.1))

# ---- p003
s = S("p003")
t, t2 = s.w("stops"), s.w("Later you")
s.add(dayscene(), house(860, 790, 1.15, False, day=True), you(1330, 800, 280, "stand", "none"), broom(1420, 700, 1450, 800))
s.add(mv([rect(-1990, -10, -40, 1090, "#0A1229"), rect(-40, -10, 0, 1090, SUN, opacity=0.8)], (1960, 0), t - 1.1, t + 0.35, False), at=t - 1.1, dur=0.01)
s.shot(t + 0.35, full(NIGHT), hills(), field(), house(860, 790, 1.15, True))
for i, (a, b, c, d) in enumerate([(0, 0, 640, 420), (640, 0, 1280, 380), (1280, 0, 1920, 420), (0, 0, 1920, 560), (0, 0, 1920, 480)]):
    s.add(stars(a, b, c, d, 30, 11 + i, 0.95), at=t + 0.6 + i * 0.8, dur=0.7)
s.add(hills(), field(), house(860, 790, 1.15, True), at=t + 0.36, dur=0.01)
s.add(you(1330, 800, 280, "stand", "scared"), until=t2)
s.add(mv(broom(1440, 730, 1550, 806), (0, 0), 0, 0.1))
s.add(you(1330, 800, 280, "think", "worried"), at=t2, dur=0.01)
mc = ell_pts(1560, 230, 88, 88, 0, 360, 40)
s.add(dashed(mc, "#A3B1C9", "#0A1229", 7), at=t2 + 0.8, dur=0.8)
s.add(text("?", 1560, 230, 80, "#A3B1C9"), at=s.w("it's missing"))
s.day("DAY 0")

# ---- p004
s = S("p004")
C = (960, 420)
s.add(space(), darksun(*C, 118))
orb = ell_pts(*C, 640, 270, -90, 270, 90)
s.add(dashed(orb, "#8794AE", "#05070F", 6), at=0.8, dur=1.4)
x0, y0 = C[0] + 640 * math.cos(math.radians(150)), C[1] + 270 * math.sin(math.radians(150))
s.add([{**e, "move": orbit_moves(*C, 640, 270, 150, -110, 0.8, s.end, 30)} for e in flat(earth(x0, y0, 58, True, False))], at=0.8, dur=0.01)
s.add(text("same gravity", 960, 604, 60), at=s.w("gravity stays"))
s.add(text("fiction: the real sun can't do this", 960, 810, 50, "#A3B1C9"), at=s.w("The real sun"))

# ---- p005
s = S("p005", fade_out=0.5)
s.add(indoors(DIM), window(1380, 190, 1620, 420), lamp(960, 190, 0, 1.2, True, 620, 0.42), table(820, 1260, 668), radio(1090, 668, 1.15))
s.add(you(660, 850, 420, "lean", [["surprised", 0], ["worried", 2.6]]))
pulse(s, s.w("crackles"), s.w("who runs"), waves(1230, 590))
t = s.w("who runs")
s.shot(t, split(DIM, SLATE, link=False), you(380, 850, 420, "lean", [["worried", t], ["smile", s.w("Still here")]]),
       noor(1540, 850, 420, "lean", [["none", t], ["smile", s.w("Then she signs")]], flip=True))
s.add(radiolink(), plate(850, 206, 1070, 294), at=s.w("twelve kilometres"), dur=0.01)
s.add(text("12 km", 960, 250, 60), at=s.w("twelve kilometres"))
s.add(thermometer(1760, 660, 190, 0.6), text("+4 °C", 1755, 750, 54), at=s.w("Four degrees"))
pulse(s, s.w("Four degrees"), s.w("Then she signs"), waves(870, 590, 1, 0.8))
pulse(s, s.w("Still here"), s.end, waves(870, 590, 1, 0.8))
s.day("DAY 0")
