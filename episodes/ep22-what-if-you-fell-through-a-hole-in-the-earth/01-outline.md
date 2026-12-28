# Outline: What If You Fell Through a Hole in the Earth? (Short, about 55 s)

## Short setup (owner to confirm)
- Format: YouTube Short, vertical 1080x1920 (assumed from recent episodes; the owner may change it)
- Reference look: usual Shorts look (flat outlined cartoons, beanie kid, up to 3 NASA photos, dark subtitles with a light outline, no 3D). Reference video: owner to confirm
- Voice: ElevenLabs Adam. Owner to confirm (about 680 credits)
- CTA line: yes, "If that surprised you, like, comment, and subscribe for more."
- Length: 9 lines, 121 words, estimate about 52 s. Ep21 ran 3.3 s over its estimate, so expect about 55 s

## Title options
1. **What If You Fell Through a Hole in the Earth?** (45) - recommended: the owner's own question, in the words people search for
2. You'd Fall Through the Earth in 38 Minutes (42) - leads with the number, but gives part of the answer away
3. Falling Through the Earth: Where Would You Stop? (48) - points straight at the myth

(No vidIQ scores: no credit-costing tools used.)

## Hook (about 12.5 s)
"You've jumped your whole life, but have you ever wondered what happens if you fall through the Earth? Many think you'd stop at the center, but the reality is completely different."

Myth tested: you'd stop at the center. The other common guess, flying out of the far side, is also wrong, and line 7 answers it in passing.

## The one thing we follow
The **orange DOWN arrow** from Ep15, travelling beside the falling kid. It always points toward the Earth's center and shows gravity's pull. It keeps its length for the first half of the way down, shrinks to a dot at the center, then grows back **pointing the other way**. That flip is the story in one picture.

**Position:** the kid falls in the middle, the arrow sits left of him at about x 230, y 600-1050. It never enters the subtitle area (y 1400-1540) or the right-hand button strip.

## Beats
Draft lines only; the scriptwriter polishes them. Seconds are estimates (154 words a minute plus about 0.5 s per line gap).

| # | Draft line | Sec | What moves |
|---|---|---|---|
| 1 Hook | You've jumped your whole life, but have you ever wondered what happens if you fall through the Earth? Many think you'd stop at the center, but the reality is completely different. | 12.6 | The kid jumps on the ice from the first frame. On "fall", a hole opens and he drops in, arrow beside him. Cut to a sliced-open Earth with a "STOP HERE?" sign at the center, crossed out on "completely" |
| 2 The hole | Imagine a hole from pole to pole, with no air or heat. | 5.2 | The tunnel draws itself through the Earth, top to bottom. Label: "IMAGINE" |
| 3 Why the poles | Anywhere else, Earth's spin pushes you into the wall. | 4.0 | The Earth spins; a second tunnel, side to side, turns with it and the kid bumps into its wall |
| 4 The fall | One minute in, you're past two thousand kilometers an hour. | 4.4 | The tunnel walls rush upward past the kid. Speed counter climbs to "2,000 KM/H" |
| 5 Center | At the center, gravity's pull is zero, but you're at top speed, about thirty-six thousand. | 6.4 | Rock changes from brown to red to pale yellow. The arrow shrinks to a dot. Counter hits "36,000 KM/H" |
| 6 **Twist** | So you shoot past. Now down is behind you, slowing you. | 4.8 | The kid flies through the dot. The arrow grows back, flipped, and the counter drops |
| 7 Other side | After thirty-eight minutes, you reach the other side and stop. | 4.4 | The kid's head rises just over the far rim and hangs still beside a surprised penguin. Label: "38 MINUTES" |
| 8 **Payoff** | Then you fall back. With no air, you'd swing pole to pole forever. | 5.6 | He drops away again. Wide view: a small kid swings end to end through the whole Earth, over and over. Headline "FOREVER" |
| 9 CTA | If that surprised you, like, comment, and subscribe for more. | 4.4 | He pops up at the rim, waves, and three buttons pop on their words (LIKE and COMMENT white, SUBSCRIBE orange) |

Total: 121 words, about 52 s.

## Twist (starts about 33 s, 63%)
You reach the center at top speed, with nothing there to stop you. Then "down" flips and points behind you.

## Payoff
"With no air, you'd swing pole to pole forever."

## Visual ideas
- Signature picture: the sliced-open Earth with the pole-to-pole tunnel (lines 2, 3 and 8).
- Side view inside the tunnel: the kid stays mid-frame while the wall scrolls, so the falling feels fast and is cheap to render.
- **Keep the camera the same way up throughout.** The kid keeps moving down the screen after the center while the arrow points up. At the far rim, turn the view over once so he comes up feet first beside the penguin.
- Photos, at most 3: NASA's Apollo 17 Blue Marble (lines 2 and 8; page says "Image Credit: NASA": Read [1]), a NASA polar ice photo (lines 1 and 9; www.nasa.gov has an Antarctic sea ice page: Search [2], check its credit). The rest is drawn.
- Reuse from `pipeline/cartoon.py`: kid, arrow, cross, tag, headline, button. Likely new: sliced Earth, scrolling tunnel, speed counter, penguin.
- Orange is for the arrow (plus the usual button). Color the hot layers brown, red and pale yellow, never orange.
- Optional small label in line 2: "DEEPEST REAL HOLE: 12 KM".

## Different from earlier Shorts
- Ep18 followed a water drop into cracks and back out of volcanoes. Here nothing leaks and no water moves.
- Ep15 used the arrow to show that down differs from place to place. Here one arrow flips in the middle of one trip.

## Facts to verify
"Read" = opened directly. "Search" = seen only in search results. "Calculated" = our own calculation, from the standard layered model of the Earth's density (PREM).

| Claim | Status | Basis | Fallback line |
|---|---|---|---|
| Many think you'd stop at the center | Not measured | No survey found. Keep "many", never "most". It is also **true if there is air**: drag would leave you floating at the center: Search [3]. So "no air" must stay in the script | "You might think you'd stop at the center" |
| Other side after 38 minutes | Read + Calculated | 38 min 11 s with the Earth's real layers, 42 min 12 s if it were equally dense throughout: Read [4]. Ours: 38.2 and 42.2 min | none |
| Top speed about 36,000 km/h, at the center | Calculated only | Ours: 35,700 km/h (9.9 km/s). The often-quoted 28,400 km/h (7.9 km/s) belongs to the equally dense Earth and its 42 minutes. Do not mix the two. Paper [4] gives no center speed for the real Earth, only "near 8 km/s" for the simple one | "faster than thirty thousand kilometers an hour" |
| Past 2,000 km/h after one minute | Calculated | 9.8 m/s² for 60 s = 2,120 km/h; no air | none |
| Gravity's pull is zero at the center | Standard physics | The Earth pulls equally from every side: Search [5] | none |
| Earth's spin pushes you into the wall, except pole to pole | Search + Calculated | Alaska Science Forum says this only works pole to pole: Search [6]. Ours, for an equator tunnel: about 50 m sideways after one minute, so any normal-width hole fails | "Anywhere else, Earth's spin would bump you into the wall." |
| Swing forever | Ideal case | Follows from having no air and no friction. "With no air" must stay | "you'd keep swinging back and forth" |
| Deepest real hole, 12 km (label only) | Search | Kola, Russia: 12,262 m, about 23 cm wide [7]. Longer holes exist, but none goes deeper | drop the label |

Wording limits
- **Gravity on the way down:** never say it is strongest at the center, or that it fades steadily. In the real Earth it stays about the same, rises slightly (9.8 to about 10.7 m/s², our calculation) at the top of the core, 2,900 km down, and only then falls to zero. The arrow must match this.
- **Weightless:** do not say you become weightless at the center. With no air you feel weightless for the whole fall. What reaches zero at the center is gravity's pull.
- **"Stop" at the far side** means for an instant. "Never shoots out" holds for a round Earth. In reality the South Pole's ice is about 2.8 km above sea level while the North Pole is sea ice over ocean, so starting in the north you would stop short of the southern surface. That is why line 7 says "the other side", not "the South Pole". Draw the Earth as a smooth ball.
- 38 minutes is one way. There and back is about 76.
- Such a tunnel cannot be built (heat, pressure, molten rock). "Imagine" covers this.

## Sources
1. https://www.nasa.gov/image-article/blue-marble-view-from-apollo-17/
2. https://www.nasa.gov/image-article/antarctic-sea-ice (search results only)
3. https://wtamu.edu/~cbaird/sq/2013/10/04/what-would-happen-if-you-fell-into-a-hole-that-went-through-the-center-of-the-earth/ (search results only)
4. Klotz 2015, The Gravity Tunnel in a Non-Uniform Earth: https://arxiv.org/abs/1308.1342
5. https://hyperphysics.gsu.edu/hbase/Mechanics/earthole.html (search results only; page blocked here)
6. https://www.gi.alaska.edu/alaska-science-forum/cannon-ball-express-0 (search results only; page blocked here)
7. https://en.wikipedia.org/wiki/Kola_Superdeep_Borehole (search results only)

Pole heights are from general knowledge; the fact-checker should confirm them.
