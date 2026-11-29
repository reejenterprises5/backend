from lib import *  # noqa

GY = 760


def chapter_open(s, num, q, t1=1.2):
    s.add(big_card(num, 0, t1))
    s.add(text(q, 960, 720, 56), at=0.2, until=t1)
    s.add(corner_card(num, at=t1, slide=True))


def cup(x, y, s=1.0):
    return [path([(x - 9 * s, y - 10 * s), (x - 7 * s, y + 8 * s), (x + 7 * s, y + 8 * s), (x + 9 * s, y - 10 * s)], "ink", 4),
            path(arcpts(x + 10 * s, y - 1 * s, 6 * s, -80, 80, 6), "ink", 3)]


def sprinkler(x, y):
    return [path([(x, y), (x, y - 24)], "ink", 5),
            dashed(arcpts(x - 45, y - 24, 45, 200, 340, 10), "accent", 4, on=10, off=8),
            dashed(arcpts(x + 45, y - 24, 45, 200, 340, 10), "accent", 4, on=10, off=8)]


def rewind(cx, cy, s=1.0):
    return [path([(cx, cy - 50 * s), (cx - 70 * s, cy), (cx, cy + 50 * s), (cx, cy - 50 * s)], "ink", 7),
            path([(cx + 70 * s, cy - 50 * s), (cx, cy), (cx + 70 * s, cy + 50 * s), (cx + 70 * s, cy - 50 * s)], "ink", 7)]


def plant(cx, gy, w=300, h=140):
    return [path([(cx - w / 2, gy), (cx - w / 2, gy - h), (cx + w / 2, gy - h), (cx + w / 2, gy)], "ink", 7, dur=0.4),
            path([(cx + w / 4, gy - h), (cx + w / 4, gy - h - 70), (cx + w / 4 + 40, gy - h - 70), (cx + w / 4 + 40, gy - h)], "ink", 6),
            box(cx - w / 2 + 30, gy - h + 30, cx - w / 2 + 80, gy - h + 70, width=5),
            box(cx - w / 2 + 110, gy - h + 30, cx - w / 2 + 160, gy - h + 70, width=5)]


def scissors(cx, cy):
    return [circ(cx - 40, cy + 60, 22, width=6), circ(cx + 40, cy + 60, 22, width=6),
            path([(cx - 28, cy + 42), (cx + 50, cy - 90)], "ink", 7), path([(cx + 28, cy + 42), (cx - 50, cy - 90)], "ink", 7)]


def price_tag(cx, cy):
    return [path([(cx - 90, cy - 50), (cx + 60, cy - 50), (cx + 110, cy), (cx + 60, cy + 50), (cx - 90, cy + 50), (cx - 90, cy - 50)], "ink", 7),
            circ(cx + 60, cy, 10, width=5), text("$", cx - 20, cy, 64)]


def fire_truck(x0, gy):
    return [box(x0, gy - 120, x0 + 230, gy - 30, width=7, allow_overlap=True),
            box(x0 + 230, gy - 100, x0 + 310, gy - 30, width=7, allow_overlap=True),
            circ(x0 + 50, gy - 22, 22, width=6), circ(x0 + 250, gy - 22, 22, width=6),
            path([(x0 + 20, gy - 140), (x0 + 210, gy - 175)], "ink", 6), path([(x0 + 20, gy - 155), (x0 + 210, gy - 190)], "ink", 6)]


def hydrant(cx, gy):
    return [path([(cx - 24, gy), (cx - 24, gy - 80)] + arcpts(cx, gy - 80, 24, 180, 360, 8)[1:] + [(cx + 24, gy)], "ink", 7),
            path([(cx - 40, gy - 50), (cx + 40, gy - 50)], "ink", 8)]


def piggy(cx, cy):
    body = [(cx + 90 * math.cos(math.radians(a)), cy + 60 * math.sin(math.radians(a))) for a in range(0, 361, 15)]
    return [path(body, "ink", 7), box(cx + 85, cy - 18, cx + 110, cy + 14, width=6),
            path([(cx - 50, cy + 50), (cx - 50, cy + 85)], "ink", 7), path([(cx + 40, cy + 50), (cx + 40, cy + 85)], "ink", 7),
            path([(cx - 20, cy - 60), (cx + 20, cy - 60)], "ink", 6), circ(cx + 55, cy - 20, 4, width=8),
            path([(cx + 30, cy - 52), (cx + 45, cy - 80), (cx + 60, cy - 50)], "ink", 6)]


def mushroom(cx, gy, s=1.0):
    P = lambda l: [(cx + x * s, gy + y * s) for x, y in l]
    cap = P([(-210, -430)] + [(math.cos(math.radians(a)) * 210, -430 - math.sin(math.radians(a)) * 110) for a in range(180, -1, -15)][1:] +
            [(210, -430), (60, -360), (-60, -360), (-210, -430)])
    return [path(cap, "ink", 7, dur=0.6), path(P([(-40, -360), (-45, 0)]), "ink", 7), path(P([(40, -360), (45, 0)]), "ink", 7)]


def fluted(cx, gy, s=1.0):
    P = lambda l: [(cx + x * s, gy + y * s) for x, y in l]
    els = [path(P([(-200, -520), (200, -520), (90, -380), (-90, -380), (-200, -520)]), "ink", 7, dur=0.6),
           path(P([(-75, -380), (-80, 0)]), "ink", 7), path(P([(75, -380), (80, 0)]), "ink", 7)]
    for dx in (-40, 0, 40):
        els.append(path(P([(dx, -370), (dx * 1.05, -10)]), "ink", 4))
    return els


def sphere_on_column(cx, gy, s=1.0):
    P = lambda l: [(cx + x * s, gy + y * s) for x, y in l]
    return [circ(cx, gy - 420 * s, 130 * s, width=7, dur=0.6), path(P([(-35, -295), (-40, 0)]), "ink", 7),
            path(P([(35, -295), (40, 0)]), "ink", 7)]


# ======================= Q2
s = S("p022")
chapter_open(s, 2, "Fuller = stronger shower?")
s.add(ground(60, 1860, GY), at=1.3)
A = Tower(600, GY, 300, 240, 260, 34)
B = Tower(1150, GY, 300, 240, 260, 34)
s.add(A.frame(), A.water(0.45, 1), at=s.w("does a fuller"))
s.add(B.frame(), B.water(0.95, 1), at=s.w("does a fuller", 0.3))
s.add(label("half", 600, 115, size=40), label("full", 1150, 115, size=40), at=s.w("a full tank"))
s.add(man(1580, GY, 320, "point_left"), at=s.w("you'd think"))
s.add(text("pressure = height,\nnot amount", 1460, 230, 48), at=s.w("pressure only cares"))

s = S("p023")
s.add(corner_card(2))
top = 300
s.add(ground(60, 1860, GY), at=0)
s.add(path([(300, top - 20), (300, GY), (800, GY), (800, top - 20)], "ink", 8), at=s.w("one is a huge"))
s.add(water(306, 794, top, GY - 10, 2), at=s.w("one is a huge", 0.3))
s.add(path([(1240, top - 20), (1240, GY)], "ink", 6), path([(1272, top - 20), (1272, GY)], "ink", 6), at=s.w("the other is a pipe"))
s.add(path([(1256, top + 4), (1256, GY - 6)], "muted", 18), at=s.w("filled to the same"))
s.add(label("pencil-thin", 1256, 200, size=40), at=s.w("as thin as a pencil"))
s.add(dashed([(260, top), (1460, top)], "ink", 5), at=s.w("same level"))
s.add(path([(800, 720), (900, 720)], "ink", 6), path([(1272, 720), (1380, 720)], "ink", 6), at=s.w("check the pressure"))
s.add(gauge(960, 720, 60, 0.6)[:-1], gauge(1440, 720, 60, 0.6)[:-1], at=s.w("check the pressure"))
s.add(needle(960, 720, 60, 0.6), needle(1440, 720, 60, 0.6), at=s.w("bottom of each"), dur=0.8)
s.add(label("same reading", 1620, 640, size=40), at=s.w("exactly the same"))
s.add(text("hydrostatic paradox", 960, 110, 64), at=s.w("hydrostatic paradox"))

s = S("p024")
s.add(corner_card(2))
t_open = s.w("open the taps")
t_big = s.w("the giant tank")
s.add(ground(60, 1860, GY), path([(300, top - 20), (300, GY), (800, GY), (800, top - 20)], "ink", 8),
      path([(1240, top - 20), (1240, GY)], "ink", 6), path([(1272, top - 20), (1272, GY)], "ink", 6),
      path([(800, 720), (900, 720)], "ink", 6), path([(1272, 720), (1380, 720)], "ink", 6),
      gauge(960, 720, 60, 0.6)[:-1], gauge(1440, 720, 60, 0.6)[:-1], at=0)
s.add(water(306, 794, top, GY - 10, 2), at=0, until=t_big)
s.add(water(306, 794, top + 12, GY - 10, 2), at=t_big)
s.add(needle(960, 720, 60, 0.6), at=0, until=t_big)
s.add(needle(960, 720, 60, 0.56), at=t_big)
lv = [top + 4, 420, 540, 650, 740]
for i, y in enumerate(lv):
    t0 = t_open + 0.6 * i
    e = path([(1256, y), (1256, GY - 6)], "muted", 18, at=0 if i == 0 else round(t0, 2), dur=0.1)
    n = needle(1440, 720, 60, 0.6 - 0.14 * i, at=0 if i == 0 else round(t0, 2), dur=0.1)
    if i < len(lv) - 1:
        e["until"] = n["until"] = round(t_open + 0.6 * (i + 1), 2)
    s.add(e, n)
s.add(spinning_clock(1030, 330, 70, s.w("you also need"), t_big, 10))
s.add(label("enough water?", 1030, 170, size=40), at=s.w("enough water"))
s.add(label("empty", 1440, 560, size=36), at=t_open + 2.6)
s.add(label("barely moves", 550, 200, size=36), at=s.w("barely notices"))

s = S("p025")
s.add(corner_card(2))
T = Tower(500, GY, 440, 260, 300, 40)
s.add(ground(60, 1860, GY), T.frame(), T.water(0.85, 2), at=0)
s.add(label("height = pressure", 1000, 610, to=(T.x1 + 10, 610)), at=s.w("the legs"))
s.add(label("volume = time", 1000, 320, to=(T.x1 + 10, 320)), at=s.w("the bowl"))
s.add(sun(1600, 190, 50), at=s.w("time to get"))
for i, x in enumerate((1320, 1540, 1760)):
    s.add(house(x, GY, 180, 130), at=s.w("a whole town", 0.2 * i))
    s.add(cup(x - 60, GY - 98, 0.9), path([(x - 64, GY - 118), (x - 58, GY - 130)], "muted", 3), at=s.w("breakfast", 0.2 * i))

s = S("p026")
s.add(corner_card(2))
T = Tower(650, 820, 560, 300, 240, 50)
t_fall = s.w("as the town")
s.add(T.frame(roof=False), at=0)
s.add(T.water(0.9, 2), at=0, until=t_fall + 1.2)
s.add(T.water(0.72, 2), at=t_fall + 1.2)
s.add(drop(650, T.level(0.9) - 30, 30, "relax"), at=0.3, until=t_fall)
s.add(travel([(650, T.level(0.9) - 30), (650, T.level(0.72) - 30)], 30, dur=1.5, trail=False, arms="relax"), at=t_fall)
s.add(arrow((1000, T.level(0.9)), (1000, T.level(0.72)), width=6, head=22), at=t_fall + 0.5)
s.add(gauge(1450, 520, 140, 0.0)[:-1], at=s.w("a little more pressure", -0.5))
s.add(needle(1450, 520, 140, 0.72), at=s.w("a little more pressure", -0.3), until=s.w("pressure falls"))
s.add(needle(1450, 520, 140, 0.64), at=s.w("pressure falls"), dur=1.0)
s.add(label("a little higher", 1000, 150, size=40), at=s.w("a little higher"), until=t_fall)
s.add(text("small change = steady shower", 1300, 160, 52), at=s.w("engineers want"))

s = S("p027")
s.add(corner_card(2))
t_drain = s.w("even a big morning rush")
s.add(path([(200, 380), (200, 560), (900, 560), (900, 380)], "ink", 8), at=s.w("make the bowl"))
s.add([path([(x, 560), (x + d, GY)], "ink", 6) for x, d in ((260, -30), (840, 30), (450, 0), (650, 0))], ground(60, 1860, GY),
      at=s.w("make the bowl", 0.3))
s.add(water(206, 894, 420, 550, 1), at=s.w("wide and shallow"), until=t_drain + 0.5)
s.add(water(206, 894, 445, 550, 1), at=t_drain + 0.5)
s.add(label("wide + shallow", 550, 300), at=s.w("wide and shallow"))
s.add(path([(1300, 170), (1300, GY), (1480, GY), (1480, 170)], "ink", 8), at=s.w("a tall narrow tank", -0.4))
s.add(water(1306, 1474, 220, GY - 10, 1), at=s.w("a tall narrow tank"), until=s.w("lose height", 0.3))
s.add(water(1306, 1474, 420, GY - 10, 1), at=s.w("lose height", 0.3))
s.add(arrow((1560, 220), (1560, 410), width=6, head=24), at=s.w("lose height", 0.5))
s.add(label("tall + narrow", 1390, 100), at=s.w("a tall narrow tank"))
s.add(arrow((960, 420), (960, 445), width=5, head=14), at=t_drain + 0.6)
s.add(label("a few feet", 1060, 360, size=36), at=s.w("a few feet"))
s.add(drop(550, 405, 24, "relax"), at=s.w("your shower barely"))

s = S("p028")
s.add(corner_card(2))
t3 = s.w("wide rounded and")
s.add(ground(60, 1860, GY), at=0, until=t3)
s.add(sphere_on_column(450, GY, 0.95), at=s.w("the golf ball"), until=t3)
s.add(mushroom(960, GY, 1.0), at=s.w("the mushroom"), until=t3)
s.add(fluted(1470, GY, 0.95), at=s.w("wide bowl on"), until=t3)
s.add(label("sphere", 450, 810), at=s.w("the golf ball"), until=t3)
s.add(label("mushroom", 960, 810), at=s.w("the mushroom"), until=t3)
s.add(label("fluted column", 1470, 810), at=s.w("wide bowl on"), until=t3)
s.add(label("most volume,\nleast surface", 450, 140, size=36), at=s.w("a sphere wraps"), until=t3)
s.add(sphere_on_column(560, 600, 0.5), mushroom(960, 600, 0.5), fluted(1360, 600, 0.5), at=t3)
s.add(text("wide + high", 960, 730, 96, underline=True), at=s.w("up high"))

s = S("p029")
s.add(corner_card(2))
T = Tower(330, GY, 260, 180, 240, 30)
t_sag = s.w("the pressure sags")
s.add(ground(60, 1150, GY), path([(1150, GY), (1260, 420), (1460, 420), (1570, GY), (1860, GY)], "ink", 6), T.frame(), at=0)
s.add(T.water(0.9, 1), at=0, until=s.w("the tank does run low"))
s.add(T.water(0.6, 1), at=s.w("the tank does run low"), until=t_sag)
s.add(T.water(0.3, 1), at=t_sag)
s.add(sun(820, 170, 55), burst(820, 170, 110, 140, 10, "ink", 5), at=s.w("hot day"))
for i, x in enumerate((700, 950)):
    s.add(house(x, GY, 140, 100), at=0.3 + 0.2 * i)
    s.add(sprinkler(x + 120, GY), at=s.w("watering lawns", 0.2 * i))
    s.add(tap(x + 90, GY - 40, s=0.6), flowlines(x + 90, GY - 34, 22), at=s.w("valley", 0) if False else s.w("first people"))
s.add(house(1360, 420, 120, 90), tap(1450, 390, s=0.6), at=0.6)
s.add(crowd(1450, 410, 6), at=s.w("closest to the"))
s.add(label("high ground notices first", 1240, 220), at=s.w("homes on high ground"))

# ======================= Q3
s = S("p030")
chapter_open(s, 3, "Why not just pump?")
T = Tower(420, 700, 300, 200, 260, 40)
lv = T.level(0.85)
s.add(ground(60, 1860, 700), T.frame(riser=False), T.riser_lines(780), T.water(0.85, 1), at=1.3)
s.add(path([(400, 780), (1400, 780)], "ink", 6), path([(440, 760), (1400, 760)], "ink", 6), at=1.5)
s.add(drop(420, lv - 26, 24), at=1.5, until=s.w("so let's rewind"))
s.add(rewind(960, 300), at=s.w("so let's rewind"))
s.add(travel([(420, lv - 26), (420, 770), (1450, 770)], 22, dur=1.6), at=s.w("so let's rewind", 0.4))
s.add(plant(1550, 700), at=s.w("how did drip"))
s.add(label("treatment plant", 1550, 430), at=s.w("how did drip"))
s.add(text("?", 1550, 300, 110), at=s.w("in the first place"))
s.add(pump(960, 520, 1.0), xmark(960, 465, 80, width=9), at=s.w("doesn't have a pump"), until=s.w("so let's rewind"))

s = S("p031")
s.add(corner_card(3))
t_sun = s.w("by sunrise")
s.add(moon(180, 150, 50), at=0, until=t_sun)
s.add(clock(380, 150, 60, 3, 0), at=s.w("three in the morning"), until=t_sun)
s.add(sun(180, 150, 45), at=t_sun)
s.add(ground(60, 1860, 700), at=0)
for i, x in enumerate((650, 860)):
    s.add(house(x, 700, 150, 110), dot(x - 45, 700 - 78, 12, "ink"), at=0.3 + 0.2 * i, until=t_sun)
    s.add(house(x, 700, 150, 110), at=t_sun)
T = Tower(1150, 700, 300, 200, 260, 40)
s.add(T.frame(riser=False), T.riser_lines(770), at=0.2)
for i, f in enumerate((0.2, 0.4, 0.6, 0.8, 0.97)):
    e = T.water(f, 1)
    t0 = 0.2 if i == 0 else s.w("up the riser", 0.6 * i)
    t1 = s.w("up the riser", 0.6 * (i + 1)) if i < 4 else None
    s.add(e, at=t0, until=t1)
s.add(plant(1700, 700, 260, 130), at=0.4)
s.add(pump(1440, 700, 0.7), at=s.w("a pump starts"))
s.add(man(1495, 700, 230, "point_left"), at=s.w("a pump starts"))
s.add(path([(1440, 700), (1440, 770), (1150, 770)], "ink", 6), at=s.w("a pump starts"))
s.add(travel([(1440, 750), (1170, 750), (1170, T.level(0.6) - 20)], 22, dur=3.0), at=s.w("pushes drip"))
s.add(label("same pipe", 900, 420, to=(1125, 420), size=36), at=s.w("the same pipe"))

s = S("p032")
s.add(corner_card(3))
t_cut = s.w("why not skip")
s.add(ground(60, 1860, GY), at=0)
s.add(pump(330, GY, 0.8), man(450, GY, 280, "point_right"), at=0)
tw, cy = ball_tower(960, GY, 100, 260)
s.add(tw, at=0.3, until=t_cut + 1.0)
s.add(path([(380, GY - 40), (900, GY - 40)], "ink", 5), at=0.5, until=t_cut + 1.0)
s.add(house(1500, GY, 200, 150), at=0.6)
s.add(dashed([(1010, GY - 40), (1410, GY - 40)], "ink", 5), at=0.8, until=t_cut + 1.0)
s.add(scissors(960, 200), at=t_cut)
s.add(dashed([(450 + 112, GY - 210), (900, GY - 260), (1250, GY - 200), (1420, GY - 100)], "accent", 6), at=s.w("pump the water straight"))
s.add(text("?", 960, 420, 120), at=s.w("to your tap"))

s = S("p033")
s.add(corner_card(3))
X0, X1, YB, YT = 300, 1600, 720, 200
hx = lambda h: X0 + (X1 - X0) * h / 24
def curve(h):
    return YB - 40 - 380 * math.exp(-((h - 7.5) / 1.6) ** 2) - 300 * math.exp(-((h - 18.5) / 2.0) ** 2) - 60 * (6 < h < 23)
cpts = [(hx(i / 4), curve(i / 4)) for i in range(97)]
s.add(path([(X0, YT - 40), (X0, YB), (X1 + 40, YB)], "ink", 6), at=0)
s.add(text("midnight", X0, YB + 40, 30, "muted"), text("noon", hx(12), YB + 40, 30, "muted"), text("24 h", X1, YB + 40, 30, "muted"), at=0.3)
s.add(path(cpts, "ink", 7), at=s.w("rush hour"), dur=2.5)
s.add(label("morning", hx(7.5), 160), at=s.w("shower in the morning"))
s.add(label("evening", hx(18.5), 240), at=s.w("in the evening"))
for i, x in enumerate((hx(6.5), hx(8.5))):
    s.add(shower(x - 40, 560, 0.5), man(x - 4, 690, 110, "stand"), at=s.w("shower in the morning", 0.3 + 0.2 * i))
for i, x in enumerate((hx(17.5), hx(19.5))):
    s.add(box(x + 10, 640, x + 70, 690, width=5, allow_overlap=True), path([(x + 15, 632), (x + 65, 632)], "ink", 5),
          man(x - 30, 690, 110, "point_right"), at=s.w("cook and wash", 0.2 * i))
t_car = s.w("like a roller coaster", -1.5)
steps = 10
for i in range(steps):
    h = 1 + 22 * i / (steps - 1)
    x, y = hx(h), curve(h)
    e = box(x - 24, y - 36, x + 24, y - 6, width=5, at=round(t_car + 0.25 * i, 2), dur=0.05, allow_overlap=True)
    if i < steps - 1:
        e["until"] = round(t_car + 0.25 * (i + 1), 2)
    s.add(e)

s = S("p034")
s.add(corner_card(3))
t_small = s.w("smaller pumps", -0.3)
s.add(ground(60, 1860, GY), at=0)
for i, x in enumerate((1380, 1560, 1740)):
    s.add(house(x, GY, 140, 100), at=0.2 + 0.15 * i)
s.add(box(250, 260, 850, GY, width=10), circ(550, 510, 140, width=9), at=s.w("you'd need pumps"), until=t_small)
s.add(label("giant pump", 550, 200), at=s.w("you'd need pumps"), until=t_small)
s.add(text("Zzz", 940, 215, 64, "muted"), at=s.w("mostly idle"), until=t_small)
s.add(pump(350, GY, 1.0), at=t_small)
s.add(path([(250, 600), (270, 590), (290, 600), (310, 590)], "ink", 4), path([(390, 600), (410, 590), (430, 600), (450, 590)], "ink", 4),
      at=s.w("run steadily"))
s.add(label("small pump, steady", 350, 520, size=40), at=s.w("smaller pumps"))
tw, cy = ball_tower(900, GY, 110, 290)
s.add(tw, path([(410, GY - 30), (880, GY - 30)], "ink", 5), at=t_small + 0.4)
s.add(arrow((1020, cy + 40), (1300, GY - 130), "accent", 10, 36), at=s.w("covers the rush"))
s.add(label("covers the rush", 1300, 260), at=s.w("covers the rush"))

s = S("p035")
s.add(corner_card(3))
t2 = s.w("third power cuts")
s.add(moon(600, 380, 80), at=s.w("pumping at night"), until=t2)
s.add(price_tag(1050, 380), at=s.w("cheaper electricity"), until=t2)
s.add(label("cheaper at night", 1050, 520), at=s.w("cheaper electricity"), until=t2)
s.add(ground(60, 1860, GY), at=t2)
tw, cy = ball_tower(330, GY, 110, 290)
s.add(tw, at=t2)
hxs = (800, 1050, 1300)
for i, x in enumerate(hxs):
    s.add(house(x, GY, 150, 110), at=t2 + 0.2 * i)
    s.add(dot(x - 45, GY - 78, 12, "ink"), at=s.w("goes out", 0.3))
s.add(path([(1650, GY), (1650, 360)], "ink", 8), path([(1610, 380), (1690, 380)], "ink", 6), at=t2 + 0.3)
s.add(path([(1610, 380), (1450, 470), (1300, 520)], "ink", 4), at=t2 + 0.5, until=s.w("goes out"))
s.add(path([(1610, 380), (1530, 450), (1520, 500)], "ink", 4), burst(1520, 510, 10, 30, 6, "ink", 4), at=s.w("goes out"))
for i, x in enumerate(hxs):
    s.add(arrow((420, cy + 60 + 20 * i), (x - 30, GY - 130), "accent", 6, 26), at=s.w("keep water flowing", 0.25 * i))
s.add(label("no power needed", 1050, 200), at=s.w("doesn't need any power"))

s = S("p036")
s.add(corner_card(3))
t2 = s.w("and fifth")
T = Tower(500, GY, 380, 260, 260, 40)
s.add(ground(60, 1860, GY), T.frame(), T.water(0.85, 1), at=0, until=t2)
s.add(hatch(T.x0 + 6, T.x1 - 6, T.yb - 80, T.yb - 6, 26), at=s.w("held back"), until=t2)
s.add(label("fire reserve", 950, T.yb - 40, to=(T.x1 + 6, T.yb - 40)), at=s.w("held back"), until=t2)
s.add(hydrant(1150, GY), at=s.w("fire hydrants"), until=t2)
s.add(fire_truck(1300, GY), at=s.w("firefighters"), until=t2)
U = Tower(960, GY, 300, 200, 300, 40)
s.add(ground(60, 1860, GY), U.frame(), U.water(0.85, 1), at=t2)
wig = [(100 + i * 10, 400 + 90 * math.sin(i * 0.45) * (0.6 + 0.4 * math.sin(i * 0.13))) for i in range(int((U.x0 - 120) / 10))]
s.add(path(wig, "ink", 6), at=s.w("as pumps switch"), dur=1.5)
s.add(label("pumps on / off", 400, 200), at=s.w("as pumps switch"))
s.add(path([(U.x1 + 20, 400), (1820, 400)], "ink", 6), at=s.w("evens out"), dur=1.0)
s.add(label("steady", 1500, 330), at=s.w("steadier supply"))

s = S("p037")
s.add(corner_card(3))
s.add(path([(960, 60), (960, 840)], "muted", 4), at=0)
s.add(moon(150, 150, 50), at=0.2)
s.add(sun(1560, 150, 45), at=0.4)
s.add(ground(60, 940, GY), ground(980, 1860, GY), at=0.4)
L = Tower(600, GY, 260, 180, 260, 34)
R_ = Tower(1250, GY, 260, 180, 260, 34)
s.add(L.frame(), at=s.w("at night"))
s.add(pump(250, GY, 0.8), path([(250, GY + 30), (600, GY + 30), (600, GY)], "ink", 5), at=s.w("at night"))
s.add(travel([(250, GY + 30), (600, GY + 30), (600, L.level(0.5))], 20, dur=2.0), at=s.w("pumps lift"))
s.add(L.water(0.85, 1), at=s.w("store it"))
s.add(R_.frame(), R_.water(0.85, 1), at=s.w("during the day"))
s.add(house(1650, GY, 150, 110), at=s.w("during the day", 0.3))
s.add(tap(1750, 700, s=0.7), path([(1250, GY + 30), (1720, GY + 30), (1720, 700)], "ink", 5), at=s.w("opening taps", -0.3))
s.add(flowlines(1750, 708, 40), at=s.w("opening taps"))
s.add(arrow((1440, 300), (1440, 600), "accent", 7, 28), at=s.w("back down"))
s.add(path([(1080, 170), (1420, 170), (1420, 640), (1080, 640), (1080, 170)], "muted", 4), box(1200, 140, 1300, 170, color="muted", width=4),
      at=s.w("sound like something"))
s.add(text("?", 1620, 360, 90), at=s.w("met before"))

s = S("p038")
s.add(corner_card(3))
T = Tower(650, GY, 400, 300, 230, 44)
t_day = s.w("the town discharges")
s.add(ground(60, 1860, GY), T.frame(), at=0)
s.add(battery_v(1200, 420, 150, 320), at=s.w("a battery made"))
s.add(label("battery", 1200, 190), at=s.w("a battery made"), until=s.w("and just like"))
s.add(moon(1600, 160, 50), at=s.w("the pumps charge"), until=t_day)
s.add(sun(1600, 160, 45), at=t_day)
t_ch = s.w("the pumps charge")
s.add(travel([(650, GY + 30), (650, T.level(0.95) - 24)], 22, dur=2.0, arms="up"), at=t_ch, until=t_day + 0.6)
s.add(travel([(650, T.level(0.95) - 24), (650, T.level(0.15) - 24)], 22, dur=1.8, trail=False, arms="down"), at=t_day + 0.6)
levels = [0.25, 0.5, 0.75, 0.95]
for i in range(4):
    a = round(t_ch + 0.5 * i, 2)
    s.add(battery_v_bars(1200, 420, 150, 320, i, i + 1), at=a, until=round(t_day + 0.6 * (4 - i), 2))
    w_ = T.water(levels[i], 1)
    s.add(w_, at=a, until=round(t_ch + 0.5 * (i + 1), 2) if i < 3 else round(t_day + 0.6, 2))
s.add(T.water(0.5, 1), at=round(t_day + 0.6, 2), until=round(t_day + 1.8, 2))
s.add(T.water(0.15, 1), at=round(t_day + 1.8, 2))
s.add(house(1600, GY, 150, 110), tap(1700, 700, s=0.7), at=t_day)
s.add(flowlines(1700, 708, 40), at=t_day + 0.3)
s.add(text("charged = height", 1200, 700, 60, "accent"), at=s.w("that position is height"))

s = S("p039")
s.add(corner_card(3))
t_flip = s.w("is really the pump's")
s.add(thought(520, 330, 520, 300), at=0)
s.add(box(390, 260, 570, 400, width=6), gear(640, 280, 46), gear(700, 370, 34), at=0, until=t_flip)
s.add(piggy(520, 330), at=t_flip)
s.add(label("savings", 520, 560), at=t_flip + 0.4)
T = Tower(1250, GY, 300, 200, 250, 36)
s.add(ground(860, 1860, GY), T.frame(), T.water(0.6, 1), at=0.3)
s.add(man(1730, GY, 170, "point_left"), pump(1640, GY, 0.5), at=s.w("the pumps are real"))
pts_ = [(1700, 560), (1620, 360), (1500, 230), (1380, 200), (1290, T.yt + 20)]
t_coin = s.w("they do the lifting", -0.5)
for i, (x, y) in enumerate(pts_):
    e = dot(x, y, 18)
    e["at"] = round(t_coin + 0.25 * i, 2)
    if i < len(pts_) - 1:
        e["until"] = round(t_coin + 0.25 * (i + 1), 2)
    s.add(e)
s.add(label("height", 1500, 150, size=40), at=t_coin, until=s.w("gravity does the pushing"))
s.add(text("pumps lift", 1600, 450, 48), arrow((1730, 520), (1730, 380), width=6, head=22), at=s.w("they do the lifting"))
s.add(text("gravity pushes", 1200, 110, 48, "accent"), arrow((1450, 330), (1450, 690), "accent", 8, 28), at=s.w("gravity does the pushing"))
