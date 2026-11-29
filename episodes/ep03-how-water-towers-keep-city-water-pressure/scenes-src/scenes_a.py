from lib import *  # noqa
from intro_sting import sting

GY = 760          # ground line for town scenes (pipes go underground at ~820, clear of subtitles)
NX, NH = 250, 320  # recurring narrator stickman spot


def town_scene(s, t_tower=0.3, t_houses=0.8, until=None):
    tw, cy = ball_tower(1500, GY, 130, 300)
    s.add(ground(60, 1860, GY), at=0, until=until)
    s.add(tw, at=t_tower, until=until)
    for i, x in enumerate((720, 920, 1120)):
        s.add(house(x, GY, 140, 100), at=t_houses + 0.25 * i, until=until)
    return cy


# ======================= INTRO
s = S("p001")
cy = town_scene(s)
s.add(man(NX, GY, NH, "stand"), at=0, until=s.w("called water towers"))
s.add(man(NX, GY, NH, "point_right"), at=s.w("called water towers"), until=s.w("most people think"))
s.add(label("water tower", 1500, 110, to=(1500, 160)), at=s.w("called water towers"), until=s.w("most people think"))
# beat 2: dotted pipes to the houses, taps gush
s.add(dashed([(1500, GY), (1500, 820), (680, 820)], "ink", 6), at=s.w("how they keep"), dur=1.0)
for i, x in enumerate((720, 920, 1120)):
    s.add(dashed([(x - 40, 820), (x - 40, GY)], "ink", 6), at=s.w("how they keep", 0.8 + 0.15 * i), dur=0.3)
    s.add(tap(x + 100, GY - 40, s=0.7), at=s.w("every tap", 0.1 * i))
    s.add(flowlines(x + 100, GY - 32, 26), at=s.w("all day long", 0.2 * i), until=s.w("most people think"))
# beat 3: myth bubble with a pump and gears inside, stamped MYTH
s.add(man(NX, GY, NH, "think"), at=s.w("most people think"))
s.add(thought(640, 250, 430, 230, tail=(NX + 40, GY - NH - 10)), at=s.w("most people think"))
s.add(box(520, 190, 700, 330, width=6), at=s.w("giant pump", -0.2))
s.add(gear(760, 210, 46), gear(820, 290, 34), at=s.w("giant pump", 0.2))
s.add(label("giant pump?", 640, 60), at=s.w("giant pump", 0.3), until=s.w("they'd be wrong"))
s.add(xmark(660, 250, 110, width=12), at=s.w("they'd be wrong"))
s.add(stamp(1010, 250, "MYTH", 56), at=s.w("they'd be wrong", 0.3))

s = S("p002")
T = Tower(960, 700, 560, 330, 140)
s.add(T.frame(legs=True), at=0, until=s.w("just water", -0.1))
s.add(T.water(0.85), at=0.3, until=s.w("just water", -0.1))
s.add(label("nothing moves", 1600, 160), at=s.w("nothing moves"), until=s.w("just water", -0.1))
# motor, fan, piston, each crossed out
s.add(box(230, 260, 390, 360, width=7), path([(390, 310), (450, 310)], "ink", 8), at=s.w("no motor"),
      until=s.w("just water", -0.1))
s.add(label("motor", 330, 410), at=s.w("no motor"), until=s.w("just water", -0.1))
s.add(xmark(330, 310, 80, width=10), at=s.w("no motor", 0.4), until=s.w("just water", -0.1))
fan = [circ(330, 600, 12, width=12)]
for k in range(3):
    a = k * 2 * math.pi / 3 - math.pi / 2
    fan.append(path([(330, 600), (330 + math.cos(a) * 80, 600 + math.sin(a) * 80),
                     (330 + math.cos(a + 0.5) * 60, 600 + math.sin(a + 0.5) * 60), (330, 600)], "ink", 6))
s.add(fan, at=s.w("no fan"), until=s.w("just water", -0.1))
s.add(xmark(330, 600, 80, width=10), at=s.w("no fan", 0.4), until=s.w("just water", -0.1))
s.add(box(1540, 300, 1660, 460, width=7), box(1556, 330, 1644, 370, width=6),
      path([(1600, 370), (1600, 520)], "ink", 8), at=s.w("no piston"), until=s.w("just water", -0.1))
s.add(label("piston", 1600, 590), at=s.w("no piston"), until=s.w("just water", -0.1))
s.add(xmark(1600, 400, 90, width=10), at=s.w("no piston", 0.4), until=s.w("just water", -0.1))
# beat 2: zoom to the top surface
zt = s.w("just water")
s.add(path([(300, 860), (300, 300), (960, 120), (1620, 300), (1620, 860)], "ink", 9), at=zt, dur=0.6)
s.add(water(310, 1610, 460, 840, 2), at=zt + 0.3)
s.add(label("very still, very high up", 960, 650), at=s.w("very still"), until=s.w("to find out"))
# beat 3: Drip pops up and waves
s.add(drop(960, 405, 50, "wave", anim=True), at=s.w("one single drop"))
s.add(label("Drip", 960, 240, size=56), at=s.w("let's call it"))

s = S("p003")
for i in range(5):
    x = 610 + i * 175
    s.add(card(x - 65, 50, x + 65, 170, i + 1, 56), at=s.w("five questions", 0.2 * i))
T = Tower(380, GY, 240, 160, 250, 30)
s.add(T.frame(), ground(60, 1860, GY), at=0)
s.add(T.water(0.8, 1), at=0.2)
lv = T.level(0.8)
s.add(house(1460, GY, 340, 260, window=False), at=0.4)
s.add(shower(1390, 650), at=0.6)
s.add(drop(380, lv - 30, 24, "wave", anim=True), at=0.3, until=s.w("moves drip"))
route = [(380, lv - 30), (380, 820), (1340, 820), (1340, 520), (1390, 520), (1390, 600), (1440, 610), (1440, 720)]
s.add(dashed(route, "accent", 6), at=s.w("moves drip"), dur=3.0)
s.add(travel(route, 22, dur=3.4, trail=False), at=s.w("moves drip"))
s.add(label("your shower", 1460, 300), at=s.w("your shower"))
s.add(label("top of the tower", 380, 230), at=s.w("top of the tower"))

# ======================= FIVE QUESTIONS
QTEXT = {1: "No pump.\nSo what pushes?", 2: "Fuller =\nstronger shower?", 3: "Why not\njust pump?",
         4: "Why don't\nthey freeze?", 5: "NYC's wooden\nbarrels"}


def card_row(s, active):
    for i in range(5):
        x = 610 + i * 175
        s.add(card(x - 65, 50, x + 65, 170, i + 1, 56, width=12 if i + 1 == active else 7), at=0)
    x = 610 + (active - 1) * 175
    s.add(box(100, 240, 900, 700, width=9, **{"from": [x - 65, 50, x + 65, 170]}), at=0.1, dur=0.6)
    s.add(text(str(active), 160, 310, 80), at=0.6)
    s.add(text(QTEXT[active], 500, 480, 64), at=0.7)


s = S("p004")
card_row(s, 1)
tw, cy = ball_tower(1130, GY, 60, 170)
s.add(ground(980, 1840, GY), tw, at=s.w("a tank"))
s.add(shower(1480, 480), at=s.w("into your shower", -0.8))
s.add(man(1525, GY, 290, "shrug", "surprised"), at=s.w("into your shower", -0.6))
s.add(text("?", 1660, 380, 120), at=s.w("into your shower"))

s = S("p005")
card_row(s, 2)
gb = [circ(1400, 530, 100, width=8)] + [circ(1400 + dx * 1.4, 530 + dy * 1.4, 8, width=4) for dx, dy in
                                        ((-30, -30), (10, -40), (40, -10), (-40, 10), (0, 0), (25, 35), (-15, 40))]
s.add(ground(1000, 1840, GY), at=0.3)
s.add(gb, path([(1400, 630), (1380, 690), (1385, GY), (1415, GY), (1420, 690), (1400, 630)], "ink", 6),
      at=s.w("does a fuller"), until=s.w("giant golf balls", -0.4))
s.add(label("golf ball", 1400, 370), at=s.w("does a fuller"), until=s.w("giant golf balls", -0.4))
gt, cy = golf_tower(1400, GY, 140, 290)
s.add(gt, at=s.w("giant golf balls", -0.4))

s = S("p006")
card_row(s, 3)
tw, cy = ball_tower(1080, GY, 70, 200)
s.add(ground(960, 1860, GY), at=0)
s.add(tw, at=0.2)
s.add(pump(1260, GY, 0.8), at=s.w("if pumps"))
s.add(man(1380, GY, 280, "point_right"), at=s.w("if pumps"))
s.add(path([(1300, GY - 50), (1340, GY - 120), (1380 + 112, GY - 210)], "ink", 6), at=s.w("if pumps", 0.3))
s.add(house(1730, GY, 170, 130), at=s.w("skip it"))
from lib import pts as _p
hose = [(1492 + (1690 - 1492) * i / 12, 545 - 140 * math.sin(math.pi * i / 12 * 0.8) + 110 * (i / 12) ** 2) for i in range(13)]
s.add(dashed(hose, "accent", 6, on=16, off=12), at=s.w("straight to your tap"))
s.add(text("?", 1080, 300, 110), at=s.w("skip it"))

s = S("p007")
card_row(s, 4)
tw, cy = ball_tower(1400, GY, 120, 250)
s.add(ground(980, 1860, GY), at=0)
s.add(tw, at=0.2, until=s.w("giant ice cube", -0.3))
s.add(snow([(1100, 260), (1700, 320), (1240, 560), (1620, 640), (1080, 450), (1780, 500)]), at=s.w("freezing wind"))
s.add(snow([(1200, 200), (1560, 190), (1700, 420), (1110, 660)]), at=s.w("freezing wind", 0.8))
# ice cube on legs
cube = [box(1270, 250, 1530, 510, width=8), path([(1270, 250), (1320, 210), (1580, 210), (1530, 250)], "ink", 7),
        path([(1580, 210), (1580, 470), (1530, 510)], "ink", 7)] + ice_lines(1270, 1530, 250, 510)
s.add(cube, at=s.w("giant ice cube", -0.3))
for sx in (-1, 1):
    s.add(path([(1400 + sx * 90, 510), (1400 + sx * 150, GY)], "ink", 7), at=s.w("giant ice cube", -0.3))
s.add(text("?", 1700, 150, 110), at=s.w("giant ice cube"))

s = S("p008")
card_row(s, 5)
sky, roofs = skyline(1000, GY, [(110, 300), (90, 420), (130, 240), (100, 470), (120, 340), (90, 280), (110, 400)])
s.add(sky, at=s.w("new york"))
for i, (rx, ry, rw) in enumerate(roofs):
    if i in (0, 2, 4, 6):
        s.add(barrel(rx, ry, 44, 44, 14), at=s.w("wooden barrels", 0.15 * i))
rx, ry, rw = roofs[3]
s.add(barrel(rx, ry, 44, 44, 14, color="accent", width=6), at=s.w("its rooftops"))

# ======================= INTRO STING
s = S("p009")
s.add(sting())
