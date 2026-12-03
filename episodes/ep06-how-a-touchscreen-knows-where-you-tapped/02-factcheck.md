# Fact-check: ep06 "Why Your Phone Obeys a Sausage but Ignores Your Gloves"

**Summary: 26 claims checked, 2 fixed, 2 CHECK items for the owner (plus one optional minor note), 22 OK.**

Note: prep_script.py could not be re-run in this session (no shell tool). Re-run `python3 pipeline/prep_script.py ep06-how-a-touchscreen-knows-where-you-tapped` before the next step.

Source note: en.wikipedia.org was blocked in this session, so sources are limited to the web search results below (Mouser application note, Newhaven Display app note TPcompare) plus standard textbook knowledge (marked "general knowledge"). The owner or a later pass should confirm the "general knowledge" rows against a standards or university source if they want them cited.

Sources:
- Mouser, Resistive and Capacitive Touch Technology: https://www.mouser.com/applications/touch_touchscreen_technology/
- Newhaven Display, touch panel comparison: https://newhavendisplay.com/content/app_notes/TPcompare.pdf

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | Hook | Touchscreens do not work by feeling pressure (modern phones) | OK (simplified) | Mouser | - |
| 2 | Resistive | Resistive screens are a sandwich of layers a small gap apart that touch when pressed | OK | Mouser | - |
| 3 | Resistive | "Two flexible layers": in practice the top is a flexible film and the bottom is usually rigid | FIX (applied) | general knowledge | "Two thin layers sat a hair apart" |
| 4 | Resistive | Works with gloves, pens, a sausage; needs firm press | OK | Mouser (resistive works with gloved hands) | - |
| 5 | Resistive | "feels like poking a wet sponge", "looks a little dull" | OK (opinion/joke) | - | - |
| 6 | Resistive | Extra layers make the screen "a little dimmer and softer" | OK | Mouser (about 80 percent transmission); Newhaven (about 75 percent resistive vs about 82 percent capacitive) | Keep "a little dimmer"; do not give a number |
| 7 | Resistive | Resistive still found in older devices and cheap kiosks/machines | OK | Mouser, general knowledge | - |
| 8 | Not pressure | "Your phone has no idea how hard you pressed at all" | FIX (applied) | general knowledge: some phones did measure force (Apple 3D Touch/Force Touch, some Huawei models), and styluses report pressure. Phones can also infer a rough press from contact area. | "for finding your finger, your phone has no idea how hard you pressed at all" |
| 9 | Grid | Fine, see-through wires in rows and columns that do not touch, with a gap at each crossing | OK (simplified; real layers are separated by thin insulator) | Mouser | - |
| 10 | Pip | Charge on one wire sets up an electric field that reaches the next wire, so some signal arrives on the other side | OK | Mouser (capacitor at each row/column intersection) | - |
| 11 | Pip | Pip "hops the gap" as a packet of charge | CHECK | Real mechanism is capacitive coupling (field), not charge jumping. The script's own note calls Pip a stand-in for the coupled signal. | Optional: "Think of Pip as a little packet of signal" in the "Now meet our traveller" line. Visuals can stay. |
| 12 | Projected capacitive | "Almost every modern phone and tablet uses projected capacitive" | OK | Mouser; general knowledge | Keep "almost every" |
| 13 | Projected capacitive | Rows are driven one at a time, columns are checked | OK | Mouser (mutual capacitance scan) | - |
| 14 | Chip | The controller chip does the sensing; "Chip" is the real term | OK | general knowledge ("touch controller IC") | - |
| 15 | Tap | Finger is a conductor; field is pulled into it; signal at the column drops | OK | Mouser: finger changes the local field and reduces mutual capacitance. Script says "pulls the field away", never "steals charge". | - |
| 16 | Tap | A feather-light tap and a hard one look identical | OK (simplified; very light hover or touch size can change the reading slightly) | general knowledge | - |
| 17 | Scan | Chip scans every crossing, "many times a second" | OK | general knowledge (typically tens to hundreds of scans per second); no number used | Keep "many times a second" |
| 18 | Position | Finger spans several crossings; comparing dips gives a position between wires | OK | general knowledge (interpolation / centroid) | - |
| 19 | Multi-touch | Several fingers give several dips; this is how pinch-to-zoom works | OK | Mouser (multi-touch tracked) | - |
| 20 | Twist | Finger counts because it conducts; "mostly salty water" | OK (simplified) | general knowledge | - |
| 21 | Gloves | Thick glove is an insulator and keeps the finger too far away; thin gloves can work | OK | Search results: light gloves can work, thick/insulating ones block | - |
| 22 | Sausage | Wet, salty, held by a hand, so it works like a finger; not every food works on every phone | OK | general knowledge; script already hedges | - |
| 23 | Stylus/hover/glove mode | Capacitive stylus has a conductive tip, a normal pen does nothing; hover works on some phones; glove mode on some phones; conductive-thread gloves work | OK | general knowledge; script says "some phones" | Optional: "a simple stylus" because active styluses also exist |
| 24 | Water | Drops cause false touches; wet fingers or a water film smear the signal across crossings; phones use different scanning or lock the screen | OK | general knowledge | - |
| 25 | Battery callback | "A battery moves a huge crowd of charge to power your phone" | CHECK | A battery drives a current through the circuit. The charge already sits in the wires, so "moves" is fine, but "a huge crowd of charge" is loose. It is a joke-level simplification and consistent with the ep02 batteries episode. | Optional: "A battery keeps a huge crowd of charge flowing to power your phone" |
| 26 | Callback | An earlier "batteries episode" exists | OK | episodes/ep02-how-batteries-work | - |

## For the owner (CHECK)
1. Row 11: Pip as a hopping packet of charge versus a stand-in for the coupled signal. Keep for story, or soften the single line?
2. Row 25: "huge crowd of charge" wording. Keep or use the suggested line?
3. Row 23 (minor, optional): "a proper stylus has a conductive tip" leaves out active styluses.

## Edits applied to 02-script.md
- Row 3: "Two flexible layers" became "Two thin layers".
- Row 8: added "for finding your finger," to the "no idea how hard you pressed" line.
