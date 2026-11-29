from lib import *  # noqa

GY = 760
NX, NH = 250, 320


def crowd_rows(s, x0, x1, ybot, rows, r=15, gap=40, t0=0.0, step=0.15, until=None):
    """rows of little drops filling a tank bottom-up. returns y of the top row."""
    n = int((x1 - x0) // gap)
    off = x0 + ((x1 - x0) - (n - 1) * gap) / 2
    y = ybot
    for k in range(rows):
        y = ybot - k * gap
        s.add([crowd(off + i * gap, y, r) for i in range(n)], at=round(t0 + step * k, 2), until=until)
    return y


# ======================= Q1
s = S("p010")
s.add(big_card(1, 0, 1.2))
s.add(text("No pump. So what pushes?", 960, 720, 56), at=0.2, until=1.2)
s.add(corner_card(1, at=1.2, slide=True))
s.add(man(NX, 840, NH, "think"), at=s.w("into your shower"), until=s.w("water is heavy"))
s.add(text("?", NX + 120, 420, 100), at=s.w("into your shower"), until=s.w("water is heavy"))
# beat 2: strain to lift a gallon jug
jx = 500
s.add(man(jx, 840, 300, "cheer", "surprised"), at=s.w("water is heavy"))
s.add(box(jx - 70, 330, jx + 50, 440, width=7), path([(jx + 50, 350), (jx + 80, 360), (jx + 80, 410), (jx + 50, 420)], "ink", 6),
      box(jx - 30, 305, jx + 10, 330, width=6), at=s.w("water is heavy", 0.2))
s.add(path([(jx - 120, 520), (jx - 140, 500)], "ink", 4), path([(jx + 120, 520), (jx + 140, 500)], "ink", 4),
      at=s.w("a single gallon"))
s.add(units("about 8 lb", "(3.8 kg)", jx, 220, size=44), at=s.w("eight pounds"))
# beat 3: a big cutaway tower full of water
T = Tower(1330, 840, 480, 300, 220)
s.add(T.frame(), at=s.w("and a big water tower", -0.2))
s.add(T.water(0.9, 2), at=s.w("can hold"))
s.add(label("hundreds of thousands of gallons", 1250, 100, size=40), at=s.w("hundreds of thousands"))

s = S("p011")
s.add(corner_card(1))
T = Tower(960, 840, 460, 300, 290, 54)
s.add(T.frame(), at=0)
top = crowd_rows(s, T.x0 + 10, T.x1 - 10, T.yb - 26, 6, t0=s.w("as drops"), step=0.25)
s.add(label("a stack of drops", 1450, 300, to=(1200, 330)), at=s.w("stacked on top"), until=s.w("drip is right"))
s.add(drop(960, top - 50, 26, "up"), at=s.w("drip is right"))
s.add(label("Drip", 1300, 180, to=(1000, top - 60)), at=s.w("drip is right"), until=s.w("all the way down"))
# beat 3: follow the column down the tank and the riser
ys = [T.yb + 22 + 42 * i for i in range(7)]
for i, y in enumerate(ys):
    s.add(crowd(960, y, 15), at=s.w("down the tall pipe", -0.6 + 0.22 * i))
s.add(arrow((620, 260), (620, 790), width=7, head=28), at=s.w("another drop"), dur=2.0)
s.add(label("riser", 1420, 700, to=(995, 700)), at=s.w("the tall pipe"))

s = S("p012")
s.add(corner_card(1))
T = Tower(420, 700, 300, 200, 240, 40)
s.add(ground(60, 1860, 700), T.frame(riser=False), T.riser_lines(770), at=0)
s.add(T.water(0.85, 1), at=0)
lv = T.level(0.85)
s.add(drop(420, lv - 24, 20), at=0.2)
s.add(label("riser", 620, 560, to=(450, 560)), at=s.w("the riser"))
# beat 2: water main under the street, branching to three houses
s.add(path([(400, 790), (1480, 790)], "ink", 6), at=s.w("the water mains"), dur=0.8)
s.add(path([(400, 770), (400, 790)], "ink", 6), at=s.w("the water mains"))
s.add(label("water main", 950, 838, size=40), at=s.w("the water mains"))
for i, x in enumerate((820, 1060)):
    s.add(house(x, 700, 130, 100), path([(x - 30, 790), (x - 30, 700)], "ink", 6), at=s.w("every house", 0.3 * i))
s.add(house(1580, 700, 380, 330, window=False), at=s.w("every house", 0.6))
s.add(path([(1480, 790), (1480, 450), (1560, 450), (1560, 480)], "ink", 6), at=s.w("every house", 0.9))
s.add(path([(1530, 480), (1590, 480), (1610, 510), (1510, 510), (1530, 480)], "ink", 6), at=s.w("every house", 1.1))
s.add(circ(1480, 600, 18, width=6), path([(1460, 600), (1500, 600)], "ink", 6), at=s.w("every house", 1.1))
s.add(label("closed tap", 1700, 600, size=36), at=s.w("so the column"))
# beat 3: the column of drops runs all the way to the tap
route = [(420, lv + 20), (420, 790), (1480, 790), (1480, 450), (1560, 450)]
L = sum(math.dist(a, b) for a, b in zip(route, route[1:]))
n = int(L // 40)
t0 = s.w("so the column")
for i in range(n):
    d = 20 + i * 40
    for a, b in zip(route, route[1:]):
        seg = math.dist(a, b)
        if d <= seg:
            x, y = a[0] + (b[0] - a[0]) * d / seg, a[1] + (b[1] - a[1]) * d / seg
            break
        d -= seg
    else:
        continue
    s.add(crowd(x, y, 11), at=round(t0 + 3.0 * i / n, 2))

s = S("p013")
s.add(corner_card(1))
s.add(path([(860, 70), (860, 830), (1060, 830), (1060, 70)], "ink", 8), at=0)
ys = [150, 290, 430, 570, 745]
s.add(drop(960, ys[0], 50, "relax", "smile"), at=s.w("drip at the top", -0.3))
s.add(label("Drip", 1200, 150, size=44), at=s.w("drip at the top"), until=s.w("but the drops"))
for i, y in enumerate(ys[1:4]):
    s.add(drop(960, y, 46, "none", "none", color="muted", legs=False), at=0.3 + 0.2 * i, until=s.w("almost nothing", 0.8) if i == 1 else None)
s.add(drop(960, ys[2], 46, "none", "worried", color="muted", legs=False, squash=0.3), at=s.w("almost nothing", 0.8))
s.add(drop(960, 745, 46, "none", "none", color="muted", legs=False), at=0.9, until=s.w("but the drops"))
s.add(drop(960, 770, 46, "none", "sweat", color="muted", legs=False, squash=0.75, anim=True), at=s.w("but the drops"))
s.add(arrow((760, 120), (760, 780), width=7, head=28), at=s.w("pressed down"), dur=1.5)
s.add(label("weight above", 560, 300, size=40), at=s.w("by the weight"))
s.add(label("pressure", 1300, 790, to=(1080, 790), size=56), at=s.w("called pressure"))
s.add(man(1600, 840, 300, "point_left"), at=s.w("that squeeze"))

s = S("p014")
s.add(corner_card(1))
s.add(path([(900, 60), (900, 570)], "ink", 8), path([(1020, 60), (1020, 570)], "ink", 8), at=0)
s.add(path([(900, 570), (860, 610), (1060, 610), (1020, 570)], "ink", 8), at=0)
wheel = lambda a: [circ(1080, 470, 26, width=6), path([(1080 + 26 * math.cos(a), 470 + 26 * math.sin(a)),
                                                       (1080 - 26 * math.cos(a), 470 - 26 * math.sin(a))], "ink", 5),
                   path([(1020, 470), (1054, 470)], "ink", 8)]
ys = [110, 180, 250, 320, 390, 460, 530]
t_open = s.w("now you open")
t_shuffle = s.w("every drop above them")
s.add(drop(960, ys[0], 28), at=0, until=t_shuffle)
for y in ys[1:-1]:
    s.add(drop(960, y, 28, "none", "none", color="muted", legs=False), at=0.2, until=t_shuffle)
s.add(drop(960, 540, 28, "none", "worried", color="muted", legs=False, squash=0.6), at=0.2, until=s.w("shoves them out"))
s.add(wheel(0), at=0, until=t_open + 0.6)
s.add(man(1300, 840, 300, "point_left"), at=t_open - 0.3)
s.add(wheel(1.2), at=t_open + 0.6)
s.add(label("open", 1180, 380, size=36), at=t_open + 0.6, until=s.w("shoves them out"))
# beat 2: bottom drop shoots out with a splash
s.add(travel([(960, 560), (960, 650), (960, 760)], 26, dur=0.6, trail=False, mood="surprised", color="muted"),
      at=s.w("shoves them out"), until=s.w("every drop above them"))
s.add(shower_spray(910, 620, 1, "accent", 110), at=s.w("shoves them out", 0.2))
s.add(burst(960, 790, 30, 70, 8, "ink", 5), at=s.w("out of the showerhead"), until=s.w("every drop above them", 1))
# beat 3: whole column shuffles down a step
s.add(drop(960, ys[1], 28, "down"), at=t_shuffle, dur=0.3)
for y in ys[2:]:
    s.add(drop(960, y, 28, "none", "none", color="muted", legs=False), at=t_shuffle, dur=0.3)
s.add(arrow((1140, 120), (1140, 220), width=6, head=22), at=t_shuffle, until=t_shuffle + 1.5)
s.add(text("gravity", 560, 300, 80, "accent"), at=s.w("gravity did"))
s.add(arrow((560, 360), (560, 620), "accent", 10, 40), at=s.w("gravity did"))
s.add(xmark(560, 160, 40, width=8), text("pump", 560, 160, 44, "muted"), at=s.w("no pump did"), until=s.w("gravity did"))

s = S("p015")
s.add(corner_card(1))
t2 = s.w("more height")
T = Tower(520, GY, 380, 250, 250, 40)
lv = T.level(0.85)
s.add(ground(60, 1860, GY), T.frame(), at=0, until=t2)
s.add(T.water(0.85, 1), at=0.2, until=t2)
s.add(house(1250, GY, 260, 200, window=False), at=0.4, until=t2)
s.add(tap(1230, 660), at=0.6, until=t2)
s.add(label("not tank size", 520, 120, size=40), at=s.w("how big the tank"), until=t2)
s.add(dashed([(T.x1 + 10, lv), (1600, lv)], "ink", 5), at=s.w("it depends on height"), until=t2)
s.add(dashed([(1180, 660), (1600, 660)], "ink", 5), at=s.w("it depends on height"), until=t2)
s.add(arrow((1560, 560), (1560, lv + 4), width=6, head=24), arrow((1560, 560), (1560, 656), width=6, head=24),
      at=s.w("how far the water's"), until=t2)
s.add(label("height", 1700, 560), at=s.w("how far the water's"), until=t2)
# beat 2: short vs tall tower, gauges at the taps
for cx, leg, v in ((480, 170, 0.3), (1250, 380, 0.8)):
    U = Tower(cx, GY, 260, 170, leg, 30)
    s.add(ground(60, 1860, GY), U.frame(), U.water(0.85, 1), at=t2)
    s.add(path([(cx + 15, GY), (cx + 15, 705), (cx + 230, 705)], "ink", 6), at=t2 + 0.3)
    s.add(gauge(cx + 300, 690, 55, 0.0)[:-1], at=t2 + 0.5)
    s.add(needle(cx + 300, 690, 55, 0.05), at=t2 + 0.5, until=t2 + 1.2)
    s.add(needle(cx + 300, 690, 55, v), at=t2 + 1.2)
s.add(text("height", 860, 110, 72, "accent"), at=s.w("and more pressure"))

s = S("p016")
s.add(corner_card(1))
cx0, cx1, y0, y1 = 900, 960, 160, 690
s.add(box(cx0, y0, cx1, y1, width=7), at=0.2)
s.add([path([(cx0 + 12, y), (cx1 - 12, y)], "muted", 4) for y in range(y0 + 40, y1 - 10, 60)], at=0.5)
s.add(path([(800, y0), (800, y1)], "ink", 6), at=s.w("two point three"))
s.add([path([(800, y0 + (y1 - y0) * i / 10), (800 + (24 if i % 5 == 0 else 14), y0 + (y1 - y0) * i / 10)], "ink", 4)
       for i in range(11)], at=s.w("two point three", 0.3))
s.add(label("1 sq in", 1120, 130, to=(965, 165)), at=s.w("one inch square"))
s.add(units("2.31 ft", "(0.7 m)", 620, 420), at=s.w("two point three"))
s.add(path([(870, 760), (885, 705), (975, 705), (990, 760), (870, 760)], "ink", 7), at=s.w("it weighs one pound"))
s.add(text("1 lb", 930, 735, 30), at=s.w("it weighs one pound", 0.3))
s.add(arrow((1060, 640), (1060, 700), width=6, head=20), at=s.w("presses one pound"))
s.add(units("1 psi", "(6.9 kPa)", 1350, 460, size=72, gap=30), at=s.w("one p s i"))
s.add(man(1650, 840, 300, "point_left"), at=0)

s = S("p017")
s.add(corner_card(1))
s.add(gauge(450, 560, 210, 0.0, band=(0.4, 0.8))[:-1], at=0.2)
s.add(text("0", 260, 600, 30, "muted"), text("100 psi", 650, 600, 30, "muted"), at=0.5)
s.add(needle(450, 560, 210, 0.05), at=0.3, until=s.w("water sitting"))
s.add(units("40-80 psi", "(about 275-550 kPa)", 450, 680), at=s.w("forty to eighty"))
tw, cy = ball_tower(1330, GY, 100, 320)
s.add(ground(980, 1860, GY), at=s.w("so the water's"))
s.add(tw, at=s.w("so the water's"))
s.add(house(1650, GY, 150, 110), tap(1745, 715, s=0.6), at=s.w("so the water's", 0.4))
s.add(arrow((1530, 450), (1530, cy - 60), width=6, head=24), arrow((1530, 450), (1530, 706), width=6, head=24),
      at=s.w("sits roughly"))
s.add(dashed([(1340, cy - 60), (1560, cy - 60)], "ink", 4), dashed([(1500, 710), (1745, 710)], "ink", 4), at=s.w("sits roughly"))
s.add(units("100-180 ft", "(30-55 m)", 1700, 360), at=s.w("a hundred to"))
s.add(needle(450, 560, 210, 0.65, "accent"), at=s.w("water sitting"), dur=1.0)
s.add(units("150 ft = about 65 psi", "(46 m = about 450 kPa)", 450, 150), at=s.w("sixty-five"))

s = S("p018")
s.add(corner_card(1))
hill = path([(60, 450), (400, 450), (520, 520), (680, 760), (1860, 760)], "ink", 7, dur=0.8)
s.add(hill, at=0)
tw, cy = ball_tower(260, 450, 60, 150)
s.add(tw, at=0.3, until=s.w("every extra foot"))
tw2, cy2 = ball_tower(260, 450, 60, 250)
s.add(tw2, at=s.w("every extra foot"), dur=0.6)
hx = (820, 1040, 1260, 1480, 1700)
for i, x in enumerate(hx):
    s.add(house(x, GY, 120, 90), at=s.w("highest hill", 0.2 * i))
for i, x in enumerate(hx):
    s.add(arrow((340, cy + 40), (x - 10, 600), "accent", 5, 22), at=s.w("more pressure", 0.15 * i), until=s.w("every extra foot"))
    s.add(arrow((340, cy2 + 40), (x - 10, 600), "accent", 5, 22), at=s.w("every extra foot", 0.4 + 0.1 * i))
s.add(text("height = pressure", 1250, 250, 64), at=s.w("more pressure"))

s = S("p019")
s.add(corner_card(1))
s.add(box(150, 140, 700, 540, width=6), at=0)
s.add(cliff(340, 620, 260, 500, 100, width=6), at=0.3)
s.add(spark(580, 225, 26), at=0.6)
s.add(label("3.7 V", 470, 380), at=0.8)
s.add(label("battery episode", 425, 95, size=36), at=0.3)
s.add(cliff(1050, 1500, 260, GY, 160), at=s.w("today the cliff"), until=s.w("it's made of water"))
s.add(ground(860, 1860, GY), at=s.w("today the cliff"))
T = Tower(1300, GY, 440, 300, 220)
s.add(T.frame(roof=False), at=s.w("it's made of water"))
s.add(T.water(0.85, 2), at=s.w("it's made of water", 0.3))
s.add(drop(T.x0 + 4, T.yt - 34, 28, "down", "surprised"), at=s.w("drip is standing"))
s.add(arrow((T.x0 - 40, T.yt + 20), (T.x0 - 40, T.yt + 200), width=5, head=20), at=s.w("on the edge"))

s = S("p020")
s.add(corner_card(1))
T = Tower(400, GY, 260, 180, 240, 30)
lv = T.level(0.85)
s.add(ground(60, 1020, GY), path([(1020, GY), (1110, 340), (1300, 340), (1400, GY), (1860, GY)], "ink", 6), T.frame(), at=0)
s.add(T.water(0.85, 1), at=0.2)
s.add(dashed([(T.x1 + 10, lv), (1700, lv)], "ink", 5), at=s.w("height of its own surface"), dur=1.0)
s.add(label("surface line", 800, lv - 34, size=36, color="muted"), at=s.w("never higher"))
for i, x in enumerate((700, 900)):
    s.add(house(x, GY, 130, 100), at=s.w("but there's a catch", 0.2 * i))
    s.add(arrow((T.x1 + 20, lv + 60 + 30 * i), (x - 50, GY - 120), "accent", 5, 22), at=s.w("never higher", 0.2 * i))
s.add(house(1205, 340, 120, 80), at=s.w("a house on a hill"))
s.add(tap(1300, 300, s=0.6), at=s.w("a house on a hill", 0.3))
s.add(label("dry", 1340, 230, size=36), at=s.w("little or no"))
s.add(path([(1480, GY), (1480, 150), (1620, 150), (1620, GY)], "ink", 7), at=s.w("top floor"))
s.add([path([(1480, y), (1620, y)], "ink", 3) for y in range(210, GY, 60)], at=s.w("top floor", 0.3))
s.add(hatch(1480, 1620, 150, lv), at=s.w("very tall building"))
s.add(box(1764, 190, 1852, 280, "5", size=48, width=6), at=s.w("key to question five"))

s = S("p021")
s.add(corner_card(1))
s.add(thought(600, 330, 520, 300), at=0)
s.add(box(470, 260, 650, 400, width=6), gear(720, 280, 46), gear(780, 370, 34), at=0.2)
s.add(xmark(620, 330, 120, width=12), at=s.w("myth busted"))
s.add(stamp(600, 600, "BUSTED: part 1", 56), at=s.w("part one"))
T = Tower(1350, 840, 400, 260, 260)
s.add(T.frame(roof=False), T.water(0.85, 2), at=0.3)
s.add(drop(1350, T.level(0.85) - 30, 30, "thumb"), at=s.w("gravity does the rest", -0.5))
s.add(label("heavy", 1700, 380, size=40), at=s.w("simply heavy"))
s.add(label("high up", 1700, 460, size=40), at=s.w("high up"))
s.add(text("gravity", 1700, 560, 56, "accent"), arrow((1700, 600), (1700, 780), "accent", 8, 30), at=s.w("gravity does"))
