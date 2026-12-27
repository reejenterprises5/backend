"""Days 211 to 300: Let It Go (p049-p055)."""
from ch6b import DULL, ice_run
from lib import *

HOT54 = "#FF8A3A"
GEAR = dict(coat=SUIT, hood=True, mask=True)

# ---- p049
s = S("p049", fade_in=0.5)
t0, t1, tk1, tk2, t2 = s.w("You go"), s.w("She stays"), s.w("One knock"), s.w("Two knocks"), s.w("I don't care")
s.add(indoors(DIM), lamp(560, 170, 0, 1, True, 460, 0.35), bigdoor(1300, 1620), you(820, 850, 440, "stand", "worried", hood_face="clear", **GEAR), ironbar(706, 846, 706, 480))
s.add(thermometer(1130, 640, 260, 0.08), text("-57 °C", 1130, 750, 64), at=s.w("it's fifty-seven"))
tf = s.w("because Noor's")
s.add(noor(480, 850, 420, "shiver", "sad"), [line([(446 + d, 604), (470 + d, 612)], "#C9D2E4", 20) for d in (6, 40)], at=tf, dur=0.01)
s.shot(t1, indoors(DIM), lamp(1240, 170, 0, 1, True, 460, 0.35), poolcorner(180, 640, lid=True), rect(900, 0, 950, 850, "#56657F"), rect(890, 420, 960, 450, "#7C8BA6"), noor(1200, 850, 440, "kneel", "worried", flip=True))
hx, hy = 1028, 687
up_ = [line([(hx, hy), (hx + 26, hy - 104)], "#C9A06A", 13), rect(hx - 22, hy - 134, hx + 70, hy - 98, "#A6AEBD")]
hit = [line([(hx, hy), (hx - 50, hy - 44)], "#C9A06A", 13), rect(hx - 76, hy - 78, hx - 36, hy - 14, "#A6AEBD")]
knocks = [tk1 + 0.2, tk2 + 0.2, tk2 + 0.65]
a = t1
for k in knocks:
    s.add(up_, at=a, until=k, dur=0.01)
    s.add(hit, [arc(925, 640, 60 + 34 * j, 200, 250, INK, 8) for j in range(2)], [arc(925, 640, 60 + 34 * j, 110, 160, INK, 8) for j in range(2)], at=k, until=k + 0.25, dur=0.01)
    a = k + 0.25
s.add(up_, at=a, dur=0.01)
s.add(text("1 knock: rising", 1400, 330, 60), at=tk1).add(text("2 knocks: come in", 1400, 430, 60), at=tk2)
s.shot(t2, full(["#010208", "#050A18", "#0A1226"]), stars(0, 0, 1920, 600, 60, 5, 0.8), poly([(-200, 760), (700, 748), (1400, 762), (2140, 752), (2140, 1200), (-200, 1200)], ["#3A5284", "#141D38", "#0A1020"], round=80),
       rect(-10, -10, 420, 1090, ["#4A3426", "#372619", "#17100D"]), {"type": "glow", "xy": [150, 380, 330, 800], "spread": 60, "color": "#FFC96B", "strength": 0.6}, rect(130, 360, 350, 830, "#E8B96A", color=DARKWOOD, width=14))
s.add(thermometer(1560, 560, 300, 0.08), text("-57 °C", 1560, 690, 84))
s.add([{**e} for e in mv(ironbar(652, 700, 760, 540), (330, 0), t2, s.end + 0.3, False)], you(600, 836, 400, "walk", "worried", snowshoes=False, move={"by": [330, 0], "start": t2, "end": s.end + 0.3}, **GEAR))
s.day("DAY 211")

# ---- p050
s = S("p050")
ta, tb, tc = s.w("You stand"), s.w("On the sixth"), s.w("and the drain bursts")
ICEWALL = [(860, 830), (850, 700), (890, 600), (960, 540), (1080, 500), (1300, 520), (1560, 470), (1960, 480), (1960, 830)]
yard = lambda w=10: [drainyard(w, color=DULL, end=DULL, warm=0.3, speed=40, x1=870, lampx=640)]
wallice = [poly(ICEWALL, ["#C9E4F8", "#6FA3D6", "#2F5688"], round=40), line(ICEWALL[:-1], "#E8F4FD", 7, round=40), line([(1000, 560), (960, 680), (1010, 760)], "#8FC0E6", 5), line([(1280, 540), (1330, 660), (1290, 790)], "#8FC0E6", 5)]
s.add(yard(), wallice)
s.add(dot(1500, 270, 112, "#101830"), ring(1500, 270, 112, "#3A4A70", 16), text("10 min", 1500, 270, 52))
s.add(arc(1500, 270, 112, -90, 262, "#F6E27A", 16, dur=ta - 0.2, at=0.2))
n = int(ta / 0.45)


def chipper(i, a, b, big=False):
    hit_ = i % 2
    s.add(you(620, 776, 380, "lean", "none" if not big else "worried", tilt=30 if hit_ else 16, hood_face="clear", **GEAR), at=a, until=b, dur=0.01)
    x, y = (806, 618) if hit_ else (770, 590)
    s.add(ironbar(x - 120, y - 40, x + 80, y + 26), at=a, until=b, dur=0.01)
    if hit_:
        s.add(mv([dot(886, 640, 9, "#E8F4FD"), dot(890, 650, 7, "#E8F4FD"), dot(884, 630, 6, "#E8F4FD")], (-60, -80), a, b), at=a, until=b, dur=0.01)


for i in range(n):
    chipper(i, i * 0.45 if i else -s.off, (i + 1) * 0.45 if i < n - 1 else ta)
s.shot(ta, night(700, count=100), house(700, 800, 1.35, True, True), text("trips", 1450, 250, 60))
trips, span_ = 5, (tb - ta - 0.2) / 5
for i in range(trips):
    a = ta + 0.1 + i * span_
    s.add(you(850, 812, 270, "walk", "worried" if i < 3 else "tired", move=[{"by": [250, 0], "start": a - 0.1, "end": a + span_ * 0.5}, {"by": [-250, 0], "start": a + span_ * 0.5, "end": a + span_ + 0.1}], **GEAR), at=a, until=a + span_, dur=0.01)
    s.add(tally(1360, 320, i + 1)[-1], at=a + span_ * 0.8, dur=0.15)
s.shot(tb, yard(), wallice, tally(1360, 250, 6))
s.add(you(560, 776, 380, "lean", "worried", tilt=30, hood_face="clear", **GEAR), ironbar(626, 578, 830, 644), until=tc)
for q, pp in enumerate(([(860, 640), (960, 620), (1010, 560), (1120, 600)], [(960, 620), (1040, 700), (1180, 690)], [(1120, 600), (1260, 560), (1330, 640), (1480, 600)])):
    s.add(line(pp, "#16305A", 11), at=s.w("the ice groans") + q * 0.35, dur=0.4)
s.add([poly([(420, 640), (600, 620), (900, 655), (1300, 630), (1700, 660), (1960, 640), (1960, 830), (420, 830)], ["#6F8CBD", "#3A5284"], round=60)], at=tc, dur=0.01)
s.add([mv([poly([(x, y), (x + 90, y - 30), (x + 130, y + 60), (x + 40, y + 90)], ["#DCEEFB", "#7FB2DE"])], (260 + i * 60, -230 + (i % 3) * 70), tc, s.end + 0.4) for i, (x, y) in enumerate(((900, 560), (1040, 620), (1180, 540), (1330, 600), (1480, 520)))], at=tc, dur=0.01)
s.add(glowline([(420, 780), (1940, 780)], HEAT, 90, 50, 0.6), flow([(430, 790), (1960, 790)], HEAT, 74, speed=700, dash=70, gap=90), at=tc, dur=0.35)
s.add([steam(700 + i * 260, 740, 160, 380, 60, 10, 0.4, 130, seed=i + 2) for i in range(5)], at=tc + 0.2)
s.add(you(560, 742, 340, "stand", "scared", hood_face="clear", **GEAR), at=tc, dur=0.01)

# ---- p051
s = S("p051")
t, t2, t3 = s.w("By morning"), s.w("You can break"), s.w("or you can send")
s.add(indoors(LIT), window(1560, 180, 1780, 400, 6), lamp(960, 250, 0, 1.2, True, 560, 0.42), you(690, 840, 440, "wave", "smile"), noor(1230, 840, 440, "wave", "smile", flip=True), bigtable(), cup(787, 392, 1.1), cup(1133, 392, 1.1))
s.add([steam(787, 360, 30, 90, 18, 6, 0.35, 40), steam(1133, 360, 30, 90, 18, 6, 0.35, 40)])
s.shot(t, full(["#1B2B50", "#101B36", "#0A1020"]), poly([(-200, 90), (500, 200), (1100, 130), (2140, 240), (2140, 500), (-200, 470)], ["#A9BEE2", "#6F8CBD"], round=120), rect(-10, 440, 1930, 700, "#0A0E1A"),
       poly([(-200, 660), (400, 610), (1000, 650), (1500, 600), (2140, 650), (2140, 1200), (-200, 1200)], ["#8CA9D2", "#3A5284", "#18223F", "#10172C"], round=120))
s.add(glowline([(296, 540), (1940, 556)], DULL, 20, 18, 0.35), {**flow([(296, 540), (1940, 556)], DULL, 22, speed=60), "round": 0}, rect(-10, 380, 300, 700, "#56657F"), ring(300, 540, 74, "#8794AE", 16))
s.add([mv([poly([(1960, y0), (560 + 90 * j, y0), (720 + 60 * j, y0 + sg * 34), (900, y0 + sg * 20), (1100, y0 + sg * 44), (1400, y0 + sg * 24), (1960, y0 + sg * 40)], [ICE, ICE2] if sg > 0 else [ICE2, ICE])], (0, sg * 40), t + 0.6, t2) for j, (y0, sg) in enumerate(((452, 1), (662, -1)))])
s.shot(t2, full(["#0A1022", "#131D38", "#0A0F1E"]), rect(140, 200, 900, 800, ["#1B2747", "#131C36"], color="#5D6B85", width=7), ironbar(230, 700, 430, 300), text("chip ice every day", 520, 850, 46) and [])
for i in range(15):
    s.add(tally(500, 290 + 0, 15)[i], at=t2 + 0.2 + i * 0.16, dur=0.1) if i < 10 else s.add(tally(500, 440, 5)[i - 10], at=t2 + 0.2 + i * 0.16, dur=0.1)
s.add(tally(670, 440, 5), tally(500, 590, 10), at=t2 + 2.7, dur=0.5)
s.add(rect(1020, 200, 1780, 800, ["#1B2747", "#131C36"], color="#5D6B85", width=7), at=t3)
s.add(rect(1026, 440, 1200, 560, "#56657F"), poly([(1200, 640), (1774, 610), (1774, 796), (1026, 796), (1026, 660)], ["#8CA9D2", "#3A5284"]), glowline([(1190, 500), (1500, 500), (1560, 640), (1770, 650)], HEAT, 40, 30, 0.5), {**flow([(1190, 500), (1500, 500), (1560, 620), (1774, 632)], HEAT, 44, speed=260), "round": 60}, at=t3 + 0.2)

# ---- p052
s = S("p052")
t1, tn, t2, tl, t3, t4 = s.w("Out comes"), s.w("and by night"), s.w("You take half"), s.w("The lettuce goes"), s.w("Then Noor"), s.w("without a word")
base = dict(loops=LOOPS4, end=DULL, width=12, bunk2=True, lid=True, vent=True, fan=True, text_=True, fx=False)
s.add(cutaway(nplates=4, **base), cupboard("on"), mushrooms())
s.add(branch(), until=t1 + 0.6)
s.add(line([(392, 756), (466, 756)], "#33241B", 1), cupboard("cold"), mushrooms(True), at=tn, dur=0.7)
s.add(c_noor(1010, "stand", "worried"), c_you(700, "point_left", "worried"), outside_fx())
s.shot(t2, indoors(["#1B1715", "#2E2520"]))
P = [(-20, 700), (1940, 700)]
s.add(glowline(P, HEAT, 40, 34, 0.4), table(1240, 1760, 560, 850) and [], rect(1180, 520, 1780, 540, DARKWOOD), lettucetray(1480, 518, 460, 6))
for i in range(8):
    x = 190 + i * 220
    s.add([rect(x - 58, y, x + 58, y + 66, "#8FB4DC", color="#1E2636", width=7) for y in (604, 730)], until=t2 + 0.7 + (i // 2) * 0.35 if i % 2 else None)
lamps = [(300, None), (700, s.w("which leaves")), (1100, s.w("which leaves") + 0.8), (1480, tl)]
for x, off in lamps:
    s.add([line([(x, 0), (x, 200)], DARKWOOD, 6), dot(x, 236, 32, "#55504A")])
    s.add(glow(x, 260, 460, "#FFD080", 0.42), dot(x, 236, 32, "#FFF0C0"), until=off)
s.add(lettucetray(1480, 518, 460, 6, True), at=tl, dur=0.3)
s.add(flow(P, HEAT, 42, speed=150))
s.shot(t3, indoors(COLD), lamp(460, 170, 0, 1, True, 420, 0.3), bigbunk(1000, 1680, 600))
fl = [(-20, 790), (1100, 790), (1100, 740), (1500, 740), (1500, 790), (1940, 790)]
s.add(glowline(fl, HEAT, 30, 26, 0.35), {**flow(fl, HEAT, 30, speed=110)}, rect(1060, 760, 1130, 816, "#7C8BA6", color="#1E2636", width=5))
for i in range(int((t4 - t3) / 0.4) + 1):
    d = 26 if i % 2 else -10
    a, b = t3 + i * 0.4, t3 + (i + 1) * 0.4
    s.add([line([(966, 692 + 0), (1088, 776 + d * 0.6)], "#A6AEBD", 15), arc(1096, 784 + d * 0.6, 20, 60, 340, "#A6AEBD", 11)], at=a, until=b if b < t4 else None, dur=0.01)
s.add(noor(790, 850, 430, "kneel", "sad", coat=SUIT))
s.shot(t4, cutaway(loops=LOOP1, end="#E8864A", width=15, bunk2=True, lid=True, vent=True, fan=True, text_=True, fx=False, wall=["#33303A", "#544C4C"], mush="cold", nplates=2))
s.add(c_noor(1020, "sit", "sad", y=748, coat=SUIT), c_you(1285, "sit", "worried", y=748, coat=MYCOAT), outside_fx(), steam(1052, 580, 40, 70, 14, 6, 0.55, 26), steam(1317, 580, 40, 70, 14, 6, 0.55, 26, seed=5))

# ---- p053
s = S("p053")
t1, t2, tf = s.w("and you cover"), s.w("The water runs"), s.w("It still freezes")
tb, tm, ts = s.w("boards"), s.w("mattresses"), s.w("and snow")
BK = [(-200, 700), (600, 696), (1180, 702), (1300, 730), (1400, 850), (1470, 1010), (1560, 1200), (-200, 1200)]
s.add(full(NIGHT), stars(0, 0, 1920, 600, 130, 5), hills("#101A36", 600), poly([(1180, 900), (1500, 720), (1960, 660), (1960, 1090), (1180, 1090)], ["#26375F", "#121B33"], round=90))
s.add(glow(300, 480, 560, "#FFD080", 0.32))
# snow bank behind the trench, then the ground
s.add(poly([(-200, 590), (300, 600), (700, 584), (1080, 604), (1300, 660), (1400, 800), (1300, 860), (-200, 860)], ["#6F8CBD", "#3A5284"], round=70),
      poly(BK, ["#3A3148", "#1B1B2C", "#0D0E18"], round=40), line([(1200, 706), (1300, 732), (1400, 852), (1470, 1010), (1530, 1140)], "#7F9CCB", 16, round=40))
# the bathhouse end wall
s.add(rect(-10, 300, 190, 700, ["#4A3426", "#372619"]), [line([(-10, y), (184, y)], "#2F2017", 4) for y in range(360, 700, 60)], rect(180, 300, 204, 706, DARKWOOD),
      poly([(-20, 250), (120, 262), (236, 292), (236, 316), (-20, 316)], "#C7D6EE", round=20), rect(40, 420, 136, 520, LAMP, color=DARKWOOD, width=8), line([(88, 420), (88, 520)], DARKWOOD, 5))
# lantern on a post, spare pipe, shovel in the snow
s.add(line([(300, 612), (300, 400), (346, 400)], "#6B5340", 12), rect(326, 424, 366, 480, "#FFF0C0", color=DARKWOOD, width=6), line([(346, 400), (346, 424)], DARKWOOD, 6))
s.add([rect(690 + i * 14, 590 - i * 24, 900 - i * 14, 612 - i * 24, "#56657F", color="#2A3348", width=4) for i in range(3)], until=ts)
s.add(line([(1190, 640), (1222, 470)], "#C9A06A", 12), poly([(1168, 624), (1214, 632), (1204, 690), (1172, 684)], "#A6AEBD"), until=ts)
# the pipe goes down piece by piece
for i, (a, b) in enumerate(((190, 540), (540, 890), (890, 1240))):
    s.add(rect(a, 655, b, 700, "#56657F", color="#2A3348", width=4), rect(b - 26, 648, b, 706, "#7C8BA6"), at=(0.3, 1.2, 2.3)[i], dur=0.3)
s.add(you(560, 652, 330, "crouch", "none", coat=MYCOAT, hood=True), noor(1010, 652, 330, "crouch", "none", flip=True, coat=SUIT, hood=True), until=t1)
# they step back and lay the cover on, standing behind the trench
s.add(you(440, 652, 330, "lean", "none", tilt=26, coat=MYCOAT, hood=True), noor(1080, 652, 330, "lean", "none", tilt=26, flip=True, coat=SUIT, hood=True), at=t1, until=ts, dur=0.01)
s.add(you(440, 652, 330, "stand", "none", coat=MYCOAT, hood=True), noor(1080, 652, 330, "stand", "none", coat=SUIT, hood=True), at=ts, dur=0.01)
s.add([rect(200 + i * 206, 628, 200 + (i + 1) * 206, 654, "#A87B4F", color=DARKWOOD, width=4) for i in range(5)], at=tb - 0.2, dur=0.3)
s.add([rect(204 + i * 171, 580, 204 + i * 171 + 165, 627, MATT, color="#3F4B69", width=5) for i in range(6)], at=tm - 0.1, dur=0.3)
s.add(poly([(200, 700), (200, 556), (500, 548), (900, 552), (1200, 560), (1290, 624), (1320, 740)], ["#C7D6EE", "#6F8CBD"], round=50), at=ts, dur=0.6)
s.add(snow(210, 0, 1920, 850, 60, floor=[(210, 560), (1200, 560), (1330, 740), (1470, 850), (1920, 850)]))
# the whole system, running
s.shot(t2, wide(people=xf([c_noor(1010, "stand", "none", coat=SUIT), c_you(1120, "stand", "none", coat=MYCOAT)], WK, WDX, WDY)))
# down the bank: the water freezes at the bottom, with a whole hillside still empty
SL = [(-300, 300), (300, 300), (540, 306), (680, 400), (860, 610), (1040, 730), (1300, 790), (1600, 820), (2220, 836)]
s.shot(tf, full(NIGHT), stars(0, 0, 1920, 700, 170, 5), hills("#101A36", 640), glow(250, 230, 360, "#FFD080", 0.22), poly(SL + [(2220, 1300), (-300, 1300)], ["#5F7BAE", "#33487A", "#1A2646", "#0E152A"], round=70), line(SL, "#B9CCEB", 6, round=70),
       house(230, 302, 0.5, True), poly([(350, 304), (380, 274), (500, 276), (552, 312)], "#C7D6EE", round=24),
       you(420, 280, 96, "stand", "none", coat=MYCOAT, hood=True), noor(476, 280, 96, "stand", "none", coat=SUIT, hood=True))
tw, th = s.w("far below"), s.w("whole hillside")
I1 = [(850, 640), (900, 604), (960, 640), (1030, 668), (1090, 736), (1100, 768), (1000, 770), (900, 720)]
I2 = [(1010, 730), (1070, 680), (1160, 700), (1260, 716), (1340, 770), (1350, 806), (1200, 806), (1060, 780)]
I3 = [(1270, 780), (1350, 722), (1460, 738), (1580, 752), (1680, 796), (1690, 834), (1500, 836), (1320, 820)]
for p_, a, d in ((I3, th + 0.1, 1.0), (I2, tw + 0.5, 1.0), (I1, tf + 0.4, 0.9)):
    s.add(poly(p_, [ICE, "#5B8FC4"], round=34), line(p_[:-2], "#E3F1FC", 6, round=34), at=a, dur=d)
s.add(glowline([(530, 300), (680, 392), (850, 600)], HEAT, 26, 24, 0.4), {**flow([(520, 300), (560, 306), (690, 392), (870, 606), (960, 668)], HEAT, 22, ICE, 230), "round": 50})
s.add(steam(700, 380, 240, 230, 44, 10, 0.26, 50), snow(0, 0, 1920, 800, 60))
s.add(label("ice", 1010, 470, (985, 636), 60), at=s.w("freezes"))

# ---- p054
s = S("p054")
t, t2, t3 = s.w("By the next"), s.w("Drain, fifty-four"), s.w("You're colder")
tp = s.w("One finger")
s.add(indoors(["#33303A", "#544C4C"]), lamp(960, 170, 0, 1, True, 500, 0.35), poolcorner(180, 640), noor(880, 850, 430, "kneel", "worried", flip=True, coat=SUIT), pencil(712, 690, -20, 90, 1.1), you(1300, 850, 420, "stand", "worried", coat=MYCOAT))
s.shot(tp - 0.4, poolwall())
s.add({"type": "water", "xy": [-10, 240, 1930, 852], "level": [0.62, 0.17], "start": tp - 0.3, "end": s.w("floor is dry") + 0.6, "color": [HEAT, "#C9520F"], "opacity": 0.88, "wave": 5, "surface": "#FFC08A"})
s.add(marks((500, 590, 680, 770), 860, 1060))
s.add(pencil(1080, 590, -40, 200, 1.5), at=tp, until=s.w("and then three")).add(pencil(1080, 770, -40, 200, 1.5), at=s.w("and then three"), dur=0.01)
s.add(rect(560, 552, 820, 628, "#2C3039"), text("1 finger", 690, 590, 54), at=s.w("One finger")).add(rect(560, 732, 820, 808, "#2C3039"), text("3 fingers", 690, 770, 54), at=s.w("and then three"))
els, col, row = page(480, 70, 1440, 850)
s.shot(t2, desk(), els, text("170", col[0], row(0), 72, PENCIL), text("29", col[2], row(0), 84, PENCIL), text("214", col[0], row(2) + 30, 84, PENCIL))
s.add(text("54", col[2], row(2) + 30, 170, PENCIL), pencil(col[2] + 124, row(2) + 60, -40, 200, 1.6)).add(ring(col[2], row(2) + 30, 124, "#C8452E" and "#2E8B6A", 11), at=s.w("best number"), dur=0.7)
s.shot(t3, indoors(["#33303A", "#544C4C"]), lamp(960, 200, 0, 1.1, True, 620, 0.45), bigbunk(480, 1440, 640), you(860, 838, 440, "sit", [["tired", t3], ["smile", s.w("and you're going")]], coat=MYCOAT), noor(1060, 838, 440, "sit", [["tired", t3], ["smile", s.w("and you're going")]], coat=SUIT, flip=True))
s.add(steam(930, 440, 50, 100, 20, 6, 0.4, 34), steam(1120, 440, 50, 100, 20, 6, 0.4, 34, seed=5))
s.day(("DAY 214", t2))

# ---- p055
s = S("p055", fade_out=0.6)
tb, t2, t3 = s.w("and that leaves"), s.w("Noor holds"), s.w("You forget")
s.add(indoors(DIM), lamp(960, 170, 0, 1, True, 560, 0.35), glow(740, 700, 600, "#FFD080", 0.25), [[sack(480 + i * 260, 848, 1.5, None, "#8A6A48"), poly([(480 + i * 260 + a, 848 - b) for a, b in ((-93, 0), (-108, 58), (-104, 100), (-40, 112), (30, 96), (104, 106), (108, 58), (93, 0))], "#4A3424", round=20)] for i in range(3)])
s.add([cross(480 + i * 260, 740, 80, "#F27C93", 15) for i in range(3)], at=s.w("ruined"), dur=0.4).add(text("-40 kg", 1440, 660, 110), at=s.w("forty kilos"))
s.shot(tb, indoors(DIM), lamp(960, 170, 0, 1.1, True, 620, 0.4), table(420, 1500, 720), [[bowl(x, 712, 1.35, 0.55, "#D8BE8E"), [bean(x - 66 + (i * 53) % 140, 652 + (i * 31) % 40, 0.8, a=i * 1.7) for i in range(6)]] for x in (680, 1240)])
s.add(text("a little over half", 960, 440, 72), at=s.w("half rations"))
s.shot(t2, indoors(DIM), lamp(560, 170, 0, 1, True, 460, 0.35), noor(960, 850, 540, "stand", "tired"))
s.add(line([(908, 612), (936, 622), (984, 622), (1012, 612)], "#191316", 17), line([(908, 612), (936, 622), (984, 622), (1012, 612)], "#B9BFCC", 9), line([(1006, 612), (1040, 650), (1030, 700)], "#B9BFCC", 9, round=20), ring(1010, 604, 16, "#B9BFCC", 8), at=t2 + 0.5)
s.add(text("radio cable", 1330, 612, 60), line([(1150, 612), (1050, 612)], "#A3B1C9", 5), at=s.w("with radio cable"))
s.shot(t3, chesstable([["none", t3], ["worried", s.w("whose move")]], "tired"))
s.add(text("?", 690, 300, 120), at=s.w("whose move"))
s.add(noor(1230, 850, 420, "sit", "smile") and [], [line([(1230, 540), (1130, 610), (1080, 640)], INK, 15)], at=s.w("and gently"), dur=0.4)
s.add(line([(690, 540), (780, 600), (858, 612)], INK, 15), at=t3 + 0.6, dur=0.4)
s.day(("DAY 214", t3), ("DAY 240", t3 + 0.4), ("DAY 270", t3 + 0.7), ("DAY 300", t3 + 1.0))
