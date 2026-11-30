from lib import *  # noqa

NA = [(120, 220), (420, 180), (470, 300), (370, 420), (300, 470), (200, 390), (120, 300), (120, 220)]
SA = [(330, 510), (430, 530), (420, 680), (360, 790), (320, 650), (330, 510)]
EUAF = [(570, 200), (700, 180), (720, 300), (690, 330), (730, 430), (700, 640), (630, 710), (570, 530), (550, 360),
        (610, 330), (570, 200)]
AS = [(750, 180), (1080, 170), (1160, 300), (1040, 420), (900, 420), (790, 330), (750, 180)]
AU = [(1000, 590), (1130, 580), (1150, 690), (1020, 700), (1000, 590)]
WORLD = [NA, SA, EUAF, AS, AU]


def world(dx=0, color="ink", width=6):
    return [path([(x + dx, y) for x, y in c], color, width, dur=0.6) for c in WORLD]


def map_stations():
    return [station(STATION_L[0] + 20, SEA, 70, 50), station(STATION_R[0] - 20, SEA, 70, 50)]


# ======================= WHAT BREAKS THEM
s = S("p039")
s.add(world(), at=0)
XS = [(510, 330), (480, 600), (770, 520), (860, 500), (950, 470), (1200, 450), (250, 560), (520, 160), (760, 640),
      (1220, 250), (880, 560), (1160, 520)]
for k, (x, y) in enumerate(XS):
    s.add(xmark(x, y, 14, width=6), at=s.w("around the world") + 0.5 * k)
s.add(slide([box(1290, 120, 1830, 250, "150-200 faults a year", size=40, width=8)], "from-right"), at=s.w("one hundred and fifty", -0.3))
s.add(text("a few every week", 1560, 300, 36, "muted"), at=s.w("a few every week"))
PC = (1560, 560, 170)
s.add(slide(pie(*PC, 0.75), "from-right"), at=s.w("and most of them"))
s.add(pie_hatch(*PC, 0.75), at=s.w("seventy to eighty"))
s.add(label("fishing + anchors", 1560, 800), at=s.w("ordinary work at sea"))

s = S("p040")
SY, BY = 200, 720
b3 = s.w("that's exactly why")
s.add(wavy_h(80, 1840, SY, 7, 12, 5), path([(80, BY), (1840, BY)], "muted", 6), at=0, until=b3)
s.add(path([(80, BY - 14), (1840, BY - 14)], "ink", 7), at=0.2, until=s.w("snag a cable"))
s.add(ship(380, SY, 0.6), at=0, until=b3)
s.add(path([(280, SY + 10), (640, BY - 70)], "ink", 4), path([(300, SY + 10), (940, BY - 70)], "ink", 4), at=s.w("drag heavy nets"),
      until=b3)
s.add(net(640, BY - 80, 940, BY - 6, 4), at=s.w("drag heavy nets"), until=b3)
sn = s.w("snag a cable")
s.add(path([(80, BY - 14), (700, BY - 14), (790, BY - 70), (880, BY - 14), (1840, BY - 14)], "ink", 7), at=sn, until=b3)
s.add(burst(790, BY - 70, 16, 40, 6, "ink", 4), at=s.w("rip it"), until=b3)
an = s.w("ships drop anchors")
s.add(ship(1400, SY, 0.6), at=an - 0.3, until=b3)
for k, (x, y) in enumerate([(1250, 600), (1320, 660), (1390, 620), (1450, 664)]):
    t0 = s.w("drag them along") + 0.5 * k
    s.add(path([(1300, SY + 15), (x, y - 60)], "ink", 4), anchor(x, y, 0.7), at=t0 if k else an, until=t0 + 0.5 if k < 3 else b3)
s.add(burst(1450, BY - 14, 16, 40, 6, "ink", 4), at=s.w("in a storm"), until=b3)
# beat 3: armoured + buried near the beach
s.add(path([(80, 300), (420, 300), (900, 640), (1840, 640)], "ink", 7), wavy_h(420, 1840, 300, 7, 10, 5), at=b3)
s.add(path([(80, 330), (420, 330), (900, 690), (1840, 690)], "ink", 18, dur=0.8), at=b3 + 0.2)
for k in range(9):
    x = 1000 + k * 90
    s.add(path([(x, 650), (x - 30, 676)], "muted", 4, dur=0.2), at=b3 + 0.6 + 0.05 * k)
s.add(label("armoured + buried", 1400, 780), at=s.w("armoured and buried"))
s.add(net(1100, 560, 1340, 636, 4), at=s.w("where those boats", -0.4))
s.add(arrow((1360, 590), (1560, 590), width=6, head=22), at=s.w("where those boats"))
s.add(shield(600, 230, 0.8), at=s.w("near the shore"))

s = S("p041")
SLOPE = [(80, 250), (380, 270), (1150, 770), (1840, 770)]
b2, b3 = s.w("set off underwater"), s.w("internet across")
for k in range(6):
    t0 = 0.2 + 0.25 * k
    s.add(path(offset_y([(x + (8 if k % 2 else -8), y) for x, y in SLOPE], 0), "ink", 7), at=t0, until=t0 + 0.25, dur=0.1)
s.add(path(SLOPE, "ink", 7), at=1.7)
s.add(label("Taiwan, 2006", 1580, 110), at=s.w("two thousand and six"))
CABS = [point_at(SLOPE, f) for f in (0.24, 0.33, 0.42, 0.51, 0.62)]
CABS = [(x + 10, y - 16) for x, y in CABS]
for x, y in CABS:
    s.add(circ(x, y, 12, width=12), at=1.9)
MUD = [point_at(SLOPE, f) for f in (0.2, 0.28, 0.36, 0.44, 0.52, 0.6, 0.68)]
for k, (x, y) in enumerate(MUD):
    t0 = b2 + 0.7 * k
    cl = [path(ellipse(x + dx, y - 40 + dy, r, r * 0.7, 180, 360, 14), "muted", 6) for dx, dy, r in
          ((-50, 10, 40), (0, -10, 55), (55, 12, 40))]
    s.add(cl, at=t0, until=t0 + 0.9)
for k, (x, y) in enumerate(CABS):
    t0 = s.w("cut many cables") + 0.6 * k
    s.add(burst(x, y, 18, 44, 6, "ink", 5), at=t0, until=t0 + 0.5)
    s.add(xmark(x, y, 16, width=6), at=t0 + 0.3)
ASIA = [(1400, 200), (1560, 210), (1640, 300), (1600, 400), (1520, 460), (1460, 560), (1420, 480), (1440, 360), (1400, 200)]
JP = [(1720, 260), (1770, 330), (1740, 420)]
TW = [(1610, 470), (1630, 500), (1612, 530), (1598, 500), (1610, 470)]
s.add(path(ASIA, "ink", 6), path(JP, "ink", 6), path(TW, "ink", 6), at=1.0, until=b3 + 0.5)
s.add(path(ASIA, GREY, 6), path(JP, GREY, 6), path(TW, GREY, 6), at=b3 + 0.5, dur=0.6)
s.add(text("disrupted for weeks", 1580, 620, 36, "muted"), at=s.w("disrupted for weeks"))

s = S("p042")
b3 = s.w("sharks are far")
s.add(path([(80, 640), (1840, 640)], "muted", 5), path([(80, 620), (1840, 620)], "ink", 8), at=0)
s.add(shark(900, 560, 1.4, "happy"), at=0.3, until=b3)
for k in range(4):
    t0 = s.w("a shark biting") + 0.4 * k
    s.add(path([(1080, 600), (1100, 640)], "ink", 5), path([(1120, 600), (1100, 640)], "ink", 5), at=t0, until=t0 + 0.2)
s.add(box(1070, 470, 1220, 770, width=5, color="muted"), at=s.w("extra protective"), until=b3)
s.add(label("extra wrapping", 1145, 820, size=36), at=s.w("extra protective"), until=b3)
s.add(box(1300, 260, 1780, 400, "≈ 0 faults", size=64, width=12, sfx="thud", dur=0.15), at=s.w("basically never"))
s.add(text("in the industry's records", 1540, 445, 32, "muted", sfx="none"), at=s.w("basically never", 0.5))
for k, x in enumerate((700, 450, 220)):
    t0 = b3 + 0.6 * k
    s.add(shark(x, 470, 0.8, "sulk", flip=True), at=t0, until=t0 + 0.6 if k < 2 else None, dur=0.1)
s.add(wavy_h(80, 1840, 160, 6, 14, 4), at=b3)
for k, x in enumerate((1840, 1650, 1460)):
    t0 = b3 + 0.4 + 0.6 * k
    s.add(ship(x if k else 1740, 160, 0.5), at=t0, until=t0 + 0.6 if k < 2 else None, dur=0.1)

s = S("p043")
b3 = s.w("it's a real worry")
s.add(wavy_h(200, 1000, 400, 6, 8, 4), at=0, until=s.w("still rare"))
s.add([dict(e, color="#555555") for e in ship(560, 400, 1.3)], at=0.2, until=s.w("still rare"))
s.add(text("?", 560, 140, 120), at=s.w("sabotage"), until=s.w("still rare"))
s.add(path([(1080, 640), (1380, 640), (1395, 625), (1405, 655)], "ink", 9),
      path([(1460, 625), (1470, 655), (1480, 640), (1800, 640)], "ink", 9), at=s.w("several cable cuts"), until=s.w("still rare"))
s.add(magnifier(1430, 600, 100), at=s.w("investigated as"), until=s.w("still rare"))
s.add(label("suspected", 1430, 420), at=s.w("suspected deliberate"), until=s.w("still rare"))
s.add(text("Baltic Sea", 1430, 320, 36, "muted"), at=s.w("the baltic sea"), until=s.w("still rare"))
s.add(slide([pile(520, 780, 220, 90)], "from-left"), at=s.w("still rare"))
s.add(label("sabotage", 520, 640), at=s.w("still rare"))
s.add(slide([pile(1200, 780, 700, 400)], "from-right"), at=s.w("everyday anchors"))
s.add(label("anchors + nets", 1200, 320), at=s.w("anchors and nets"))

s = S("p044")
b3 = s.w("on a busy route")
CUT = 0.5
s.add(path(LAND_L, "ink", 8), path(LAND_R, "ink", 8), path(BED, "muted", 6), sea_surface(), map_stations(),
      man(ME[0], ME[1], 200, "stand"), man(FRIEND[0], FRIEND[1], 200, "stand", flip=True), map_phone("me"), map_phone("friend"),
      at=0, until=b3)
left, right = sub_path(CABLE, 0, CUT - 0.015), sub_path(CABLE, CUT + 0.015, 1)
s.add(path(CABLE, "ink", 7), at=0, until=s.w("is cut"))
s.add(path(left, "ink", 7), path(right, "ink", 7), at=s.w("is cut"), until=b3)
cx, cy = point_at(CABLE, CUT)
s.add(burst(cx, cy, 14, 44, 8, "ink", 5), at=s.w("is cut"), until=s.w("is cut", 0.8))
s.travel(sub_path(CABLE, 0, CUT - 0.03, 12), 0.3, s.w("is cut"), n=10, r=26, until_last=b3)
s.add(text("!", cx, cy - 90, 80), at=s.w("is cut", 0.3), until=s.w("within moments"))
LONG = arc((STATION_L[0] + 20, SEA - 60), (STATION_R[0] - 20, SEA - 60), 110, 40)
s.add(dashed(LONG, color="ink", width=5, t0=s.w("within moments"), t1=s.w("a different way")), until=b3)
s.add(label("the long way round", 960, 70), at=s.w("the long way round"), until=b3)
s.travel(LONG, s.w("through another cable"), s.w("round the world", 0.5), n=14, r=24, until_last=b3)
# beat 3: the friend's screen
PH = (900, 470, 300, 460)
s.add(man(1300, 860, 380, "point_left", "smile", flip=False), at=b3)
s.add(box(PH[0] - PH[2] / 2, PH[1] - PH[3] / 2, PH[0] + PH[2] / 2, PH[1] + PH[3] / 2, width=9), at=b3)
s.add(box(PH[0] - 125, PH[1] - 190, PH[0] + 125, PH[1] + 170, width=5), at=b3)
fz = s.w("freeze")
s.add(circ(PH[0], PH[1] - 40, 50, width=6), path(arc((PH[0] - 80, PH[1] + 120), (PH[0] + 80, PH[1] + 120), 60), "ink", 6),
      at=b3 + 0.2)
for k, (x, y) in enumerate([(-80, -140), (40, -120), (-20, 20), (70, 60), (-90, 90), (20, 130)]):
    s.add(box(PH[0] + x, PH[1] + y, PH[0] + x + 44, PH[1] + y + 34, width=4, color="muted", allow_overlap=True), at=fz,
          until=s.w("a little blurry", 0.8))
s.add(text("frozen", PH[0] + 320, PH[1] - 150, 44, "muted"), at=fz, until=s.w("a little blurry", 0.8))
s.add(spark(PH[0] + 100, PH[1] - 150, 22), at=s.w("a little blurry", 0.8))

# ======================= REPAIR
s = S("p045")
b2 = s.w("waiting in ports")
s.add(world(), at=0, until=b2 + 1.2)
PORTS = [(130, 260), (420, 200), (300, 450), (350, 560), (420, 640), (570, 230), (690, 200), (560, 420), (640, 690),
         (740, 420), (760, 200), (1070, 190), (1150, 300), (1040, 410), (900, 430), (800, 340), (1010, 600),
         (1140, 600), (1130, 690), (200, 380), (460, 300), (720, 600)]
for k, (x, y) in enumerate(PORTS):
    s.add(ship(x, y, 0.12), at=s.w("a repair ship") + 0.12 * k, until=b2 + 1.2, dur=0.2)
s.add(label("a few dozen repair ships", 1500, 420), at=s.w("a few dozen"), until=b2 + 1.2)
q = b2 + 1.2
s.add(path([(80, 640), (600, 640), (600, 760)], "ink", 8), wavy_h(600, 1840, 640, 6, 12, 4), at=q)
for k, x in enumerate((780, 1050, 1350)):
    t0 = q + 0.3 + 1.2 * k
    s.add(ship(x, 640, 0.9), at=t0, until=t0 + 1.2 if k < 2 else None, dur=0.15)
    if k == 0:
        s.add(burst(x - 25, 640 - 70, 6, 18, 6, "ink", 4), at=t0 + 0.3, until=t0 + 1.2)
        s.add(path(ellipse(x - 50, 640 - 150, 30, 30, -60, 0, 6), "ink", 5), path(ellipse(x - 50, 640 - 150, 55, 55, -60, 0, 6), "ink", 5),
              at=t0 + 0.4, until=t0 + 1.2)
    if k:
        s.add(wavy_h(x - 420, x - 170, 660, 5, 3, 4, "muted"), at=t0, until=t0 + 1.2 if k < 2 else None, dur=0.15)
s.add(text("ready to sail", 1350, 380, 48), at=q + 0.6)

s = S("p046")
s.add(box(80, 300, 600, 800, width=8), path([(60, 300), (340, 160), (620, 300)], "ink", 8), at=0)
s.add(man(220, 790, 280, "point_right"), at=0.3)
s.add(box(380, 520, 560, 640, width=6), path([(470, 640), (470, 700)], "ink", 6), path([(400, 700), (540, 700)], "ink", 6), at=0.5)
s.add(label("landing station", 340, 110, size=36, sfx="none"), at=0.5)
BRK = 1560
s.add(path([(600, 720), (BRK, 720)], "ink", 8), path([(BRK, 720), (BRK + 20, 700), (BRK + 10, 735), (BRK + 30, 715)], "ink", 6),
      at=s.w("first they have"))
ps = s.w("send pulses")
s.travel([(620, 720), (BRK - 10, 720)], ps, ps + 2.2, n=10, r=30, color="ink", until_last=ps + 2.2)
s.travel([(BRK - 10, 720), (620, 720)], ps + 2.2, s.w("the delay tells", 0.0), n=10, r=26, color="muted",
         until_last=s.w("the delay tells", 0.4))
s.add(path(ellipse(BRK - 30, 720, 30, 30, 120, 240, 8), "ink", 4), path(ellipse(BRK - 30, 720, 55, 55, 130, 230, 8), "ink", 4),
      at=s.w("bounces back"))
s.add(stopwatch(1100, 380, 80), at=s.w("like shouting"))
s.add(label("break at ~1,200 km", 1560, 560, to=(BRK, 700)), at=s.w("how far away"))

s = S("p047")
s.add(wavy_h(80, 1840, 180, 6, 14, 4), ship(560, 180, 0.8), at=0)
for y in (330, 480, 630):
    s.add(wavy_h(200, 1700, y, 4, 8, 3, GREY), at=0.3)
s.add(path([(80, 780), (1840, 780)], "ink", 6), at=0.4)
CX = 1260
s.add(circ(CX, 762, 16, width=10), at=0.5)
GP = [(700 + k * 96, 740 + 4 * (k % 2)) for k in range(6)]  # drag steps, 700 -> 1180
lw = s.w("the crew lowers")
s.add(path([(660, 195), (700, 680)], "ink", 4, dur=1.2), grapnel(700, 720, 1.0), at=lw, until=s.w("the ship creeps"))
s.add(label("grapnel", 900, 560, to=(730, 700)), at=s.w("a heavy hooked"), until=s.w("the ship creeps"))
cr = s.w("the ship creeps")
ca = s.w("until it catches", 0.3)
step = (ca - cr) / len(GP)  # spread the drag over the whole phrase so the hook never vanishes
for k, (x, y) in enumerate(GP):
    t0 = round(cr + step * k, 2)
    t1 = round(cr + step * (k + 1), 2) if k < len(GP) - 1 else ca
    s.add(path([(660, 195), (x, y - 40)], "ink", 4), grapnel(x, y - 20, 1.0), at=t0, until=t1, dur=0.15)
    s.add(path([(x - 60, 772), (x - 20, 766)], "muted", 4), at=t0 + 0.3, until=ca + 0.3)
s.add(path([(660, 195), (CX - 10, 735)], "ink", 9, sfx="thud"), grapnel(CX - 10, 750, 1.0), at=ca)
s.add(label("grapnel", 900, 600, to=(CX - 40, 720)), at=ca)
s.add(text("caught!", 1500, 620, 48), at=ca + 0.3)

s = S("p048")
s.add(wavy_h(80, 1840, 200, 6, 14, 4), path([(80, 780), (1840, 780)], "muted", 6), at=0)
cu = s.w("they cut the cable")
s.add(path([(120, 764), (1800, 764)], "ink", 8), at=0, until=cu + 0.6)
s.add(scissors(960, 700, 1.2), at=cu - 0.4, until=cu + 1.0)
s.add(path([(120, 764), (930, 764)], "ink", 8), path([(990, 764), (1800, 764)], "ink", 8), at=cu + 0.6, until=s.w("one end is"))
s.add(path([(120, 764), (600, 764), (850, 500), (900, 220)], "ink", 8, dur=1.0), path([(990, 764), (1800, 764)], "ink", 8),
      at=s.w("one end is"))
s.add(buoy(900, 200), at=s.w("floating buoy", -0.3))
s.add(label("buoy", 760, 90), at=s.w("floating buoy"))
s.add(ship(1450, 200, 0.8), at=s.w("while the ship"))
s.add(arrow((1380, 300), (1100, 600), width=6, head=24), at=s.w("goes back for"))
s.add(label("hours", 1600, 520), at=s.w("many hours"))
for k in range(10):
    t0 = s.w("lifting a cable") + 0.35 * k
    s.add(clock(1600, 400, 60, k * 70), at=t0, until=t0 + 0.35 if k < 9 else None, dur=0.05)

s = S("p049")
b3 = s.w("that extra piece")
s.add(box(360, 160, 1560, 800, width=8), at=0, until=b3)
s.add(label("clean room", 960, 110), at=0.2, until=b3)
for x, fl in ((560, False), (1360, True)):
    s.add(man(x, 780, 320, "point_left" if fl else "point_right", flip=False), at=0.3, until=b3)
    s.add(path([(x - 60, 520), (x - 60, 760), (x + 60, 760), (x + 60, 520)], GREY, 6), at=0.4, until=b3)
fu = s.w("hair to hair")
s.add(path([(740, 500), (940, 500)], "ink", 3), path([(980, 500), (1180, 500)], "ink", 3), at=s.w("splice the broken", -0.3),
      until=fu)
s.add(path([(740, 500), (1180, 500)], "ink", 3), at=fu)
s.add(spark(960, 500, 26), at=fu, until=fu + 2.0)
s.add(dot(960, 500, 8), at=fu + 2.0, until=b3)
s.add(text("almost no light lost", 960, 620, 36, "muted"), at=s.w("almost no light"), until=b3)
for k, x in enumerate((760, 960, 1160)):
    s.add(tick(x, 300, 24, width=6), at=s.w("test every fibre") + 0.3 * k, until=b3)
s.add(path([(120, 760), (1800, 760)], "ink", 8), at=b3)
for k in range(6):
    s.add(path(ellipse(960, 740 - k * 22, 260, 34, 0, 360, 30), "ink", 6), at=b3 + 0.15 * k, dur=0.2)
s.add(label("extra cable", 960, 470), at=b3 + 0.4)
s.add(text("longer than the sea is deep", 960, 330, 44, "muted"), at=s.w("than the sea is deep", -0.6))

s = S("p050")
s.add(wavy_h(80, 1840, 200, 6, 14, 4), ship(960, 200, 0.8), path([(80, 800), (1840, 800)], "muted", 6), at=0)
lw = s.w("so the repaired")
s.add(path([(120, 784), (560, 784), (900, 240)], "ink", 7), path([(1800, 784), (1360, 784), (1020, 240)], "ink", 7), at=0.3,
      until=lw)
s.add(label("both ends up", 620, 420), at=s.w("lifted all the way"), until=lw)
s.add(path([(120, 784), (560, 784), (800, 500), (960, 470), (1120, 500), (1360, 784), (1800, 784)], "ink", 7), at=lw, until=lw + 1.2,
      dur=0.3)
s.add(path([(120, 784), (560, 784), (700, 650), (960, 620), (1220, 650), (1360, 784), (1800, 784)], "ink", 7), at=lw + 1.2,
      until=s.w("laid gently"), dur=0.3)
s.add(path([(120, 784), (560, 784), (680, 760), (960, 745), (1240, 760), (1360, 784), (1800, 784)], "ink", 7), at=s.w("laid gently"),
      dur=0.3)
s.add(label("long loop", 960, 690), at=s.w("long loop"), until=s.w("a repair can"))
rc = s.w("a repair can")
s.add(calendar(420, 420, 180, 160), at=rc)
s.add(label("days to weeks", 420, 580), at=s.w("days or weeks"))
s.add(slide([dict(e, sfx="none") if e["type"] == "text" else e for e in money(1480, 560, 5)], "from-right"), at=s.w("hundreds of thousands", -0.3))
s.add(label("$100,000s to $1,000,000s", 1480, 650), at=s.w("hundreds of thousands"))

# ======================= PAYOFF
REP_F = [0.42, 0.5, 0.58]
s = S("p051")
s.add(journey_map(cable_dur=0.4), map_stations(), map_phone("me"), map_phone("friend"), at=0, dur=0.4)
for f in REP_F:
    x, y = point_at(CABLE, f)
    s.add(repeater(x, y, 50, 24, 5), at=0.3)
lp = s.w("it left your phone")
s.travel([(ME[0] + 60, SEA - 140), (STATION_L[0], SEA - 2)], lp, lp + 1.0, n=4, r=22, until_last=s.w("dove off"))
s.travel(sub_path(CABLE, 0, 0.36, 12), s.w("dove off"), s.w("it faded"), n=10, r=26, until_last=s.w("it faded"))
fa = s.w("it faded")
seq = [(0.38, PEACH), (0.42, "spark"), (0.46, PEACH), (0.5, "spark"), (0.54, PEACH), (0.58, "spark"), (0.62, PEACH)]
dt = (s.w("then it climbed") - fa) / len(seq)
for k, (f, c) in enumerate(seq):
    x, y = point_at(CABLE, f)
    t0 = fa + dt * k
    if c == "spark":
        s.add(spark(R(x), R(y - 30), 30, dur=0.12, allow_overlap=True), at=t0, until=t0 + dt)
    else:
        s.add(dot(x, y - 26, 9, PEACH), at=t0, until=t0 + dt)
for k, y in enumerate((520, 600)):
    s.add(wavy_arrow((1120 - 30 * k, y), (800 + 30 * k, y), "muted", 5, 8, 4, 20), at=s.w("powered through") + 0.3 * k)
cl = s.w("then it climbed")
s.travel(sub_path(CABLE, 0.64, 1, 10), cl, cl + 1.6, n=8, r=26, until_last=cl + 1.8)
s.add(spark(FRIEND[0] - 60, SEA - 140, 22), at=s.w("on the far shore"))
s.add(man(FRIEND[0], FRIEND[1], 200, "wave", flip=True), at=s.w("on the far shore"))

s = S("p052")
s.add(journey_map(cable_dur=0.3), map_stations(), map_phone("me"), map_phone("friend"), at=0, dur=0.3)
s.add(stopwatch(960, 470, 70), at=0.3)
s.add(label("~1/30 s", 960, 590), at=s.w("a thirtieth"))
s.add(arrow((420, 830), (1500, 830), width=5, head=20), arrow((1500, 830), (420, 830), width=5, head=20), at=s.w("six thousand"))
s.add(label("~6,000 km", 960, 790, size=40), at=s.w("six thousand"))
fs = s.w("doesn't fall from space")
for k, (x, y) in enumerate([(960, 160), (1120, 135), (1290, 115)]):
    t0 = fs + 0.7 * k
    s.add(satellite(x, y, 0.8), xmark(x, y, 50, width=7), at=t0, until=t0 + 0.7, dur=0.15)
s.travel(sub_path(CABLE, 0, 1, 20), s.w("it's a blink"), s.w("kept alive", 0.5), n=16, r=26, until_last=s.w("kept alive", 0.7))
for k, y in enumerate((645, 685)):
    s.add(wavy_arrow((1100, y), (820, y), "muted", 5, 8, 4, 20), at=s.w("the ocean itself") + 0.3 * k)
s.add(ship(1300, SEA, 0.35), at=s.w("by ships ready"))
s.add(spark(FRIEND[0] - 60, SEA - 140, 24), at=s.w("kept alive", 0.7))
s.add(man(FRIEND[0], FRIEND[1], 200, "cheer", flip=True), at=s.w("kept alive", 0.7))

s = S("p053")
FP = (640, 470)
s.add(man(400, 860, 380, "point_right"), at=0)
s.add(phone(FP[0], FP[1], 150, 250, 7), at=0)
s.add(spark(FP[0], FP[1] - 20, 30), at=0, until=s.w("subscribe", -1.6))
HOP = arc((FP[0], FP[1] - 20), (980, 790), 120, 12) + arc((980, 790), (1240, 790), 90, 10)[1:] + [(1300, 790), (1360, 790)]
s.travel(HOP, s.w("subscribe", -1.6), s.w("subscribe", 0.6), n=14, r=30, until_last=s.w("next spark"))
s.add(slide([box(1420, 520, 1820, 650, "SUBSCRIBE", size=52, width=10)], "from-right"), at=s.w("subscribe", -0.6))
s.travel([(1360, 790), (1620, 760), (1620, 700)], s.w("next spark"), s.w("next spark", 0.8), n=4, r=30)
