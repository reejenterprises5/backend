# Outline: How a touchscreen knows where you tapped (10 min)

## Title options
1. Why Your Phone Obeys a Sausage but Ignores Your Gloves (55 chars) - recommended. Concrete, funny, a real "wait, why?" and it is the sharp angle other explainers do not lead with.
2. Your Touchscreen Can't Feel Your Touch (38 chars) - states the twist as a claim; strong curiosity, no lie.
3. How a Touchscreen Knows Exactly Where You Tapped (49 chars) - plain search-friendly fallback.

(vidIQ title scoring was not available; titles are untested estimates. Owner should run a quick YouTube search for the exact title before locking.)

## Hook (first 10 s)
"You've tapped a touchscreen your whole life, but have you ever wondered how it knows exactly where your finger is? Most people think the screen feels the pressure of your press, but the reality is completely different."

(About 11 s at speed 0.85. Next line goes straight into the story: "Here's a clue. Put on thick gloves and it ignores you. Tap it with a sausage and it works.")

## The one thing we follow
One tiny packet of electric charge (glowing orange). It is sent along a wire in the glass, hops across a small gap to the next wire, and is counted. We follow it through every chapter: when the finger is far away, the packet arrives in full. When the finger is near, part of it gets pulled away, and the screen notices the packet came up short. Callback to Ep 2: charge is the same stuff that moves in a battery, just a far smaller amount.

## Twist (about 60% in)
The screen never feels a touch at all. Pressure is not what it measures. It measures a tiny change in an electric field, and your finger only matters because you are a conductor of electricity, mostly salty water. That is why a sausage works, a banana works, and a finger hovering a hair above the glass can register, while a gloved finger pressing hard does nothing.

## Payoff
"Your screen doesn't feel your touch. It feels you disturbing its electric field."

## Chapters
| # | Chapter | Covers | Min |
|---|---------|--------|-----|
| 1 | Hook + the puzzle | 3-beat hook. Gloves fail, sausage works. Promise: follow one packet of charge to find out why. | 1.0 |
| 2 | The old way: pressing | Resistive screens: two flexible layers pushed together, pressure picks the spot. Works with gloves and pens, but needs a firm press and is dull and bendy. Quick myth setup: "so surely phones still do this?" No. | 1.25 |
| 3 | Glass with a secret grid | Modern phones use projected capacitive touch. Thin see-through wires run in rows and columns under the glass, crossing like a net. Meet our orange charge packet sent along a row. A small amount hops across each crossing to the column (mutual capacitance) and is measured. | 1.75 |
| 4 | The tap | Finger near the crossing pulls away part of the field, so less charge reaches the column. The chip scans every crossing many times a second and finds the dip. Uses the strength of dips at neighbouring crossings to place the finger between wires (finer than the grid). Several fingers at once = several dips. | 2.0 |
| 5 | Twist: it can't feel touch | Why gloves fail (insulator, too far from the field). Why a sausage works (wet, conductive, big enough). Stylus with conductive tip vs ordinary pen. Hovering and "glove mode" (screen turns up sensitivity). Conductive-thread gloves. | 1.5 |
| 6 | When the screen is fooled | Water drops and rain bridge crossings and make ghost touches, because water conducts too. Phones fight it by changing how they scan, and sometimes lock up the screen. Same rule, different trouble. | 1.5 |
| 7 | Payoff + recap | Follow the packet one last time. Answer the hook in one line. Callback to batteries: charge again, just a whisper of it. Closing question for comments. | 1.0 |

Total: 10.0 min. Twist lands at about 6.0 min.

## Visual ideas
- A glass pane drawn as a grid of thin lines (rows and columns) with a small orange dot (the charge) sliding along a row and hopping the gap at a crossing.
- Side-by-side tap: bare finger vs gloved finger vs sausage hovering over the same crossing, with orange field lines that bend to the finger or stop short at the glove.
- Resistive screen as a two-layer sandwich being squished, shown briefly and then crossed out with the "it's not pressure" idea.
- A heat-map style grid where the crossing nearest the finger dips; a stickman reads the numbers and points at the spot between two lines.
- Raindrop on the glass making a false orange dip, with a stickman shrugging at a ghost tap.

## Risks / facts to verify
- Wording of the physics must stay correct. Mutual capacitance: charge couples from a drive line to a sense line at each crossing. A finger takes some of that field to ground through the body, so the coupled signal DROPS. Avoid saying "the finger steals the charge" without the "field/coupling" nuance; script as "pulls some away".
- Resistive vs projected capacitive: confirm that most current phones and tablets use projected capacitive, and that resistive survives in some older/industrial devices and cheap kiosks.
- Sausage and fruit: confirm they work because of water and salt content and being grounded enough through the hand or surroundings. Do not claim any food works on any phone.
- Hovering: some phones detect a finger a few mm above the glass; do not say all phones.
- Glove mode: some phones raise sensitivity (often via self-capacitance scanning); do not say thin gloves always fail. Thick insulating gloves fail.
- Sub-grid precision: describe as "estimating between lines from neighbouring signals", no specific numbers unless sourced.
- Water false touches: verify the explanation (water changes the coupling and can look like a finger); avoid claiming exact phone behaviour.
- Sausage joke tone: keep it light, no naming brands.
- Competition: web search earlier found only written explainers; a YouTube check of the exact title is still recommended (see ideas.md caveat).
