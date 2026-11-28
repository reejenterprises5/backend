from lib import *  # noqa
from scenes_a import NX, NY, NH, L, Rb, TUN, TY, PH, WIRE, WIRE2, cell, bouncer_man, li_ion, hatch  # noqa


def car(cx, cy, ang=0.0, w=110, h=44):
    """small car (rotated by ang degrees, positive = nose down to the right). cy = wheel contact line."""
    a = math.radians(ang)
    rot = lambda x, y: (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    body = [rot(-w / 2, -16), rot(-w / 2, -16 - h), rot(w / 2, -16 - h), rot(w / 2, -16), rot(-w / 2, -16)]
    wl, wr = rot(-w / 3, -10), rot(w / 3, -10)
    return [path(body, "ink", 7), circ(wl[0], wl[1], 12, width=7, allow_overlap=True),
            circ(wr[0], wr[1], 12, width=7, allow_overlap=True)]


# ======================= CHAPTER: lithium shuttle
s = S("p026")
s.add(man(NX, NY, NH, "think"), at=0)
s.add(tank(640, 460, 260, 330), at=s.w("not in a tank"), until=s.w("chemists call"))
s.add(xmark(640, 460, 160, width=12), at=s.w("not in a tank", 0.5), until=s.w("chemists call"))
s.add(path([(520, 760), (560, 745), (600, 760), (640, 775), (680, 760), (720, 745), (760, 760)], "ink", 6),
      at=s.w("not floating"), until=s.w("chemists call"))
s.add(xmark(640, 760, 50, width=8), at=s.w("in a liquid"), until=s.w("chemists call"))
s.add(sheets(1000, 1600, [300, 420, 540, 660], 8), at=s.w("it slides", -0.5))
s.add(spark(900, 480, 38), at=s.w("it slides"), until=s.w("between the layers", 0.6))
s.add(arrow((950, 480), (1180, 480), "ink", 6, 24), at=s.w("between the layers"), until=s.w("chemists call"))
s.add(li(1300, 480, 38, (1720, 480)), at=s.w("between the layers", 0.6))
s.add(text("intercalation", 1300, 170, 76, "ink"), at=s.w("intercalation"))
s.add(text("= slotting in", 1300, 780, 56, "accent"), at=s.w("slotting in"))

s = S("p027")
s.add(pencil(420, 420), at=0)
s.add(label("pencil lead", 300, 530), at=0.4, until=s.w("like a multi-storey"))
s.add(sheets(560, 860, [300, 340, 380], 5), at=s.w("stacked sheets"), until=s.w("like a multi-storey"))
cp, floors = carpark(600, 250, 1100, 800, 3)
s.add(cp, at=s.w("like a multi-storey"))
s.add(label("graphite", 850, 190), at=s.w("like a multi-storey", 0.3))
k = 0
for fy in floors:
    for x in (660, 760, 860, 960, 1040):
        if (fy, x) == (floors[1], 960):
            continue
        s.add(man(x, fy, 90, "stand"), at=s.w("lithium ions drive", 0.12 * k))
        k += 1
s.add(spark(960, floors[1] - 40, 30), at=s.w("lithium ions drive", 0.6))
s.add(label("Li", 1180, 470, to=(992, floors[1] - 40)), at=s.w("lithium ions drive", 0.6))
s.add(box(680, 830, 1020, 910, "1 Li : 6 C", size=40), at=s.w("one lithium for"), until=s.w("the cobalt oxide"))
cp2, _ = carpark(1300, 250, 1800, 800, 3)
s.add(cp2, at=s.w("the cobalt oxide"))
s.add(label("cobalt oxide", 1550, 190), at=s.w("the cobalt oxide", 0.3))
s.add(sheets(1340, 1760, [282, 420, 557, 695], 3, "muted"), at=s.w("built in layers"))

s = S("p028")
SL = lambda x: 410 + (x - 470) * (780 - 410) / (1430 - 470)
ANG = math.degrees(math.atan2(780 - 410, 1430 - 470))
s.add(path([(120, 410), (470, 410), (1430, 780), (1800, 780)], "ink", 7), at=0)
cpa, _ = carpark(160, 190, 440, 410, 2, width=7)
cpb, _ = carpark(1480, 560, 1760, 780, 2, width=7)
s.add(cpa, cpb, at=0.2)
s.add(label("graphite", 300, 130), at=0.4, until=s.w("when you charge"))
s.add(label("cobalt oxide", 1620, 500), at=0.4, until=s.w("when you charge"))
for k, x in enumerate([640, 950, 1260]):
    t0 = s.w("lee drives downhill", 0.9 * k)
    t1 = s.w("lee drives downhill", 0.9 * (k + 1)) if k < 2 else s.w("when you charge")
    s.add(car(x, SL(x), ANG), spark(x, SL(x) - 95, 26), at=t0, until=t1)
s.add(label("Li", 1260, SL(1260) - 175), at=s.w("lee drives downhill", 1.8), until=s.w("when you charge"))
TX = 1000
s.add(car(800, SL(800), ANG), spark(800, SL(800) - 95, 26), at=s.w("the charger tows"), until=s.w("same atom"))
s.add(label("Li", 800, SL(800) - 175), at=s.w("the charger tows"), until=s.w("same atom"))
s.add(path([(865, SL(865) - 30), (935, SL(935) - 40)], "ink", 5), at=s.w("the charger tows"), until=s.w("same atom"))
s.add(box(TX - 60, SL(TX) - 130, TX + 130, SL(TX) - 30, "charger", size=34), at=s.w("the charger tows"),
      until=s.w("same atom"))
s.add(circ(TX - 20, SL(TX) - 18, 16, width=8, allow_overlap=True), circ(TX + 90, SL(TX) + 2, 16, width=8, allow_overlap=True),
      at=s.w("the charger tows"), until=s.w("same atom"))
s.add(arrow((1120, SL(1120) - 200), (900, SL(900) - 260), "ink", 6, 24), at=s.w("back uphill"), until=s.w("same atom"))
s.add(path(arc((470, 340), (1420, 700), 150), "accent", 6), at=s.w("same atom"))
s.add(path(arc((1400, 680), (520, 360), 40), "ink", 6), at=s.w("back and forth"))
s.add(arrow((1380, 660), (1420, 700), "accent", 6, 20), arrow((560, 372), (520, 360), "ink", 6, 20), at=s.w("back and forth", 0.5))
s.add(spark(950, 330, 30), at=s.w("same atom"))
s.add(label("Li", 950, 250), at=s.w("same atom"))
for k, (txt, ph) in enumerate([("100", "back and forth"), ("300", "hundreds of times"), ("500 trips", "life of your")]):
    nxt = [None, "hundreds of times", "life of your", None][k + 1]
    s.add(text(txt, 1550, 160, 72, "ink"), at=s.w(ph), **({"until": s.w(nxt)} if nxt else {}))

s = S("p029")
s.add(man(NX, NY, NH, "point_right"), at=0)
s.add(path([(1150, 200), (1150, 620)], "ink", 12), path([(1150, 760), (1150, 900)], "ink", 12), at=s.w("narrow doorways", -0.3))
crowd1 = [700, 800, 990, 1080]
crowd2 = [660, 760, 860, 960, 1060]
s.add(minimen(crowd1, 720, 110), at=s.w("the ions have"))
s.add(minimen(crowd2, 880, 110), at=s.w("squeeze through"))
s.add(spark(895, 660, 30), at=s.w("that crowding"))
s.add(label("Li", 895, 520, to=(895, 622)), at=s.w("that crowding"))
s.add(label("internal resistance", 1450, 300, to=(1170, 690)), at=s.w("internal resistance"))
s.add(text("rush hour!", 1520, 520, 56, "muted"), at=s.w("picture rush hour"))
s.add(arrow((420, 650), (590, 650), "ink", 8), arrow((420, 790), (590, 790), "ink", 8), at=s.w("the harder you push"))
s.add(path([(1190, 690), (1260, 690)], "ink", 6), path([(1190, 640), (1240, 610)], "ink", 4),
      path([(1190, 740), (1240, 770)], "ink", 4), at=s.w("the worse the jam"))

s = S("p030")
s.add(man(330, 880, 340, "point_right"), at=0)
s.add(phone(520, 630, 100, 170), at=s.w("your phone gets"))
s.add(heat(520, 520, 3, 70, 30), at=s.w("gets warm"))
s.add(label("heat", 520, 380), at=s.w("as heat"))
s.add(ground(820, 1230, 860), at=s.w("the voltage sags"))
s.add(cliff(900, 1160, 520), at=s.w("the voltage sags"), until=s.w("like during a"))
s.add(cliff(900, 1160, 640), at=s.w("like during a"))
s.add(arrow((1200, 520), (1200, 630), "ink", 6, 22), at=s.w("like during a"))
s.add(label("voltage", 1030, 440), at=s.w("the voltage sags", 0.3))
s.add(path([(505, 610), (505, 650), (540, 630), (505, 610)], "ink", 4), at=s.w("a game or"))
for k, (x, y) in enumerate([(1380, 170), (1560, 240), (1760, 160), (1470, 360), (1790, 360)]):
    s.add(snowflake(x, y), at=s.w("and in the cold", 0.2 * k))
for k, x in enumerate([1400, 1520, 1640, 1760]):
    s.add(man(x, 860, 110, "stand"), at=s.w("the ions slow", 0.2 * k))
    s.add(path([(x - 40, 800), (x - 32, 790)], "ink", 4), path([(x + 32, 790), (x + 40, 800)], "ink", 4),
          at=s.w("slow right down"))
s.add(label("ions slow down", 1580, 660), at=s.w("slow right down"))

s = S("p031")
s.add(phone(700, 470, 260, 460), at=0)
s.add(text("20%", 700, 450, 64), at=s.w("twenty percent"), until=s.w("the voltage just"))
s.add(ground(450, 950, 720), at=0.2)
for k, (x, y) in enumerate([(470, 200), (950, 180), (430, 560), (980, 520), (520, 800), (900, 820)]):
    s.add(snowflake(x, y, 22), at=s.w("freezing day", 0.15 * k))
s.add(label("off", 700, 450), at=s.w("phone gives up"), until=s.w("warm it"))
s.add(arrow((900, 430), (1140, 500), "ink", 6, 24), at=s.w("warm it"))
s.add(path([(1180, 480), (1180, 780), (1540, 780), (1540, 480)], "ink", 8), path([(1180, 520), (1540, 520)], "ink", 4),
      at=s.w("warm it"))
s.add(box(1300, 380, 1420, 560, width=7), at=s.w("in your pocket"))
s.add(glow(1360, 630, 360, 300, 10), at=s.w("in your pocket", 0.4))
s.add(battery(1360, 230, 200, 90), at=s.w("much of that"))
s.add(battery_bars(1360, 230, 200, 90, 0, 4), at=s.w("comes back"))
s.add(label("back on", 1640, 230), at=s.w("comes back", 0.3))

# ======================= TWIST
s = S("p032")
s.add(man(NX, NY, NH, "shrug", "surprised"), at=0, until=s.w("nothing ran out"))
s.add(man(NX, NY, NH, "point_right"), at=s.w("nothing ran out"))
sc_, pl, pr = scale(1060, 320, 320, 0, 860, 240, 120)
s.add(sc_, at=s.w("take a fully"))
s.add(battery(pl[0] - 5, pl[1] - 42, 140, 72, None, "100%", 32), at=s.w("fully charged"))
s.add(battery(pr[0] - 5, pr[1] - 42, 140, 72, None, "0%", 32), at=s.w("completely dead"))
s.add(text("=", 1060, 210, 140, "accent"), at=s.w("they weigh the"))

s = S("p033")


def panel(x0, x1, y0=260, y1=700):
    mid = (x0 + x1) / 2
    els = [box(x0, y0, x1, y1, width=8), path([(mid, y0), (mid, y1)], "muted", 4)]
    for fy in (390, 520, 650):
        els += [path([(x0 + 15, fy), (mid - 15, fy)], "ink", 4), path([(mid + 15, fy), (x1 - 15, fy)], "muted", 4)]
    return els, mid


p1, m1 = panel(140, 860)
p2, m2 = panel(1060, 1780)
s.add(p1, at=0)
s.add(label("0%", 500, 200), at=0.3)
for k, fy in enumerate((390, 520, 650)):
    s.add([man(x, fy, 95, "stand") for x in (m1 + 70, m1 + 180, m1 + 290)], at=s.w("a dead battery", 0.3 * k))
s.add(p2, at=s.w("charged isn't", -1.5))
s.add(label("100%", 1420, 200), at=s.w("charged isn't", -1.2))
for k, fy in enumerate((390, 520, 650)):
    s.add([man(x, fy, 95, "stand") for x in range(1100, int(m2) - 30, 50)], at=s.w("charged isn't", 0.3 * k))
s.add(text("Charged = a position", 960, 820, 72, "accent"), at=s.w("it's a position"))

s = S("p034")
s.add(ground(120, 1800, 860), at=0)
s.add(cliff(380, 820, 420), at=0)
s.add(spark(760, 360, 36), at=0.4)
s.add(label("Li", 760, 260), at=0.4)
s.add(dot(820, 340, 12), at=0.7)
s.add(text("the energy is in the arrangement", 1150, 120, 52), at=s.w("the energy lives"), until=s.w("a charged battery"))
s.add(path([(830, 420), (1700, 420)], "muted", 6), at=s.w("a charged battery"))
s.add(gate(1230, 300, 520), at=s.w("held back only"))
s.add(label("no road", 1450, 360), at=s.w("have no road"))
s.add(man(1560, 880, 380, "point_left"), at=s.w("until you give"))
s.add(plug(1340, 600, "left"), at=s.w("until you give", 0.3))

s = S("p035")
s.add(box(200, 170, 840, 520, "E = mc²", size=96, width=10), at=0.2, until=s.w("so a charged"))
s.add(man(1100, 880, 380, "point_left"), at=s.w("einstein's"), until=s.w("so a charged"))
for a in range(-160, -10, 25):
    r = math.radians(a)
    hx, hy = 1100, 880 - 0.9 * 380
    s.add(path([(hx + 40 * math.cos(r), hy + 40 * math.sin(r)), (hx + 70 * math.cos(r), hy + 70 * math.sin(r))], "ink", 5),
          at=s.w("einstein's", 0.3), until=s.w("so a charged"))
sc_, pl, pr = scale(900, 330, 300, 8, 860, 220, 110)
s.add(sc_, at=s.w("so a charged"))
s.add(battery(pl[0] - 5, pl[1] - 42, 130, 70, 1.0), at=s.w("so a charged", 0.3))
s.add(battery(pr[0] - 5, pr[1] - 42, 130, 70), at=s.w("so a charged", 0.3))
s.add(magnifier(600, 300, 70), at=s.w("heavier by"))
s.add(label("half a nanogram heavier", 640, 120), at=s.w("half a nanogram"))
pc = [(1560, 760), (1560, 430), (1600, 390), (1640, 430), (1640, 720), (1620, 740), (1600, 720), (1600, 470)]
s.add(path(paperclip(1620, 560), "ink", 8), at=s.w("of a paperclip"), dur=1.0)
s.add(label("over a billion times heavier", 1560, 250), at=s.w("of a paperclip", 0.3))

# ======================= why it dies in a drawer
s = S("p036")
s.add(dresser(560, 640), at=0, until=s.w("the electrolyte is"))
s.add(battery(730, 564, 140, 64, level=0.5), at=0.3, until=s.w("the electrolyte is"))
s.add(text("?", 760, 260, 160, "accent"), at=s.w("why does a"), until=s.w("the electrolyte is"))
s.add(path([(1300, 880), (1300, 300), (1600, 300), (1600, 880)], "ink", 9), at=s.w("because the door"))
s.add(path([(1300, 300), (1540, 330), (1540, 850), (1300, 880)], "ink", 6), at=s.w("never perfectly"))
s.add([path([(1560, y), (1585, y)], "muted", 4) for y in range(380, 840, 70)], at=s.w("never perfectly", 0.4))
s.add(label("never perfectly shut", 1450, 220), at=s.w("never perfectly"))
s.add(man(1000, 880, 400, "stand", "none"), at=s.w("the electrolyte is"), until=s.w("but it isn't"))
s.add(man(1000, 880, 400, "stand", "surprised"), at=s.w("but it isn't"))
s.add(text("z z z", 1110, 400, 44, "muted"), at=s.w("but it isn't", 0.3))
s.add(label("bouncer", 760, 560), at=s.w("very good bouncer"))

s = S("p037")
s.add(man(560, 880, 380, "stand", "surprised"), at=0, until=s.w("a double-a loses"))
s.add(path([(800, 880), (800, 340), (1080, 340), (1080, 880)], "ink", 9), at=0, until=s.w("a double-a loses"))
s.add(path([(800, 340), (1020, 370), (1020, 850), (800, 880)], "ink", 6), at=0, until=s.w("a double-a loses"))
for k, (x, y) in enumerate([(960, 620), (1050, 620), (1150, 600), (1260, 580)]):
    s.add(dot(x, y, 10), at=s.w("let a trickle", 0.35 * k), until=s.w("a double-a loses"))
s.add(arrow((1140, 520), (1320, 520), "ink", 6, 22), at=s.w("sneak across"), until=s.w("a double-a loses"))
s.add(label("self-discharge", 1350, 260), at=s.w("that's called"), until=s.w("a double-a loses"))


def calendar(x0, y0, x1, y1):
    return [box(x0, y0, x1, y1, width=8), path([(x0, y0 + 60), (x1, y0 + 60)], "ink", 6),
            path([(x0 + 70, y0 - 25), (x0 + 70, y0 + 20)], "ink", 8), path([(x1 - 70, y0 - 25), (x1 - 70, y0 + 20)], "ink", 8)]


s.add(calendar(200, 300, 520, 600), at=s.w("a double-a loses"))
yrs = ["year 1", "year 2", "year 3"]
for k, y in enumerate(yrs):
    s.add(text(y, 360, 470, 52), at=s.w("a double-a loses", 0.8 * k),
          until=s.w("a double-a loses", 0.8 * (k + 1)) if k < 2 else s.w("a lithium-ion"))
s.add(battery_v(700, 460, 110, 280), at=s.w("a double-a loses", 0.2))
s.add(path([(700, 580), (700, 370)], "ink", 40), at=s.w("loses only a"))
s.add(label("a few % a year", 450, 700), at=s.w("a few percent a year"))
s.add(calendar(1000, 300, 1320, 600), at=s.w("a lithium-ion"))
for k, y in enumerate(["month 1", "month 2", "month 3"]):
    s.add(text(y, 1160, 470, 52), at=s.w("a lithium-ion", 0.8 * k),
          until=s.w("a lithium-ion", 0.8 * (k + 1)) if k < 2 else s.w("and part of"))
s.add(battery_v(1540, 470, 140, 300), at=s.w("a lithium-ion", 0.2))
s.add(path([(1540, 600), (1540, 520)], "ink", 56), at=s.w("a few percent a month"))
s.add(label("a few % a month", 1260, 700), at=s.w("a few percent a month"))
s.add(man(1730, 880, 200, "stand"), at=s.w("safety chip"))
s.add(label("safety chip", 1745, 500), at=s.w("safety chip", 0.2))
s.add(path([(1712, 705), (1600, 590)], "ink", 5), at=s.w("quietly sipping"))

s = S("p038")
s.add(path([(250, 780), (250, 470), (360, 400), (360, 470), (470, 400), (470, 470), (580, 400), (580, 470), (650, 470), (650, 780), (250, 780)],
           "ink", 8), at=0, until=s.w("the electrolyte touching"))
s.add(box(590, 290, 640, 440, width=7), at=0.2, until=s.w("the electrolyte touching"))
s.add(path([(650, 740), (1300, 740)], "ink", 7), at=s.w("very first charge"), until=s.w("the electrolyte touching"))
s.add([circ(x, 768, 16, width=6, allow_overlap=True) for x in range(700, 1300, 110)], at=s.w("very first charge"),
      until=s.w("the electrolyte touching"))
s.add(battery(980, 700, 140, 60), at=s.w("back at the"), until=s.w("the electrolyte touching"))
s.add(label("first charge", 980, 580), at=s.w("very first charge"), until=s.w("the electrolyte touching"))
s.add(sheets(400, 1200, [520, 600, 680, 760, 840], 7), at=s.w("the electrolyte touching"))
s.add(hatch(400, 1200, 320, 460, 50), at=s.w("the electrolyte touching", 0.3))
s.add(label("graphite", 1400, 680), at=s.w("touching the graphite"))
s.add(label("electrolyte", 1400, 390), at=s.w("the electrolyte touching"))
s.add(path([(400, 490), (1200, 490)], "ink", 22), at=s.w("breaks down a"), dur=2.0)
s.add(label("SEI = protective skin", 800, 220, to=(800, 470)), at=s.w("it's called the"))

s = S("p039")
s.add(sheets(300, 1100, [520, 600, 680, 760, 840], 7), at=0)
s.add(path([(300, 490), (1100, 490)], "ink", 22), at=0)
s.add(label("SEI", 1220, 490), at=0)
SH = [(-70, -80), (70, -80), (70, 0), (0, 70), (-70, 0), (-70, -80)]
s.add(path([(700 + x, 220 + y) for x, y in SH], "ink", 8), at=s.w("it shields"))
s.add(path([(700, 160), (700, 260)], "ink", 5), at=s.w("it shields", 0.2))
for k, x in enumerate([450, 600, 800, 950]):
    s.add(man(x, 470, 100, "walk"), at=s.w("building it costs", 0.2 * k), until=s.w("some of the"))
for k, x in enumerate([450, 600, 800, 950]):
    s.add(box(x - 40, 430, x + 40, 470, width=6), at=s.w("some of the", 0.3 * k))
s.add(label("lost lithium", 700, 370), at=s.w("locked into the"))
s.add(box(1380, 480, 1780, 800, width=9), path([(1380, 560), (1780, 560)], "ink", 6), at=s.w("before you ever"))
s.add(box(1480, 340, 1680, 420, "-Li", size=44, width=7), at=s.w("out of the box"))

s = S("p040")
wall = bricks(300, 860, 5, 6, skip={(3, 2)})
row_at = [0, s.w("slowly every day"), s.w("it thickens"), s.w("grows fastest"), s.w("hot and full"), s.w("then one day")]
for r, b in wall:
    s.add(b, at=row_at[r], dur=0.3)
s.add(label("SEI skin", 575, 480), at=0.3, until=s.w("gets caught"))
s.add(path([(1000, 780), (1300, 700), (1700, 690), (1860, 720)], "ink", 8), at=s.w("then one day"))
s.add(phone(1440, 600, 150, 190), at=s.w("one hundred percent", -0.5))
s.add(text("100%", 1440, 590, 30), at=s.w("one hundred percent"))
s.add(sun(1640, 240, 66), at=s.w("on a hot"))
s.add(spark(630, 685, 26, allow_overlap=True), at=s.w("gets caught"))
s.add(path([(655, 665), (680, 615), (700, 600)], "accent", 6), at=s.w("gets caught", 0.4))
s.add(label("Li", 630, 480, to=(630, 645)), at=s.w("gets caught"))

s = S("p041")
s.add(phone(450, 500, 400, 640), at=0)
s.add(text("Battery health", 450, 390, 40), at=0.3)
s.add(text("85%", 450, 520, 110, "accent"), at=s.w("eighty-five percent"))
cp, fl = carpark(800, 280, 1300, 800, 2)
s.add(cp, at=s.w("lost travellers", -1.0))
k = 0
for fy in fl:
    for j, x in enumerate([860, 960, 1060, 1160, 1250]):
        if (fy, j) in {(fl[0], 1), (fl[1], 3), (fl[2], 0), (fl[2], 2)}:
            s.add(xmark(x, fy - 40, 24, "ink", 5), at=s.w("lost travellers", 0.2 * k))
        else:
            s.add(man(x, fy, 100, "stand"), at=s.w("lost travellers", -0.8))
        k += 1
s.add(sun(1600, 300, 50, 8), at=s.w("out of the heat"))
s.add(xmark(1600, 300, 100, width=10), at=s.w("out of the heat", 0.4))
s.add(box(1480, 600, 1720, 700, "100%", size=48), at=s.w("one hundred percent"))
s.add(xmark(1600, 650, 100, width=10), at=s.w("for days"))

# ======================= dark side
s = S("p042")
s.add(spark(420, 420, 50), at=0, until=s.w("if you charge"))
s.add(label("Li", 420, 300), at=0, until=s.w("if you charge"))
s.add(text("lucky", 420, 560, 56, "muted"), at=0.3, until=s.w("if you charge"))
s.add(minimen([800, 920, 1040], 700, 130, mood="surprised"), at=s.w("some of its neighbours"), until=s.w("if you charge"))
cp, fl = carpark(1300, 250, 1750, 820, 3)
s.add(cp, at=s.w("if you charge"))
s.add(label("graphite", 1525, 190), at=s.w("arrive at the"))
for k, x in enumerate([350, 520, 690, 860, 1030]):
    s.add(man(x, 820, 150, "walk"), at=s.w("if you charge", 0.25 * k), until=s.w("so they pile"))
    s.add(path([(x - 110, 720), (x - 60, 720)], "ink", 4), path([(x - 120, 760), (x - 70, 760)], "ink", 4),
          at=s.w("charge too fast", 0.2 * k), until=s.w("so they pile"))
for k, (x, y) in enumerate([(1240, 820), (1180, 820), (1240, 700), (1120, 820), (1180, 700), (1240, 580)]):
    s.add(man(x, y, 120, "stand", "none"), at=s.w("so they pile", 0.3 * k), until=s.w("growing into"))
SP = [(1300, 470), (1120, 500), (1180, 525), (980, 520), (1070, 555), (860, 560), (1060, 590), (1000, 625), (1300, 610)]
s.add(path(SP, "ink", 10), at=s.w("growing into"), dur=1.0)
s.add(label("dendrite", 900, 380, to=(930, 540)), at=s.w("called dendrites"))

s = S("p043")
s.add(path([(960, 260), (960, 800)], "ink", 3), at=0)
s.add(label("separator", 960, 190), at=s.w("sits a separator"))
s.add(wavy(1350, 260, 800, 14, 1, 30), at=s.w("human hair"), until=s.w("if a dendrite"))
s.add(label("human hair", 1350, 190), at=s.w("human hair"), until=s.w("if a dendrite"))
s.add(box(300, 260, 440, 800, width=8), box(1480, 260, 1620, 800, width=8), at=s.w("if a dendrite"))
s.add(path([(440, 520), (560, 505), (520, 535), (700, 520), (650, 545), (800, 535)], "ink", 9), at=s.w("grows long"), dur=1.0)
s.add(path([(800, 535), (900, 525), (1000, 535), (1100, 528), (1200, 536), (1300, 530), (1480, 532)], "ink", 9),
      at=s.w("poke right through"), dur=1.2)
s.add(burst(960, 530, 30, 60, 8, "ink", 5), at=s.w("poke right through", 0.6))
for k, x in enumerate([560, 760, 960, 1160, 1360]):
    s.add(dot(x, 480, 11), at=s.w("now the electrons", 0.3 * k))
s.add(arrow((560, 430), (1360, 430), "accent", 6, 26), at=s.w("their short cut"))
s.add(label("short circuit", 960, 880), at=s.w("a short circuit"))

s = S("p044")
DX = [460, 810, 1160, 1510]
names = ["short", "SEI breaks", "electrolyte"]
tips = ["makes heat", "the heat breaks", "then the flammable", "each step heats"]
for k, x in enumerate(DX):
    d, top = domino(x, 780, 80, 300, 0)
    s.add(d, at=0.2 * k, until=s.w(tips[k]))
    d2, top2 = domino(x, 780, 80, 300, 28)
    s.add(d2, at=s.w(tips[k]))
    s.add(flame(top2[0] + 10, top2[1] - 30, 0.9), at=s.w(tips[k], 0.3))
    if k < 3:
        s.add(label(names[k], x, 850), at=0.3 + 0.2 * k, until=s.w("called thermal runaway"))
s.add(text("thermal runaway", 960, 170, 80, underline=True), at=s.w("called thermal runaway"))
s.add(man(1770, 880, 300, "shrug", "surprised"), at=s.w("very hard to"))

s = S("p045")
s.add(path([(300, 380), (380, 345), (460, 390), (540, 340), (600, 380), (600, 450), (540, 420), (460, 470), (380, 430), (300, 450), (300, 380)],
           "ink", 7), at=s.w("a crushed"), until=s.w("so please"))
s.add(label("crushed", 450, 560), at=s.w("a crushed"), until=s.w("so please"))
s.add(plug(900, 400, "right"), at=s.w("overcharging"), until=s.w("so please"))
s.add([arrow((1000, 470 - 40 * i), (1060, 400 - 40 * i), "ink", 5, 16) for i in range(3)], at=s.w("overcharging", 0.3),
      until=s.w("so please"))
s.add(label("overcharging", 960, 560), at=s.w("overcharging"), until=s.w("so please"))
s.add(battery(1470, 410, 200, 90), at=s.w("factory defect", -0.6), until=s.w("so please"))
s.add([dict(e, allow_overlap=True) for e in magnifier(1520, 400, 50)], at=s.w("factory defect"), until=s.w("so please"))
s.add(label("tiny defect", 1470, 560), at=s.w("factory defect"), until=s.w("so please"))
s.add(man(450, 880, 380, "point_right", "none"), at=s.w("so please"), until=s.w("and take a"))
s.add(path([(610, 600), (640, 560)], "ink", 6), path([(610, 600), (650, 590)], "ink", 6), at=s.w("so please"),
      until=s.w("and take a"))
s.add(battery(1000, 560, 240, 110), at=s.w("never puncture"), until=s.w("and take a"))
s.add(path([(1220, 380), (1100, 500)], "ink", 5), circ(1230, 370, 14, width=14, allow_overlap=True), at=s.w("never puncture", 0.3),
      until=s.w("and take a"))
s.add(xmark(1020, 520, 170, width=12), at=s.w("crush or heat"), until=s.w("and take a"))
s.add(label("don't try this at home", 1000, 200), at=s.w("don't try any"), until=s.w("and take a"))
s.add(man(1150, 880, 380, "point_right"), at=s.w("and take a"))
s.add(path([(1340, 380), (1340, 470)], "ink", 7), path([(1500, 380), (1500, 470)], "ink", 7), path(arc((1340, 380), (1500, 380), 22), "ink", 7),
      path(arc((1340, 470), (1500, 470), -22), "ink", 7), path([(1500, 405), (1520, 405), (1520, 445), (1500, 445)], "ink", 6), at=s.w("a swollen"))
s.add(label("swollen", 1420, 280), at=s.w("a swollen", 0.3))
s.add(arrow((1450, 500), (1570, 585), "ink", 6, 22), at=s.w("to a proper"))
s.add(path([(1560, 600), (1590, 870), (1770, 870), (1800, 600)], "ink", 8), path([(1540, 600), (1820, 600)], "ink", 8),
      at=s.w("and take a", 0.4))
s.add(path(arc((1630, 760), (1730, 760), 30), "ink", 5), arrow((1720, 750), (1735, 780), "ink", 5, 14),
      at=s.w("recycling point"))
s.add(label("recycling", 1730, 530), at=s.w("recycling point"))

s = S("p046")
s.add(ground(120, 760, 860), at=0)
s.add(cliff(280, 560, 300), at=0)
s.add(label("3.7 V", 420, 230), at=0.3)
s.add(spark(520, 260, 26), at=0.6)
s.add(flask(660, 740, 0.75), at=s.w("the water-free"))
s.add(flame(660, 560, 0.6), at=s.w("can burn"))
gx, gy = 1100, 470
s.add(path(arc((gx - 150, gy), (gx + 150, gy), 75), "ink", 8), at=s.w("chargers slow"))
s.add(path([(gx, gy), (gx + 90, gy - 90)], "ink", 7), at=s.w("chargers slow"), until=s.w("cold or nearly"))
s.add(path([(gx, gy), (gx - 20, gy - 125)], "ink", 7), at=s.w("cold or nearly"), until=s.w("nearly full"))
s.add(path([(gx, gy), (gx - 105, gy - 70)], "ink", 7), at=s.w("nearly full"))
s.add(label("charging speed", gx, 250), at=s.w("chargers slow"))
s.add(battery(gx, 640, 220, 90, 0.75), at=s.w("chargers slow", 0.3))
s.add(path([(gx + 125, 640), (gx + 200, 640), (gx + 230, 720)], "ink", 6), at=s.w("chargers slow", 0.5))
s.add(battery_v(1600, 680, 200, 300), at=s.w("and why the"))
s.add(man(1600, 508, 150, "stand", "none", allow_overlap=True), at=s.w("little chip"))
hx, hy = 1600, 508 - 0.8 * 150 - 15 * 1.1
s.add(circ(hx - 12, hy, 10, width=6, allow_overlap=True), circ(hx + 12, hy, 10, width=6, allow_overlap=True), at=s.w("watching over"))
s.add(label("safety chip", 1600, 280), at=s.w("little chip"))

# ======================= PAYOFF
s = S("p047")
t1, t2, t3 = s.w("it split in"), s.w("and it reunited"), s.w("until one hot")
s.add(sheets(560, 1100, [330, 430, 530, 630], 7), at=0, until=t1)
s.add(li(830, 480, 40, (560, 760), gap=0), at=0.3, until=t1)
s.add(dot(905, 480, 12), at=0.3, until=t1)
s.add(path([(770, 440), (760, 480), (770, 520)], "ink", 4), path([(890, 440), (900, 480), (890, 520)], "ink", 4),
      at=s.w("loaded and"), until=t1)
s.add(cell(bouncer=True), at=t1, until=t3)
s.add(li_ion(740), at=t1, until=s.w("the ion through"))
s.add(li_ion(960), at=s.w("the ion through"), until=t2)
s.add(dot(530, 320, 14), at=t1, until=s.w("the electron through"))
s.add(dot(960, 200, 14), at=s.w("the electron through"), until=t2)
s.add(glow(*PH), at=s.w("through your phone"), until=t3)
s.add(spark(1320, 560, 34), label("Li", 1320, 470), dot(1385, 560, 14), at=t2, until=t3)
s.add(burst(1350, 560, 48, 70, 8), at=s.w("again and again"), until=t3)
for r, b in bricks(660, 860, 5, 6, skip={(3, 2)}):
    s.add(b, at=t3 + 0.05 * r)
s.add(spark(990, 685, 26, allow_overlap=True), at=t3 + 0.3)
s.add(path([(1015, 665), (1040, 615), (1060, 600)], "accent", 6), at=t3 + 0.5)
s.add(label("Li", 990, 480, to=(990, 645)), at=t3 + 0.3)

s = S("p048")
s.add(dresser(560, 640), at=0, until=s.w("slowly leaks"))
s.add(battery(730, 564, 140, 64, level=0.5), at=0.3, until=s.w("slowly leaks"))
s.add(text("?", 760, 250, 160, "accent"), at=0.4, until=s.w("a battery doesn't"))
s.add(label("not stored electricity", 700, 240), at=s.w("a battery doesn't"), until=s.w("it holds a"))
s.add(ground(1080, 1840, 860), at=s.w("it holds a"))
s.add(cliff(1280, 1560, 330), at=s.w("it holds a"))
s.add(spark(1420, 270, 34), at=s.w("a reaction that's"))
s.add(label("Li", 1340, 200), at=s.w("a reaction that's"))
s.add(box(1530, 170, 1600, 330, width=8), at=s.w("the only door"))
s.add(label("the only door", 1700, 120), at=s.w("the only door", 0.3))
s.add(path([(1600, 330), (1615, 400), (1600, 480), (1625, 580), (1605, 680), (1630, 800)], "accent", 5),
      at=s.w("no door is"), dur=1.5)
s.add(dresser(560, 640, open_=False), at=s.w("slowly leaks"))

s = S("p049")
s.add(dresser(500, 660, open_=False), at=0)
s.add(li(700, 420, 34, "above"), at=0, until=s.w("changed how"))
s.add(path(arc((540, 480), (700, 400), 60), "muted", 4), at=0, until=s.w("subscribe"))
s.add(li(1000, 330, 34, "above"), at=s.w("changed how"), until=s.w("subscribe"))
s.add(path([(1025, 310), (1050, 260), (1070, 245)], "accent", 6), at=s.w("changed how", 0.3), until=s.w("subscribe"))
s.add(box(1300, 360, 1760, 500, "SUBSCRIBE", size=56, width=10), at=s.w("subscribe"))
s.add(li(1180, 560, 34, "below"), at=s.w("subscribe", 0.3))
s.add(arrow((1220, 520), (1290, 470), "ink", 6, 20), at=s.w("and follow"))
s.add(man(1560, 900, 300, "wave"), at=s.w("the next spark"))
