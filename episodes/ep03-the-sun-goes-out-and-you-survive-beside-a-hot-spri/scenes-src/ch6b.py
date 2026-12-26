"""Days 171 to 211: The Spring Is Dying (p041-p048)."""
from ch5 import DRAIN29
from lib import *

DULL = "#A97F72"


def ice_run(p, w=34):
    p = dense(p)
    return [line(p, "#5E93C6", w + 8), line(p, ICE, w - 6)]


def flooded(depth=0.4):
    """Water standing under the floor and over the boards."""
    return [{"type": "water", "xy": [506, 756, 1414, 862], "level": 1, "color": HEAT, "opacity": 0.85, "wave": 0},
            {"type": "water", "xy": [506, 640, 1414, 740], "level": depth, "color": HEAT, "opacity": 0.8, "wave": 3, "surface": "#FFC08A"}]


HUMP = [(1330, 800), (1400, 730), (1520, 690), (1680, 700), (1800, 664), (1960, 676), (1960, 830), (1330, 830)]

# ---- p041
s = S("p041", fade_in=0.5)
t, t2 = s.w("There's ice beyond"), s.w("Tonight")
s.add(drainyard(14, color="#D48A62", end=DULL, warm=0.35, lampx=640), poly([(1000, 690), (1160, 660), (1400, 640), (1960, 626), (1960, 830), (1020, 830)], ["#7F98C4", "#2C3F6B"], round=60))
n = int(t2 / 0.7)
for i in range(n):
    a, b = i * 0.7, (i + 1) * 0.7 if i < n - 1 else None
    up = i % 2
    s.add(you(690, 776, 380, "lean", "none", tilt=20 if up else 42, coat=MYCOAT, hood=True, hood_face="clear"), at=a if i else None, until=b, dur=0.01)
    x, y = (842, 600) if up else (880, 640)
    s.add(line([(x - 50, y - 46), (x + 90, y + 84)], "#C9A06A", 12), poly([(x + 78, y + 66), (x + 122, y + 70), (x + 150, y + 128), (x + 84, y + 120)], "#A6AEBD"), at=a if i else None, until=b, dur=0.01)
    if up:
        s.add(mv([dot(x + 120, y + 80, 9, "#E8F2FF"), dot(x + 150, y + 90, 6, "#E8F2FF")], (110, -60), a, a + 0.6), at=a, until=b, dur=0.01)
s.add(poly(HUMP, ["#A9D3F2", "#4B78A8"], round=60, opacity=0.8), line(HUMP[:-2], "#CFE6F8", 6, round=60), at=t, dur=0.9)
s.add(text("ice", 1660, 590, 64), at=t + 0.4)
s.shot(t2, full(["#1B2B50", "#101B36", "#0A1020"]), poly([(-200, 90), (500, 200), (1100, 130), (2140, 240), (2140, 500), (-200, 470)], ["#A9BEE2", "#6F8CBD"], round=120), rect(-10, 440, 1930, 700, "#0A0E1A"),
       poly([(-200, 660), (400, 610), (1000, 650), (1500, 600), (2140, 650), (2140, 1200), (-200, 1200)], ["#8CA9D2", "#3A5284", "#18223F", "#10172C"], round=120))
s.add(glowline([(-20, 540), (1940, 556)], DULL, 14, 18, 0.35), {**flow([(-20, 540), (1940, 556)], DULL, 13, speed=60), "round": 0})
s.add(rect(-10, 380, 300, 700, "#56657F"), dot(300, 540, 62, "#20283A"), ring(300, 540, 74, "#8794AE", 16), {**flow([(296, 540), (1940, 556)], DULL, 13, speed=60), "round": 0})
s.day("DAY 196")

# ---- p042
s = S("p042")
ta, tb, t, t2 = s.w("A week later"), s.w("A few days"), s.w("If the Earth's"), s.w("there's nowhere")
s.add(full(["#0A1022", "#131D38", "#0A0F1E"]))
for i, (name, at_) in enumerate((("stream", -s.off), ("trickle", 0.7), ("drip", tb))):
    x = 200 + i * 540
    s.add(rect(x, 230, x + 440, 700, ["#33456F", "#1B2747"], color="#8794AE", width=7), rect(x + 5, 300, x + 170, 370, "#56657F"), dot(x + 170, 335, 35, "#20283A"),
          poly([(x + 8, 640), (x + 160, 622), (x + 432, 640), (x + 432, 694), (x + 8, 694)], "#8CA9D2"), text(name, x + 220, 780, 64), at=at_, dur=0.3 if i else None)
    if i < 2:
        s.add(flow([(x + 168, 335), (x + 230, 335), (x + 250, 400), (x + 250, 636)], DULL, (22, 7)[i], speed=(170, 80)[i]), at=at_)
x = 200 + 2 * 540 + 190
for i in range(6):
    a = tb + 0.2 + i * 0.9
    if a < t:
        s.add({**drop(x, 370, 0.5, DULL), "move": {"by": [0, 252], "start": a, "end": a + 0.6}}, at=a, until=a + 0.6, dur=0.01)
s.shot(t, indoors(DIM), window(1390, 160, 1650, 400, 6), bigbunk(560, 1320, 640), you(920, 640, 430, "lie", "worried"), blanket(0, 0, 1) and [])
s.shot(t2, snowfield_ := [full(["#010208", "#060C1E", "#0C1631"]), stars(0, 0, 1920, 560, 70, 5, 0.8), hills("#0B1228", 660), field(720)], house(960, 790, 0.4, False), {"type": "glow", "xy": [890, 724, 936, 756], "spread": 22, "color": "#FFC96B", "strength": 0.35}, rect(888, 722, 936, 758, "#A88F57", color=DARKWOOD, width=4))
s.day(("DAY 196", -s.off), ("DAY 203", ta + 0.7), ("DAY 207", tb))

# ---- p043
s = S("p043")
t, t2 = s.w("You fill every"), s.w("You turn the fan")
tc = s.w("That night")
s.add(indoors(DIM), window(1560, 180, 1780, 400, 6), lamp(960, 170, 0, 1.1, True, 620, 0.4), you(700, 840, 580, "stand", [["worried", 0], ["sad", s.w("You nod")]]), noor(1220, 840, 580, "stand", [["worried", 0], ["sad", s.w("You nod")]]), bigtable())
s.shot(tc, chesstable("sad", "sad"))
s.shot(t, indoors(DIM), glow(960, 640, 760, HEAT, 0.16), lamp(960, 170, 0, 1, True, 420, 0.28))
for i in range(6):
    s.add(pot(330 + i * 255, 846, 1.25, HEAT, 0.85), at=t + i * 0.22, dur=0.01)
s.add([steam(330 + i * 255, 740, 90, 180, 28, 7, 0.28, 45, seed=3 + i) for i in range(6)], at=t + 0.8)
s.shot(t2, indoors(DIM), lamp(480, 170, 0, 1, True, 420, 0.3), fanbox(1420, 420, 200), line([(1420, 656), (1420, 850)], "#7D8AA3", 24), line([(1320, 846), (1520, 846)], "#7D8AA3", 18))
s.add(dot(960, 546, 74, "#39404F"), ring(960, 546, 74, "#8794AE", 8), [line([(960 + 88 * math.cos(math.radians(a)), 546 + 88 * math.sin(math.radians(a))), (960 + 104 * math.cos(math.radians(a)), 546 + 104 * math.sin(math.radians(a)))], INK, 6) for a in range(150, 391, 40)],
      you(720, 850, 420, "point_right", "sad"))
s.add(dial(960, 546, 56, t2 + 0.3, t2 + 2.0, -0.5, 7, INK, 20))
T, k, ang, gap = t2, 0, 0, 0.09
while T < s.end:
    s.add(fanblades(1420, 420, 200, ang), at=T, until=T + gap, dur=0.01)
    T, ang = T + gap, ang + 34
    if T > t2 + 0.6:
        gap = min(0.5, gap * 1.13)

# ---- p044
s = S("p044")
t, t2 = s.w("The water"), s.w("That makes no")
s.add(indoors(DIM), lamp(960, 170, 0, 1, True, 500, 0.35), poolcorner(180, 640, lid=True), bigbunk(1180, 1800, 640))
for i in range(int(t / 0.35) + 1):
    up = i % 2 == 0
    s.add([line([(712, 690), (694, 590) if up else (654, 646)], "#C9A06A", 13), rect(648, 560, 738, 596, "#A6AEBD") if up else rect(630, 612, 672, 674, "#A6AEBD")], at=i * 0.35, until=min(t, (i + 1) * 0.35), dur=0.01)
    if i % 2:
        s.add([line([(560 + 44 * q, 650), (548 + 56 * q, 600)], INK, 7) for q in (0, 1)], at=i * 0.35, until=min(t, (i + 1) * 0.35), dur=0.01)
s.add(noor(880, 850, 430, "kneel", "scared", flip=True))
s.add(you(1490, 640, 420, "lie", "sleep"), until=1.4).add(you(1490, 829, 420, "sit", "surprised"), at=1.4, dur=0.01)
s.shot(t, poolwall())
s.add({"type": "water", "xy": [-10, 240, 1930, 852], "level": [0.33, 0.55], "start": t + 0.3, "end": t2 - 0.4, "color": [HEAT, "#C9520F"], "opacity": 0.88, "wave": 5, "surface": "#FFC08A"})
s.add(marks((640, 540, 440)), text("midnight", 690, 640, 52), at=t + 0.02, dur=0.01)
s.add(pencil(1080, 540, -40, 200, 1.5), at=s.w("two fingers"))
s.shot(t2, indoors(DIM), lamp(960, 170, 0, 1, True, 620, 0.42), you(640, 850, 520, "think", "worried"), noor(1290, 850, 520, "shrug", "worried"), text("?", 960, 420, 190))
s.day("DAY 211")

# ---- p045
s = S("p045")
t, t2, tv = s.w("The lowest sacks"), s.w("And there's that"), s.w("where your lid")
s.add(full(["#4A3526", "#6B4A30"]), rect(-10, 690, 1930, 1090, ["#4A3324", "#241912", "#140E0C"]), rect(-10, 690, 1930, 716, "#7A573C"), [line([(x, 716), (x - 40, 850)], DARKWOOD, 7) for x in range(60, 1960, 230)], rect(-10, 850, 1930, 1090, ["#241912", "#140E0C"]),
      bunk(120, 720, 400, 700), glow(1000, 720, 600, HEAT, 0.25))
s.add({"type": "water", "xy": [-10, 640, 1930, 852], "level": 0.62, "color": [HEAT, "#C9520F"], "opacity": 0.82, "wave": 6, "surface": "#FFC08A"})


def foot(x, y):
    return [line([(x, -420), (x, y - 110)], INK, 26), line([(x, y - 180), (x, y - 14), (x + 150, y)], "#7FA6C9", 58, round=40), line([(x - 28, y - 178), (x + 28, y - 178)], "#D5E1F5", 18)]


td = s.w("your sock")
s.add(mv(foot(960, 520), (0, 200), 0.1, td), until=td + 0.5)
s.add(mv(foot(960, 720), (0, -230), td + 0.5, td + 0.85), at=td + 0.5, dur=0.01)
s.add([mv([dot(960 + 30 * i, 700, 10)], (60 * i, -120 + 14 * i * i), td, td + 0.5) for i in (-2, -1, 1, 2)], at=td, until=td + 0.5, dur=0.01)
s.shot(t, indoors(DIM), lamp(480, 170, 0, 1, True, 460, 0.3), shelf(900, 1700, 480), [sack(1000 + i * 200, 480, 1.05) for i in range(4)], [sack(820 + i * 245, 848, 1.5) for i in range(4)])
for i in range(4):
    x = 820 + i * 245
    s.add(poly([(x - 93, 848), (x - 108, 790), (x - 104, 748), (x - 40, 736), (x + 30, 752), (x + 104, 742), (x + 108, 790), (x + 93, 848)], "#4F3B2A", round=20), at=t + 0.6 + i * 0.25, dur=1.4)
s.add({"type": "water", "xy": [-10, 760, 1930, 850], "level": [0.2, 0.72], "start": t, "end": t2, "color": [HEAT, "#C9520F"], "opacity": 0.8, "wave": 4, "surface": "#FFC08A"})
s.add(you(420, 850, 420, "stand", "scared"))
s.shot(t2, scene_wall(), rect(1330, 262, 1480, 372, "#0B1226"))
s.add(rect(1330, 262, 1480, 372, "#5F6E92", color="#1E2636", width=8), until=tv)
s.add(rect(1316, 372, 1494, 398, "#5F6E92", color="#1E2636", width=8), at=tv, dur=0.01)
s.add(rect(1130, 786, 1330, 850, "#3A281C", color=DARKWOOD, width=6), rect(1130, 730, 1330, 788, "#4A3324", color=DARKWOOD, width=6), noor(1230, 730, 400, "wave", "scared"))
s.add({"type": "water", "xy": [-10, 760, 1380, 850], "level": 0.5, "color": [HEAT, "#C9520F"], "opacity": 0.8, "wave": 4, "surface": "#FFC08A"})
s.add([mv([gaswave(140 + i * 125, 790 - (i % 2) * 60, 170, 14)], (0, -190), t2 + (i % 4) * 0.3, s.end + 1.5, False) for i in range(8)], at=t2 + 0.1, dur=0.8)
s.day("DAY 211")

# ---- p046
s = S("p046")
t38, t29, t = s.w("It was thirty-eight"), s.w("It was twenty-nine"), s.w("It isn't dying")
els, col, row = page(430, 70, 910, 850, ("day", "drain"))
tr = s.w("and runs her")
s.add(indoors(DIM), lamp(900, 170, 0, 1.1, True, 620, 0.42), table(860, 1500, 668), book(1180, 658, 1.5), noor(700, 850, 440, "lean", "worried"), pencil(945, 648, -60, 100))
s.shot(tr, desk(), els, [[text(d, col[0], row(i * 2), 72, PENCIL), text(v, col[1], row(i * 2), 100, PENCIL)] for i, (d, v) in enumerate((("30", "51"), ("99", "38"), ("170", "29")))])
t51 = s.w("The drain was")
for i, (a, b) in enumerate(((t51, t38), (t38, t29), (t29, t))):
    s.add(rect(col[1] - 100, row(i * 2) - 62, col[1] + 100, row(i * 2) + 58, "#F6D95A", opacity=0.7), at=a, dur=0.3).add(text(("51", "38", "29")[i], col[1], row(i * 2), 100, PENCIL, allow_overlap=True), at=a + 0.02, dur=0.01)
P = [(col[1] + 96, row(0) + 34), (col[1] + 96, row(2) + 34), (col[1] + 96, row(4) + 34)]
s.add(legs(pencil(*P[0], -20, 150, 1.6), ((0, P[1][1] - P[0][1]), t38 - 0.7, t38), ((0, P[2][1] - P[1][1]), t29 - 0.7, t29)))
ic = lambda y: rect(1170, y - 78, 1450, y + 78, "#17131A", color="#8794AE", width=6)
y = row(0)
lp = [(1190, y + 34), (1225, y + 34), (1225, y - 34), (1265, y - 34), (1265, y + 34), (1300, y + 34), (1300, y - 34), (1340, y - 34), (1340, y + 34), (1370, y + 34), (1370, y - 34), (1410, y - 34), (1410, y + 34), (1432, y + 34)]
s.add(ic(y), {**flow(lp, HEAT, 13, speed=80), "round": 16}, text("floor", 1610, y, 50), at=t51 + 0.3)
y = row(2)
s.add(ic(y), [rect(1230 + d - 9, y + 4, 1230 + d + 9, y + 52, "#EDE6D6") for d in (0, 78)], [poly(ell_pts(1230 + d, y + 8, 38, 40, 180, 360, 16), "#C9B9A6") for d in (0, 78)], rect(1366, y - 36, 1420, y + 36, "#8FB4DC", color="#1E2636", width=5), text("plates,\nmushrooms", 1640, y, 40), at=t38 + 0.3)
y = row(4)
s.add(ic(y), rect(1200, y - 6, 1420, y + 18, "#6F86AD"), rect(1196, y + 18, 1424, y + 36, "#8A6A4E"), rect(1206, y + 36, 1220, y + 60, "#8A6A4E"), rect(1400, y + 36, 1414, y + 60, "#8A6A4E"), text("her bunk", 1640, y, 46), at=t29 + 0.3)
s.shot(t, indoors(DIM), lamp(760, 170, 0, 1.1, True, 620, 0.42), noor(700, 850, 560, "point_right", [["worried", t], ["surprised", s.w("It's stuck")]]), pencil(1010, 430, 180, 110, 1.4))
s.add([rect(1290, 640, 1640, 700, "#56657F"), rect(1640, -10, 1720, 850, "#33241B"), rect(1720, -10, 1930, 850, NIGHT), rect(1720, 640, 1930, 700, "#56657F")])
s.add(ice_run([(1930, 670), (1650, 670)], 60), text("stuck", 1440, 560, 80), at=s.w("It's stuck"), dur=0.4)
s.day("DAY 211")

# ---- p047
s = S("p047")
t_far, t_back = s.w("that it froze"), s.w("and week after week")
t_snow, t_floor = s.w("first out under"), s.w("and then up through")
s.add(cutaway(loops=LOOPS4, end=DULL, width=10, bunk2=True, lid=True, vent=True, fan=True, nplates=4, mush="on", text_=True, heat=0.45, fx=False))
s.add(ice_run([(1935, 908), (1830, 902), (1772, 884)], 40), at=t_far, dur=2.2)
s.add(ice_run([(1772, 884), (1738, 868), (1700, 838), (1440, 838)], 40), at=t_back, dur=max(3.0, t_snow - t_back + 1.5))
wedge = [(1438, 772), (1438, 738), (1500, 748), (1560, 770), (1620, 800), (1665, 832), (1700, 866), (1640, 852)]
s.add(poly(wedge, [HEAT, "#D9803F"]), at=t_snow, dur=1.4)
s.add(poly(wedge, [ICE, ICE2]), at=t_floor + 0.6, dur=2.2)
s.add({"type": "water", "xy": [506, 756, 1414, 862], "level": [0, 1], "start": t_snow + 0.4, "end": t_floor + 0.4, "color": HEAT, "opacity": 0.85, "wave": 0}, at=t_snow + 0.4)
s.add({"type": "water", "xy": [506, 640, 1414, 740], "level": [0, 0.42], "start": t_floor + 0.3, "end": s.end - 0.6, "color": HEAT, "opacity": 0.8, "wave": 3, "surface": "#FFC08A"}, at=t_floor + 0.3)
s.add(c_noor(1020, "sit", [["worried", 0], ["scared", t_floor]], y=748), c_you(1285, "sit", [["worried", 0], ["scared", t_floor]], y=748), outside_fx(0, False))
s.add(label("ice", 1790, 760, (1800, 868), 48), at=t_far + 1.2, until=t_snow)
s.day("DAY 211")

# ---- p048
s = S("p048", fade_out=0.6, camera=([960, 540, 1], [1000, 560, 1.07], {"start": 0, "end": 5}))
t, tm = s.w("On the wall"), s.w("For seven months")
t2 = t + 0.9
s.add(cutaway(loops=LOOPS4, end=DULL, width=10, bunk2=True, lid=True, vent=True, fan=True, nplates=4, mush="on", text_=True, heat=0.45, fx=False),
      ice_run([(1935, 908), (1830, 902), (1772, 884), (1738, 868), (1700, 838), (1440, 838)], 40), poly(wedge, [ICE, ICE2]), flooded(0.42),
      c_noor(1020, "sit", "worried", y=748), c_you(1285, "sit", "scared", y=748), outside_fx(0, False))
s.shot(tm, indoors(DIM), bigbunk(150, 880, 600), bigbunk(1040, 1770, 600), noor(515, 789, 420, "sit", "scared"), you(1405, 789, 420, "sit", [["worried", tm], ["scared", s.w("could kill")]]))
s.add({"type": "water", "xy": [-10, 600, 1930, 850], "level": [0.42, 0.72], "start": tm, "end": t, "color": [HEAT, "#C9520F"], "opacity": 0.82, "wave": 6, "surface": "#FFC08A"})
back, a, b = wallwords()
s.shot(t, back, rect(-10, -10, 1930, 850, "#0E0907", opacity=0.62), a, b, rect(-10, -10, 1930, 850, "#1A110B", opacity=0.72))
s.shot(t2, back, glow(960, 420, 900, "#FFD080", 0.3), a, b)
for e in s.els:
    if e["type"] == "text":
        e["dur"] = 0.01
s.day(("DAY 211", -s.off))
s.els[-1]["until"] = t
