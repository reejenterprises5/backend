"""Chapters 3-4: the slimmest bridge; Galloping Gertie (p012-p033)."""
from common_ep import *  # noqa

# ======================= CH3
s = S("p012")
t_plan = s.w("his plan was")
s.add(man(220, 900, 320, "stand", **ELDRIDGE), at=0)
s.add(label("Clark Eldridge", 560, 820), at=0.3, until=t_plan + 1.0)
s.add(GB.towers(), at=s.w("suspension bridge"))
s.add(label("tower", GB.tx1 + 170, 330, to=(GB.tx1 + 18, 340)), at=s.w("two tall towers"))
s.add(GB.deck(), at=s.w("a road deck"))
s.add(label("deck", 960, 650, to=(960, 572)), at=s.w("a road deck", 0.2))
s.add(GB.main_cable(), GB.side_cables(), at=s.w("two huge cables"))
s.add(label("cable", 960, 200, to=(960, 300)), at=s.w("two huge cables", 0.3))
s.add(GB.hangers(), at=s.w("slung over"))
s.add(GB.water(x0=420), at=s.w("classic way"))
s.add(man(220, 900, 320, "point_right", **ELDRIDGE), at=s.w("classic way"))

s = S("p013")
TX0, TX1, TT, TH = 380, 1460, 300, 300
s.add(man(220, 900, 320, "point_right", **ELDRIDGE), at=0, until=s.w("a truss that deep"))
s.add(path([(TX0 - 40, TT - 8), (TX1 + 40, TT - 8)], "ink", 14, dur=0.5), at=0)
s.add(label("road", 920, 230), at=0.2, until=s.w("stiffening truss"))
s.add(truss_block(TX0, TT, TX1 - TX0, TH, wl=9, panels=8), at=s.w("stiffening truss"), dur=1.2)
s.add(label("truss, 25 ft deep", 920, 230), at=s.w("twenty-five feet"))
s.add(path([(TX1 + 70, TT), (TX1 + 70, TT + TH)], "ink", 5), path([(TX1 + 50, TT), (TX1 + 90, TT)], "ink", 5),
      path([(TX1 + 50, TT + TH), (TX1 + 90, TT + TH)], "ink", 5), at=s.w("twenty-five feet"))
s.add(label("backbone", 1680, 450), at=s.w("backbone"), until=s.w("hard to bend"))
s.add(text("$ $ $", 1300, 720, 64), at=s.w("heavy and costly"), until=s.w("hard to bend"))
s.add(man(760, 870, 300, "cheer", "surprised", **ELDRIDGE), at=s.w("hard to bend"), until=s.w("or twist", 0.4))
s.add(text("won't bend", 1300, 720, 56), at=s.w("or twist"))
s.add(man(760, 870, 300, "shrug", **ELDRIDGE), at=s.w("or twist", 0.4))

s = S("p014")
t_star = s.w("and one of them")
s.add(man(260, 900, 300, "point_right", **OFFICIAL), at=0, until=t_star)
s.add(box(480, 200, 1180, 420, "PWA condition:\noutside consultants", size=48), at=0.3)
s.add(man(1620, 900, 320, "walk", "smile", **MOISSEIFF), at=t_star, until=s.w("leon moisseiff", 0.8))
s.add(man(1620, 900, 320, "stand", **MOISSEIFF), at=s.w("leon moisseiff", 0.8))
s.add(box(1670, 760, 1770, 830, width=6, allow_overlap=True), path([(1700, 760), (1705, 742), (1735, 742), (1740, 760)], "ink", 5), at=t_star)
s.add(label("Leon Moisseiff, New York", 1180, 700), at=s.w("leon moisseiff"))
s.add(man(260, 900, 300, "stand", **OFFICIAL), at=t_star)
s.add(thought(1500, 240, 380, 240, (1600, 560)), at=s.w("golden gate"))
s.add(bridge_icon(1500, 315, 280, 130), at=s.w("golden gate", 0.3))
s.add(label("Golden Gate", 1500, 160), at=s.w("golden gate", 0.5))

s = S("p015")
RX0, RX1, RY = 520, 1700, 330
k12 = 12  # px per foot
s.add(man(260, 900, 320, "point_right", **MOISSEIFF), at=0)
s.add(path([(RX0 - 40, RY - 8), (RX1 + 40, RY - 8)], "ink", 14), at=0)
s.add(truss_block(RX0, RY, RX1 - RX0, 25 * k12, wl=8, panels=8), at=0, until=s.w("he proposed swapping"))
s.add(label("Eldridge's truss", 1110, 240), at=0.2, until=s.w("he proposed swapping"))
s.add(bubble(760, 560, 420, 110, (420, 640), "you don't need all that", size=36), at=s.w("you don't need"),
      until=s.w("he proposed swapping", 0.5))
s.add(girder_block(RX0, RY, RX1 - RX0, 8 * k12), at=s.w("solid steel plate"))
s.add(label("solid girder, 8 ft", 1110, 240), at=s.w("eight feet"))
s.add(path([(RX0, RY + 300), (RX1, RY + 300)], "muted", 4), at=s.w("eight feet"), until=s.w("less steel"))
s.add(label("was 25 ft", 1110, 690), at=s.w("eight feet"), until=s.w("less steel"))
for i in range(6):
    y = 840 - i * 34
    s.add(fillrect(1360, y - 12, 1700, y + 12, "ink"), at=s.w("less steel", -0.5 + 0.08 * i), until=s.w("less weight") if i >= 2 else None)
s.add(label("steel", 1530, 560), at=s.w("less steel"), until=s.w("much less money"))
s.add(text("$", 1530, 600, 90), at=s.w("much less money"))

s = S("p016")
t_7 = s.w("to about seven")
s.add(man(220, 900, 300, "stand", **OFFICIAL), at=0)
s.add(moneybag(760, 470, 1.7), at=0, until=t_7)
s.add(label("about $11 million", 760, 800), at=s.w("eleven million"), until=t_7)
s.add(moneybag(760, 560, 1.0), at=t_7)
s.add(label("about $7 million", 760, 800), at=t_7 + 0.3)
s.add(arrow((1000, 360), (1000, 520), width=8), at=s.w("dropped from"), until=t_7 + 0.5)
s.add(paper(1450, 470, 300, 380, 5, "CONTRACT", 34), at=s.w("in the end"))
s.add(label("final cost: about $6.5 million", 1450, 150), at=s.w("six and a half"))
s.add(man(220, 900, 300, "point_right", **OFFICIAL), at=s.w("hard to say no"))
s.add(path([(1360, 620), (1400, 600), (1430, 630), (1470, 595), (1520, 625)], "ink", 6, dur=0.8), at=s.w("hard to say no", 0.3))

s = S("p017")
WB = (480, 140, 1560, 820)
s.add(man(260, 900, 320, "point_right"), at=0)
s.add(box(*WB, width=9), at=0)
s.add(text("deflection theory", 1020, 220, 56), at=s.w("deflection theory"))
s.add(text("?", 1020, 480, 160), at=s.w("why did"), until=s.w("deflection theory"))
b = Bridge(700, 1340, 600, 330, 120, water_y=720)
s.add(b.towers(), b.main_cable(), b.side_cables(), b.hangers(9), at=s.w("in plain words"))
s.add(path([(b.tx0 - 120, 600), (b.tx1 + 120, 600)], "ink", 26), at=s.w("in plain words"), until=s.w("so the deck"))
for x in (820, 1020, 1220):
    s.add(arrow((x, b.cable_y(x) + 6), (x, b.cable_y(x) + 70), "ink", 6, 20), at=s.w("heavy cables"))
s.add(label("gravity", 1020, 700), at=s.w("and gravity"), until=s.w("so the deck"))
s.add(path([(b.tx0 - 120, 600), (b.tx1 + 120, 600)], "ink", 7, dur=0.6), at=s.w("so the deck"))
s.add(label("slim deck, still level", 1020, 700), at=s.w("can be slim"))

s = S("p018")
s.add(man(220, 900, 300, "stand"), at=0)
for i, wd in enumerate((22, 15, 9, 4)):
    cx = 640 + i * 330
    s.add(path([(cx - 130, 470), (cx + 130, 470)], "ink", wd), tower_icon(cx - 80, 500, 110, 14), tower_icon(cx + 80, 500, 110, 14),
          path(sag((cx - 80, 392), (cx + 80, 392), 60), "ink", 4), at=s.w("slim was beautiful", 0.5 * i))
s.add(label("1930s fashion: slimmer is better", 1130, 200), at=s.w("height of fashion", -2.0), until=None)
for i, sc in enumerate(("8", "9", "9")):
    x = 760 + i * 260
    s.add(man(x, 880, 200, "cheer", "smile"), at=s.w("designers were racing", 0.5 * i))
    s.add(box(x + 50, 660, x + 130, 720, sc, size=40, width=5, allow_overlap=True), at=s.w("designers were racing", 0.5 * i + 0.3))
s.add(circ(1630, 600, 44, width=8), path([(1610, 640), (1595, 700)], "ink", 7), path([(1650, 640), (1665, 700)], "ink", 7),
      path([(1630, 556), (1630, 500)], "muted", 4), at=s.w("height of fashion"))
s.add(text("10", 1630, 600, 36, allow_overlap=True), at=s.w("height of fashion", 0.2))
s.add(text("$", 1000, 400, 120), at=0.2, until=s.w("slim was beautiful"))
s.add(text("not only", 1000, 250, 56), at=0.2, until=s.w("slim was beautiful"))

s = S("p019")
TRX, GRX, MX = 330, 1130, 860
s.add(man(NX - 40, NY, NH, "point_right"), at=0)
s.add(path([(TRX - 20, SEC_TOP - 6), (GRX + 290, SEC_TOP - 6)], "ink", 12, dur=0.6), at=0.2)
s.add(sec_truss(TRX), at=s.w("on the left"))
s.add(label("Eldridge, 25 ft", TRX + 135, 260), at=s.w("on the left", 0.3))
s.add(sec_girder(GRX), at=s.w("on the right"))
s.add(label("Moisseiff, 8 ft", GRX + 135, 260), at=s.w("on the right", 0.3))
s.add(scale_man(MX), at=s.w("six-foot person"))
s.add(label("6 ft person", MX, 520), at=s.w("for scale"))
s.add(text("to scale", 1500, 760, 44, "muted"), at=s.w("to scale"))

s = S("p020")
t_sl = s.w("but it slams")
s.add(path([(TRX - 20, SEC_TOP - 6), (GRX + 290, SEC_TOP - 6)], "ink", 12), sec_truss(TRX), sec_girder(GRX), scale_man(MX, pose="stand"),
      at=0)
s.add(label("Eldridge, 25 ft", TRX + 135, 260), label("Moisseiff, 8 ft", GRX + 135, 260), at=0)
for i, y in enumerate((470, 590, 710)):
    s.add(arrow((60 + 0 * i, y), (760, y), "ink", 6, 22, dur=1.2), at=s.w("slips right", 0.25 * i))
s.add(label("slips through", TRX + 135, 840), at=s.w("through the gaps"))
for i, y in enumerate((400, 470)):
    s.add(arrow((780, y), (1100, y), "ink", 6, 22, dur=0.8), at=t_sl + 0.2 * i)
s.add(path([(1090, 370), (1060, 400), (1050, 435), (1060, 470), (1090, 495)], "ink", 16), at=s.w("like a hand"))
s.add(label("slams into the wall", GRX + 135, 600), at=s.w("like a hand"))
s.add(spark(GRX + 135, 432, 30), at=s.w("keep these two"))

s = S("p021")
t_3 = s.w("that made her")
s.add(guide("stand"), at=0, until=t_3)
s.add(GB.full(), at=0, dur=1.0, until=t_3)
s.add(path([(GB.tx0, 210), (GB.tx1, 210)], "ink", 5), path([(GB.tx0, 190), (GB.tx0, 230)], "ink", 5),
      path([(GB.tx1, 190), (GB.tx1, 230)], "ink", 5), at=s.w("main span"), until=t_3)
s.add(label("main span", 960, 150), at=s.w("main span"), until=s.w("two thousand"))
s.add(label("2,800 ft", 960, 150), at=s.w("two thousand"), until=t_3)
s.add(guide("point_right"), at=t_3)
s.add(podium(1000, 840, 250), at=t_3)
s.add(bridge_icon(1250, 750 - 26, 170, 80, slim=True), at=s.w("third-longest", 0.3))
s.add(label("Gertie", 1250, 600), at=s.w("third-longest", 0.3))
s.add(bridge_icon(1000, 660 - 26, 170, 80), at=s.w("golden gate"))
s.add(label("Golden Gate", 1000, 480), at=s.w("golden gate"))
s.add(bridge_icon(750, 710 - 26, 170, 80), at=s.w("george washington"))
s.add(label("George Washington", 700, 560), at=s.w("george washington"))

s = S("p022")
t_pull = s.w("long narrow")
s.add(guide("point_right"), at=0, until=t_pull)
s.add(deck(1000, 420, 760, 60, still=True, allow_overlap=True), at=0, until=t_pull)
s.add(path([(620, 560), (1380, 560)], "ink", 5), path([(620, 540), (620, 580)], "ink", 5), path([(1380, 540), (1380, 580)], "ink", 5),
      at=s.w("thirty-nine feet"), until=t_pull)
s.add(label("39 ft wide", 1000, 630), at=s.w("thirty-nine feet"), until=t_pull)
for x in (850, 1150):  # two tiny cars seen from behind
    s.add(box(x - 70, 330, x + 70, 405, width=6), box(x - 50, 290, x + 50, 330, width=5),
          circ(x - 48, 405, 9, width=9, allow_overlap=True), circ(x + 48, 405, 9, width=9, allow_overlap=True), at=s.w("two lanes"), until=t_pull)
s.add(label("two lanes", 1000, 220), at=s.w("two lanes"), until=s.w("for her length"))
s.add(label("very thin deck", 1000, 220), at=s.w("astonishingly thin"), until=t_pull)
lb = Bridge(260, 1660, 520, 300, 120, water_y=650)
s.add(lb.towers(), lb.main_cable(), lb.side_cables(), lb.hangers(19), at=t_pull)
s.add(lb.side_decks(), at=t_pull)
s.add(ribbon(lb.tx0, lb.tx1, lb.y, 0, width=5, still=True), at=t_pull, until=s.w("and ribbons"))
s.add(lb.water(rows=3), at=s.w("deep windy water"))
s.add(label("a ribbon of road", 960, 180), at=s.w("ribbon of road"))
s.add(ribbon(lb.tx0, lb.tx1, lb.y, 10, width=5, period=3.5, waves=1), at=s.w("and ribbons"))

# ======================= CH4 GALLOPING GERTIE
s = S("p023")
t_str = s.w("noticed something strange")
t_mv = s.w("on windy days")
s.add(guide("stand"), at=0, until=t_str)
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.water(x0=420), at=0, until=t_str)
s.add(calendar(1600, 170 + 30, "construction", "1938", 260, 200, 60), at=0.3, until=t_str)
hx = GB.hanger_xs()
for i, k in enumerate((6, 5, 7, 4, 8, 3, 9, 2, 10, 1, 11, 0, 12)):
    x = hx[k]
    s.add(path([(x, GB.cable_y(x)), (x, GB.y - 4)], "muted", 4, dur=0.2), at=s.w("construction began", 0.4 + 0.35 * i), until=t_str)
    s.add(path([(x - 28, GB.y), (x + 28, GB.y)], "ink", 10, dur=0.2), at=s.w("construction began", 0.5 + 0.35 * i), until=t_str)
s.add(label("the deck is hung, piece by piece", 960, 160), at=s.w("even before"), until=t_str)
# close-up: workers on the deck
s.add(ribbon(160, 1760, 560, 0, men=[0.3, 0.45, 0.62], man_h=170, wear="hardhat", width=14, still=True), at=t_str,
      until=t_mv)
s.add(label("the builders", 960, 230), at=t_str + 0.3)
s.add(ribbon(160, 1760, 560, 70, waves=0.7, period=5.0, men=[0.3, 0.45, 0.62], man_h=170, wear="hardhat", width=14,
             pin="none", grow=3.0, grow_from=0.2), at=t_mv)
s.add(label("long, slow waves", 960, 840), at=s.w("long slow waves"))

s = S("p024")
t_gg = s.w("galloping gertie")
t_st = s.w("but the nickname")
for x, kw in ((420, dict(wear="hardhat")), (960, dict(wear="cap")), (1500, dict(wear="hat"))):
    s.add(man(x, 860, 260, "stand", **kw), at=0.2 + (x - 420) / 1200, until=t_st)
    s.add(bubble(x + 110, 430, 180, 110, (x + 30, 560)), at=0.4 + (x - 420) / 1200, until=t_gg)
    s.add(bubble(x + 110, 430, 180, 110, (x + 30, 560), "!", size=60), at=t_gg + 0.2, until=t_st)
s.add(label("worker", 420, 250), label("driver", 960, 250), label("passer-by", 1500, 250), at=0.6, until=t_gg)
s.add(text("Galloping Gertie", 960, 220, 72), at=t_gg, until=t_st)
s.add(text("who said it first?", 960, 310, 44, "muted"), at=s.w("nobody is quite"), until=t_st)
s.add(GB.full(), at=t_st)
s.add(text("Galloping Gertie", 960, 170, 64), at=t_st + 0.2)
s.add(path([(960, 210), (960, 520)], "muted", 4), at=s.w("nickname stuck"))
s.add(guide("point_right"), at=s.w("nickname stuck"))

s = S("p025")
t_gal = s.w("and she kept")
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.hangers(), GB.water(x0=420), at=0)
s.add(GB.side_decks(), at=0)
s.add(GB.ribbon(0, width=10, still=True), at=0, until=t_gal)
s.add(calendar(260, 220, "opening day", "July 1, 1940", 380, 200, 48), at=0.3, until=t_gal + 1.5)
for i in range(7):  # small flags on the cable
    x = 640 + i * 110
    y = GB.cable_y(x)
    s.add(path([(x, y), (x + 24, y + 14), (x, y + 26)], "ink", 4, dur=0.2), at=s.w("crowds and", 0.15 * i), until=t_gal)
for i in range(6):
    s.add(man(1520 + i * 60, 860, 110, "cheer", "none"), at=s.w("crowds and celebrations", 0.1 * i), until=t_gal + 2)
s.add(GB.ribbon(46, waves=1.5, period=3.4, width=10, grow=4.0, grow_from=0.3), at=t_gal)
s.add(label("rise and fall", 960, 150), at=s.w("rise and fall"), until=s.w("rolling along"))
s.add(arrow((700, 210), (1250, 210), "ink", 6, 24, dur=1.0), at=s.w("rolling along"))
s.add(label("rolling along", 960, 140), at=s.w("rolling along", 0.3))
s.add(guide("point_right"), at=s.w("several feet"))

s = S("p026")
t_dip = s.w("drop into a dip")
t_up = s.w("rise back up")
WS_ = [(440, 820), (560, 200), (1360, 200), (1480, 820)]
s.add(path(WS_ + [WS_[0]], "ink", 10, dur=0.6), at=0)
s.add(label("the view through your windscreen", 960, 140), at=0.2, until=s.w("the car ahead"))
s.add(path([(800, 820), (940, 440)], "ink", 6), path([(1120, 820), (980, 440)], "ink", 6), at=0.4)
s.add(path(arc((470, 790), (1450, 790), -40), "ink", 8), at=0.5)  # steering wheel top
CA = (960, 440)
def rear(cx, by, s_=1.0, until=None, at=0):
    return [box(cx - 60 * s_, by - 52 * s_, cx + 60 * s_, by, width=6), box(cx - 40 * s_, by - 86 * s_, cx + 40 * s_, by - 52 * s_, width=5),
            circ(cx - 40 * s_, by + 4, 8, width=8, allow_overlap=True), circ(cx + 40 * s_, by + 4, 8, width=8, allow_overlap=True)]
s.add(rear(*CA), at=s.w("the car ahead"), until=t_dip)
# the road ahead dips: a crest hides the car
s.add(path(arc((850, 480), (1070, 480), 22), "ink", 9), at=t_dip, until=t_up)
s.add(path([(930, 452), (930, 428), (990, 428), (990, 452)], "ink", 5), at=t_dip, until=s.w("and vanish"))
s.add(label("gone!", 1200, 400), at=s.w("vanish from view"), until=t_up)
s.add(rear(960, 400), at=t_up)
s.add(guide("stand", "surprised"), at=s.w("a few seconds"))
s.add(label("as if breathing", 1650, 500), at=s.w("bridge were breathing"))

s = S("p027")
t_ride = s.w("instead they came")
s.add(guide("think"), at=0, until=t_ride)
s.add(box(1500, 520, 1640, 760, width=8), path([(1480, 520), (1660, 520), (1570, 460), (1480, 520)], "ink", 7), at=0.2,
      until=s.w("locals and tourists"))
s.add(box(1460, 300, 1680, 400, "Gertie", size=48), at=0.4, until=s.w("locals and tourists"))
for i in range(4):
    s.add(car(1340 - i * 230, 760, 180, driver=True), at=t_ride + 0.3 * i, until=s.w("locals and tourists"))
s.add(label("a queue to ride", 960, 400), at=t_ride + 0.4, until=s.w("locals and tourists"))
s.add(guide("cheer"), at=s.w("locals and tourists"))
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.side_decks(), GB.water(x0=420), at=s.w("locals and tourists"))
s.add(GB.ribbon(48, waves=1.5, period=3.2, cars=[0.1, 0.4, 0.75], car=80, car_speed=0.04, width=10), at=s.w("locals and tourists"))
s.add(label("whee!", 760, 420), at=s.w("feel the road"))
s.add(path([(1600, 560), (1600, 300)], "ink", 7), path([(1600, 300), (1700, 325), (1600, 350)], "ink", 6),
      at=s.w("fairground ride"))
s.add(label("a fairground ride", 1600, 200), at=s.w("fairground ride", 0.3))

s = S("p028")
t_fade = s.w("but then the waves")
t_sc = s.w("in comes a bit")
rb = Bridge(400, 1520, 330, 140, 160, water_y=430)
s.add(rb.towers(), rb.main_cable(), rb.side_cables(), rb.side_decks(), at=0)
s.add(rb.ribbon(36, waves=1.5, period=3.0, width=10), at=0, until=s.w("little orange waves"))
s.add(rb.ribbon(36, waves=1.5, period=3.0, width=10, energy=True, breathe=6.0), at=s.w("little orange waves"))
s.add(label("energy in", 960, 90 - 30 + 30, color="accent"), at=s.w("energy going in"), until=t_fade)
for i, x in enumerate((700, 960, 1220)):
    s.add(path([(x + 10 * math.sin(k), 300 - k * 22) for k in range(7)], "muted", 4, dur=0.6), at=s.w("energy leaks", 0.3 * i))
s.add(label("leaks away", 960, 90), at=s.w("energy leaks"))
sc, lp, rp = scale(960, 600, 300, 0, 860, 170, 100)
s.add(sc, at=t_sc - 0.3)
s.add(label("energy in", lp[0], 540, color="accent"), dot(lp[0], lp[1] - 10, 18), at=s.w("in comes a bit"))
s.add(label("energy out", rp[0], 540), dot(rp[0], rp[1] - 10, 18, "muted"), at=s.w("out goes a bit"))
s.add(guide("point_right"), at=s.w("it's scary"))

s = S("p029")
s.add(GB.full(water_=False), GB.water(x0=420), at=0, dur=0.6)
s.add(man(200, 900, 300, "stand"), at=0)
tdx = GB.tx0 - 110
s.add(path([(tdx - 30, GB.y), (tdx - 10, 820)], "ink", 6), path([(tdx + 30, GB.y), (tdx + 30, 820)], "ink", 6), at=s.w("cables were tied"))
s.add(box(tdx - 50, 820, tdx + 70, 870, width=8), at=s.w("concrete blocks"))
s.add(label("tie-downs", tdx + 200, 820), at=s.w("concrete blocks", 0.3))
px = GB.tx1 + 60
s.add(box(px - 18, GB.y + 30, px + 18, GB.y + 110, width=6), path([(px, GB.y + 4), (px, GB.y + 30)], "ink", 8),
      path([(px - 26, GB.y + 110), (px + 26, GB.y + 110)], "ink", 8), at=s.w("hydraulic buffers"))
s.add(label("buffers", px + 200, GB.y + 80, to=(px + 24, GB.y + 70)), at=s.w("hydraulic buffers", 0.3))
for dx in (-1, 1):
    s.add(path([(960 + dx * 30, GB.cable_y(960 + dx * 30) + 2), (960 + dx * 120, GB.y - 4)], "ink", 6),
          at=s.w("diagonal stays"))
s.add(label("stays", 960, 400, to=(960 + 75, 535)), at=s.w("diagonal stays", 0.3))
s.add(man(200, 900, 300, "point_right"), at=s.w("they tried to calm"))

s = S("p030")
t_f = s.w("so the state")
tdx = GB.tx0 - 110
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.side_decks(), GB.water(x0=420), at=0, until=t_f)
s.add(GB.ribbon(44, waves=1.5, period=3.2, width=10), at=0, until=t_f)
s.add(path([(tdx, GB.y), (tdx - 20, 690)], "ink", 6), path([(tdx - 35, 735), (tdx - 50, 820)], "ink", 6),
      box(tdx - 90, 820, tdx + 30, 870, width=8), at=0.2, until=t_f)
s.add(label("snap!", tdx + 150, 640), at=s.w("cables snapped"), until=t_f)
s.add(man(200, 900, 300, "think", "none"), at=0.4, until=t_f)
s.add(text("?", 330, 520, 90), at=s.w("galloping went on"), until=t_f)
s.add(man(260, 900, 320, "stand", **FARQ), at=t_f + 0.3)
s.add(label("Prof. Farquharson,\nUniversity of Washington", 900, 260), at=s.w("frederick farquharson"))
s.add(paper(560, 640, 150, 190, 4), at=s.w("work out what"))
s.add(label("notebook", 560, 800), at=s.w("work out what", 0.3))
s.add(bridge_icon(1200, 660, 420, 180), at=s.w("work out what", 0.6))
s.add(label("a small model", 1200, 800), at=s.w("going on"))

s = S("p031")
t_tun = s.w("wind tunnel")
s.add(man(200, 900, 300, "point_right", **FARQ), at=0)
s.add(bridge_icon(700, 520, 360, 160), at=s.w("scale model"), until=t_tun)
s.add(label("scale model", 700, 330), at=s.w("scale model", 0.3), until=t_tun)
s.add(tunnel(500, 1760, 300, 720), at=t_tun)
s.add(label("wind tunnel", 1130, 220), at=t_tun + 0.3)
mb = Bridge(1080, 1460, 560, 420, 90, water_y=620)
s.add(mb.towers(w=7), mb.main_cable(w=5), mb.side_cables(w=5), at=s.w("past a model", -0.4))
s.add(ribbon(mb.tx0, mb.tx1, mb.y, 0, width=7, still=True), mb.side_decks(w=7), at=s.w("past a model", -0.4), until=s.w("the model galloped"))
s.add(wind_lines(720, 1720, [380, 460, 660], "muted", 5), at=s.w("fans blow air"))
s.add(ribbon(mb.tx0, mb.tx1, mb.y, 24, width=7, period=2.6), at=s.w("the model galloped"))
s.add(label("it gallops too", 1130, 800), at=s.w("just like gertie"))

s = S("p032")
t_fin = s.w("or adding curved")
t_see = s.w("do you see")
GX0, GX1, GT, GHt = 620, 1300, 260, 140
s.add(man(200, 900, 300, "point_right", **FARQ), at=0)
s.add(girder_block(GX0, GT, GX1 - GX0, GHt), at=0)
s.add(label("the solid girder", (GX0 + GX1) / 2, 190), at=0.2)
s.add(path([(GX0 - 10, GT + 10), (GX0 - 40, GT + 40), (GX0 - 48, GT + 70), (GX0 - 40, GT + 100), (GX0 - 10, GT + 130)], "ink", 16),
      at=0.4, until=s.w("stop the wind"))
for i in range(5):
    x = GX0 + 90 + i * 125
    s.add(circ(x, GT + 70, 30, width=8), fillrect(x - 24, GT + 46, x + 24, GT + 94, "bg"), at=s.w("cutting holes", 0.25 * i))
s.add(label("holes", 1450, 330), at=s.w("cutting holes"), until=t_fin)
s.add(deck(960, 640, 520, 50, still=True), at=t_fin)
for sx in (-1, 1):
    ex = 960 + sx * 260
    s.add(path([(ex, 636), (ex + sx * 45, 642), (ex + sx * 72, 662), (ex + sx * 50, 684), (ex, 692)], "ink", 8),
          at=s.w("curved deflectors"))
s.add(label("curved deflectors", 1520, 640), at=s.w("curved deflectors", 0.3))
for y, bend in ((560, -40), (740, 40)):
    s.add(path([(540, y - bend * 0.0), (640, y), (760, y + bend * 0.6), (960, y + bend), (1160, y + bend * 0.6), (1280, y), (1420, y)], "muted", 5, dur=0.8),
          at=s.w("guide the air"))
s.add(arrow((470, 560), (560, 560), "ink", 6, 22), arrow((470, 740), (560, 740), "ink", 6, 22), at=s.w("guide the air"))
s.add(man(200, 900, 300, "point_right", "surprised", **FARQ), at=t_see)
s.add(text("no more wall", 1500, 470, 48), at=s.w("stop the wind"))

s = S("p033")
t_nov = s.w("the changes were")
s.add(calendar(500, 330, "1940", "July", 320, 260, 64), at=0, until=s.w("testing takes time", 0.6))
s.add(calendar(500, 330, "1940", "November", 320, 260, 56), at=s.w("early november"))
for i, m in enumerate(("August", "September", "October")):
    s.add(calendar(500, 330, "1940", m, 320, 260, 56), at=s.w("testing takes time", 0.9 * i + 0.6),
          until=s.w("testing takes time", 0.9 * i + 1.5))
s.add(paper(1000, 360, 240, 300, 5), at=t_nov)
s.add(stamp(1000, 420, "PROPOSED", size=40), at=s.w("still being worked"))
sb = Bridge(1280, 1760, 720, 600, 90, water_y=800)
s.add(sb.towers(w=7), sb.main_cable(w=5), sb.side_cables(w=5), at=s.w("open for just"))
s.add(ribbon(sb.tx0, sb.tx1, sb.y, 22, width=7, period=3.0), at=s.w("open for just"))
s.add(clockface(1520, 330, 90)[:-2], at=s.w("four months"))
t0 = s.w("four months")
n = int((s.end - 0.3 - t0) / 0.5)
for i in range(n):
    a_ = math.radians(i * 30)
    s.add(path([(1520, 330), (1520 + math.sin(a_) * 72, 330 - math.cos(a_) * 72)], "ink", 6, dur=0.05),
          at=round(t0 + 0.5 * i, 2), until=round(t0 + 0.5 * (i + 1), 2) if i < n - 1 else None)
s.add(label("out of time", 1520, 470), at=s.w("run out of time"))
