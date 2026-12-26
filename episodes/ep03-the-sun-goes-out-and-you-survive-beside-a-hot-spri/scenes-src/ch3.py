"""Days 11 to 30: A House Built Around Heat (p013-p019)."""
from lib import *

# ---- p013
s = S("p013", fade_in=0.5)
s.add(rock(True, 250), rect(-10, -10, 1930, 245, NIGHT), stars(0, 0, 1920, 200, 50, 5), house(960, 238, 0.42), poly([(-200, 236), (500, 232), (1200, 238), (2140, 232), (2140, 268), (-200, 268)], "#8CA9D2", round=60))
s.add({**text("heat from Earth's birth", 520, 610, 48)}, at=s.w("left over"))
s.add([glow(1420, 700, 90, HEAT, 0.5), [line([(1420 + 22 * math.cos(a), 700 + 22 * math.sin(a)), (1420 + 46 * math.cos(a), 700 + 46 * math.sin(a))], HEAT, 6) for a in (0.3, 1.5, 2.7, 3.9, 5.1)], dot(1420, 700, 13)], at=s.w("radioactive"))
s.add(text("radioactive decay", 1420, 610, 54), at=s.w("radioactive"))
t = s.w("Old rain")
up = s.w("and rises")
down = [(170, 262), (190, 420), (150, 560), (210, 700), (420, 740)]
s.add(line(dense(down), "#9CC8EE", 5, round=40), at=t, dur=up - t)
s.add(legs(drop(170, 262, 1.1), ((20, 158), t, t + 0.7), ((-40, 140), t + 0.7, t + 1.4), ((60, 140), t + 1.4, t + 2.1), ((210, 30), t + 2.1, up)), at=t, until=up, dur=0.01)
rise = [(420, 738), (880, 712), (980, 560), (1005, 400), (960, 262)]
s.add(flow(rise, HEAT, 14, speed=150), at=up, dur=2.0)
s.add(legs(drop(420, 740, 1.1, HEAT), ((460, -26), up, up + 0.6), ((100, -152), up + 0.6, up + 1.1), ((25, -160), up + 1.1, up + 1.6), ((-45, -120), up + 1.6, up + 2.1)), at=up, dur=0.01)
s.add(plate(1050, 296, 1250, 376, "#2B1D14"), text("65 °C", 1150, 336, 60), at=s.w("sixty-five"))


# ---- p014
def bucket(x, y, w=230, h=240):
    return [poly([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2 - 34, y), (x - w / 2 + 34, y)], "#39404F"),
            arc(x, y - h, w / 2, 200, 340, "#A6AEBD", 7, ry=110)]


def bucketrim(x, y, w=230, h=240):
    return line([(x - w / 2, y - h), (x - w / 2 + 34, y), (x + w / 2 - 34, y), (x + w / 2, y - h)], "#A6AEBD", 10)


s = S("p014")
t, t2 = s.w("That can't"), s.w("You keep one")
s.add(indoors(DIM), rect(-10, 330, 640, 386, "#56657F"), rect(600, 318, 660, 398, "#6C7C98"), glow(700, 600, 380, HEAT, 0.35), bucket(720, 850))
k = lambda q: 95 - 34 * (1 - q)
for i in range(16):  # the bucket is wider at the top, so the level is drawn in slices
    y1, y0 = 846 - i * 13.5, 846 - (i + 1) * 13.5 - 1
    hw = lambda y: 81 + (850 - y) / 240 * 34 - 4
    s.add(poly([(720 - hw(y0), y0), (720 + hw(y0), y0), (720 + hw(y1), y1), (720 - hw(y1), y1)], HEAT), at=0.6 + i * (t - 1.0) / 16, dur=0.05)
s.add(bucketrim(720, 850), flow([(-20, 358), (690, 358), (720, 400), (720, 842)], HEAT, 26, speed=220))
s.add(dot(1330, 400, 150, "#EDE3C8"), ring(1330, 400, 150, DARKWOOD, 12), [line([(1330 + 124 * math.cos(a * math.pi / 6), 400 + 124 * math.sin(a * math.pi / 6)), (1330 + 138 * math.cos(a * math.pi / 6), 400 + 138 * math.sin(a * math.pi / 6))], PENCIL, 7) for a in range(12)])
s.add(dial(1330, 400, 112, 0.5, t - 0.2, 1.0, 25, PENCIL), text("1 minute", 1330, 630, 64))
R = [(480 + (i % 3) * 320, 170 + (i // 3) * 310) for i in range(6)]
rooms = [rect(x, y, x + 320, y + 310, "#8F6D40") for x, y in R]
s.shot(t, full(["#0A1022", "#131D38", "#0A0F1E"]), rooms)
cold = [(0, 0.3), (1, 1.0), (5, 1.7), (3, 2.4), (4, 3.1)]
t3 = s.w("and you let")
for j, (i, d) in enumerate(cold):
    x, y = R[i]
    s.add(rect(x, y, x + 320, y + 310, ["#1B2A4C", "#24385F"]), snowflake(x + 160, y + 155, 44, "#7FB2DE", 6), at=t3 - 0.6 + j * 0.45, dur=0.5)
s.add([rect(x, y, x + 320, y + 310, None, color="#2B1D14", width=16) for x, y in R])
s.add([[rect(x + 306, y + 120, x + 334, y + 200, "#8A6440") for x, y in (R[0], R[1], R[3], R[4])], [rect(x + 120, y + 296, x + 200, y + 324, "#8A6440") for x, y in (R[0], R[1], R[2])]])
x, y = R[2]
s.add(glow(x + 250, y + 70, 190, HEAT, 0.5), rect(x + 180, y + 18, x + 302, y + 120, HEAT, color="#7D7168", width=8), you(x + 90, y + 280, 170, "stand", "worried"))
s.add(rect(x, y, x + 320, y + 310, None, color=LAMP, width=12), at=t2)

# ---- p015
s = S("p015")
t, t2 = s.w("Then you take"), s.w("By day eighteen")
s.add(indoors(DIM), lamp(560, 180, 0, 1.1, True, 520, 0.38))


def mat(x, y):
    return [rect(x, y, x + 250, y + 330, MATT, color="#3F4B69", width=8), [line([(x + 14, y + v), (x + 236, y + v)], "#4E5C80", 5) for v in (82, 165, 248)],
            [dot(x + a, y + b, 8, "#C9D2E4") for a in (24, 226) for b in (24, 306)]]


s.add(mat(1040, 60), mat(1310, 60), mat(1580, 60), mat(1310, 410), mat(1580, 410))
s.add(mat(1040, 410), at=1.2)
cols = ["#C9D2E4", "#8FA3C4", "#A9A08C"]
ts = s.w("stack towels")
for i in range(17):
    s.add(rect(130, 812 - i * 38, 380, 846 - i * 38, cols[i % 3], color="#3A4258", width=4), at=ts + i * 0.06 if i > 3 else None, dur=0.05)
for i in range(int(t / 0.45)):
    up_ = i % 2 == 0
    a, b = i * 0.45, min(t, (i + 1) * 0.45)
    s.add(you(860, 850, 420, "wave" if up_ else "point_right", "none"), at=a if i else None, until=b, dur=0.01)
    hx, hy = (952, 405) if up_ else (1028, 535)
    s.add(line([(hx - 6, hy + 34), (hx + 6, hy - 60)], "#C9A06A", 11), rect(hx - 32, hy - 84, hx + 36, hy - 52, "#A6AEBD"), at=a if i else None, until=b, dur=0.01)
s.shot(t, cutaway(surf=170, pipes=False, fx=False, wall=DIM))
s.add(glowline(FEED[:2] + [(520, 838)], HEAT, 26, 20, 0.5), flow(FEED, HEAT, 17), glowline(loop_points([]), HEAT, 26, 20, 0.3), {**flow(loop_points([]) + [(1712, 838), (1736, 874)], HEAT, 17, "#E8864A"), "until": s.w("and lay them")})
tl = s.w("and lay them")
s.add(rect(642, 758, 1412, 860, "#17131A"), glowline(loop_points(LOOPS3), HEAT, 26, 20, 0.4), at=tl, dur=0.4)
s.add(flow(loop_points(LOOPS3) + [(1712, 838), (1736, 874)], HEAT, 17, "#E07C46"), at=tl, dur=1.8)
s.add(glow(960, 640, 640, "#FFB060", 0.3), at=s.w("so the spring"), dur=1.2)
s.add(c_you(1020, "crouch", "none", flip=True), outside_fx(170))
s.shot(t2, full(["#6B4A30", "#8A6440"]), rect(-10, 640, 1930, 1090, ["#241912", "#17131A", "#0E0B10"]), rect(-10, 640, 1930, 690, "#6B4A34"), [line([(x, 642), (x, 688)], DARKWOOD, 6) for x in range(90, 1920, 260)])
pp = [(-20, 830), (260, 830), (260, 750), (660, 750), (660, 830), (1060, 830), (1060, 750), (1460, 750), (1460, 830), (1940, 830)]
s.add(glowline(pp, HEAT, 40, 34, 0.45), flow(pp, HEAT, 34, speed=150))
sock = lambda x, d, lift=0: [line([(x, -20), (x, 500 - lift)], INK, 26), line([(x, 430 - lift), (x, 596 - lift), (x + d * 150, 610 - lift)], "#7FA6C9", 58, round=40),
                             line([(x - 28, 432 - lift), (x + 28, 432 - lift)], "#D5E1F5", 18), [line([(x - 26, v - lift), (x + 26, v - lift)], "#D5E1F5", 7) for v in (478, 502)]]
n = int((s.end - t2) / 0.5) + 1
for i in range(n):
    a, b = t2 + i * 0.5, t2 + (i + 1) * 0.5
    s.add(sock(840, -1, 26 if i % 2 else 0), sock(1060, 1, 0 if i % 2 else 26), at=a, until=b if i < n - 1 else None, dur=0.01)
s.day(("DAY 18", t2))

# ---- p016
s = S("p016")
t, tb, t2 = s.w("hot water splashes"), s.w("and at that"), s.w("You hold it")
pipe = [rect(-10, 640, 1090, 690, "#56657F"), rect(1130, 640, 1930, 690, "#56657F"), rect(1060, 628, 1100, 702, "#7C8BA6")]
s.add(indoors(DIM), pipe, rect(1100, 640, 1130, 690, "#56657F"))
s.add(rect(1096, 634, 1134, 696, "#20283A"), glow(1115, 660, 260, HEAT, 0.6), at=t)
s.add(you(890, 850, 430, "kneel", [["none", 0], ["pained", t + 0.1]]))
import random
random.seed(5)
for i in range(16):
    a = random.uniform(-2.7, -0.5)
    d = random.uniform(150, 330)
    t0 = t + (i % 8) * 0.28
    s.add(mv([dot(1115, 640, random.choice((8, 11, 14)))], (d * math.cos(a), d * math.sin(a)), t0, t0 + 0.55), at=t0, until=t0 + 0.6, dur=0.01)
s.add(dot(1056, 690, 30, HEAT, fill_opacity=0.55), at=t + 0.2)
s.add(text("65 °C: burns in seconds", 1330, 300, 72), at=tb)
s.shot(t2, indoors(DIM), window(1300, 170, 1600, 440, 9), lamp(560, 180, 0, 1, True, 420, 0.3), table(920, 1330, 668), you(760, 850, 420, "lean", [["pained", t2], ["sad", s.w("wondering")]]))
s.add(poly([(930, 580), (1150, 580), (1110, 666), (970, 666)], ["#9CCBEE", "#5E93C6"], color="#D5E1F5", width=7))
s.add(text("20 minutes", 1220, 500, 60), at=s.w("for twenty"))

# ---- p017
s = S("p017")
t, tc, t2, t3 = s.w("carry things like"), s.w("so you don't rely"), s.w("You melt"), s.w("and you keep")
s.add(indoors(DIM), glow(960, 420, 700, "#FFD080", 0.2), poly([(800, 440), (1080, 440), (1040, 800), (840, 800)], "#39404F"), poly([(812, 520), (1068, 520), (1036, 790), (844, 790)], [HEAT, "#D9600F"]),
      line([(800, 440), (840, 800), (1040, 800), (1080, 440)], INK, 10), arc(1080, 600, 70, -80, 80, INK, 10, ry=90), rect(-10, 800, 1930, 850, "#3A281C"), steam(940, 500, 150, 300, 50, 12, 0.4, 60))
s.add(text("arsenic?", 1330, 620, 72), at=t)
s.add(text("gas?", 1330, 240, 72), at=s.w("and its steam"))
s.add(cross(940, 500, 230, "#F27C93", 22), at=tc, dur=0.4)
P = [(-20, 800), (1940, 800)]
s.shot(t2, indoors(DIM), glowline(P, HEAT, 50, 40, 0.45), pot(960, 776, 2.6, ICE2, 0.55))
s.add(flow(P, HEAT, 46, speed=170))
snowpile = [(790, 640), (830, 560), (900, 520), (960, 490), (1040, 525), (1090, 565), (1132, 640)]
s.add(poly(snowpile, ["#F4F8FF", "#C7D6EE"], round=30), until=t2 + 1.4).add(mv([poly([(q[0] * 0.8 + 192, q[1]) for q in snowpile], ["#F4F8FF", "#C7D6EE"], round=30)], (0, 26), t2 + 1.4, t2 + 2.6), at=t2 + 1.4, until=t2 + 2.6, dur=0.01)
s.add(steam(960, 520, 200, 260, 40, 8, 0.25, 50), text("clean snow", 1400, 470, 64))
s.shot(t3, indoors(DIM), lamp(1240, 180, 0, 1, True, 520, 0.35), bigdoor(170, 450))
s.add(poly([(150, 860), (170, 520), (300, 430), (440, 480), (560, 700), (680, 850)], ["#DCE6F7", "#8CA9D2"], round=70), at=s.w("buries the door") - 0.6, dur=0.8)
s.add([pot(1010 + i * 210, 848, 1.0, ICE2, 0.85) for i in range(4)], you(800, 850, 400, "crouch", "none"))
s.add(cup(1006, 752, 1.0))

# ---- p018
s = S("p018")
t, t2 = s.w("So every night"), s.w("On day thirty")
s.add(split(LIT, SLATE), you(380, 850, 420, "lean", [["none", 0], ["smile", s.w("I give you")]]), noor(1560, 850, 420, "point_left", "none"), pencil(1382, 535, 0, 80, 1.1))
pulse(s, s.w("A proper"), t, waves(870, 590, 1, 0.8))
s.add(text("air", 1240, 480, 60), at=s.w("I give you")).add(text("drain", 740, 480, 60), at=s.w("You give me"))
s.shot(t, drainyard(26, end="#E8864A"), house(120, 0, 0.01) and [], you(780, 776, 400, "crouch", "none"))
s.add(line([(978, 664), (1010, 800)], INK, 16), line([(980, 668), (1008, 790)], HEAT, 7), dot(1010, 800, 15, HEAT), dot(978, 664, 10, INK))
s.add([steam(620 + i * 330, 790, 120, 330, 46, 9, 0.3, 50, seed=3 + i) for i in range(4)])
els, col, row = page(480, 70, 1440, 850)
s.shot(t2, desk(), els, text("30", col[0], row(1), 84, PENCIL))
s.add(text("-31", col[1], row(1), 110, PENCIL), at=s.w("the air is minus")).add(text("51", col[2], row(1), 110, PENCIL), at=s.w("fifty-one")).add(pencil(col[2] + 90, row(1) + 40, -40, 220, 1.6), at=s.w("fifty-one"))
s.day(("DAY 30", t2))

# ---- p019
s = S("p019", fade_out=0.5)
t, t2 = s.w("Noor hums"), s.w("There's just")
s.add(half("l", LIT), half("r", SLATE), rect(952, -10, 968, 1090, "#05070F"))
pcs = [(0, 0, 0, 1), (4, 0, 0, 1), (6, 1, 0, 0), (2, 1, 0, 0), (5, 2, 0, 0), (1, 6, 1, 0), (3, 5, 1, 0), (4, 7, 1, 1), (6, 6, 1, 0), (7, 7, 1, 0)]
tm = max(0.6, t * 0.45)
for bx in (252, 1224):
    s.add(board_top(bx, 250, 56), [piece_top(bx, 250, 56, c, r, bool(w), bool(k_)) for c, r, w, k_ in pcs])
    s.add(mv(piece_top(bx, 250, 56, 2, 6, True, True), (4 * 56, -4 * 56), tm, tm + 1.1))
s.shot(t, split(LIT, SLATE), you(380, 850, 420, "think", [["worried", t], ["pained", s.w("and has never")]]), noor(1540, 850, 420, "stand", "smile"))
s.add(board_side(610, 668, 80), board_side(1325, 668, 64))
for i in range(3):
    s.add(mv(note(1640 + i * 60, 520 - i * 20, 1.2), (30, -70), t + 0.3 + i * 0.6, t + 3.2 + i * 0.6, False), at=t + 0.3 + i * 0.6, dur=0.3)
s.shot(t2, indoors(LIT), bigdoor(300, 620), lamp(1240, 180, 0, 1, True, 520, 0.35), you(1240, 850, 420, "shiver", "worried"))
for i in range(4):
    y = 838 - i * 24
    s.add(mv([hwave(440 + i * 40, 760 + i * 60, y, 9, ICE, 7, 2)], (240, 0), s.w("that's the draught"), s.end + 0.5, False), at=s.w("that's the draught") + i * 0.15, dur=0.6)
