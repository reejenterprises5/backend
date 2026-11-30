from lib import *  # noqa
from scenes_a import SL, SLS, slice_els, NX, NY, NH  # noqa

# ======================= LAYING
s = S("p017")
WL = 520
s.add(wavy_h(80, 1840, WL + 40, 7, 14, 4, "muted"), at=0)
s.add(cutaway_ship(960, WL, 1.3), at=0, dur=0.8)
tanks = tank_xy(960, WL, 1.3)
for k, (x0, y0, x1, y1) in enumerate(tanks):
    s.add(box(x0, y0, x1, y1, width=7), at=s.w("giant round tanks", 0.3 * k))
    s.add(path(ellipse((x0 + x1) / 2, y1 - 6, (x1 - x0) / 2, 14, 0, 180, 16), "ink", 5), at=s.w("giant round tanks", 0.3 * k))
wk = s.w("workers coil")
for k, (x0, y0, x1, y1) in enumerate(tanks):
    for i, el in enumerate(coil_lines(x0, y0 + 40, x1, y1, 3)):
        s.add(el, at=wk + 0.8 * i + 0.3 * k)
    for j, x in enumerate((x0 + 80, x1 - 80)):
        s.add(man(x, y1 - 2, 110, "walk", "none", flip=bool(j)), hard_hat(x, y1 - 2, 110), at=wk + 0.2 * j)
s.add(label("1,000s of km of cable", 1340, 170), at=s.w("thousands of kilometres"))
s.add(text("by hand", 1340, 245, 36, "muted"), at=s.w("often by hand"))

s = S("p018")
s.add(wavy_h(80, 600, 200, 6, 5, 4), ship(300, 200, 0.6), at=0)
for k, r in enumerate((70, 140, 210, 280)):
    s.add(path(ellipse(300, 230, r * 0.9, r, 40, 140, 14), "muted", 5), at=s.w("with sound", 0.3 * k), dur=0.3)
MP = (640, 100, 1800, 840)
mp = s.w("looking for a safe")
s.add(slide([box(*MP, width=7)], "from-right"), at=mp - 0.6)
s.add(volcano(880, 380, 0.8), at=s.w("underwater volcanoes"))
cl = [(1250, 520), (1225, 580), (1265, 640), (1230, 700), (1270, 760), (1245, 820)]
s.add(path(cl, "ink", 8), path([(p[0] + 30, p[1]) for p in cl], "muted", 4), at=s.w("steep cliffs"))
s.add(wreck(1020, 760, 0.7), at=s.w("old shipwrecks"))
s.add(label("volcano", 880, 140, size=36), at=s.w("underwater volcanoes"))
s.add(label("wreck", 1020, 620, size=36), at=s.w("old shipwrecks"))
s.add(label("cliff", 1350, 540, size=36), at=s.w("steep cliffs"))
ROUTE = [(660, 600), (800, 560), (960, 500), (1130, 430), (1300, 330), (1470, 360), (1600, 470), (1780, 420)]
s.add(dashed(ROUTE, color="ink", width=7, t0=s.w("anything else"), t1=s.w("in a landslide", 0.5)))

s = S("p019")
SW, BB = 200, 700
s.add(wavy_h(80, 1840, SW, 7, 12, 5), path([(80, BB), (1840, BB)], "ink", 6), at=0)
s.add(ship(1450, SW, 0.8), at=0.2)
PL = (900, BB)
s.add(path([(1320, SW + 15), (1000, PL[1] - 80)], "ink", 4, dur=0.8), at=s.w("tows a sea plough"))
s.add(path([(1330, SW + 20), (1040, PL[1] - 40)], "muted", 4, dur=0.8), at=s.w("tows a sea plough", 0.3))
s.add(plough(PL[0], PL[1], 1.2)[0] | {"sfx": "thud"}, plough(PL[0], PL[1], 1.2)[1:], at=s.w("sea plough"))
s.add(label("sea plough", PL[0], PL[1] - 220), at=s.w("a heavy sled"))
s.add(text("tens of tonnes", PL[0], PL[1] - 160, 34, "muted"), at=s.w("tens of tonnes"))
tr = s.w("cuts a narrow trench")
s.add(path([(830, BB), (830, BB + 70), (240, BB + 70), (240, BB)], "ink", 5, dur=0.8), at=tr)
s.add(path([(860, BB + 10), (840, BB + 55), (240, BB + 55)], "ink", 9, dur=0.8), at=s.w("tucks the cable"))
sf = s.w("lets the sand fall")
for k in range(10):
    x = 820 - k * 60
    s.add(path([(x, BB + 6), (x - 40, BB + 40)], "muted", 4, dur=0.2), at=sf + 0.15 * k)
s.add(arrow((160, BB + 6), (160, BB + 52), width=5, head=16), arrow((160, BB + 52), (160, BB + 6), width=5, head=16),
      at=s.w("burying it"))
s.add(label("~1 m or more", 260, BB - 70, size=40), at=s.w("about a metre"))

s = S("p020")
s.add(wavy_h(80, 1840, 160, 6, 14, 4), at=0)
s.add(ship(1300, 160, 0.7), at=0)
for y in (330, 500, 670):
    s.add(wavy_h(200, 1700, y, 4, 8, 3, GREY), at=0.3)
CAT = [(1185, 175), (1130, 300), (1060, 430), (980, 540), (880, 640), (760, 720), (600, 780), (300, 800)]
s.add(path(CAT, "ink", 6, dur=1.5), at=s.w("simply lowered"))
s.add(path([(80, 812), (1840, 812)], "muted", 5, sfx="thud"), at=s.w("to the bottom"))
s.add(text("4 km+", 1620, 760, 44, "muted", sfx="none"), at=s.w("four kilometres"))
sp = s.w("pays out")
s.add(label("ship forward", 1610, 280, size=36), at=sp)
s.add(arrow((1470, 320), (1700, 320), width=7, head=24), at=sp)
s.add(label("cable out", 1610, 400, size=36), at=s.w("slightly faster"))
s.add(arrow((1470, 440), (1780, 440), "accent", width=7, head=24), at=s.w("slightly faster"))
s.add(path(ellipse(930, 560, 46, 30, 0, 360), "ink", 6), at=s.w("a little slack"))
s.add(label("slack", 790, 470, to=(890, 545), size=40), at=s.w("a little slack"))

s = S("p021")
PROF = mountains(80, 1840, 800, [(380, 380), (760, 520), (1080, 320), (1460, 470)])
s.add(path(PROF, "ink", 7, dur=1.0), at=0.3)
dr = s.w("with that slack")
CAB = offset_y(PROF, -12)
s.add(path(CAB, "ink", 5, dur=1.2), at=dr)
s.travel(CAB, dr + 0.8, s.w("resting on the ground", 0.6), n=16, r=24)
wi = s.w("without it")
s.add(circ(1180, 250, 10, width=5), circ(1205, 215, 14, width=5), at=wi - 0.2)
s.add(box(1240, 60, 1830, 300, width=6), at=wi)
s.add(text("what if?", 1535, 98, 36, "muted"), at=wi + 0.1)
s.add(path([(1300, 290), (1380, 170), (1460, 290)], "ink", 6), path([(1610, 290), (1690, 170), (1770, 290)], "ink", 6),
      at=wi + 0.1)
s.add(path([(1380, 170), (1690, 170)], "ink", 5), at=s.w("like a tightrope"))
s.add(burst(1535, 170, 10, 26, 6, "ink", 4), at=s.w("slowly wear through"))
s.add(xmark(1535, 230, 50, width=8), at=s.w("wear through", 0.5))

s = S("p022")
rd = s.w("and that's the blink's road")
s.add(wavy_h(80, 1840, 560, 8, 12, 5), ship(760, 560, 0.9), at=0, until=rd)
s.add(crescent(1300, 220, 60), at=0.3, until=rd)
for k, (d, t0) in enumerate([("day 1", 0.4), ("day 12", 1.4), ("day 26", 2.4), ("day 40", 3.4)]):
    s.add(calendar(1550, 520, 180, 160, d, 36), at=t0, until=(t0 + 1.0 if k < 3 else rd), dur=0.15)
s.add(text("far coast", 1720, 330, 40, "muted"), at=s.w("far coast", -0.3), until=rd)
s.add(journey_map(), at=rd, dur=0.8)
s.add(station(STATION_L[0] + 20, SEA, 70, 50), station(STATION_R[0] - 20, SEA, 70, 50), at=rd + 0.3)
s.travel(CABLE, s.w("it dives off"), s.w("crosses the abyss", 0.9), n=18, r=26)

# ======================= 1858
s = S("p023")
b2, b3 = s.w("there were fireworks"), s.w("queen victoria")
s.add(wavy_h(200, 1500, 640, 7, 10, 5, SEPIA), at=0, until=b2)
s.add(sailing_ship(820, 640, 1.0), at=0.2, until=b2)
s.add(path([(620, 650), (560, 720), (420, 790)], SEPIA, 5), at=0.8, until=b2)
s.add(text("1858", 1400, 260, 110, SEPIA), at=s.w("eighteen fifty-eight"), until=b2)
for k, (x, y) in enumerate([(560, 220), (960, 160), (1360, 240)]):
    s.add(burst(x, y, 20, 80, 12, "ink", 5), at=b2 + 0.4 * k, until=b3)
for k, x in enumerate(range(520, 1420, 110)):
    y = 820 - (k % 2) * 30
    s.add(man(x, y, 150, "cheer" if k % 2 else "wave", "none"), top_hat(x, y - 150 * 0.98 - 22, 0.7), at=s.w("and parades") + 0.1 * k,
          until=b3)
s.add(wavy_h(640, 1280, 640, 9, 6, 6), at=b3)
s.add(man(420, 840, 340, "point_right"), crown(420, 840 - 340 * 1.0 + 6, 1.0), at=b3)
s.add(man(1500, 840, 340, "point_left", flip=False), top_hat(1500, 840 - 340 * 1.0 - 40, 1.2), at=s.w("american president"))
s.add(box(560, 540, 640, 600, width=5), path([(572, 560), (628, 560)], "ink", 3), path([(572, 580), (612, 580)], "ink", 3),
      at=s.w("sent a message"))
s.add(box(1280, 540, 1360, 600, width=5), path([(1292, 560), (1348, 560)], "ink", 3), at=s.w("james buchanan"))
s.add(dashed(arc((660, 540), (1260, 540), 110), width=5, t0=s.w("sent a message"), t1=s.w("american president")))
s.add(label("Queen Victoria", 420, 360, size=40), at=s.w("queen victoria", 0.4))
s.add(label("President Buchanan", 1500, 330, size=40), at=s.w("james buchanan"))

s = S("p024")
b3 = s.w("the chief electrician")
IN = (1000, 560, 320, 220)
s.add(man(520, 860, 400, "point_right", "none"), at=0, until=b3)
s.add(path([(500, 860 - 400 * 0.9 - 2), (522, 860 - 400 * 0.9 + 4)], "ink", 5), path([(540, 860 - 400 * 0.9 + 4), (560, 860 - 400 * 0.9 - 2)], "ink", 5),
      at=s.w("incredibly faint"), until=b3)
s.add(instrument(*IN), at=0.2, until=b3)
for k in range(8):
    t0 = 0.6 + k * 0.6
    s.add(needle(*IN, 4 if k % 2 else -4), at=t0, until=t0 + 0.6 if k < 7 else b3)
s.add(label("faint", IN[0], IN[1] - 170), at=s.w("incredibly faint"), until=b3)
cl = s.w("even a short")
for k in range(12):
    t0 = cl + k * 0.35
    s.add(clock(1500, 300, 80, k * 75), at=t0, until=t0 + 0.35 if k < 11 else b3, dur=0.05)
s.add(box(1360, 470, 1640, 690, width=6), at=cl + 0.3, until=b3)
s.add(path([(1390, 520), (1610, 520)], "ink", 4), path([(1390, 570), (1560, 570)], "ink", 4), at=cl + 0.8, until=b3)
WH = (620, 860, 400)
s.add(man(*WH, "point_right", "none"), moustache(*WH), at=b3)
s.add(label("Whitehouse", 620, 380), at=s.w("named whitehouse"))
s.add(machine(1250, 560, 420, 380), at=s.w("decided the answer"))
s.add(text("more power", 1250, 300, 48), at=s.w("more power"))

s = S("p025")
LV = (420, 720)
up = s.w("pushed up to")
s.add(lever(LV[0], LV[1], False, SEPIA), at=0, until=up)
s.add(lever(LV[0], LV[1], True, SEPIA), at=up)
s.add(label("~2,000 V", 420, 380, size=56), at=s.w("two thousand volts"))
CB = [(760, 640), (1800, 640)]
s.add(wavy_h(700, 1840, 360, 7, 9, 4), at=s.w("into the cable"))
cab_dark = s.w("was failing")
s.add(path(CB, SEPIA, 8, dur=0.6), at=s.w("into the cable"), until=cab_dark)
for k, x in enumerate(range(860, 1800, 160)):
    s.add(burst(x, 640, 12, 40, 6, "ink", 4), at=s.w("force the signal") + 0.25 * k, until=cab_dark)
s.add(path(CB, GREY, 8, dur=0.3), at=cab_dark)
s.add(calendar(1650, 200, 170, 150, "weeks", 36), at=s.w("within a few weeks"))
sil = s.w("gone silent")
s.add(instrument(1200, 500, 300, 200), at=sil - 0.3)
s.add(needle(1200, 500, 300, 200, 0), at=sil - 0.3)
s.add(path([(1080, 460), (1320, 460)], "ink", 5), at=sil)
s.add(text("silent", 1480, 500, 44, "muted"), at=sil + 0.2)

s = S("p026")
sh = s.w("you can't shout")
TH = (520, 860, 400)
s.add(man(*TH, "point_right"), beard(*TH), at=0, until=sh)
s.add(label("Thomson (Lord Kelvin)", 520, 370), at=0.4, until=sh)
s.add(battery_h(TH[0] + 0.4 * TH[2] + 60, TH[1] - 0.75 * TH[2], 80, 40), at=s.w("a weak gentle"), until=sh)
md = s.w("build a detector")
s.add(path([(1250, 140), (1250, 380)], "ink", 3), at=md, until=sh)
s.add(path([(1225, 395), (1275, 375)], "ink", 9), at=md + 0.2, until=sh)
s.add(box(950, 560, 1050, 620, "lamp", size=24, width=5), at=md + 0.4, until=sh)
s.add(path([(1050, 580), (1240, 395)], "muted", 3), at=md + 0.6, until=sh)
s.add(path([(1450, 700), (1750, 700)], "ink", 6), at=md + 0.6, until=sh)
s.add(path([(1260, 390), (1600, 680)], "muted", 3), at=md + 0.8, until=sh)
for k, dx in enumerate([0, 18, -10, 24, 6, 30]):
    t0 = md + 1.0 + k * 0.7
    s.add(dot(1600 + dx, 672, 10), at=t0, until=t0 + 0.7 if k < 5 else sh)
s.add(label("tiny mirror", 1460, 320, to=(1280, 380), size=36), at=md + 0.4, until=sh)
s.add(man(300, 640, 300, "cheer", "surprised"), at=sh)
for k, r in enumerate((60, 110, 160)):
    s.add(path(ellipse(360, 420, r, r, -40, 40, 10), "ink", 7), at=sh + 0.2 * k)
s.add(wavy_h(140, 820, 700, 9, 6, 6), at=sh)
s.add(xmark(560, 460, 150, width=14), at=sh + 0.9)
ch = s.w("you have to keep")
s.add(wavy_h(1000, 1840, 700, 9, 7, 6), at=ch)
for k, x in enumerate((1060, 1260, 1460, 1660)):
    s.add(man(x, 640, 220 if k == 0 else 170, "point_right", "smile" if k == 0 else "none"), at=ch + 0.4 * k)
    s.add(path(ellipse(x + 70, 640 - 160, 20, 20, -40, 40, 6), "ink", 5), at=ch + 0.4 * k + 0.2)
s.add(tick(1400, 260, 70, width=12), at=s.w("again and again"))

# ======================= KEEPING THE LIGHT ALIVE
s = S("p027")
FY = 260
s.add(path([(80, FY), (1840, FY)], "ink", 5), path([(80, FY - 16), (1840, FY - 16)], "muted", 2),
      path([(80, FY + 16), (1840, FY + 16)], "muted", 2), at=0)
s.travel([(100, FY), (1820, FY)], 0.3, s.w("because it has", 0.8), n=14, r=26, until_last=s.w("but after a few"))
gl = s.w("the glass in")
s.add(box(560, 560, 1700, 640, width=7), at=gl)
s.add(path(ellipse(560, 600, 14, 40, 0, 360), "ink", 6), path(ellipse(1700, 600, 14, 40, 0, 360), "ink", 6), at=gl)
s.add(man(380, 860, 380, "point_right"), at=gl + 0.3)
s.add(text("clearer than any window", 1130, 480, 40, "muted"), at=s.w("far clearer"))
dim = s.w("but after a few")
for k, (x, c, r) in enumerate([(300, "accent", 26), (620, "accent", 22), (940, PEACH, 22), (1260, PEACH, 18), (1580, PEACH, 16)]):
    t0 = dim + 0.6 * k
    if c == "accent":
        s.add(spark(x, FY, r, dur=0.12, allow_overlap=True), at=t0, until=t0 + 0.6)
    else:
        s.add(dot(x, FY, r * 0.5, c), at=t0, until=t0 + 0.6 if k < 4 else None)
s.add(label("after a few dozen km", 1580, 140, size=40), at=s.w("few dozen kilometres"))

s = S("p028")
BY = 380
s.add(path([(80, BY + 20), (1840, BY + 20)], "muted", 5), path([(80, BY), (1840, BY)], "ink", 6), at=0)
for k, x in enumerate((300, 700, 1100, 1500)):
    s.add(repeater(x, BY, 70, 34), at=s.w("every fifty") + 0.2 * k)
s.add(arrow((340, BY - 80), (660, BY - 80), width=5, head=18), arrow((660, BY - 80), (340, BY - 80), width=5, head=18),
      at=s.w("ninety kilometres"))
s.add(label("every 50-90 km", 500, BY - 140), at=s.w("ninety kilometres"))
rp = s.w("a repeater")
s.add(path([(1065, BY + 20), (720, 620)], "muted", 3), path([(1135, BY + 20), (1200, 620)], "muted", 3), at=rp)
s.add(repeater(960, 700, 460, 150, 10), at=rp + 0.2)
s.add(path([(240, 700), (690, 700)], "ink", 6), path([(1230, 700), (1700, 700)], "ink", 6), at=rp + 0.2)
s.add(label("repeater", 960, 700), at=s.w("sealed metal cylinder"))
pd = s.w("it takes the dim")
s.add(dot(300, 700, 12, PEACH), at=pd, until=pd + 0.7)
s.add(dot(520, 700, 12, PEACH), at=pd + 0.7, until=s.w("makes it bright"))
s.add(spark(1450, 700, 34), at=s.w("makes it bright"))

s = S("p029")
CY = 460
s.add(repeater(960, CY, 900, 380, 9), at=0)
s.add(path([(120, CY), (440, CY)], "ink", 6), path([(1480, CY), (1800, CY)], "ink", 6), at=0)
co = s.w("coil of special")
s.add(coil(960, CY, 140, 110, 6, 520, "ink", 6), at=co)
s.add(label("erbium fibre", 960, 210), at=s.w("called erbium"))
pl = s.w("a small pump laser")
s.add(box(840, 760, 1080, 840, "pump laser", size=30, width=7), at=pl)
s.add(arrow((960, 755), (960, 600), "ink", 6, 22), at=s.w("shines into"))
sp = s.w("like stretching")
for k, (x, y) in enumerate([(760, 312), (960, 312), (1160, 312), (860, 608), (1060, 608)]):
    s.add(spring(x - 30, y, x + 30, 8, 5), at=s.w("fills its atoms") + 0.2 * k, until=sp)
    s.add(spring(x - 55, y, x + 55, 16, 5), at=sp + 0.15 * k)

s = S("p030")
s.add(repeater(960, CY, 900, 380, 9), path([(120, CY), (440, CY)], "ink", 6), path([(1480, CY), (1800, CY)], "ink", 6),
      coil(960, CY, 140, 110, 6, 520, "ink", 6), at=0)
SPR = [(760, 312), (960, 312), (1160, 312), (860, 608), (1060, 608)]
rel = s.w("it triggers")
for k, (x, y) in enumerate(SPR):
    s.add(spring(x - 55, y, x + 55, 16, 5), at=0, until=rel + 0.4 * k)
    s.add(spring(x - 30, y, x + 30, 6, 5, "muted", 3), at=rel + 0.4 * k)
s.travel([(160, CY), (560, CY)], 0.3, s.w("passes through", 0.4), n=6, r=26, color=PEACH,
         until_last=s.w("release their energy"))
for k, x in enumerate(range(620, 1320, 100)):
    t0 = s.w("release their energy") + 0.35 * k
    s.add(spark(x, CY, 12 + k * 2, dur=0.12, allow_overlap=True), at=t0, until=t0 + 0.6)
    s.add(arrow((x + 14, CY - 40), (x + 60, CY - 40), "accent", 4, 12), at=t0, until=t0 + 0.6)
bo = s.w("so the blink comes")
s.add(spark(1700, CY, 40), at=bo)
s.add(label("brighter copy", 1700, CY - 120), at=s.w("brighter copy"))
s.add(text("primed to shine", 960, 780, 56), at=s.w("primed to shine"))

s = S("p031")
CC = (1300, 480)
s.add(path([(1000, CC[1]), (1820, CC[1])], "ink", 5), coil(CC[0], CC[1], 110, 100, 5, 380, "ink", 6), at=0)
s.add(label("erbium-doped fibre amplifier", 1180, 250), at=0.3)
s.add(label("1990s", 1300, 680), at=s.w("nineteen nineties"), until=s.w("now no electronics"))
s.add(slide([circuit_box(520, 480, 300, 220), path([(120, 480), (370, 480)], "ink", 5),
             path([(670, 480), (860, 480)], "ink", 5)], "from-left"), at=s.w("before that"))
s.add(label("before", 520, 680), at=s.w("before that", 0.4))
s.add(text("light → electricity → light", 520, 780, 34, "muted"), at=s.w("into electricity"))
nw = s.w("now no electronics")
s.add(label("now", 1300, 680), at=nw)
s.travel([(1020, CC[1]), (1800, CC[1])], nw, s.w("the data at all", 0.8), n=12, r=26)

s = S("p032")
FY2 = 440
s.add(path([(80, FY2 - 60), (1840, FY2 - 60)], "ink", 5), path([(80, FY2 + 60), (1840, FY2 + 60)], "ink", 5), at=0)
SH = ["#555555", "#999999", "accent", "#777777", "#BBBBBB"]
a2 = s.w("all get amplified")
for k, c in enumerate(SH):
    y = FY2 - 40 + k * 20
    x = 420 + k * 70
    if c == "accent":
        s.add(spark(x, y, 18, allow_overlap=True), at=s.w("many colours") + 0.2 * k, until=a2 + 1.0)
    else:
        s.add(dot(x, y, 10, c), at=s.w("many colours") + 0.2 * k, until=a2 + 1.0)
s.add(label("wavelengths = colours", 640, 220), at=s.w("called wavelengths"))
s.add(coil(1150, FY2, 120, 90, 4, 300, "ink", 5), at=s.w("they all", -0.3))
for k, c in enumerate(SH):
    y = FY2 - 40 + k * 20
    x = 1480 + k * 70
    if c == "accent":
        s.add(spark(x, y, 26, allow_overlap=True), at=a2 + 1.0 + 0.1 * k)
    else:
        s.add(dot(x, y, 14, {"#999999": "#666666", "#BBBBBB": "#888888"}.get(c, "#333333")), at=a2 + 1.0 + 0.1 * k)
s.add(label("same coil", 1150, 640, size=40), at=s.w("in the same coil"))

s = S("p033")
s.add(path([(80, 720), (1840, 720)], "muted", 6), path([(80, 700), (860, 700)], "ink", 6), path([(1060, 700), (1840, 700)], "ink", 6), at=0)
s.add(repeater(960, 700, 200, 70, 8), at=0.2)
for y in (200, 330, 460):
    s.add(wavy_h(200, 1700, y, 4, 8, 3, GREY), at=0.4)
yr = s.w("twenty-five years", -1.5)
for k, d in enumerate(["year 1", "year 10", "year 25"]):
    s.add(calendar(1550, 300, 200, 170, d, 36), at=yr + 0.6 * k, until=yr + 0.6 * (k + 1) if k < 2 else None, dur=0.1)
s.add(label("~25 years", 1550, 460), at=s.w("twenty-five years"))
s.add(battery_h(400, 300, 140, 64), at=s.w("needs power"))
s.add(xmark(410, 300, 70, width=9), at=s.w("needs power", 0.4))
s.add(plug(400, 480), at=s.w("needs power", 0.6))
s.add(xmark(400, 490, 70, width=9), at=s.w("needs power", 1.0))
s.add(text("?", 960, 470, 220, "accent"), at=s.w("where does that power"))

# ======================= TWIST
TS, TB = 520, 780
T_LAND_L = [(60, TS), (520, TS)]
T_LAND_R = [(1400, TS), (1860, TS)]
T_BED = [(520, TS), (620, 600), (760, TB), (1160, TB), (1300, 600), (1400, TS)]
T_CAB = [(420, TS), (520, TS + 10), (620, 588), (760, TB - 12), (1160, TB - 12), (1300, 588), (1400, TS + 10), (1500, TS)]
T_REP = [860, 960, 1060]
PF_L, PF_R = (300, TS), (1620, TS)


def twist_coasts(boxes=True):
    els = [path(T_LAND_L, "ink", 8), path(T_LAND_R, "ink", 8), path(T_BED, "muted", 6, dur=0.8),
           wavy_h(520, 1400, TS, 6, 9, 4), path(T_CAB, "ink", 7, dur=0.8)]
    els += station(PF_L[0], TS, 320, 230) + station(PF_R[0], TS, 320, 230)
    return els


def pf_boxes():
    return [box(PF_L[0] - 130, TS - 190, PF_L[0] + 130, TS - 70, "power feed", size=34, width=7),
            box(PF_R[0] - 130, TS - 190, PF_R[0] + 130, TS - 70, "power feed", size=34, width=7)]


def reps():
    return [repeater(x, TB - 12, 54, 28, 6) for x in T_REP]


s = S("p034")
lb = s.w("at the landing stations")
s.add(slice_els(), at=0, until=lb)
s.add(slice_els(layers=("copper",)), at=s.w("this is its job"), until=lb)
s.add(slice_els(layers=("steel", "gel", "tube", "fibres")), at=s.w("this is its job"), until=lb)
s.add(circ(SL[0], SL[1], 80 * SLS, width=10 * SLS * 0.9, color="accent"), at=s.w("this is its job"), until=lb)
s.add(label("copper", 1330, 230, to=(SL[0] + 140, SL[1] - 140)), at=s.w("remember the copper"), until=lb)
s.add(text("also a power line", 1400, 640, 56), at=s.w("also a power line"), until=lb)
s.add(twist_coasts(), at=lb, dur=0.8)
s.add(reps(), at=lb + 0.6)
s.add(pf_boxes(), at=s.w("power feed equipment"))
s.add(text("+", PF_L[0], TS - 290, 90, "accent"), at=s.w("one end positive"))
s.add(text("−", PF_R[0], TS - 290, 90, "accent"), at=s.w("other negative"))
tv = s.w("ten thousand volts", -0.8)
s.add(bolt(470, TS + 60, 0.8), at=tv)
s.add(arrow((560, 400), (1360, 400), "ink", 5, 20), arrow((1360, 400), (560, 400), "ink", 5, 20), at=tv)
s.add(label("10,000+ V between them", 960, 340), at=tv + 0.2)

s = S("p035")
s.add(twist_coasts(), pf_boxes(), reps(), at=0, dur=0.3)
s.add(text("+", PF_L[0], TS - 290, 90, "accent"), text("−", PF_R[0], TS - 290, 90, "accent"), at=0)
cr = s.w("that current runs")
s.add(path(offset_y(T_CAB, -10), "accent", 6, dur=3.0), at=cr)
for k, x in enumerate(T_REP):
    t0 = s.w("each repeater takes") + 0.7 * k
    s.add(burst(x, TB - 12, 36, 62, 8, "accent", 5), at=t0, until=t0 + 0.9)
s.add(label("each takes a slice", 960, 860 - 10 - 20, size=36), at=s.w("small slice"), until=s.w("and there's no"))
rt = s.w("the ocean does that", -0.6)
s.add(wavy_arrow((1230, 640), (700, 640), "ink", 6, 10, 5, 24), at=rt)
s.add(wavy_arrow((1180, 705), (745, 705), "ink", 6, 10, 5, 24), at=rt + 0.4)
s.add(label("back through the sea", 960, 455, size=40), at=rt + 0.4)

s = S("p036")
lp = s.w("so the ocean is")
s.add(twist_coasts(), at=0, until=lp, dur=0.3)
s.add(path([(555, 562), (600, 596)], "ink", 14), path([(1320, 600), (1365, 566)], "ink", 14), at=s.w("metal plates"), until=lp)
s.add(label("sea earth", 760, 440, to=(585, 570)), at=s.w("metal plates", 0.6), until=lp)
for k, y in enumerate((640, 705)):
    s.add(wavy_arrow((1230 - 50 * k, y), (700 + 45 * k, y), "ink", 6, 10, 5, 24), at=s.w("flow back") + 0.4 * k, until=lp)
s.add(text("salty water conducts", 1130, 400, 44, "muted"), at=s.w("salty seawater"), until=lp)
s.add(slide([arrow((560, 260), (1360, 260), "accent", 8, 30),
             path([(1360, 260), (1420, 260), (1420, 640), (1360, 640)], "ink", 6),
             wavy_arrow((1360, 640), (560, 640), "ink", 7, 12, 6, 28),
             path([(560, 640), (500, 640), (500, 260), (560, 260)], "ink", 6)], "from-top", dur=0.5), at=lp)
s.add(label("cable", 960, 190), at=lp + 0.2)
s.add(label("ocean", 960, 730), at=lp + 0.5)
s.add(text("the circuit", 960, 450, 64), at=s.w("half of the circuit"))

s = S("p037")
b3 = s.w("and the electricity never")
s.add(slice_els(layers=("plastic", "steel", "gel", "tube", "fibres")), at=0, until=b3)
s.add(circ(SL[0], SL[1], 80 * SLS, width=10 * SLS * 0.9, color="accent"), at=0.3, until=b3)
s.add(label("light = your data", 1400, 300, to=(SL[0] + 40, SL[1] - 30)), at=s.w("your data is pure"), until=b3)
s.add(label("electricity = power", 1400, 640, to=(SL[0] + 150, SL[1] + 110)), at=s.w("hair-thin threads"), until=b3)
s.add(text("mostly a power cable", 1400, 160, 44, "muted"), at=s.w("mostly a power cable"), until=b3)
s.add(path([(120, 460), (720, 460)], "ink", 6), path([(1200, 460), (1800, 460)], "ink", 6), at=b3)
s.add(repeater(960, 460, 440, 160, 10), at=b3)
for k in range(5):
    t0 = b3 + 0.3 + k * 0.5
    s.add(burst(960, 460, 110, 140, 10, "muted", 4, rot=0.3 * k), at=t0, until=t0 + 0.25)
s.travel([(140, 460), (1780, 460)], b3 + 0.2, s.w("touches it", 0.8), n=14, r=26)

s = S("p038")
td = s.w("today's cables")
s.add(lever(500, 720, True, SEPIA), at=0, until=td)
s.add(text("1858", 500, 300, 80, SEPIA), at=0.2, until=td)
s.add(label("~2,000 V", 820, 420), at=s.w("two thousand volts"), until=td)
s.add(box(340, 400, 660, 600, "power feed", size=40, width=8), at=td)
s.add(label("10,000+ V", 500, 330), at=s.w("even more voltage"))
pw = s.w("it powers the amplifiers")
s.add(path([(660, 500), (900, 500)], "accent", 6), at=pw - 0.3)
s.add(path([(1100, 500), (1820, 500)], "ink", 6), at=pw - 0.3)
s.add(repeater(1000, 500, 180, 70, 8), at=pw - 0.3)
s.add(burst(1000, 500, 70, 100, 8, "accent", 5), at=pw, until=pw + 1.0)
s.add(text("no message, just power", 1150, 650, 40, "muted"), at=s.w("never carries the message"), until=pw + 1.5)
THm = (1450, 870, 260)
s.add(man(*THm, "stand"), beard(*THm), at=s.w("just as thomson", -1.0))
s.add(spark(1680, 650, 30), at=s.w("signal can stay gentle"))
