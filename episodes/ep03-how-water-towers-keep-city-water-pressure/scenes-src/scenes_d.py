from lib import *  # noqa
from scenes_c import chapter_open, hydrant  # noqa

GY = 760


def wrapped_pipe(cx, cy):
    els = [path([(cx - 90, cy - 18), (cx + 90, cy - 18)], "ink", 6), path([(cx - 90, cy + 18), (cx + 90, cy + 18)], "ink", 6)]
    for x in range(-70, 80, 28):
        els.append(path([(cx + x, cy + 24), (cx + x + 18, cy - 24)], "muted", 6))
    return els


def mixer(cx, cy):
    els = [path([(cx, cy - 60), (cx, cy)], "ink", 6), circ(cx, cy, 8, width=8)]
    for a in (0, 180):
        els.append(path(arcpts(cx + 30 * math.cos(math.radians(a)), cy, 30, a - 90, a + 90, 8), "ink", 6))
    return els


def heater(cx, cy):
    return [box(cx - 60, cy - 40, cx + 60, cy + 40, width=6),
            path([(cx - 40, cy), (cx - 25, cy - 20), (cx - 10, cy + 20), (cx + 5, cy - 20), (cx + 20, cy + 20), (cx + 40, cy)], "ink", 5)]


def icons(s, x, ys, at_list, labels=True, until=None):
    s.add(wrapped_pipe(x, ys[0]), at=at_list[0], until=until)
    s.add(mixer(x, ys[1]), at=at_list[1], until=until)
    s.add(heater(x, ys[2]), at=at_list[2], until=until)


def checklist(cx, cy):
    els = [box(cx - 50, cy - 65, cx + 50, cy + 65, width=6, allow_overlap=True)]
    for i in range(3):
        y = cy - 35 + 35 * i
        els += [path([(cx - 35, y), (cx - 25, y + 10), (cx - 10, y - 10)], "ink", 4), path([(cx, y), (cx + 35, y)], "ink", 4)]
    return els


def crane(x, gy, top=180, jib=260):
    return [path([(x, gy), (x, top)], "ink", 8), path([(x - 60, top), (x + jib, top)], "ink", 7),
            path([(x, top - 50), (x + jib * 0.7, top)], "ink", 4), path([(x, top - 50), (x - 60, top)], "ink", 4),
            path([(x + jib - 20, top), (x + jib - 20, top + 160)], "ink", 3)]


# ======================= Q4
s = S("p040")
chapter_open(s, 4, "Why don't they freeze?")
tw, cy = ball_tower(650, GY, 130, 290)
s.add(ground(60, 1860, GY), tw, at=1.3)
s.add(snow([(260, 200), (420, 420), (900, 180), (1000, 520), (300, 620), (820, 650), (1150, 300)]), at=s.w("freezing wind"))
s.add(snow([(500, 120), (1100, 680), (180, 400), (960, 380)]), at=s.w("a northern winter"))
for k, (x, y) in enumerate(((330, 300), (950, 260), (1050, 420))):
    s.add(path([(x, y), (x + 60, y + 10)], "muted", 4), path([(x + 10, y + 30), (x + 70, y + 40)], "muted", 4), at=s.w("freezing wind", 0.3 * k))
s.add(thermometer(1250, 260, 260, 0.08), at=s.w("twenty degrees"))
s.add(units("-20°F", "(-29°C)", 1420, 400), at=s.w("twenty degrees"))
s.add(bucket(1620, GY), at=s.w("a bucket"))
s.add(water(1572, 1668, 670, 750, 0), at=s.w("a bucket", 0.3), until=s.w("freeze solid"))
s.add(path([(1572, 670), (1668, 670)], "ink", 7), ice_lines(1575, 1665, 672, 750), at=s.w("freeze solid"))
s.add(path([(1600, 640), (1620, 615), (1612, 600), (1630, 575)], "ink", 4), at=s.w("freeze solid", 0.4))

s = S("p041")
s.add(corner_card(4))
G = 330
s.add(path([(60, G), (1860, G)], "ink", 7), at=0)
s.add(hatch(60, 1860, 640, 760, 40), at=0.3)
s.add(path([(60, 640), (1860, 640)], "muted", 4), path([(60, 760), (1860, 760)], "muted", 4), at=0.3)
s.add(label("groundwater", 1150, 700, size=40), at=s.w("deep underground"))
s.add(path([(580, G - 40), (580, 700)], "ink", 6), path([(620, G - 40), (620, 700)], "ink", 6), at=s.w("comes from"))
s.add(travel([(600, 700), (600, G - 70)], 26, dur=2.0, trail=False, arms="hold"), at=s.w("starts its trip"))
s.add(thermometer(700, 120, 150, 0.55), at=s.w("mild all year"))
s.add(units("about 50°F", "(10°C)", 890, 150), at=s.w("fifty degrees"))
s.add(path([(1300, G), (1300, 400), (1700, 400), (1700, G)], "ink", 6), at=s.w("cold for a swim", -0.5))
s.add(path([(1310, G + 12), (1690, G + 12)], "muted", 4), at=s.w("cold for a swim", -0.3))
s.add(man(1220, G, 230, "shrug", "surprised"), at=s.w("cold for a swim"))
s.add(box(1194, G - 112, 1246, G - 80, width=6, allow_overlap=True), at=s.w("cold for a swim"))
s.add(path([(1120, 140), (1105, 160), (1120, 180)], "ink", 4), path([(1320, 140), (1335, 160), (1320, 180)], "ink", 4),
      at=s.w("a long way"))
s.add(label("no ice", 1500, 470, size=40), at=s.w("from freezing"))

s = S("p042")
s.add(corner_card(4))
t_pool = s.w("a swimming pool")
s.add(ground(60, 1860, GY), at=0)
s.add(glass(330, GY), at=s.w("a glass of water"))
s.add(water(298, 362, 680, 750, 0), at=s.w("a glass of water"), until=s.w("a few hours"))
s.add(path([(300, 680), (360, 680)], "ink", 7), ice_lines(300, 360, 682, 752), at=s.w("a few hours"))
s.add(label("ice", 330, 590, size=36), at=s.w("a few hours"))
s.add(spinning_clock(330, 400, 60, s.w("in the freezer"), s.w("a few hours"), 8))
s.add(path([(560, 560), (560, GY), (1160, GY), (1160, 560)], "ink", 8), at=t_pool)
s.add(water(566, 1154, 600, GY - 10, 2), at=t_pool + 0.3)
s.add(spinning_clock(860, 400, 60, t_pool + 0.4, s.w("a big mass"), 16))
s.add(path([(566, 598), (620, 598)], "muted", 9), path([(1100, 598), (1154, 598)], "muted", 9), at=s.w("far far longer"))
s.add(label("thin edge of ice", 860, 520, size=36), at=s.w("far far longer", 0.5))
U = Tower(1550, GY, 300, 220, 280, 36)
s.add(U.frame(), U.water(0.85, 1), at=s.w("a full tower"))
s.add(text("big = slow to cool", 1100, 200, 56), at=s.w("more like the pool"))

s = S("p043")
s.add(corner_card(4))
T = Tower(760, 820, 440, 280, 300, 60)
s.add(T.frame(), T.water(0.85, 1), at=0)
loop = [(745, 820), (745, T.yb + 10), (700, T.yb - 60), (640, T.yb - 140), (760, T.yb - 200), (880, T.yb - 140),
        (820, T.yb - 60), (775, T.yb + 10), (775, 820)]
for k in range(12):
    t0 = round(0.4 + 1.2 * k, 2)
    if t0 + 3 > s.end:
        break
    s.add(travel(loop, 13, dur=3.0, trail=False, color="muted", mood="none", legs=False), at=t0, until=round(t0 + 3.0, 2))
t_d = s.w("so drip doesn't")
s.add(travel(loop, 22, dur=4.0, trail=True), at=t_d, until=t_d + 4.2)
s.add(arrow((640, 900 - 80), (640, T.yb + 20), width=6, head=24), at=s.w("pumps refill"))
s.add(box(1350, 230, 1650, 450, width=7), path([(1350, 290), (1650, 290)], "ink", 6), at=s.w("for months"))
for i, d in enumerate(("Mon", "Tue", "Wed", "Thu")):
    e = text(d, 1500, 370, 64, at=round(s.w("within days") + 0.6 * i, 2), dur=0.15)
    if i < 3:
        e["until"] = round(s.w("within days") + 0.6 * (i + 1), 2)
    s.add(e)
s.add(text("always moving", 1500, 600, 64, "accent"), at=s.w("keeps arriving"))

s = S("p044")
s.add(corner_card(4))
s.add(box(160, 440, 460, 720, width=7), path([(310, 720), (310, GY)], "ink", 6), ground(60, 1860, GY), at=0)
s.add(circ(310, 580, 60, width=7), at=0.2)
s.add(path([(310, 580), (310, 530)], "ink", 7), at=0.2, until=s.w("deliberately"))
s.add(path([(310, 580), (355, 545)], "ink", 7), at=s.w("deliberately"))
s.add(label("cycle the level", 310, 380), at=s.w("operators often"))
s.add(man(600, GY, 300, "point_left"), at=s.w("in a cold snap"))
T = Tower(1050, GY, 320, 240, 260, 40)
s.add(T.frame(), at=0.3)
t_d = s.w("let the level drop")
s.add(T.water(0.9, 1), at=0.3, until=t_d)
s.add(T.water(0.4, 1), at=t_d, until=s.w("refill more"))
s.add(T.water(0.9, 1), at=s.w("refill more"))
s.add(arrow((1260, T.level(0.9)), (1260, T.level(0.4)), "accent", 7, 26), at=t_d, until=s.w("refill more"))
s.add(arrow((1260, T.level(0.4)), (1260, T.level(0.9)), "accent", 7, 26), at=s.w("refill more"))
s.add(wrapped_pipe(1620, 220), at=s.w("insulated pipes"))
s.add(mixer(1560, 440), at=s.w("mixers"))
s.add(label("mixer", 1720, 420), at=s.w("mixers"))
s.add(heater(1560, 640), at=s.w("heaters"))
s.add(label("some towers", 1765, 640, size=36), at=s.w("sometimes heaters"))

s = S("p045")
s.add(corner_card(4))
t2 = s.w("and towers can freeze")
icons(s, 300, (300, 480, 660), (0, 0.2, 0.4), until=t2)
s.add(label("for winter,\nnot pressure", 760, 480), at=s.w("for the winter"), until=t2)
s.add(xmark(1300, 480, 120, width=10), text("pressure", 1300, 480, 56, "muted"), at=s.w("nothing to do"), until=t2)
T = Tower(800, GY, 420, 280, 220, 44)
s.add(ground(60, 1860, GY), at=t2)
s.add(T.frame(), at=t2, until=s.w("sucked inward", -0.6))
s.add(T.water(0.5, 1), at=t2)
s.add(path([(T.x0 + 10, T.yt + 30), (T.x1 - 10, T.yt + 30)], "muted", 6), path([(T.x0 + 20, T.yt + 50), (T.x0 + 120, T.yt + 50)], "muted", 5),
      at=s.w("ice can build"))
s.add(path(arcpts(T.cx, T.roof - 24, 40, 180, 360, 10), "muted", 12), snowflake(T.cx, T.roof - 80, 20), at=s.w("block the vent"))
s.add(label("blocked vent", 1150, T.roof - 40, to=(T.cx + 50, T.roof - 30), size=36), at=s.w("block the vent"))
dent = [(T.x0, T.yt), (T.x0, T.yb), (T.x1, T.yb), (T.x1, T.yt - 0)]
mid = (T.yt + T.yb) / 2
s.add(path([(T.x0, T.yt), (T.x0 + 40, mid), (T.x0, T.yb), (T.x1, T.yb), (T.x1 - 40, mid), (T.x1, T.yt)], "ink", 8),
      path([(T.x0 - 14, T.yt), (T.cx, T.roof), (T.x1 + 14, T.yt)], "ink", 8),
      [path([(T.cx + sx * T.w * 0.42, T.yb), (T.cx + sx * (T.w * 0.5 + 30), GY)], "ink", 7) for sx in (-1, 1)],
      T.riser_lines(GY), at=s.w("sucked inward", -0.6))
s.add(man(1500, GY, 300, "point_left", "surprised"), at=s.w("that's why"))
s.add(checklist(1640, 470), at=s.w("winter care"))

# ======================= Q5
s = S("p046")
chapter_open(s, 5, "NYC's wooden barrels")
t3 = s.w("and in new york")
T = Tower(400, GY, 260, 180, 240, 30)
lv = T.level(0.85)
s.add(ground(60, 1860, GY), at=1.3)
s.add(T.frame(), T.water(0.85, 1), at=s.w("remember the catch"), until=t3)
s.add(dashed([(T.x1 + 10, lv), (1700, lv)], "ink", 5), at=s.w("own surface", -1), until=t3, dur=0.8)
s.add(house(900, GY, 140, 100), at=s.w("remember the catch", 0.3), until=t3)
sky, roofs = skyline(260, GY, [(140, 260), (120, 560), (160, 420), (130, 640), (150, 350), (120, 600), (160, 480), (130, 300), (140, 540), (120, 380)])
s.add(sky, at=t3, dur=0.8)
s.add(dashed([(100, 470), (1820, 470)], "ink", 5), at=t3 + 0.6)
s.add(label("taller than the pressure", 960, 80), at=s.w("taller than the pressure"))

s = S("p047")
s.add(corner_card(5))
BX0, BX1, F = 700, 1200, 68
s.add(ground(60, 1860, GY), path([(BX0, GY), (BX0, GY - 10 * F), (BX1, GY - 10 * F), (BX1, GY)], "ink", 8), at=0)
s.add([path([(BX0, GY - k * F), (BX1, GY - k * F)], "ink", 3) for k in range(1, 10)], at=0.3)
y6 = GY - 6 * F + 34
s.add(dashed([(BX0 - 60, y6), (BX1 + 60, y6)], "ink", 6), at=s.w("around the sixth floor"))
s.add(label("street pressure,\nroughly here", 1500, y6, to=(BX1 + 64, y6), size=40), at=s.w("around the sixth floor"))
for k in range(5):
    yy = GY - k * F - 30
    s.add(tap(BX1 - 30, yy, s=0.5), at=s.w("lower floors", 0.1 * k))
    s.add(flowlines(BX1 - 30, yy + 6, 16), at=s.w("enough pressure", 0.1 * k))
y8 = GY - 7 * F
s.add(tap(BX1 - 30, y8 - 30, s=0.5), at=s.w("above that"))
s.add(man(1040, y8, 62, "point_right", face=False), at=s.w("above that"))
s.add(path([(1150, y8 - 22), (1156, y8 - 4), (1172, y8 - 4), (1178, y8 - 22)], "ink", 4), at=s.w("above that", 0.3))
s.add(travel([(1170, y8 - 30), (1164, y8 - 12)], 5, dur=0.6, trail=False, color="muted", mood="none", legs=False), at=s.w("sad little trickle"))
s.add(label("dry tap", 520, y8 - 30, to=(BX1 - 50, y8 - 30), size=36), at=s.w("or nothing at all"))

s = S("p048")
s.add(corner_card(5))
BX0, BX1, TOP = 600, 1100, 260
s.add(path([(60, 700), (BX0, 700)], "ink", 6), path([(BX1, 700), (1860, 700)], "ink", 6), at=0)
s.add(path([(BX0, 800), (BX0, TOP), (BX1, TOP), (BX1, 800), (BX0, 800)], "ink", 8), at=0)
s.add([path([(BX0, y), (BX1, y)], "ink", 3) for y in range(TOP + 74, 700, 74)], path([(BX0, 700), (BX1, 700)], "ink", 6), at=0.2)
s.add(label("basement", 400, 820, size=36), at=0.4)
s.add(path([(100, 760), (BX0, 760)], "ink", 6), at=s.w("follow drip", -0.6), dur=0.6)
s.add(travel([(100, 750), (700, 750)], 20, dur=2.0, trail=False), at=s.w("follow drip"), until=s.w("a pump in the"))
s.add(pump(720, 790, 0.6), at=s.w("a pump in the"))
s.add(man(820, 790, 90, "point_left"), at=s.w("a pump in the"))
s.add(path([(760, 760), (1050, 760), (1050, TOP - 100)], "ink", 6), at=s.w("lifts drip"))
s.add(barrel(950, TOP, 220, 150, 30, width=7), at=s.w("a wooden tank"))
s.add(label("wooden tank", 1400, 140), at=s.w("a wooden tank"))
s.add(travel([(760, 750), (1050, 750), (1050, TOP - 110), (1000, TOP - 110)], 20, dur=3.0), at=s.w("lifts drip"))
s.add(burst(990, TOP - 120, 24, 50, 8, "accent", 5), at=s.w("on the roof"), until=s.w("and from there"))
s.add(path([(860, TOP - 30), (860, TOP + 20), (760, TOP + 20), (760, TOP + 40)], "ink", 6), at=s.w("and from there"))
s.add(path([(730, TOP + 40), (790, TOP + 40), (805, TOP + 56), (715, TOP + 56), (730, TOP + 40)], "ink", 5), at=s.w("and from there"))
s.add([path([(760 + dx * 0.4, TOP + 60), (760 + dx, TOP + 74)], "accent", 4) for dx in (-25, 0, 25)], at=s.w("feeding every floor"))
s.add(arrow((1250, 300), (1250, 680), "accent", 7, 26), at=s.w("gravity takes over"))
s.add(text("gravity", 1400, 470, 56, "accent"), at=s.w("gravity takes over"))

s = S("p049")
s.add(corner_card(5))
t2 = s.w("and new york has")
tw, cy = ball_tower(420, GY, 110, 280)
s.add(ground(60, 1860, GY), at=0, until=t2)
s.add(tw, at=0.2, until=t2)
s.add(path([(1000, GY), (1000, 380), (1300, 380), (1300, GY)], "ink", 7), barrel(1150, 380, 130, 100, 24, width=6), at=0.4, until=t2)
s.add(arrow((640, 450), (640, cy - 100), width=6, head=22), arrow((640, 450), (640, GY - 10), width=6, head=22), at=s.w("the same idea"), until=t2)
s.add(arrow((1380, 560), (1380, 200), width=6, head=22), arrow((1380, 560), (1380, GY - 10), width=6, head=22), at=s.w("the same idea"), until=t2)
s.add(label("same idea", 880, 120), at=s.w("the same gravity"), until=t2)
specs = [(90, 300), (80, 420), (110, 260), (90, 480), (100, 350), (80, 520), (110, 300), (90, 440), (100, 380), (80, 500),
         (110, 280), (90, 460), (100, 340), (80, 400), (110, 360), (90, 300), (90, 420)]
sky, roofs = skyline(80, 680, specs)
s.add(sky, path([(60, 680), (1860, 680)], "ink", 5), at=t2, dur=0.6)
for i, (rx, ry, rw) in enumerate(roofs):
    s.add(barrel(rx - 10 + 20 * (i % 2), ry, 30, 30, 10, width=4), at=round(t2 + 0.6 + 0.08 * i, 2))
s.add(label("thousands", 960, 70), at=s.w("thousands of them"))
s.add(path([(60, 852), (1860, 852)], "ink", 4), at=s.w("so many that", -0.3))
s.add(man(1000, 850, 160, "walk", **{"from": [300, 850], "dur": 4.0}), at=s.w("so many that"))

s = S("p050")
s.add(corner_card(5))
CX, BASE, BW, BH = 520, 760, 380, 460
x0, x1, yt = CX - BW / 2, CX + BW / 2, BASE - BH
s.add(path([(x0 - 30, BASE), (x1 + 30, BASE)], "ink", 6), at=0)
for i in range(9):
    x = x0 + BW * i / 8
    s.add(path([(x, BASE), (x, yt)], "ink", 6), at=round(s.w("why wood", 0) + 0.25 * i, 2), dur=0.3)
for k, f in enumerate((0.2, 0.5, 0.8)):
    s.add(path([(x0 - 8, yt + BH * f), (x1 + 8, yt + BH * f)], "ink", 10), at=s.w("steel hoops", 0.3 * k))
s.add(path([(x0 - 10, yt), (CX, yt - 120), (x1 + 10, yt)], "ink", 7), at=s.w("cedar or redwood"))
s.add(label("cedar or redwood", 520, 150), at=s.w("cedar or redwood"))
s.add(label("steel hoops", 900, yt + BH * 0.5, to=(x1 + 12, yt + BH * 0.5)), at=s.w("steel hoops"))
s.add(label("no glue", 900, 680, size=40), at=s.w("no glue"))
MX, MY, MR = 1400, 430, 260
s.add(circ(MX, MY, MR, width=7), path([(x1 - 40, 500), (MX - MR, MY + 40)], "muted", 4), at=s.w("when the tank fills"))
t_sw = s.w("swells and the gaps")
s.add(box(MX - 170, MY - 200, MX - 20, MY + 200, width=7, allow_overlap=True), box(MX + 20, MY - 200, MX + 170, MY + 200, width=7, allow_overlap=True),
      at=s.w("when the tank fills", 0.3), until=t_sw)
for k in range(4):
    s.add(drop(MX, MY - 120 + 80 * k, 10, "none", "none", color="muted", legs=False),
          at=s.w("when the tank fills", 0.8 + 0.3 * k), until=t_sw + 0.6)
s.add(box(MX - 175, MY - 200, MX - 2, MY + 200, width=7, allow_overlap=True), box(MX + 2, MY - 200, MX + 175, MY + 200, width=7, allow_overlap=True), at=t_sw + 0.6)
s.add(arrow((MX - 240, MY), (MX - 185, MY), width=6, head=20), arrow((MX + 240, MY), (MX + 185, MY), width=6, head=20), at=t_sw + 0.6)
s.add(text("swells shut", MX, 780, 60, "accent"), at=s.w("seal themselves"))

s = S("p051")
s.add(corner_card(5))
t2 = s.w("and wooden tanks")
s.add(path([(100, GY), (1000, GY)], "ink", 7), path([(100, GY), (100, 840)], "ink", 7), path([(1000, GY), (1000, 840)], "ink", 7), at=0)
s.add(barrel(450, GY, 300, 300, 50, width=8), at=0)
s.add(snow([(200, 200), (700, 150), (820, 400), (150, 520), (900, 600), (360, 120), (1100, 260)]), at=s.w("winter rooftop"))
s.add(thermometer(450, 430, 180, 0.55), at=s.w("good insulator"))
s.add(label("above freezing", 450, 250, size=36), at=s.w("keep the water from"))
s.add(path([(1100, GY), (1800, GY)], "ink", 7), at=t2)
s.add(crane(1300, GY, 200, 360), at=t2 + 0.3)
s.add(box(1580, 360, 1720, 380, width=5), box(1580, 384, 1720, 404, width=5), at=s.w("replace"))
s.add(man(1500, GY, 160, "cheer"), man(1700, GY, 160, "point_left"), at=s.w("put together by hand"))
s.add(label("family companies", 1450, 95), at=s.w("family companies"))
s.add(box(1764, 190, 1852, 280, "4", size=48, width=7, color="accent"), at=s.w("question four"), until=s.w("question four", 2.0))
s.add(box(1764, 190, 1852, 280, "4", size=48, width=6), at=s.w("question four", 2.0))

s = S("p052")
s.add(corner_card(5))
TX0, TX1, TY0, TY1 = 560, 1000, 180, 640
s.add(path([(TX0, TY0), (TX0, TY1), (TX1, TY1), (TX1, TY0)], "ink", 8), path([(TX0 - 20, TY0), (780, 90), (TX1 + 20, TY0)], "ink", 7), at=0)
s.add(water(TX0 + 6, TX1 - 6, 240, TY1 - 10, 2), at=0.2)
s.add(path([(400, 720), (1200, 720)], "ink", 6), at=0.3)
s.add(path([(620, TY1), (620, 720)], "ink", 6), path([(940, TY1), (940, 720)], "ink", 6), at=0.3)
s.add(hatch(TX0 + 6, TX1 - 6, TY1 - 150, TY1 - 6, 26), at=s.w("the bottom part"))
s.add(label("fire reserve", 1300, TY1 - 75, to=(TX1 + 6, TY1 - 75)), at=s.w("the bottom part"))
s.add(path([(TX0, 420), (330, 420), (330, 800)], "ink", 7), at=s.w("everyday water"))
s.add(label("everyday water", 330, 360), at=s.w("everyday water"))
s.add(path([(780, TY1), (780, 800)], "ink", 6), path([(740, 800), (820, 800)], "ink", 6), at=s.w("fire sprinklers"))
s.add(dashed(arcpts(780, 800, 60, 200, 340, 10), "ink", 4, on=10, off=8), at=s.w("fire sprinklers", 0.4))
s.add(box(1764, 190, 1852, 280, "3", size=48, width=7, color="accent"), at=s.w("question three"), until=s.w("question three", 2.0))
s.add(box(1764, 190, 1852, 280, "3", size=48, width=6), at=s.w("question three", 2.0))
s.add(drop(780, 210, 22, "thumb"), at=s.w("one small barrel"))

# ======================= PAYOFF
s = S("p053")
T = Tower(450, 680, 360, 240, 240, 44)
t_day = s.w("all day")
t_fall = s.w("the moment you")
s.add(ground(60, 1860, 680), T.frame(riser=False), T.riser_lines(770), at=0)
s.add(moon(150, 120, 45), at=0, until=t_day)
s.add(sun(150, 120, 40), at=t_day)
s.add(pump(150, 680, 0.7), path([(190, 760), (450, 760)], "ink", 6), at=0)
s.add(travel([(150, 750), (450, 750), (450, T.level(0.9) - 30)], 22, dur=2.2), at=s.w("a pump lifted"), until=t_day)
top = crowd_y = T.yb - 22
for k in range(5):
    y = T.yb - 22 - 40 * k
    s.add([crowd(T.x0 + 30 + 40 * i, y, 14) for i in range(8)], at=round(t_day + 0.1 * k, 2))
s.add(drop(450, T.yb - 22 - 40 * 4 - 46, 24, "relax"), at=t_day, until=t_fall)
s.add(path([(450, 780), (1300, 780), (1300, 380), (1400, 380), (1400, 420)], "ink", 6), at=0.3)
s.add(house(1450, 680, 520, 420, window=False), at=0.3)
s.add(path([(1370, 420), (1430, 420), (1450, 450), (1350, 450), (1370, 420)], "ink", 6), at=0.4)
s.add(travel([(450, T.yb - 230), (450, 780), (1300, 780), (1300, 380), (1400, 380), (1400, 470)], 20, dur=2.4), at=t_fall)
s.add([path([(1400 + dx * 0.4, 460), (1400 + dx, 540)], "accent", 5) for dx in (-40, -14, 14, 40)], at=t_fall + 2.3)
s.add(man(1420, 680, 200, "cheer"), at=s.w("it fell to you"))

s = S("p054")
tw, cy = ball_tower(1500, GY, 130, 300)
s.add(ground(60, 1860, GY), tw, at=0)
for i, x in enumerate((720, 920, 1120)):
    s.add(house(x, GY, 140, 100), tap(x + 100, GY - 40, s=0.7), at=0.2 + 0.15 * i)
s.add(man(250, GY, 320, "stand"), at=0)
s.add(arrow((1220, 220), (1220, 680), "accent", 14, 50), at=s.w("gravity does"))
s.add(text("gravity", 1200, 160, 72, "accent"), at=s.w("gravity does"))
for i, x in enumerate((720, 920, 1120)):
    s.add(flowlines(x + 100, GY - 32, 26), at=s.w("every time you", 0.2 * i))
s.add(moon(1700, 690, 26), pump(1790, 740, 0.4), at=s.w("the pumps lift"))
s.add(sun(820, 180, 45), at=s.w("all day"))
s.add(circ(1500, cy, 150, width=6, color="accent"), at=s.w("spends that height"))
s.add(man(250, GY, 320, "point_right"), at=s.w("it doesn't push"), until=s.w("every time you"))

s = S("p055")
s.add(shower(260, 300, 1.4), at=0)
t_off = s.w("follow the next", -1.0)
s.add(travel([(330, 300), (360, 420), (420, 600)], 32, dur=0.8, trail=False, arms="wave", anim=True), at=0.2, until=t_off)
s.add(thumbs_up(800, 400, 1.3), at=s.w("hit like"))
s.add(speech_bubble(1200, 380, 260, 170), text("?", 1200, 380, 90), at=s.w("tell me"))
s.add(box(1460, 340, 1780, 440, "SUBSCRIBE", size=44, width=8), at=s.w("and subscribe"))
s.add(travel([(420, 600), (900, 640), (1400, 640), (1846, 640)], 18, dur=2.5, trail=False, arms="down"), at=t_off, until=t_off + 2.5)
