"""Days 1 to 10: The Slow Freeze (p006-p012)."""
import random

from lib import *

random.seed(3)


def bigbunk(x0=560, x1=1240, y=650):
    return [rect(x0, y + 34, x1, y + 66, DARKWOOD), rect(x0 + 6, y, x1, y + 36, "#6F86AD"), rect(x0 - 16, y - 90, x0 + 6, 850, DARKWOOD),
            rect(x1, y - 10, x1 + 18, 850, DARKWOOD), rect(x0 + 14, y - 26, x0 + 130, y + 4, "#C9D2E4")]


def frostfern(x, y, ang, L, depth=3):
    """Branching frost line."""
    a = math.radians(ang)
    end = (x + math.cos(a) * L, y + math.sin(a) * L)
    out = [line(dense([(x, y), end], 10), "#CFE6F8", 3 + depth * 1.6)]
    if depth > 1:
        for q in (0.35, 0.6, 0.82):
            p = (x + (end[0] - x) * q, y + (end[1] - y) * q)
            out += [frostfern(*p, ang + d, L * 0.42 * (1.2 - q * 0.5), depth - 1) for d in (-42, 42)]
    return out


# ---- p006
s = S("p006", fade_in=0.5)
t, t2, t3 = s.w("Instead there's"), s.w("and the thermometer"), s.w("So where")
s.add(indoors(DIM), window(1390, 180, 1650, 430), lamp(960, 170, 0, 1.1, True, 520, 0.35), bigbunk())
s.add(you(900, 650, 420, "lie", "sleep"), until=1.3)
s.add(you(900, 839, 420, "sit", "surprised"), at=1.3, dur=0.01)
s.shot(t, indoors(DIM), window(560, 130, 1240, 740, 8))
for i, (x, y, a, L) in enumerate([(572, 728, -48, 300), (1228, 728, -132, 300), (572, 142, 40, 250), (1228, 142, 140, 250)]):
    s.add(frostfern(x, y, a, L), at=t + 0.2 + i * 0.35, dur=6.2)
tr = s.w("three")
s.add(thermometer(1560, 640, 430, 0.0), {"type": "water", "xy": [1553, 210, 1567, 640], "level": [0.72, 0.42], "start": t2 + 0.3, "end": tr + 0.5, "wave": 0, "color": "#7FC4F5"}, at=t2, dur=0.3)
s.add(text("-3 °C", 1560, 760, 84), at=tr)
s.shot(t3, indoors(DIM), window(1390, 180, 1650, 430), lamp(960, 170, 0, 1.1, True, 520, 0.35), bigbunk(), you(900, 839, 420, "sit", "worried"))
s.add(steam(935, 520, 60, 130, 22, 5, 0.4, 42), at=t3 + 0.2)
s.add(text("instant freeze?", 1340, 560, 60), at=s.w("instant freeze"))
s.day("DAY 1")

# ---- p007
s = S("p007")
s.add(full(["#0E1A3A", "#24407A"]), stars(0, 0, 1920, 160, 40, 5), poly([(-20, 440), (300, 410), (560, 432), (770, 470), (800, 860), (-20, 860)], ["#6A4C36", "#3D2A20"], round=40),
      rect(780, 470, 1940, 860, ["#1F5F8F", "#0F2F55"]), poly([(690, 445), (770, 470), (850, 860), (690, 860)], "#4B3425"), rect(-10, 850, 1940, 1090, ["#10141F", "#080A12"]))
s.add(text("air", 130, 300, 56), text("ground", 150, 790, 56), text("sea", 1790, 790, 56))
ta, tg, to, tb = s.w("stored heat"), s.w("stored heat", 1.4), s.w("in the oceans"), s.w("Just the top")
pts_air = [(300 + i * 118 + random.uniform(-25, 25), 230 + (i * 83) % 170) for i in range(14)]
for i, (x, y) in enumerate(pts_air):
    up = {} if i % 3 else {"move": {"by": [0, -330], "start": tb + 2.2 + i * 0.2, "end": s.end + 2}}
    s.add(dot(x, y, 10, **up), at=ta + i * 0.05, dur=0.3)
for i in range(16):
    s.add(dot(60 + (i * 41) % 600, 500 + (i * 67) % 230, 10), at=tg + i * 0.05, dur=0.3)
for i in range(96):
    c, r = i % 16, i // 16
    if c > 11 and r == 5:
        continue
    s.add(dot(880 + c * 64 + (r % 2) * 30 + random.uniform(-9, 9), 496 + r * 54 + random.uniform(-7, 7), 10), at=to + i * 0.025, dur=0.3)
s.add(rect(780, 470, 1940, 522, "#FFFFFF", opacity=0.22), line([(1890, 470), (1908, 470), (1908, 522), (1890, 522)], INK, 6), at=tb)
s.add(plate(930, 96, 1650, 176), text("= all the heat in the air", 1290, 136, 56), at=s.w("as much heat"))
s.add({"type": "arrow", "from": [1290, 190], "to": [1290, 455], "width": 7, "head": 26, "color": INK}, at=s.w("as much heat"), dur=0.6)
s.day("DAY 1")

# ---- p008
s = S("p008")
X = lambda d: 640 + d * 82
Y = lambda T: 230 + (4 - T) * 20
s.add(full(["#0A1022", "#131D38", "#0A0F1E"]), [line([(530, Y(v)), (1590, Y(v))], "#26345A", 3) for v in (0, -10, -20)])
s.add({"type": "arrow", "from": [530, 800], "to": [1640, 800], "width": 7, "head": 24, "color": INK}, line([(530, 800), (530, 170)], INK, 7), text("days", 1710, 800, 50), text("°C", 530, 125, 50), at=0.1, dur=0.8)
s.add(text("0", 480, Y(0), 40, "#A3B1C9"), text("-10", 470, Y(-10), 40, "#A3B1C9"), text("-20", 470, Y(-20), 40, "#A3B1C9"), at=0.4)
tm = s.w("Every evening")
s.add(dashed([(X(0), Y(4)), (X(0.35), Y(-24))], "#F27C93", "#0D142A", 8), text("myth", 800, 740, 46, "#F27C93"), at=0.9, until=tm + 1.6, dur=0.6)
t3, t10 = s.w("Nine below"), s.w("Twenty-one below")
s.add(line(dense([(X(0), Y(4)), (X(1), Y(-3))]), ICE, 9), dot(X(0), Y(4), 13, ICE), at=tm, dur=1.0).add(dot(X(1), Y(-3), 15, INK), text("day 1:  -3", X(1) + 170, Y(-3) - 22, 46), at=tm + 1.0)
s.add(line(dense([(X(1), Y(-3)), (X(3), Y(-9))]), ICE, 9), at=t3 - 0.6, dur=0.9).add(dot(X(3), Y(-9), 15, INK), text("day 3:  -9", X(3) + 170, Y(-9) - 26, 46), at=t3 + 0.2)
s.add(line(dense([(X(3), Y(-9)), (X(10), Y(-21))]), ICE, 9), at=t10 - 0.8, dur=1.2).add(dot(X(10), Y(-21), 15, INK), text("day 10:  -21", X(10) + 60, Y(-21) - 74, 46), at=t10 + 0.3)
s.add(text("one valley's readings", 1330, 165, 56), at=s.w("That's one inland"))
s.add(text("estimates vary", 1330, 240, 48, "#A3B1C9"), at=s.w("estimates vary"))

# ---- p009
s = S("p009")
s.add(full(NIGHT), stars(0, 0, 1920, 440, 110, 5), poly([(1040, 700), (1250, 470), (1420, 350), (1580, 430), (1760, 330), (1940, 400), (1940, 1090), (1040, 1090)], ["#53699A", "#1E2C50", "#141D38"], round=90),
      rect(-10, 620, 1260, 1090, ["#173A63", "#0D1E3A", "#0A1226"]), [line([(80 + i * 270, 660 + (i % 2) * 60), (230 + i * 270, 660 + (i % 2) * 60)], "#2F5F92", 5) for i in range(4)],
      poly([(1130, 1090), (1150, 660), (1290, 560), (1500, 640), (1940, 600), (1940, 1090)], ["#53699A", "#1E2C50", "#141D38"], round=70))
s.add([mv([steam(180 + i * 230, 640, 110, 380, 60, 12, 0.34, 60, seed=3 + i)], (170, -30), 0, 6, False) for i in range(4)])
t = s.w("By the end")
s.shot(t, night(), house(800, 800, 1.15), fence(1180, 1700, 800))
a, b, c = s.w("Snow covers"), s.w("then the fence"), s.w("then the bottom")
drift = [(-60, 800), (300, 792), (560, 806), (800, 800), (1100, 806), (1450, 794), (1980, 804), (1980, 1500), (-60, 1500)]
cap = [(q[0], q[1]) for q in drift[:-2]]
s.add(legs([poly(drift, ["#9DB6DE", "#3A5284", "#1A2646", "#141D38"], round=80), line(cap, "#D5E1F5", 7, round=80)], ((0, -36), a, a + 1.0), ((0, -58), b, b + 1.0), ((0, -58), c, c + 1.4)))
s.add(snow(count=170, y1=800))
s.day(("DAY 6", t), ("DAY 7", b), ("DAY 8", c))

# ---- p010
s = S("p010")
t, t2 = s.w("The last voice"), s.w("After that")
s.add(night(720, count=120))
for i, x in enumerate((330, 640, 960, 1270, 1580)):
    y = (560, 520, 640, 560, 500)[i]
    s.add(line([(x - 34, 740), (x, y - 180), (x + 34, 740)], "#8794AE", 6), [line([(x - 34 * q, y - 180 + (920 - y) * q), (x + 34 * q, y - 180 + (920 - y) * q)], "#8794AE", 4) for q in (0.3, 0.55, 0.8)],
          dot(x, y - 186, 9, "#4A5570"))
    off = 0.8 + i * (t - 1.0) / 5
    s.add(glow(x, y - 186, 110, LAMP, 0.8), dot(x, y - 186, 13, LAMP), until=off)
s.shot(t, indoors(DIM), window(1380, 190, 1620, 420), lamp(960, 190, 0, 1.2, True, 620, 0.42), table(820, 1260, 668), radio(1090, 668, 1.15), you(660, 850, 420, "lean", [["worried", t], ["sad", s.w("language")]]))
for i in range(5):
    s.add(line([(1127 + i * 13, 550), (1127 + i * 13, 582)], "#B3261E", 6), at=t + i * 1.0, until=t + i * 1.0 + 1.0 if i < 4 else None, dur=0.01)
pulse(s, s.w("woman"), t2, waves(1230, 590))
s.shot(t2, split(DIM, SLATE, rr=(1115, 0.8)), book(1290, 662, 0.6), you(380, 850, 420, "lean", "worried"))
tp = s.w("Pencil")
s.add(noor(1540, 850, 420, "lean", "none", flip=True), pencil(1322, 652, -55, 80, 0.8), until=tp)
s.add(noor(1540, 850, 420, "wave", "smile", flip=True), pencil(1428, 372, 65, 130, 1.1), at=tp, dur=0.01)
pulse(s, s.w("I've started"), s.end, waves(870, 590, 1, 0.8))



# ---- p011
def logs(x, y, rows, a=46):
    out = []
    for r, n in enumerate(rows):
        for c in range(n):
            px, py = x + (c + r * 0.5) * a * 2, y - a - r * a * 1.75
            out += [dot(px, py, a, "#7A5638"), dot(px, py, a - 8, "#C9A676"), arc(px, py, a * 0.5, 0, 330, "#8F6A45", 4)]
    return out


s = S("p011")
t, t2, t3 = s.w("you have about"), s.w("Then you notice"), s.w("Snow has buried")
s.add(indoors(DIM), lamp(960, 170, 0, 1.1, True, 520, 0.35), window(200, 220, 440, 450))
s.add(logs(1000, 846, (6, 5, 4)), until=1.8).add(logs(1000, 846, (6, 5)), at=1.8, until=3.2, dur=0.01).add(logs(1000, 846, (6, 3)), at=3.2, dur=0.01)
s.add(you(720, 850, 420, "point_right", "worried"), until=t2)
s.add(text("3 weeks", 1260, 480, 84), at=t)
s.add(you(720, 850, 420, "stand", "surprised", flip=True), at=t2, dur=0.01)
s.add(line([(560, 470), (590, 480)], INK, 7), line([(552, 510), (586, 508)], INK, 7), at=t2 + 0.2)
s.shot(t3, night(680), house(560, 780, 1.1))
ch = [(850, 770), (1100, 775), (1420, 792), (1940, 840)]
s.add(poly([(850, 758), (1100, 760), (1420, 772), (1940, 806), (1940, 872), (1420, 816), (1100, 792), (850, 784)], "#080B16"), glowline(ch, HEAT, 14, 14, 0.4), {**flow(ch, HEAT, 9, COOL, 120), "round": 60})
s.add([steam(980 + i * 270, 780 + i * 12, 130, 300 + i * 30, 48, 11, 0.36, 50, seed=4 + i) for i in range(4)], at=s.w("and the strip"), dur=0.8)
s.day("DAY 10")

# ---- p012
s = S("p012", fade_out=0.6)
t = s.w("The hot spring")
s.add(cutaway(surf=170, wall=DIM, lampon=False, matt=False, pipes=False, pool_=False, fx=False, win=False))
s.add(rect(520, 742, 640, 862, "#120D12"), line([(516, 740), (516, 862), (644, 862), (644, 740)], "#7D7168", 8))
s.add(flow(FEED, HEAT, 17), glowline(FEED[:2] + [(520, 838)], HEAT, 26, 20, 0.5), at=t, dur=1.4)
s.add(pool(), at=t + 1.0, dur=0.5)
s.add(glowline(loop_points([]), HEAT, 26, 20, 0.4), flow(loop_points([]) + [(1712, 838), (1736, 874)], HEAT, 17, "#E8864A"), at=t + 1.4, dur=1.4)
s.add(glow(1760, 870, 150, HEAT, 0.35), ell(1772, 884, 66, 14, "#E8864A", color="#F5B78E", width=4), at=t + 2.6)
s.add(c_you(705, "stand", [["none", 0], ["surprised", t + 0.4]]), outside_fx(170))
s.day("DAY 10")
