"""Days 101 to 170: Noor's Walk (p035-p040)."""
from ch5 import DRAIN29, DRAIN38, heater
from lib import *

FROST = "#DDEBFA"


def station(cold=False, lamp_on=True):
    """Noor's weather station, full frame."""
    return [indoors(SLATECOLD if cold else SLATE), window(1440, 170, 1700, 420, 4), lamp(960, 170, 0, 1, lamp_on, 460, 0.3)]


def can(x, y, k=1.0, col="#9AA7BD"):
    return [rect(x - 24 * k, y - 62 * k, x + 24 * k, y, col, color="#1E2636", width=4), rect(x - 24 * k, y - 44 * k, x + 24 * k, y - 18 * k, "#D9CDB0")]


def snowfield(y=620, flip=False):
    """Huge dark snowfield with the line of poles into the distance."""
    return [full(NIGHT), stars(0, 0, 1920, y - 10, 170, 5, 0.9), hills("#0F1935", y), field(y), poles((1700, 846), (230, y + 22), 10)]


# ---- p035
s = S("p035", fade_in=0.5)
t, t2 = s.w("The fuel looks"), s.w("Her generator")
s.add(station(True), heater(1130, 850, False), noor(850, 850, 420, "kneel", [["surprised", 0], ["worried", 2.0]]))
s.add([line([(1090 + i * 40, 600), (1090 + i * 40, 560)], "#7FB2DE", 6) for i in range(3)], at=s.w("heater's stopped"))
s.shot(t, night(660, count=80))
s.add(rect(560, 760, 620, 860, "#39404F"), rect(1180, 760, 1240, 860, "#39404F"), rect(470, 400, 1330, 780, "#7D8AA3", color="#1E2636", width=12), rect(500, 430, 1300, 750, "#202838"),
      rect(500, 520, 1300, 750, ["#C9B36A", "#9C8744"]), line([(480, 392), (1320, 392)], "#D5E1F5", 26), rect(1330, 660, 1940, 730, "#7D8AA3"), rect(1300, 674, 1940, 716, "#202838"), rect(1300, 678, 1420, 714, "#C9B36A"))
lumps = [(600, 700), (690, 640), (780, 710), (870, 650), (960, 705), (1050, 640), (1130, 700), (1220, 660), (1290, 696), (1370, 696), (1430, 696)]
s.add([[poly([(x + 44 * math.cos(a) * (1 + 0.16 * math.sin(3 * a + x)), y + 27 * math.sin(a) * (1 + 0.16 * math.cos(2 * a + x))) for a in [i * math.pi / 9 for i in range(18)]], "#F4F1E4", color="#C9C2A6", width=4)] for x, y in lumps[:-1]], at=t + 0.2, dur=0.9)
s.add(poly([(1350, 676), (1450, 680), (1462, 696), (1450, 712), (1350, 714)], "#F4F1E4"), at=s.w("candle wax"))
s.add(text("winter diesel", 900, 300, 66), at=s.w("winter diesel")).add(text("like wax", 1580, 590, 60), at=s.w("candle wax"))
s.shot(t2, station(True), table(1000, 1500, 668), radio(1240, 668, 1.0), noor(850, 850, 420, "lean", "worried"))
s.add(steam(905, 480, 90, 140, 28, 6, 0.4, 45))
bx, by = 420, 360
s.add(rect(bx - 120, by - 60, bx + 120, by + 60, "#141A28", color=INK, width=8), rect(bx + 124, by - 24, bx + 144, by + 24, INK))
n = max(1.0, s.end - t2 - 0.6)
for i in range(4):
    s.add(rect(bx - 104 + i * 54, by - 44, bx - 60 + i * 54, by + 44, "#F27C93" if i == 0 else LAMP), until=t2 + 0.6 + n * (3 - i) / 3.2 if i else None)
s.day("DAY 103")

# ---- p036
s = S("p036")
t, t2 = s.w("You say nothing"), s.w("You tell her that")
s.add(indoors(LIT), shelf(1080, 1800, 330), [sack(1180 + i * 180, 330, 0.95) for i in range(4)], lamp(560, 170, 0, 1, True, 460, 0.35), you(330, 850, 420, "think", "worried"))
s.add(rect(640, 600, 1760, 660, "#1E1510", color=DARKWOOD, width=6), text("day 365", 1700, 720, 46))
s.add(rect(644, 604, 644 + 1112 * 300 / 365, 656, "#F6E27A"), text("2 people", 1020, 540, 58), at=s.w("For two people"), dur=0.8)
s.add(line([(644 + 1112 * 300 / 365, 584), (644 + 1112 * 300 / 365, 676)], "#F27C93", 9), text("day 300", 1500, 540, 58, "#FFB3C2"), at=s.w("around day three"))
s.shot(t, split(LIT, SLATECOLD, link=False, lr=True), you(380, 850, 420, "stand", "sad"), noor(1540, 850, 420, "stand", "sad"))
s.add([dot(e["x"], e["y"], 5, "#6F7B93") for e in radiolink()])
pulse(s, s.w("You've counted"), t2, waves(870, 590, 1, 0.8))
s.shot(t2, split(LIT, SLATECOLD, link=False), noor(1540, 850, 420, "stand", [["sad", t2], ["surprised", s.w("to come anyway")]]))
s.add(you(380, 850, 420, "think", "worried"), line([(468, 536), (468, 508)], "#39404F", 24), dot(468, 498, 21, "#8FA0BC"))
s.add([dot(e["x"], e["y"], 5, "#6F7B93") for e in radiolink()])
s.add([[glow(e["x"], e["y"], 40, LAMP, 0.6), dot(e["x"], e["y"], 8, LAMP)] for e in radiolink()], at=s.w("You tell her to"), dur=0.6)
s.day("DAY 103")

# ---- p037
s = S("p037")
t0, t1, t2 = s.w("Noor has"), s.w("and a small sledge"), s.w("The road has")
s.add(station(True), [])
s.add(thermometer(1310, 640, 260, 0.14), text("-44 °C", 1310, 750, 60), at=s.w("forty-four"))
steps = [(0, {}), (s.w("a polar suit"), dict(coat=SUIT, hood=True, hood_face="clear")), (s.w("a face mask"), dict(coat=SUIT, hood=True, hood_face="clear", mask=True)),
         (s.w("snowshoes"), dict(coat=SUIT, hood=True, hood_face="clear", mask=True, snowshoes=True)), (t1 + 0.0, None)]
for (a, kw), (b, _) in zip(steps, steps[1:]):
    s.add(noor(860, 846, 480, "stand", [["none", a]] if a else [["worried", 0], ["none", 2.5]], **kw), at=a, until=b, dur=0.01)
s.add(label("polar suit", 480, 610, (770, 610), 52), at=steps[1][0]).add(label("mask", 520, 470, (800, 480), 52), at=steps[2][0]).add(label("snowshoes", 470, 800, (770, 842), 52), at=steps[3][0])
s.shot(t1, station(True), rect(760, 808, 1330, 826, "#A87B4F"), line([(700, 780), (740, 842), (1350, 842)], "#A87B4F", 14), [rect(x, 824, x + 16, 842, "#A87B4F") for x in (820, 1040, 1260)], rect(960, 700, 1290, 806, "#7C8FA8", color=INK, width=5), line([(1070, 702), (1070, 804)], INK, 5), line([(1180, 702), (1180, 804)], INK, 5))
s.add(noor(560, 850, 460, "crouch", "none", coat=SUIT, hood=True, hood_face="clear"))
s.add(mv(xf(book(0, 0, 0.75), 1, 880, 690), (0, 100), t1 + 0.5, t1 + 1.1), at=t1 + 0.3, dur=0.01)
for i in range(3):
    s.add(mv(can(1030 + i * 90, 640), (0, 58), t1 + 0.9 + i * 0.4, t1 + 1.3 + i * 0.4), at=t1 + 0.8 + i * 0.4, dur=0.01)
s.shot(t2, snowfield())
s.add(noor(1590, 836, 190, "walk", "none", flip=True, **polar(), move={"by": [-330, -52], "start": t2 + 0.4, "end": s.end + 0.5}))
s.day("DAY 103")

# ---- p038
s = S("p038")
tb, th, t1, t2 = s.w("Then she says"), s.w("the radio hisses"), s.w("You carry"), s.w("You go out")
s.add(snowfield(), noor(1350, 806, 100, "walk", "none", flip=True, **polar(), move={"by": [-640, -86], "start": 0, "end": t1}))
wave_ = [(150 + i * 36, 300 - 90 * math.sin(i / 45 * math.pi)) for i in range(46)]
s.add([dot(x, y, 5, INK) for x, y in wave_], until=th)
import random
random.seed(8)
s.add([mv([dot(x, y, 5, "#8794AE")], (random.uniform(-26, 26), random.uniform(20, 90)), th, t1 - 0.2) for i, (x, y) in enumerate(wave_) if i % 3], at=th, until=t1 - 0.7, dur=0.01)
s.add([mv([dot(x, y, 4, "#56617A")], (random.uniform(-26, 26), random.uniform(60, 110)), th, t1) for i, (x, y) in enumerate(wave_) if i % 7 == 0], at=th, dur=0.01)
s.shot(t1, indoors(DIM), window(1000, 180, 1440, 560, 6), table(960, 1480, 690))
s.add(glow(1220, 560, 460, "#FFD080", 0.65), rect(1180, 640, 1260, 688, DARKWOOD), rect(1192, 540, 1248, 642, "#FFF0C0", color=DARKWOOD, width=8), poly([(1176, 540), (1264, 540), (1220, 500)], DARKWOOD), you(740, 850, 420, "lean", "worried"))
s.shot(t2, full(["#010208", "#050A18", "#0A1226"]), poly([(-20, 720), (700, 706), (1400, 722), (1940, 712), (1940, 1090), (-20, 1090)], ["#1D2A4A", "#0D142A", "#070C1A"], round=80))
s.add({"type": "glow", "xy": [300, 660, 340, 688], "spread": 30, "color": "#FFC96B", "strength": 0.8}, rect(262, 640, 372, 716, "#1A130E"), poly([(250, 642), (317, 604), (384, 642)], "#8FA0BC"), rect(300, 660, 336, 688, LAMP),
      line([(1240, 838), (1240, 420)], "#8E9DB8", 14), line([(1240, 420), (1240, 480)], "#F27C93", 18))
s.add(you(1090, 840, 380, "cheer", [["scared", t2], ["sad", s.w("You can't go")]], coat=MYCOAT, hood=True), until=s.w("You can't go"))
s.add([line([(1170 + 46 * i, 440 + q * 34), (1210 + 46 * i, 440 + q * 52)], INK, 7) for i in range(0) for q in (-1, 0, 1)])
s.add(you(1090, 840, 380, "stand", "sad", coat=MYCOAT, hood=True), at=s.w("You can't go"), dur=0.01)
pulse(s, s.w("and shout"), s.w("You can't go"), waves(1320, 520, 1, 1.4), 0.5, 0.3)
tn, tl = s.w("You can't go"), s.w("nobody comes")
s.add(steam(1118, 552, 70, 130, 22, 5, 0.38, 38), at=tn + 0.2)
s.add(snow(0, 0, 1920, 712, 45, speed=38, size=3.5, drift=14), at=t2)
s.add(glow(318, 676, 190, "#FFC96B", 0.55), at=tl, dur=1.8)
s.scene["camera"] = {"from": [960, 540, 1], "to": [905, 560, 1.09], "start": tn, "end": s.end, "ease": True}
s.day("DAY 103")

# ---- p039
s = S("p039", fade_out=0.6)
t1, t2, t3 = s.w("It's Noor"), s.w("You warm"), s.w("Is there lettuce")
s.add(night(680, count=150), house(1220, 790, 0.9, True), noor(690, 800, 150, "walk", "tired", **polar(mask=FROST, coat="#8FA6CC", hood="#C9DCF2"), move={"by": [580, -4], "start": 0, "end": t1 + 0.0}, allow_overlap=True))
s.add([line([(1262 + 0 * i, 700 + i * 16), (1240, 694 + i * 16)], INK, 5) for i in range(3)], at=s.w("something scrapes"), until=t1)
s.shot(t1, indoors(LIT), lamp(1300, 170, 0, 1, True, 520, 0.4), rect(320, 250, 700, 850, "#060A18"), stars(330, 260, 690, 640, 24, 3), poly([(320, 760), (700, 748), (700, 850), (320, 850)], ["#8CA9D2", "#4C6A9C"]), line([(320, 850), (320, 250), (700, 250), (700, 850)], DARKWOOD, 20),
       poly([(700, 250), (820, 290), (820, 880), (700, 850)], "#4A3324", color=DARKWOOD, width=8))
s.add(noor(850, 850, 420, "lean", "tired", tilt=30, coat="#8FA6CC", hood="#DDEBFA", hood_face="clear", mask=FROST), you(1130, 850, 430, "lean", [["surprised", t1], ["worried", t1 + 1.6]], flip=True, tilt=10))
s.add([dot(640 + (i * 97) % 430, 420 + (i * 61) % 380, 5, "#E8F2FF") for i in range(16)], snow(320, 250, 700, 760, 30))
s.shot(t2, indoors(LIT), lamp(960, 160, 0, 1, True, 620, 0.45), glow(700, 560, 420, "#FFD080", 0.18))
WOOL, HEM = "#8A4A5A", "#D9B8A8"
s.add(noor(700, 850, 371, "stand", [["tired", t2], ["smile", t3]], head=1.54))
# blanket: over her shoulders and down both sides, open at the front
s.add([poly([(700 + d * q, y) for q, y in ((14, 578), (70, 582), (128, 640), (168, 770), (58, 770), (40, 660))], WOOL, color=HEM, width=6, round=26) for d in (-1, 1)],
      [line([(700 + d * 112, 652), (700 + d * 134, 766)], HEM, 5) for d in (-1, 1)])
# low table, then the basin standing on it: back, water, her arms, front
BX, BY = 700, 678
s.add(rect(480, 768, 920, 792, "#6B4A34", color=DARKWOOD, width=5), rect(502, 792, 898, 860, ["#4A3324", "#38261B"]))
s.add(poly([(BX - 152, BY), (BX + 152, BY), (BX + 112, 766), (BX - 112, 766)], "#C3CCDA", color="#EEF2F8", width=6), ell(BX, BY, 152, 27, "#7FC0EC", color="#EEF2F8", width=7))
s.add([mv([line([(BX + d * 22, 592), (BX + d * 88, 646), (BX + d * 58, 682)], INK, 15), [line([(BX + d * 58, 680), (BX + d * (58 - f), 694)], INK, 7) for f in (-10, 3, 16)]], (0, 5), a, b) for d in (-1, 1) for a, b in ((t2 + 0.6, t2 + 2.6),)])
s.add([arc(BX + d * 58, 690, 32, 200, 340, "#D8EEFB", 4, ry=8) for d in (-1, 1)], [arc(BX, BY, 152, 0, 180, "#EEF2F8", 7, ry=27)])
s.add(steam(700, 665, 170, 120, 24, 7, 0.22, 26))
s.add(text("warm, never hot", 700, 350, 56), at=s.w("in warm water"), until=t3 - 0.3)
s.add(you(1110, 850, 420, "kneel", [["worried", t2], ["none", s.w("because your own")]], flip=True), until=t3)
s.add(you(1110, 850, 420, "kneel", "smile", flip=True), leaf(944, 690, 1.0, 14), at=t3, dur=0.01)

# ---- p040
s = S("p040", fade_out=0.6)
t0, t1, t2, t3 = s.w("and run another"), s.w("You both eat"), s.w("Noor takes"), s.w("She looks")
base = dict(end=DRAIN38, lid=True, vent=True, fan=True, nplates=4, mush="on", text_=True, fx=False)
s.add(cutaway(loops=LOOPS3, width=15, **base))
s.add(bunk(905, 1135), at=0.4, dur=1.0)
s.add(rect(642, 758, 1412, 862, "#17131A"), glowline(loop_points(LOOPS4), HEAT, 26, 20, 0.4), line([(1436, 838), (1652, 838)], "#15192A", 24), ell(1772, 884, 72, 18, "#0D1122"), at=t0, dur=0.3)
s.add(ell(1772, 884, 50, 9, DRAIN29, color="#C9A596", width=3), flow(loop_points(LOOPS4) + [(1712, 838), (1736, 874)], HEAT, 11, DRAIN29, 100), at=t0, dur=1.6)
s.add(c_noor(860, "stand", "none"), c_you(1200, "point_left", "smile"), outside_fx())
s.shot(t1, indoors(LIT), lamp(960, 170, 0, 1.1, True, 620, 0.45), table(420, 1500, 720), [[bowl(x, 712, 1.35, 0.75, "#D8BE8E"), [bean(x - 76 + (i * 53) % 160, 634 + (i * 31) % 54, 0.8, a=i * 1.7) for i in range(9)]] for x in (680, 1240)])
s.add(text("3/4", 680, 470, 84), text("3/4", 1240, 470, 84), at=s.w("three-quarters"))
els, col, row = page(660, 70, 1260, 850, ("day", "drain"))
s.shot(t2, desk(), els, text("30", col[0], row(0), 72, PENCIL), text("51", col[1], row(0), 100, PENCIL), text("99", col[0], row(2), 72, PENCIL), text("38", col[1], row(2), 100, PENCIL), text("170", col[0], row(4), 72, PENCIL))
s.add(text("29", col[1], row(4), 116, PENCIL), pencil(col[1] + 96, row(4) + 30, -35, 240, 1.7), at=s.w("Drain, twenty"))
s.add(ring(col[1], row(4), 78, "#B8455E", 8), at=t3, dur=0.8)
s.day(("DAY 170", t2))
