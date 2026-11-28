from lib import *  # noqa

NX, NY, NH = 230, 900, 340  # recurring narrator spot

# ---- battery-cell diagram used in chapter 2 and the payoff
L = (380, 420, 680, 760)
Rb = (1240, 420, 1540, 760)
TUN = (690, 750)
PH = (960, 200, 140, 220)
WIRE = [(530, 420), (530, 200), (890, 200)]
WIRE2 = [(1030, 200), (1390, 200), (1390, 420)]


def hatch(x0, x1, y0, y1, step=56):
    els = []
    x = x0 - (y1 - y0)
    while x < x1:
        a = (x, y1)
        b = (x + (y1 - y0), y0)
        if a[0] < x0:
            a = (x0, y1 - (x0 - a[0]))
        if b[0] > x1:
            b = (x1, y0 + (b[0] - x1))
        if a[0] < b[0]:
            els.append(path([a, b], "muted", 3, dur=0.3))
        x += step
    return els


def cell(bouncer=True, wire=True, ph=True, rsheets=True, lsheets=True):
    els = [box(*L, width=8), box(*Rb, width=8)]
    if lsheets:
        els += sheets(L[0] + 20, L[2] - 20, [500, 580, 660], 5)
    if rsheets:
        els += sheets(Rb[0] + 20, Rb[2] - 20, [500, 580, 660], 5, "muted")
    els += hatch(L[2], 870, L[1], TUN[0] - 10) + hatch(1050, Rb[0], L[1], TUN[0] - 10)
    els += [path([(L[2], TUN[0]), (Rb[0], TUN[0])], "ink", 6), path([(L[2], TUN[1]), (Rb[0], TUN[1])], "ink", 6)]
    if wire:
        els += [path(WIRE, "ink", 7, dur=0.8), path(WIRE2, "ink", 7, dur=0.8)]
    if ph:
        els += phone(PH[0], PH[1], PH[2], PH[3])
    if bouncer:
        els.append(bouncer_man())
    return els


def bouncer_man(mood="none"):
    return man(960, TUN[0], 230, "stand", mood)


TY = (TUN[0] + TUN[1]) / 2


def li_ion(x, side="below"):
    return li(x, TY, 24, side, "Li+", gap=40)


# ======================= INTRO
s = S("p001")
s.add(man(NX, NY, NH, "point_right"), at=0, until=s.w("most people think"))
s.add(phone(640, 600, 170, 300), at=0.3, until=s.w("most people think"))
s.add(path([(NX + 136, NY - 255), (420, 760), (560, 800), (640, 750)], "ink", 6), at=0.6, until=s.w("most people think"))
s.add(battery(640, 330, 200, 90), at=s.w("almost every day"), until=s.w("most people think"))
for i in range(4):
    s.add(battery_bars(640, 330, 200, 90, i, i + 1), at=s.w("almost every day", 0.8 + 0.7 * i), until=s.w("most people think"))
s.add(label("what's inside?", 1250, 330), at=s.w("what's actually inside"), until=s.w("most people think"))
s.add(man(NX, NY, NH, "think"), at=s.w("most people think"), until=s.w("so where does"))
s.add(tank(960, 470), at=s.w("most people think", 0.3), until=s.w("nothing inside it"))
s.add(label("tank of electricity?", 960, 210), at=s.w("little tank"), until=s.w("nothing inside it"))
s.add(box(1180, 560, 1480, 680, "MYTH", size=64, width=10), at=s.w("reality is completely"), until=s.w("nothing inside it"))
s.add(xmark(960, 470, 180, width=14), at=s.w("completely different"), until=s.w("nothing inside it"))
s.add(turbine(760, 420, 120), at=s.w("nothing inside it spins"), until=s.w("so where does"))
s.add(xmark(760, 470, 170, width=14), at=s.w("spins", 0.5), until=s.w("so where does"))
s.add(flame(1300, 520, 2.2), at=s.w("nothing burns"), until=s.w("so where does"))
s.add(xmark(1300, 470, 170, width=14), at=s.w("burns", 0.4), until=s.w("so where does"))
s.add(man(NX, NY, NH, "shrug", "surprised"), at=s.w("so where does"))
s.add(text("?", 1050, 210, 200, "accent"), at=s.w("so where does", 0.3))
s.add(dresser(960, 660), at=s.w("why does it drain", -1.2))
s.add(battery(1130, 330, 140, 64), at=s.w("why does it drain", -0.8), until=s.w("even in a drawer"))
s.add(battery(1130, 584, 140, 64, level=0.5), at=s.w("even in a drawer"))
s.add(arrow((1130, 390), (1130, 500), width=6, head=24), at=s.w("drain away"), until=s.w("even in a drawer"))

s = S("p002")
s.add(man(NX + 120, NY, NH, "stand"), at=0)
s.add(path([(1100, 560), (1350, 430), (1600, 420), (1820, 560)], "ink", 6), at=0, until=s.w("today the power"))
s.add(box(1450, 340, 1560, 425, width=6), box(1500, 260, 1530, 340, width=6), at=0.4, until=s.w("today the power"))
s.add(label("power plant", 1500, 200), at=0.6, until=s.w("today the power"))
s.add(label("miles away", 1500, 640), at=s.w("miles away"), until=s.w("today the power"))
s.add(path(arc((1440, 300), (NX + 150, NY - 480), 160), "muted", 5), at=s.w("today the power"),
      until=s.w("to understand it"), dur=1.0)
s.add(box(NX + 100, NY - 470, NX + 150, NY - 430, width=5), at=s.w("fits in your pocket"), until=s.w("to understand it"))
s.add(label("in your pocket", 760, 500), at=s.w("fits in your pocket"), until=s.w("to understand it"))
s.add(phone(780, 480, 240, 440), at=s.w("to understand it"), until=s.w("let's call it"))
s.add(box(700, 340, 860, 600, width=5), at=s.w("to understand it", 0.7), until=s.w("let's call it"))
s.add(arrow((920, 470), (1180, 470), width=8), at=s.w("follow one single"), until=s.w("let's call it"))
s.add(box(1230, 220, 1800, 740, width=10), box(1800, 400, 1840, 560, width=8), at=s.w("follow one single", 0.5))
s.add(sheets(1270, 1760, [330, 430, 530, 630], 5), at=s.w("atom of lithium", -0.4))
s.add(li(1515, 480, 40, "above", gap=58), at=s.w("let's call it"))
s.add(man(NX + 120, NY, NH, "wave"), at=s.w("let's call it"))

s = S("p003")
s.add(man(NX, NY, NH, "think"), at=0)
s.add(sheets(560, 1100, [330, 430, 530, 630], 7), at=0)
s.add(spark(830, 480, 40), at=s.w("lee is parked"))
s.add(label("Li", 830, 240, to=(830, 425)), at=s.w("lee is parked"))
s.add(label("carbon sheets", 830, 720), at=s.w("thin sheets of carbon"), until=s.w("by the end"))
s.add(arrow((830, 390), (830, 440), width=6, head=18), arrow((830, 570), (830, 520), width=6, head=18),
      at=s.w("not comfortable"), until=s.w("by the end"))
s.add(dot(905, 500), at=s.w("holding its one"))
s.add(path([(870, 492), (895, 500)], "accent", 4), at=s.w("holding its one"))
s.add(box(1340, 170, 1760, 320, "3.7 V", size=64), at=s.w("three point seven"))
s.add(box(1340, 380, 1760, 530, "1.5 V", size=64), at=s.w("one point five"))
s.add(box(1340, 590, 1760, 740), at=s.w("slowly dies"))
s.add(box(1460, 620, 1640, 710, width=6), path([(1500, 665), (1600, 665)], "ink", 6), at=s.w("slowly dies", 0.3))
s.add(man(NX, NY, NH, "point_right"), at=s.w("by the end"))

# ======================= CHAPTER: atoms that want to trade
s = S("p004")
s.add(circ(960, 430, 34, width=34), at=0)
s.add(circ(960, 430, 190, width=6), at=0.3, dur=0.8)
for k, a in enumerate([20, 140, 260]):
    r = math.radians(a)
    s.add(dot(960 + 190 * math.cos(r), 430 + 190 * math.sin(r), 14, "ink"), at=0.9 + 0.2 * k)
s.add(label("core", 960, 790, to=(960, 480)), at=s.w("tiny core"), until=s.w("some atoms hold"))
s.add(label("outer electrons", 1450, 300, to=(1145, 380)), at=s.w("deal-makers", -0.8), until=s.w("some atoms hold"))
s.until_ = s.w("some atoms hold")
for e in s.els:
    e.setdefault("until", s.until_)
GX, GR = 640, 1280
s.add(man(GX, 880, 360, "point_right"), at=s.w("some atoms hold"))
s.add(dot(GX + 150, 590, 14), at=s.w("loosely like loose"), until=s.w("an electron jumps"))
s.add(label("loose", GX, 470), at=s.w("like loose change"))
s.add(man(GR, 880, 360, "point_left", "none", flip=False), at=s.w("others grab"))
s.add(circ(GR - 144, 610, 20, width=20), at=s.w("others grab", 0.3))
s.add(label("tight", GR, 470), at=s.w("grab electrons hard"))
s.add(path(arc((GX + 150, 580), (GR - 150, 575), 90), "accent", 6),
      at=s.w("put a loose holder"), dur=1.2)
s.add(dot(GR - 144, 575, 14), at=s.w("an electron jumps"))

s = S("p005")
s.add(man(GX, 880, 360, "point_right"), man(GR, 880, 360, "point_left", "none"),
      circ(GR - 144, 610, 20, width=20), dot(GR - 144, 575, 14), at=0)
s.add(label("oxidation = give", GX, 450), at=s.w("giving an electron"))
s.add(label("reduction = take", GR, 450), at=s.w("taking one in"))
s.add(path([(GX, 405), (GX, 330), (GR, 330), (GR, 405)], "ink", 6), at=s.w("together they're called", -0.5))
s.add(text("redox", 960, 250, 84, underline=True), at=s.w("a redox reaction"))
s.add(man(NX - 40, NY, 300, "cheer"), at=s.w("a huge part"))
s.add(flame(1700, 200, 0.8), at=s.w("to fire"))

s = S("p006")
s.add(ground(200, 1720, 860), at=0)
s.add(path([(300, 640), (560, 640)], "ink", 10), path([(300, 640), (300, 860)], "ink", 8), at=0)
s.add(circ(470, 600, 36, width=8), at=0.3, until=s.w("rolling off"))
s.add(path(fall((470, 600), (650, 790)), "muted", 4), at=s.w("rolling off"))
s.add(circ(650, 822, 36, width=8), at=s.w("onto the floor"))
s.add(label("thud", 650, 740, size=40), at=s.w("onto the floor", 0.2), until=s.w("the bigger the"))
s.add(label("weak difference", 430, 560), at=s.w("the bigger the"))
s.add(path([(1050, 300), (1310, 300)], "ink", 10), path([(1050, 300), (1050, 860)], "ink", 8), at=s.w("the higher the shelf"))
s.add(circ(1220, 260, 36, width=8), at=s.w("the higher the shelf", 0.3), until=s.w("from the fall"))
s.add(label("big difference", 1180, 140), at=s.w("the higher the shelf", 0.5))
s.add(path(fall((1220, 260), (1430, 790)), "accent", 5), at=s.w("from the fall"))
s.add(circ(1430, 822, 36, width=8), at=s.w("from the fall", 0.3))
s.add(burst(1430, 822, 52, 100, 7), at=s.w("from the fall", 0.4))
s.add(text("THUD", 1640, 700, 80, "accent"), at=s.w("from the fall", 0.4))

s = S("p007")
SX = 420
s.add(man(SX, 880, 340, "point_right"), at=s.w("luigi galvani"), until=s.w("around eighteen"))
for k, a in enumerate([-150, -120, -90, -60, -30]):
    r = math.radians(a)
    s.add(circ(SX + 50 * math.cos(r), 880 - 0.9 * 340 + 50 * math.sin(r), 16, width=6), at=s.w("luigi galvani"),
          until=s.w("around eighteen"))
s.add(label("1780s", SX, 200), at=s.w("seventeen eighties"), until=s.w("around eighteen"))
leg1 = [(820, 600), (930, 700), (880, 820), (960, 830)]
s.add(path(leg1, "ink", 12), at=s.w("dead frog legs"), until=s.w("twitch"))
s.add(path([(820, 600), (950, 640), (1000, 540), (1070, 520)], "ink", 12), at=s.w("twitch"), until=s.w("around eighteen"))
s.add(path([(1080, 500), (1110, 470)], "ink", 4), path([(1090, 560), (1130, 560)], "ink", 4), at=s.w("twitch"),
      until=s.w("around eighteen"))
s.add(label("frog leg", 980, 380), at=s.w("dead frog legs", 0.4), until=s.w("around eighteen"))
s.add(path([(SX + 136, 625), (850, 655)], "ink", 6), at=s.w("two different metals"), until=s.w("around eighteen"))
s.add(path([(SX + 136, 625), (880, 760)], "muted", 6), at=s.w("two different metals", 0.4), until=s.w("around eighteen"))
VX, PX = 560, 960
s.add(man(VX, 880, 340, "point_right"), at=s.w("alessandro volta"))
for i in range(7):
    y1 = 860 - i * 48
    s.add(box(PX - 100, y1 - 26, PX + 100, y1, width=6), at=s.w("stacked discs", 0.35 * i))
    s.add(path([(PX - 90, y1 - 37), (PX + 90, y1 - 37)], "muted", 8), at=s.w("salty cardboard", 0.3 * i))
s.add(label("zinc + copper", PX, 440), at=s.w("zinc and copper"))
s.add(path([(PX + 100, 530), (1300, 530), (1460, 450)], "ink", 6), at=s.w("got the first"))
s.add(path([(PX + 100, 845), (1560, 845), (1560, 520)], "ink", 6), at=s.w("got the first", 0.3))
s.add(spark(1520, 430, 60), at=s.w("steady electric current"))
s.add(label("around 1800", 1520, 270), at=s.w("steady electric current", 0.4))
s.add(text("the first battery", 1350, 160, 56, "ink"), at=s.w("that was the first"))
