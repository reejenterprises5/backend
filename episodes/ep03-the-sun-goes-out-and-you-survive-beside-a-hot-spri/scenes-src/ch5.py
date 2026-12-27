"""Days 61 to 100: Light and Food (p027-p034)."""
from lib import *

DRAIN30, DRAIN38, DRAIN29 = "#E07C46", "#CF8258", "#A97F72"

# ---- p027
s = S("p027", fade_in=0.5)
t1, t2, t3, tp = s.w("You need a fan"), s.w("Luckily"), s.w("the owner bolted"), s.w("thermoelectric")
s.add(scene_wall(), rect(1330, 262, 1480, 372, "#0B1226"), rect(1330, 690, 1480, 762, "#0B1226"), glowline([(-20, 810), (1330, 810)], HEAT, 36, 30, 0.4), flow([(-20, 810), (1330, 810)], HEAT, 34, speed=150))
s.add(airlines(1090, 1790, (285, 317, 349)), until=s.w("and some nights"))
for i in range(3):  # the draught weakens: same three lines, now sinking in front of the blocked hole
    x, y = 1300 - i * 42, 285 + i * 32
    s.add({**flow([(1090, y), (x - 80, y), (x, y + 80), (x, 520)], HEAT, 9, None, 28, dash=30, gap=60), "round": 70}, poly([(x - 15, 516), (x, 546), (x + 15, 516)], HEAT), at=s.w("and some nights"), dur=0.9)
for i, (y0, y1) in enumerate(((262, 296), (372, 340))):
    for w_, c, d in ((26, "#7FB2DE", 0.6), (30, ICE, 1.6)):
        yy = y0 + (y1 - y0) * (0.4 if c != ICE else 0.75)
        s.add(line(dense([(1340 + q * 7, yy + (7 if q % 2 else -7)) for q in range(20)]), c, w_), at=d + i * 0.3, dur=2.2)
s.add(you(960, 850, 420, "stand", "worried"))
s.shot(t1, indoors(DIM), glow(960, 420, 600, "#FFD080", 0.15), fanbox(960, 440, 190), fanblades(960, 440, 190, 20), line([(960, 664), (960, 850)], "#7D8AA3", 24), line([(860, 846), (1060, 846)], "#7D8AA3", 18))
s.add(text("needs power", 960, 150, 72), at=s.w("a fan needs"))
s.shot(t2, night(700, count=50), house(420, 800, 0.9, False))
s.add(line([(1180, 806), (1310, 330)], "#6B5340", 24), line([(1220, 356), (1384, 402)], "#6B5340", 14), line([(1384, 400), (1500, 560), (1700, 700), (1940, 740)], "#8794AE", 5, round=120), line([(1220, 356), (900, 500), (660, 640)], "#8794AE", 5, round=120),
      you(870, 800, 300, "point_right", "worried"), line([(992, 575), (1050, 540)], "#A6AEBD", 14), arc(1064, 530, 20, 60, 340, "#A6AEBD", 11))
s.add(snow(count=260, speed=330, drift=420, size=5, y1=800))
s.shot(t3, indoors(DIM), glow(960, 500, 700, "#FFD080", 0.15))
P = [(-20, 560), (1940, 560)]
s.add(glowline(P, HEAT, 60, 44, 0.45))
for i in range(9):
    x = 180 + i * 195
    s.add([rect(x - 62, y, x + 62, y + 84, "#8FB4DC", color="#1E2636", width=8) for y in (446, 590)], [dot(x + a, y + b, 7, "#1E2636") for y in (446, 590) for a in (-44, 44) for b in (16, 68)], at=t3 + 0.2 + i * 0.12, dur=0.3)
s.add(flow(P, HEAT, 56, speed=170))
s.add(text("thermoelectric plates", 960, 330, 76), at=tp)

# ---- p028
s = S("p028")
t, t2 = s.w("With spring water"), s.w("dozens of plates")
s.add(indoors(DIM), glow(660, 480, 330, HEAT, 0.35), rect(640, 250, 800, 710, [HEAT, "#D9600F"]), rect(800, 250, 960, 710, [ICE, "#6FA3D6"]), rect(640, 250, 960, 710, None, color="#1E2636", width=14), line([(800, 250), (800, 710)], "#1E2636", 10))
s.add(text("hot", 500, 480, 84), at=s.w("one side is hot")).add(text("cold", 1100, 340, 84), at=s.w("the other is cold"))
W1 = [(960, 600), (1300, 600), (1300, 430), (1480, 430)]
s.add({**flow(W1, "#2B2320", 18, speed=260, dash_color="#FFE9A0", dash=16, gap=44)}, dot(1540, 430, 58, "#55504A"), rect(1500, 476, 1580, 520, "#7D8AA3"), at=s.w("makes electricity"), dur=0.8)
s.add(glow(1540, 430, 260, "#FFD080", 0.6), dot(1540, 430, 58, "#FFF0C0"), at=t)
s.shot(t2, indoors(DIM), glow(700, 460, 460, HEAT, 0.15))
for i in range(40):
    x, y = 260 + (i % 8) * 112, 200 + (i // 8) * 118
    s.add([rect(x, y, x + 44, y + 92, HEAT), rect(x + 44, y, x + 88, y + 92, ICE2), rect(x, y, x + 88, y + 92, None, color="#1E2636", width=6)], at=t2 + i * 0.04, dur=0.15)
s.add(flow([(1160, 480), (1360, 480)], "#2B2320", 18, speed=260, dash_color="#FFE9A0", dash=16, gap=44), at=t2 + 1.0)
s.add(glow(1560, 380, 300, "#FFD080", 0.5), text("about\n100 watts", 1590, 480, 84), at=s.w("a hundred"))

# ---- p029
s = S("p029")
tr, tl, t = s.w("the radio"), s.w("The first night"), s.w("Then you look")
base = [indoors(["#1B1715", "#2E2520"]), window(200, 220, 440, 450), fanbox(1380, 250, 90), table(980, 1300, 668)]
s.add(base, radio(1130, 668, 0.9, False), rect(1360, 356, 1400, 372, "#7D8AA3"))
s.add(radio(1130, 668, 0.9, True), at=tr, dur=0.2)
s.add(glow(760, 360, 760, "#FFD080", 0.5), at=s.w("L E D"), dur=0.6)
s.add([line([(760, 0), (760, 250)], DARKWOOD, 6), dot(760, 290, 34, "#55504A")])
s.add([dot(760, 290, 34, "#FFF0C0")], at=s.w("L E D"), dur=0.3)
s.add(rect(560, 688, 740, 718, DARKWOOD), rect(590, 718, 610, 850, DARKWOOD), rect(690, 718, 710, 850, DARKWOOD), you(650, 875, 420, "sit", [["none", 0], ["smile", tl]], allow_overlap=True))
spin(s, 1380, 250, 90, 0.2, t)
s.shot(t, indoors(LIT), lamp(560, 170, 0, 1, True, 480, 0.4), shelf(980, 1760, 420), shelf(980, 1760, 740), [sack(1070 + i * 200, y, 1.0) for y in (420, 740) for i in range(4)], you(640, 850, 420, "think", "worried"))
s.day("DAY 66")

# ---- p030
s = S("p030")
t, t2, t3 = s.w("You weigh"), s.w("So for one"), s.w("You sleep")
s.add(indoors(LIT), lamp(560, 170, 0, 1, True, 480, 0.4), shelf(780, 1820, 420), [sack(890 + i * 205, 420, 1.15, ("rice", "beans")[i % 2], size=44) for i in range(5)], [sack(850 + i * 232, 848, 1.35, ("beans", "rice")[i % 2], size=52) for i in range(5)])
tw, tq = s.w("and its dry"), s.w("dry stores")
s.add(you(250, 850, 420, "walk", "smile", move={"to": [500, 850], "start": 0, "end": tw}), until=tw)
s.add(you(500, 850, 420, "point_right", "smile"), at=tw, dur=0.01)
for i in range(10):  # counting them off: a chalk tick over each sack
    x, y = (890 + i * 205, 206) if i < 5 else (850 + (i - 5) * 232, 610)
    s.add(line(dense([(x - 20, y), (x - 6, y + 15), (x + 22, y - 18)]), LAMP, 8), at=tq + 0.2 + i * 0.26, dur=0.25)
s.shot(t, full(["#0A1022", "#131D38", "#0A0F1E"]))
s.add(rect(420, 270, 420 + 280 * 3.8, 400, "#C9A676"), text("rice + beans", 620, 210, 52), at=t + 0.3, dur=0.6)
s.add(text("280 kg", 952, 335, 84, "#2B1D14"), at=s.w("two hundred"), dur=0.4)
tb = s.w("around two hundred")
s.add(rect(420, 560, 420 + 230 * 3.8, 690, "#8FA3C4"), text("230 kg", 857, 625, 84, "#141D38"), at=tb, dur=0.6)
s.add(text("1 person, 1 year", 660, 500, 52), at=s.w("One person"))
s.add(line([(1294, 540), (1294, 710)], "#A3B1C9", 6), at=tb + 0.8)
s.shot(t2, indoors(LIT), lamp(1300, 170, 0, 1, True, 480, 0.4), table(900, 1300, 668), book(1080, 660, 1.1), you(700, 850, 420, "lean", "smile"), pencil(915, 650, -60, 100))
s.add(line([(1020, 560), (1070, 610), (1180, 470)], LEAF, 20), at=t2 + 0.6)
s.shot(t3, indoors(DIM), lamp(560, 170, 0, 1, True, 400, 0.25), bigbunk(640, 1400, 640), you(1010, 640, 430, "lie", "smile"), text("z", 830, 480, 60), text("z", 890, 410, 80))

# ---- p031
s = S("p031")
t, t2, t3 = s.w("To grow everything"), s.w("day and night"), s.w("You've got a hundred")
s.add(indoors(DIM), lamp(620, 330, 0, 1.5, True, 520, 0.5), table(420, 820, 740), poly([(570, 660), (670, 660), (655, 738), (585, 738)], "#8A5E4A", color=DARKWOOD, width=5), line([(620, 660), (620, 590)], LEAF, 10), leaf(622, 610, 0.5, -50), leaf(618, 610, 0.5, 50))
s.add(bubble(1330, 360, 640, 400, (900, 640)), ell(1330, 400, 220, 78, "#DCE3EE", color="#8FA3C4", width=6), ell(1330, 392, 150, 50, "#C3CDDD"), [ell(1260 + i * 30, 376 - (i % 2) * 16, 34, 22, "#F2EBD5") for i in range(3)], leaf(1410, 400, 0.6, 20), leaf(1390, 400, 0.6, -10), at=1.0, dur=0.4, until=s.w("The maths"))
s.add([line([(1330 + 330 * math.cos(a) * q, 360 + 210 * math.sin(a) * q) for q in (0.75, 1.0)], INK, 9) for a in [i * math.pi / 5 for i in range(10)]], at=s.w("The maths"), until=s.w("The maths") + 0.7, dur=0.25)
s.shot(t, full(["#0A1022", "#131D38", "#0A0F1E"]), line([(400, 830), (1560, 830)], INK, 7))
s.add(mv([rect(560, 830, 860, 1900, ["#FFE9A0", "#E3C04A"])], (0, -1000), t + 0.1, t + 1.6), at=t + 0.1, dur=0.01)
s.add(rect(-10, 833, 1930, 1090, "#0A0F1E"), line([(400, 830), (1560, 830)], INK, 7), at=t + 0.1, dur=0.01)
s.add(text("needed:\nthousands of watts", 1260, 260, 72), at=s.w("several thousand"))
s.add(rect(1160, 806, 1460, 828, HEAT and "#FFE9A0"), text("you: 100", 1310, 740, 72), at=t3 - 0.1, dur=0.3)

# ---- p032
s = S("p032")
t, t1, t2 = s.w("You find some"), s.w("and run a warm"), s.w("It's the rice")
s.add(indoors(DIM), lamp(960, 300, 0, 1.6, True, 700, 0.55), table(560, 1360, 740), lettucetray(960, 738, 640, 7))
s.shot(t, cutaway(loops=LOOPS3, end=DRAIN30, lid=True, vent=True, fan=True, nplates=4, text_=True, fx=False))
s.add(cupboard("cold"), at=t + 0.2, dur=0.01)
s.add(cupboard("on"), branch(), at=t1 + 0.6, dur=0.8).add(mushrooms(), at=t1 + 1.4, dur=0.5)
s.add(c_you(1010, "point_left", "none"), outside_fx())
s.shot(t2, indoors(LIT), lamp(960, 170, 0, 1.1, True, 560, 0.45), you(960, 830, 460, "sit", "smile"), table(560, 1360, 700), bowl(960, 694, 1.15, 0.72, "#D8BE8E"))
s.add([bean(890 + (i * 53) % 150, 624 + (i * 31) % 50, 0.62, a=i) for i in range(12)], leaf(960, 620, 0.62, 20))

# ---- p033
s = S("p033")
t, t2, tn = s.w("So once a week"), s.w("For vitamin"), s.w("and spring water")
s.add(indoors(DIM), glow(960, 420, 600, "#FFD080", 0.15), bowl(620, 760, 1.9, 0.6, "#D8C9A8"), [bean(494 + c_ * 62 + (r_ % 2) * 30, 660 + r_ * 34, 1.0, a=c_ * 2 + r_) for r_ in range(3) for c_ in range(4 if r_ else 5)], rect(300, 790, 940, 812, DARKWOOD))
s.add(text("undercooked: can be poisonous", 640, 420, 60), at=s.w("Undercooked"))
s.add(glowline([(1100, 700), (1940, 700)], HEAT, 40, 34, 0.4), flow([(1080, 700), (1940, 700)], HEAT, 42, speed=150), text("65 °C: not enough", 1470, 560, 66), at=tn)
s.add(cross(1470, 700, 62, "#F27C93", 16), at=s.w("hot enough"), dur=0.5)
s.shot(t, indoors(COLD), window(260, 180, 500, 420, 6), rect(1290, -10, 1360, 420, "#39404F"), rect(1000, 420, 1420, 850, ["#4A5266", "#2C3242"], color="#161B28", width=10), rect(1060, 560, 1360, 780, "#0F0B0C", color="#7D8AA3", width=8))
s.add([glow(1210, 720, 260, HEAT, 0.5), rect(1090, 744, 1330, 772, "#6B4A34"), pot(1150, 416, 1.6, "#8A5A50", 0.6)])
for i in range(int((t2 - t) / 0.3) + 1):
    k = 1 if i % 2 else -1
    s.add([poly([(x - 34, 746), (x - 24, 690), (x + k * 12, 610 + (j % 2) * 20), (x + 26, 690), (x + 34, 746)], [HEAT, "#FFB45E"], round=18) for j, x in enumerate((1140, 1210, 1280))], at=t + i * 0.3, until=min(t2, t + (i + 1) * 0.3), dur=0.01)
s.add(steam(1150, 270, 150, 230, 46, 12, 0.45, 80), you(800, 850, 420, "kneel", "none", coat=MYCOAT))
s.add(line([(960, 700), (1050, 690)], "#7A5638", 30))
s.shot(t2, indoors(DIM), glow(960, 420, 700, "#FFD080", 0.25), rect(640, 190, 1280, 760, "#DCE3EE", color="#5D6B85", width=12))
s.add(rect(930, 330, 990, 620, "#D9536A"), rect(815, 445, 1105, 505, "#D9536A"), until=t2 + 1.0)
s.add(rect(652, 202, 1268, 748, "#3A4256"), line([(652, 560), (1268, 560)], "#8FA3C4", 12), rect(520, 190, 640, 760, "#B9C4D6", color="#5D6B85", width=8), rect(860, 330, 1080, 552, "#F2F4F8", color="#8FA3C4", width=6), rect(846, 300, 1094, 340, "#8FA3C4"), at=t2 + 1.0, dur=0.01)
s.add(text("vitamin C", 970, 440, 44, "#2A3042"), at=t2 + 1.0)

# ---- p034
s = S("p034", fade_out=0.6)
t, t2 = s.w("Then you swap"), s.w("Her heater")
tk = s.w("and you both laugh")
s.add(split(LIT, SLATE), you(380, 850, 420, "wave", "smile"), leaf(474, 420, 0.85, 12), noor(1540, 850, 420, "shiver", [["surprised", 0], ["smile", s.w("You promise")]]))
pulse(s, 0.0, s.w("You promise"), waves(870, 590, 1, 0.8))
s.add(plate(850, 206, 1070, 294), text("12 km", 960, 250, 60), at=s.w("because twelve"), dur=0.01)
s.add([line([(1500 + d * 70, 470), (1500 + d * 100, 440)], INK, 7) for d in (-0.4, 1.5)], [line([(330, 470), (300, 440)], INK, 7), line([(322, 510), (286, 500)], INK, 7)], at=tk, until=s.w("because twelve"))
els, col, row = page(480, 70, 1440, 850)
s.shot(t, desk(), els, text("30", col[0], row(0), 72, PENCIL), text("-31", col[1], row(0), 84, PENCIL), text("51", col[2], row(0), 84, PENCIL), text("99", col[0], row(2), 72, PENCIL))
s.add(text("-43", col[1], row(2), 110, PENCIL), at=s.w("minus forty")).add(text("38", col[2], row(2), 110, PENCIL), pencil(col[2] + 90, row(2) + 40, -40, 220, 1.6), at=s.w("thirty-eight"))
s.shot(t2, split(LIT, SLATE), you(380, 850, 420, "lean", "worried"), noor(1470, 850, 420, "stand", [["none", t2], ["worried", t2 + 1.4]]))


def heater(x, y, on=True):
    return [on and glow(x, y - 110, 150, HEAT, 0.45), rect(x - 90, y - 210, x + 90, y - 16, "#6B7487", color="#1E2636", width=8), [rect(x - 66 + i * 36, y - 180, x - 44 + i * 36, y - 60, "#E8702A" if on else "#2A3042") for i in range(4)],
            line([(x - 70, y - 14), (x - 70, y)], "#1E2636", 12), line([(x + 70, y - 14), (x + 70, y)], "#1E2636", 12)]


for i in range(int((s.end - t2) / 0.14) + 1):
    a = t2 + i * 0.14
    s.add(heater(1750 + (4 if i % 2 else -4), 850), at=a, until=a + 0.14, dur=0.01)
s.add([line([(1630, 600 + i * 26), (1600, 590 + i * 26)], INK, 6) for i in range(3)], [line([(1866, 600 + i * 26), (1892, 590 + i * 26)], INK, 6) for i in range(2)], at=t2 + 0.5)
s.day(("DAY 99", t))
