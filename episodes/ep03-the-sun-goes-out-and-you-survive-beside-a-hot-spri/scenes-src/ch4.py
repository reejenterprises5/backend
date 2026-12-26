"""Days 31 to 60: The Air That Nearly Kills You (p020-p026)."""
from lib import *

# ---- p020
s = S("p020", fade_in=0.5)
t, t2 = s.w("You tape"), s.w("By day forty-one")
s.add(indoors(LIT), bigdoor(1240, 1560), lamp(760, 170, 0, 1, True, 520, 0.4))
gaps = [(200, 330), (200, 560), (200, 760)]
stops = [s.w("You stuff"), s.w("with rags"), s.w("and candle wax")]
for (x, y), q in zip(gaps, stops):
    s.add(line([(150, y), (212, y)], "#120C09", 26))
    s.add([hwave(230, 520, y - 10, 9, ICE, 7, 2), hwave(240, 480, y + 16, 8, ICE, 6, 2)], until=q + 0.4)
    s.add(line([(150, y - 2), (182, y + 3), (212, y - 1)], "#B7A7C4", 34), at=q + 0.3, dur=0.3)
for a, b, x, y, p in ((None, stops[1], 460, 850, "point_left"), (stops[1], stops[2], 420, 850, "point_left"), (stops[2], t, 420, 850, "kneel")):
    s.add(you(x, y, 420, p, "none", flip=(p == "kneel")), at=a, until=b, dur=0.01)
s.add(hwave(1160, 960, 836, 8, ICE, 7, 2), until=t + 1.0)
s.add(tapes(1240, 1560), at=t, dur=1.4)
s.add(you(1040, 850, 420, "point_right", "none"), at=t, dur=0.01)
s.shot(t2, cutaway(loops=LOOPS3, end="#E07C46", tape=True, fx=False), glow(960, 640, 600, "#FFB060", 0.10))
tp = s.w("You're proud")
tw = s.w("and it's the warmest")
s.add(c_you(790, "walk", "smile", move={"to": [1010, 736], "start": t2 + 1.2, "end": tw}), until=tp).add(c_you(1010, "cheer", "smile"), at=tp, dur=0.01)
s.add(glow(960, 640, 640, "#FFB060", 0.2), at=tw, dur=1.5)
s.add(outside_fx())
s.day(("DAY 41", t2))

# ---- p021
s = S("p021")
t, t2 = s.w("That evening"), s.w("You lie down")
s.add(indoors(LIT), lamp(1160, 170, 0, 1, True, 560, 0.4), poolcorner())
s.add([mv([gaswave(x, 720, 170, 14)], (0, -120), i * 0.3, s.speech, False) for i, x in enumerate((280, 400, 520, 630))], at=0.2, dur=0.6)
s.add(you(1000, 850, 420, "think", "none"), until=t).add(you(1000, 850, 420, "shrug", "none"), at=t, dur=0.01)
s.add(dot(1450, 420, 130, "#232A3C"), line([(1470, 320), (1452, 390), (1402, 456), (1410, 480), (1460, 486)], INK, 11, round=18), at=t + 0.4)
s.add(cross(1450, 420, 84, "#F27C93", 14), at=s.w("has finally gone") - 0.2, dur=0.3)
s.shot(t2, indoors(DIM), lamp(560, 170, 0, 1, True, 460, 0.3), bigbunk(700, 1500, 640), you(1100, 640, 440, "lie", [["tired", t2], ["sleep", s.w("just to close")]]))
s.add({"type": "water", "xy": [-10, 640, 1930, 850], "level": [0.02, 0.55], "start": t2 + 0.2, "end": s.end, "color": GAS, "opacity": 0.42, "wave": 5})


# ---- p022
def nightroom(level, lamp_on=False):
    return [indoors(["#1B1715", "#2E2520"]), window(1100, 160, 1330, 370, 4), bigdoor(1500, 1780, 330, 850, True), bigbunk(300, 900, 640), table(1000, 1330, 700), radio(1165, 700, 0.95)]


def gaslayer(level, **kw):
    return {"type": "water", "xy": [-10, 600, 1930, 850], "level": level, "color": GAS, "opacity": 0.4, "wave": 5, **kw}


s = S("p022")
t, t2, t3 = s.w("It's Noor"), s.w("Your head"), s.w("Open the door")
s.add(nightroom(1), you(600, 640, 420, "lie", [["sleep", 0], ["pained", 1.8]]))
s.add(gaslayer(0.86))
pulse(s, 0.1, t, [waves(1290, 625), waves(1040, 625, -1)], 0.45, 0.25)
s.shot(t, split(["#1B1715", "#2E2520"], SLATE, tables=False, radios=False, ll=False))
s.add(table(90, 700, 700), radio(520, 700, 1.0), table(1030, 1330, 668), radio(1140, 668, 0.8), noor(1480, 850, 440, "think", "scared", flip=True), line([(1384, 520), (1384, 494)], "#39404F", 24), dot(1384, 486, 20, "#8FA0BC"))
s.add({"type": "water", "xy": [-10, 600, 952, 850], "level": 0.86, "color": GAS, "opacity": 0.4, "wave": 5})
pulse(s, t, t2, waves(645, 620, 1, 0.9), 0.45, 0.25)
s.shot(t2, nightroom(1), you(600, 829, 420, "sit", [["pained", t2], ["worried", s.w("You mumble")], ["scared", s.w("There's a pause")]]))
s.add(gaslayer(0.9))
s.add(line([(520, 330), (490, 300)], INK, 7), line([(600, 300), (600, 262)], INK, 7), line([(680, 330), (710, 300)], INK, 7), at=t2 + 0.2, until=s.w("There's a pause"))
s.shot(t3, nightroom(1), you(1000, 850, 420, "crawl", "pained", move={"by": [330, 0], "start": t3, "end": s.end}))
s.add(gaslayer(0.92))
pulse(s, t3, s.end, waves(1040, 625, -1), 0.4, 0.2)

# ---- p023
s = S("p023")
t, t2, t3 = s.w("The spring brings"), s.w("right up until"), s.w("The smell never")
s.add(night(690), house(700, 800, 1.7, True, True))
s.add(you(900, 800, 330, "crawl", "scared", move={"by": [330, 14], "start": 0.0, "end": 1.7}), until=1.8)
s.add(you(1330, 850, 350, "lie", "pained", flip=True), at=1.8, dur=0.01)
s.add([mv([steam(1040, 780, 170, 240, 74, 14, 0.5, 80, color=GAS)], (260, 0), 0, t, False), steam(900, 780, 120, 380, 60, 12, 0.4, 70, color=GAS, seed=6)])
s.shot(t, full(["#0A1022", "#131D38", "#0A0F1E"]), nose())
s.add([mv([hwave(330 + (i % 2) * 90, 640 + (i % 2) * 90, 420 + i * 70, 13, GAS, 9, 2)], (300, (2 - i) * 22), t + 0.2 + i * 0.2, t + 3.2 + i * 0.2, False) for i in range(5)], until=t2)
s.add([mv([hwave(330 + (i % 2) * 90, 640 + (i % 2) * 90, 420 + i * 70, 13, GAS, 9, 2)], (300, (2 - i) * 22), t2 + i * 0.15, s.end + 1, False) for i in range(5)], at=t2, dur=0.6)
s.add(text("hydrogen sulfide", 540, 270, 72), at=s.w("hydrogen"))
s.add(nose("#5C5F66"), at=s.w("it numbs"), dur=0.8)
s.add(plate(160, 214, 920, 326, "#101830"), text("smell gone = danger", 540, 270, 72, "#F6E27A"), at=t3, dur=0.3)
for e in s.els:
    if e.get("text") == "hydrogen sulfide":
        e["until"] = t3

# ---- p024
s = S("p024", fade_out=0.6)
t, t2 = s.w("It was only"), s.w("You didn't survive")
s.add(night(690, count=60), house(960, 790, 0.62, True))
random_ = __import__("random").Random(4)
for i in range(110):
    x, y = random_.uniform(20, 1900), random_.uniform(170, 680)
    if abs(x - 960) > 220 or y < 440:
        s.add(dot(x, y, random_.choice((5, 6, 8)), "#CFE6F8", fill_opacity=0.85), at=s.w("The world outside") - 1.2 + (i % 22) * 0.08, dur=0.3)
s.add(plate(640, 250, 1280, 350, "#0A1229"), text("plenty of oxygen", 960, 300, 68), at=s.w("still has oxygen"))
s.shot(t, night(690, count=60), [dot(random_.uniform(20, 1900), random_.uniform(170, 660), random_.choice((5, 6, 8)), "#CFE6F8", fill_opacity=0.85) for _ in range(90)])
s.add(rect(700, 420, 1220, 790, "#33241B"), rect(722, 442, 1198, 768, DIM), rect(722, 442, 1198, 768, "#8DB52E", opacity=0.62), poly([(670, 424), (960, 300), (1250, 424), (1250, 392), (960, 262), (670, 392)], "#D5E1F5"),
      bunk(830, 1090, 690, 766), you(960, 690, 230, "lie", "sleep"))
nt = [rect(250, 50, 1670, 262, "#1A1206", color="#F6E27A", width=8), text("REAL LIFE: NEVER SEAL A ROOM\nOVER A HOT SPRING", 960, 152, 74, "#F6E27A")]
s.shot(t2, indoors(DIM), glow(960, 560, 700, "#FFD080", 0.25), table(660, 1260, 760), radio(960, 760, 1.8))
s.add(nt, at=t2, dur=0.3)
pulse(s, s.w("because a radio"), s.end, [waves(1190, 650, 1, 1.3), waves(730, 650, -1, 1.3)], 0.5, 0.25)

# ---- p025
s = S("p025")
t1, t2, t = s.w("You put a tight"), s.w("and run a pipe"), s.w("Then you do")
s.add(cutaway(loops=LOOPS3, end="#E07C46", tape=False, fx=False))
s.add([mv([gaswave(x, 736, 70, 6, width=5)], (0, -40), i * 0.3, t1 + 1, False) for i, x in enumerate((545, 580, 615))], until=t1 + 0.7)
s.add(mv([rect(508, 728, 652, 742, "#8A7F78", color="#1E1A1C", width=3)], (0, 90), t1, t1 + 0.9), at=t1, dur=0.01)
s.els[-1]["points"] = [[x, y - 90] for x, y in s.els[-1]["points"]]
s.add(line(list(GASPIPE), "#56657F", 20), line(list(GASPIPE), "#20283A", 11), at=t2, dur=0.8)
s.add(flow([(545, 728), (545, 336)], "#4F6B1E", 9, speed=70, dash_color=GAS, dash=20, gap=26), at=t2 + 0.7, dur=0.8)
s.add(steam(545, 340, 40, 150, 22, 8, 0.5, 40, color=GAS), at=t2 + 1.3)
s.add(c_you(745, "stand", "none"), outside_fx())
s.shot(t, scene_wall())
c1, c2, c3 = s.w("You cut a hole"), s.w("and another"), s.w("and you let")
s.add(rect(1330, 262, 1480, 372, "#0B1226"), at=c1 + 1.0, dur=0.3).add(rect(1330, 690, 1480, 762, "#0B1226"), at=c2, dur=0.3)
P = [(-20, 810), (1330, 810)]
s.add(glowline(P, HEAT, 36, 30, 0.4), flow(P, HEAT, 34, speed=150))
s.add(rect(1130, 786, 1330, 850, "#6B4A34", color=DARKWOOD, width=6), rect(1130, 730, 1330, 788, "#7A573C", color=DARKWOOD, width=6), until=c3)
s.add(you(1230, 730, 400, "wave", "worried"), until=c3)
for i in range(6):
    dx = 18 if i % 2 else 0
    a, b = c1 - 0.3 + i * 0.3, c1 - 0.3 + (i + 1) * 0.3
    s.add(poly([(1306 + dx, 318), (1306 + dx, 300), (1400 + dx, 312), (1400 + dx, 322)], "#C7CEDB"), at=a, until=b, dur=0.01)
s.add(you(960, 850, 420, "stand", [["sad", c3]]), at=c3, dur=0.01)
s.add([mv([hwave(1060 + i * 10, 1290 + i * 10, 300 + i * 34, 12, HEAT, 9, 2)], (480, 0), c3 + i * 0.3, s.end + 0.6, False) for i in range(2)], at=c3)
s.add([mv([hwave(1130 + i * 10, 1330 + i * 10, 290 + i * 40, 12, HEAT, 9, 2)], (420, -10), c3 + 1.6 + i * 0.3, s.end + 1.2, False) for i in range(2)], at=c3 + 1.6)
s.add({**flow([(1900, 726), (1300, 726), (1050, 740)], ICE, 12, "#E9A877", 160), "round": 40}, at=c2 + 0.5, dur=1.2)

# ---- p026
s = S("p026", fade_out=0.6)
t, t2 = s.w("You scratch"), s.w("You think you're")
s.add(indoors(["#3B2F2A", "#5A4738"]), lamp(560, 170, 0, 1, True, 520, 0.4), window(1300, 190, 1560, 430, 5), you(960, 850, 420, "stand", [["none", 0], ["smile", s.w("and you can")]], coat=MYCOAT))
s.add(steam(1010, 470, 90, 150, 30, 7, 0.4, 45))
s.shot(t, indoors(["#5A3E28", "#6B4A30"]), lamp(560, 170, 0, 1, True, 520, 0.4), bigbunk(1080, 1720, 640), you(700, 850, 420, "point_right", "none", coat=MYCOAT), line([(866, 535), (900, 528)], "#C7CEDB", 9))
for i in range(5):
    s.add(line([(920 + i * 34, 520 - (i % 2) * 14), (944 + i * 34, 548)], "#F0DDB8", 6), at=t + 0.3 + i * 0.32, dur=0.25)
back, a, b = wallwords()
s.shot(s.w("Whatever comes", -0.3), back)
s.add(a, at=s.w("Whatever comes"), dur=0.9).add(b, at=s.w("has to be able"), dur=0.9)
s.shot(t2, cutaway(loops=LOOPS3, end="#E07C46", lid=True, vent=True, text_=True, people=[c_you(1040, "stand", "none", coat=MYCOAT)]))
s.day(("DAY 60", t2))
