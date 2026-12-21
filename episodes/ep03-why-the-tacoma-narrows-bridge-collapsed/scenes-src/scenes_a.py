"""Chapters 1-2: hook, and a town on the wrong side of the water (p001-p011)."""
from common_ep import *  # noqa

# ======================= CH1 HOOK
s = S("p001")
t_q = s.w("have you ever wondered")
t_myth = s.w("most people think")
t_name = s.w("its name was")
small = Bridge(700, 1300, 560, 330, 220)
s.add(guide("wave"), at=0, until=t_myth)
s.add(small.towers(), small.main_cable(), small.side_cables(), small.hangers(9), small.water(), at=0, until=t_myth, dur=0.8)
s.add(small.deck(), at=0.2, until=t_myth)
s.add(ribbon(480, 1520, 560, 0, cars=[0.1], car=90, car_speed=0.07, width=10, still=False), at=0.6, until=t_myth)
s.add(text("?", 1000, 190, 220, "ink"), at=t_q + 0.6, until=t_myth)
s.add(label("tore itself apart?", 1000, 830 - 30), at=s.w("tore itself apart"), until=t_myth)
s.add(guide("think"), at=t_myth, until=t_name)
s.add(wind(560, 900, [400, 470, 540], width=8, head=28), at=t_myth + 0.3, until=t_name)
s.add(label("wind", 730, 330), at=t_myth + 0.5, until=t_name)
s.add(metronome(1220, 620, 260, amp=28, period=1.4), at=s.w("matched its rhythm"), until=t_name)
s.add(label("rhythm", 1220, 300), at=s.w("matched its rhythm", 0.3), until=t_name)
s.add(text("=", 1010, 470, 110), at=s.w("matched its rhythm", 0.5), until=t_name)
s.add(stamp(960, 760, "MYTH?", size=64), at=s.w("completely different"), until=t_name)
s.add(guide("point_right"), at=t_name)
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.hangers(), GB.side_decks(), GB.water(), at=t_name, dur=0.8)
s.add(ribbon(GB.tx0, GB.tx1, GB.y - 14, 34, mode="stand", waves=2, period=4.5, width=8, still=False),
      ribbon(GB.tx0, GB.tx1, GB.y + 14, 34, mode="stand", waves=2, period=4.5, phase=180, width=8), at=t_name, dur=0.8)
s.add(spark(960, 560, 34), at=s.w("washington state"))
s.add(label("Tacoma Narrows, 1940", 960, 150), at=s.w("nineteen forty"))

s = S("p002")
t_tw = s.w("she began to twist")
s.add(guide("stand"), at=0)
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.side_decks(), GB.water(), at=0, until=t_tw, dur=0.6)
s.add(GB.ribbon(40, waves=1.5, period=3.2, cars=[0.25], car=80, width=10), at=0.2, until=s.w("for four months"))
s.add(label("Galloping Gertie", 1300, 150), at=s.w("galloping gertie"), until=t_tw)
s.add(GB.ribbon(48, waves=1.5, period=3.2, cars=[0.2, 0.55], car=80, car_speed=0.05, width=10),
      at=s.w("for four months"), until=t_tw)
s.add(man(1700, 900, 220, "cheer"), at=s.w("drivers came"), until=t_tw)
s.add(label("for the ride", 1700, 590), at=s.w("just to ride", 0.2), until=t_tw)
s.add(wind(380, 760, [120, 175], "ink", 6, 20), at=s.w("steady wind"), until=t_tw)
s.add(label("steady wind", 570, 240), at=s.w("steady wind", 0.3), until=t_tw)
s.add(guide("point_right"), at=t_tw)
s.add(deck(1000, 480, 620, 50, amp=22, period=4.0, centre=True), at=t_tw)
s.add(spark(1000, 480, 30), at=s.w("never stopped", -0.4))
s.add(label("seen from the end", 1000, 200), at=t_tw + 0.4)

s = S("p003")
t_why = s.w("why it isn't")
t_ev = s.w("why every big")
s.add(guide("point_right"), at=0)
c1, c2, c3 = (720, 460), (1150, 460), (1580, 460)
s.add(card(*c1, 340, 300), at=s.w("real reason"))
s.add(path([(600, 430), (700, 430)], "ink", 9), path([(740, 470), (840, 520)], "ink", 9), at=s.w("real reason", 0.3))
s.add(arrow((720, 420), (720, 560), width=6, head=22), at=s.w("gertie fell"))
s.add(wave_marks(720, 580, 3, 50, 20, "ink"), at=s.w("gertie fell"))
s.add(card(*c2, 340, 300), textbook(1150, 470, 200, 150), at=t_why)
s.add(text("?", 1270, 380, 110, "ink", allow_overlap=True), at=s.w("learned in school"))
s.add(card(*c3, 340, 300), bridge_icon(1580, 510, 260, 140), at=t_ev)
s.add(label("built differently", 1580, 700), at=s.w("built differently"))

s = S("p004")
t_sea = s.w("to the bottom")
t_sp = s.w("watch this little")
s.add(guide("stand"), at=0)
s.add(path([(520, 260), (1400, 220), (1440, 560), (560, 600), (520, 260)], "ink", 8, dur=0.6), at=0)  # drawing board
s.add(path([(640, 400), (1300, 380)], "ink", 9, dur=1.6), at=s.w("let's follow"))
s.add(path([(1300, 380), (1318, 336), (1490, 170), (1520, 200), (1346, 362), (1300, 380)], "ink", 7, dur=0.4),
      path([(1318, 336), (1346, 362)], "ink", 5, dur=0.2), at=s.w("let's follow"))  # pencil
s.add(label("Gertie", 1150, 330), at=s.w("gertie herself"))
s.add(water(470, 1500, 700, rows=1), at=t_sea - 0.4)
s.add(path([(980, 400), (1020, 560), (1080, 700), (1140, 800)], "muted", 5, dur=1.0), at=t_sea)
s.add(path([(600, 840), (1350, 836)], "ink", 8), path([(1100, 830), (1200, 812)], "ink", 9), at=t_sea + 0.5)
s.add(label("seabed", 1520, 820), at=t_sea + 0.7)
s.add(spark(900, 393, 44), at=t_sp + 0.3)
s.add(label("energy", 900, 170, to=(900, 335), color="accent"), at=s.w("it's energy"))
s.add(guide("point_right"), at=t_sp)

# ======================= CH2 MAP 1
s = S("p005")
s.add(guide("point_right"), at=0)
s.add(map1(1.6), at=0.3)
s.add(text("Puget Sound", 978, 150, 38, "muted"), at=s.w("this is puget"))
s.add(wave_marks(960, 400, 1, 50), wave_marks(700, 785, 3, 50, 40), at=s.w("this is puget", 0.5))
s.add(town(SEATTLE, "Seattle"), at=s.w("this is puget", 1.0))
s.add(town(TACOMA, "Tacoma"), at=s.w("city of tacoma"))
s.add(label("Kitsap Peninsula", 560, 420), at=s.w("kitsap peninsula"))
s.add(town(GIG, "Gig Harbor", "left"), at=s.w("gig harbor"))

s = S("p006")
# close-up of the Narrows: west shore left, east shore right
WS = [(820, 60), (840, 200), (860, 330), (880, 470), (870, 600), (850, 760)]
ES = [(1110, 60), (1090, 200), (1060, 330), (1040, 470), (1060, 600), (1080, 760)]
s.add(guide("stand"), at=0)
s.add(path(WS, "ink", 8, dur=1.0), path(ES, "ink", 8, dur=1.0), at=0)
s.add(label("the Narrows", 960, 820), at=s.w("called the narrows"))
s.add(circ(960, 420, 170, width=5, color="muted"), at=s.w("called the narrows"), until=s.w("but the water"))
s.add(man(600, 520, 220, "wave"), man(1340, 520, 220, "wave", flip=True), at=s.w("clearly see"))
s.add(path([(420, 525), (780, 525)], "ink", 6), path([(1150, 525), (1520, 525)], "ink", 6), at=s.w("clearly see"))
for i, x in enumerate((920, 1000)):
    s.add(path([(x + 12 * math.sin(k / 3), 120 + k * 40) for k in range(15)], "ink", 5, dur=0.8),
          arrow((x, 700), (x, 760), width=5, head=20), at=s.w("tides rush", 0.2 * i), until=s.w("and the wind"))
s.add(label("fast tides", 1340, 200), at=s.w("tides rush"), until=s.w("and the wind"))
s.add(wind(960, 960, [], "ink"), at=0)
s.add(arrow((900, 120), (930, 700), "ink", 6, 22), arrow((960, 100), (960, 720), "ink", 6, 22),
      arrow((1020, 120), (1000, 700), "ink", 6, 22), at=s.w("and the wind"))
s.add(label("strong wind", 1340, 200), at=s.w("funnels down"))
s.add(text("wall of water", 960, 880 - 40, 1, "bg"), at=0)  # (placeholder removed below)
s.els = [e for e in s.els if not (e["type"] == "text" and e["text"] == "wall of water") and
         not (e["type"] == "arrow" and e["from"] == e["to"])]
s.add(man(600, 520, 220, "shrug", "none"), man(1340, 520, 220, "shrug", "none", flip=True), at=s.w("a wall of water"))

s = S("p007")
s.add(map1(0.6), at=0)
s.add(town(GIG, "Gig Harbor", "left"), town(TACOMA, "Tacoma"), at=0.2)
s.add(man(150, 900, 260, "think", "none"), car(320, 900, 170), at=0.4)
s.add(clockface(150, 520, 48), at=s.w("you had two"))
s.add(dashed((900, 580), (1000, 580), 14, 10, "ink", 5), at=s.w("wait for a ferry"))
s.add(path([(930, 560), (970, 560), (962, 572), (938, 572), (930, 560)], "ink", 5), path([(950, 560), (950, 540)], "ink", 4),
      at=s.w("wait for a ferry"))
s.add(label("ferry", 1180, 520, to=(975, 560)), at=s.w("cross the water"), until=s.w("long drive"))
ROAD = [(1080, 700), (1110, 790), (1060, 856), (880, 866), (650, 866), (470, 848), (440, 790), (500, 720), (640, 682),
        (780, 655), (880, 625)]
s.add(dashed_poly(ROAD, dash=18, gap=12, width=6), at=s.w("long drive"), dur=0.2)
s.add(label("the long way round", 1450, 800), at=s.w("all the way"))

s = S("p008")
t_sh = s.w("and plans were shelved")
s.add(guide("stand"), at=0)
s.add(path([(520, 640), (1100, 640)], "ink", 10), path([(560, 640), (560, 860)], "ink", 8), path([(1060, 640), (1060, 860)], "ink", 8), at=0)
for i in range(5):
    y = 610 - i * 46
    s.add(path([(640 + 10 * (i % 2), y), (980 + 10 * (i % 2), y)], "ink", 40, dur=0.2), at=s.w("plans were drawn", 0.4 * i),
          until=t_sh + 0.5 + 0.6 * i)
    s.add(path([(640 + 10 * (i % 2), y), (980 + 10 * (i % 2), y)], "bg", 26, dur=0.2), at=s.w("plans were drawn", 0.4 * i + 0.05),
          until=t_sh + 0.5 + 0.6 * i)
s.add(path([(1240, 300), (1760, 300)], "ink", 9), path([(1260, 300), (1290, 330)], "ink", 6), path([(1740, 300), (1710, 330)], "ink", 6), at=0.4)
for i in range(5):
    x = 1300 + i * 95
    s.add(circ(x, 262, 32, width=7), circ(x, 262, 10, width=5), at=t_sh + 0.6 + 0.6 * i)
s.add(man(1180, 860, 260, "point_left", "none"), at=t_sh)
s.add(stamp(1500, 130, "SHELVED", size=52), at=t_sh + 0.3)
s.add(label("dust", 1500, 380), at=s.w("the gap was"), until=s.w("nobody could"))
s.add(path([(1300, 345), (1310, 352)], "muted", 4), path([(1450, 350), (1462, 356)], "muted", 4), at=s.w("the gap was"))
# empty wallet
s.add(path([(1330, 620), (1470, 640), (1470, 780), (1330, 760), (1330, 620)], "ink", 8), at=s.w("nobody could find"))
s.add(path([(1470, 640), (1610, 620), (1610, 760), (1470, 780)], "ink", 8), at=s.w("the money"))
s.add(path([(1355, 660), (1445, 672)], "muted", 5), path([(1495, 672), (1585, 660)], "muted", 5), at=s.w("the money", 0.2))
s.add(label("empty wallet", 1470, 850), at=s.w("pay for it"))

s = S("p009")
t_pwa = s.w("public works")
t_catch = s.w("there was a catch")
s.add(box(560, 130, 900, 240, "1930s", size=64), at=0)
for i in range(4):
    x = 520 + i * 120
    s.add(man(x, 860, 230, "stand", "none", wear="cap"), at=0.3 + 0.3 * i)
    s.add(box(x + 30, 760, x + 70, 790, width=5, allow_overlap=True), at=0.5 + 0.3 * i)
s.add(label("the Great Depression", 760, 330), at=s.w("great depression"), until=t_pwa)
s.add(man(1220, 860, 300, "point_right", wear="hat"), at=s.w("federal government"))
s.add(moneybag(1500, 560, 1.0), at=s.w("paying for big"))
s.add(label("PWA", 1500, 360), at=t_pwa)
s.add(box(1640, 640, 1800, 720, "$ ?", size=44), path([(1590, 560), (1640, 650)], "ink", 4), at=t_catch)
s.add(tick(1720, 790, 36, "ink", 9), at=s.w("price had to be"))

s = S("p010")
s.add(map1(0.6), town(TACOMA, "Tacoma"), at=0)
s.add(guide("stand"), at=0)
s.add(town(BREM, "Bremerton", "left"), at=s.w("bremerton"))
ax, ay = BREM[0] + 60, BREM[1] + 40
s.add(path([(ax, ay - 34), (ax, ay + 20)], "ink", 6), path([(ax - 22, ay - 20), (ax + 22, ay - 20)], "ink", 5),
      path([(ax - 26, ay + 2), (ax - 18, ay + 22), (ax, ay + 28), (ax + 18, ay + 22), (ax + 26, ay + 2)], "ink", 6),
      at=s.w("navy yard"))
s.add(label("Navy Yard", 620, 520), at=s.w("navy yard"))
SHIP = [(1260, 440), (1600, 440), (1560, 500), (1300, 500), (1260, 440)]
s.add(path(SHIP, "ink", 7), path([(1380, 440), (1380, 400), (1460, 400), (1460, 440)], "ink", 6),
      path([(1420, 400), (1420, 360)], "ink", 5), at=s.w("warships"))
s.add(wave_marks(1430, 525, 3, 60, 30), at=s.w("warships"))
s.add(dashed_poly([TACOMA, (945, 600), (850, 500), (BREM[0] + 14, BREM[1] + 12)], dash=20, gap=12, width=7),
      at=s.w("faster road"), dur=0.15)
s.add(guide("point_right"), at=s.w("looked very useful"))

s = S("p011")
t_board = s.w("as a line")
s.add(guide("stand"), at=0)
s.add(map1(0.4), at=0, until=s.w("one of the longest"))
s.add(path([(860, 460), (1060, 460)], "ink", 70, dur=0.4), path([(860, 460), (1060, 460)], "bg", 54, dur=0.4),
      circ(860, 460, 36, width=8), at=s.w("as cheaply"), until=s.w("that is where"))
s.add(text("one of the longest bridges", 960, 200, 56), at=s.w("one of the longest"), until=s.w("that is where"))
s.add(path([(480, 300), (1480, 260), (1520, 700), (520, 740), (480, 300)], "ink", 8, dur=0.6), at=s.w("that is where"))
s.add(path([(700, 560), (700, 380)], "ink", 8), path([(1300, 545), (1300, 365)], "ink", 8), at=s.w("really begins"))
s.add(path(sag((700, 380), (1300, 365), 140), "muted", 5), at=s.w("really begins", 0.3))
s.add(path([(620, 560), (1380, 545)], "muted", 9, dur=1.4), at=t_board)
s.add(label("Gertie", 1000, 630), at=s.w("drawing board", -0.3))
