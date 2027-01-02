---
name: stickman-visuals
description: Step 5 - design scenes.json for every paragraph in the channel's stickman style (off-white, black ink, orange spark) or the vertical Shorts cartoon look (photo background, outlined cartoons), timed to the final voice, check layouts with sample frames, and render. Includes the full scene element reference. Use after the voice preview is approved.
---

# Stickman visuals (step 5)

## 0. Time to the FINAL voice (never a placeholder)
```bash
python3 pipeline/state.py EP require voice_preview
python3 pipeline/build_timing.py EP          # -> work/timing.json
python3 pipeline/state.py EP step visuals running
```

## 1. Write `EP/scenes.json`
One key per paragraph id (`p001`...), read the `visual` field in `script.json`.
```json
{"p001": {"elements": [
  {"type": "stickman", "x": 640, "y": 880, "h": 380, "pose": "think", "at": 0},
  {"type": "spark", "x": 1200, "y": 480, "r": 60, "at": "40%"},
  {"type": "label", "text": "electron", "x": 1200, "y": 330, "to": [1200, 430], "at": "word:9"}
]}}
```
Canvas 1920x1080. Keep everything inside x 40-1880, y 40-940 (bottom is subtitles).

**Timing** (`at`, optional `until`, `dur` = draw-in, default 0.5 s):
`1.5` = seconds after this paragraph's speech starts, `"40%"` = 40% through the
spoken line, `"word:9"` = around the 9th word, `"word:edge"` = the START of the spoken
word "edge" (`"word:no#2"` = its 2nd use; matched in `tts_text`, so write numbers as
spoken). Make things appear when they're said: **any pop that names a word uses
`"word:<that word>"`** (ep15: EDGE?/CENTER? bubbles came 2 s early).

**Elements**
| type | keys |
|---|---|
| stickman | x, y (feet), h (height, 250-450), pose: stand wave point_right point_left think cheer shrug sit walk; mood: smile/surprised/none; flip |
| spark | x, y, r, rays, pulse(bool), spin - the orange "thing we follow" |
| text | text, x, y (centre), size (64), color (ink/accent/muted/#hex), underline |
| label | like text, size 44, `to: [x,y]` draws a leader line |
| arrow | from [x,y], to [x,y], color, width, head |
| box | xy [x0,y0,x1,y1], label, size |
| circle | x, y, r, label |
| path | points [[x,y],...] drawn progressively (wires, paths, graphs) |
| image | path, x, y, w (use sparingly; must match the style) |

**Style rules:** off-white background, black ink, orange ONLY for the spark /
the one key idea; <= 3 labels on screen; big empty space; one new visual beat
every 5-8 s (split long paragraphs into several timed elements); keep a
recurring stickman character across the episode for continuity.

## 1b. Vertical Shorts + cartoon look (owner reference, 2026-12-18)
For a native Short: normally already set by `new_episode.py --format short_vertical`;
otherwise `python3 pipeline/state.py EP format short_vertical` (before
`render_scenes.py`). Canvas becomes **1080x1920**; default stays 1920x1080.
Look: full-bleed real photo (darkened), flat cartoon drawings with thick #222
outlines, big white outlined headline near the top, optional rounded panels,
orange #FF7A1A still the one accent (beam, hot tub, Subscribe).

**Safe areas (checked by `--check`):** top 140 px clear (only `credit`);
subtitle band y 1395-1565 clear; right 140 px of the lower half (x>940, y>960)
clear (Shorts buttons); foreground above y 1700 (title overlay); 40 px edges.
`photo`/`panel`/`ground`/`ocean` are backdrops (not checked). A scene with a
photo must have a `credit` element. Conservative boxes (e.g. a sweeping beam)
can be waived per element with `"allow_overlap": true`.

**Animation keys (cartoon elements):** `anim`: pop (default) | scale | fade |
slide_up/down/left/right | none; `out: true` (or seconds) plays it backwards
before `until` (beam: shrinks). `slide_fade: false` = slide in fully visible (seamless hand-off from an
identical element that ends at the same moment, e.g. a kid that moves sideways). `at`/`until`/`dur` as above.

| type | keys (defaults) |
|---|---|
| photo | path (repo-relative or absolute), darken 0.3, desat 0.25, blur 0, brighten 0, zoom [1.0,1.08] (Ken Burns over the scene), pan [[fx,fy],[fx,fy]] or focus [0.5,0.5] (0-1 of the image), continuous (true = zoom/pan over the whole episode, so the same photo in consecutive scenes does not jump - use identical zoom/pan in each), anim none/fade |
| credit | text "Image: NASA", size 26; pill at top-right (x = right edge, y = top). Default anim: **none in Shorts** (a fading pill blinks at every cut - ep15 final QA failure), fade in 16:9. `--check` WARNs if a Short's credit animates |
| headline | text (\n for 2 lines), x W/2, y 13% of H, size 96 (auto-shrinks to max_w W-120), color white, shadow true |
| tag | text, x, y, size 40, fill white/accent, `to` [x,y] leader line - small labels on photos |
| panel | xy [x0,y0,x1,y1], r 32, border 8, border_color, fill + fill_alpha, or photo (+ focus, photo_zoom, darken 0.1), ground (strip height px), shadow true |
| ground | xy, style strip (grey + white line) / hill (dark mound), color |
| kid | x, y (feet), h 420, pose stand/look_up/point/point_up/hold_up/hold/wave/shrug/cheer, mood smile/wow/worried/none, flip, jacket/hat/skin colours, shadow. hold_up hands at about (x +-0.22h, y-0.86h); hold (object in front at waist, e.g. a hottub w ~0.47h with its bottom at y-0.31h, listed after the kid) hands at about (x +-0.25h, y-0.36h) |
| dish | x, y (base), h 260, tilt (deg, + = right), glow (pulsing orange). Feed (beam start) at (x, y-0.88h) when tilt 0 |
| beam | x, y (origin), angle (0 = up, + = right), length 900, spread 10, sweep (deg amplitude), sweep_period 4, waves true, core 7; grows over `dur`; `out` shrinks it. Light is screen-blended |
| hottub | x, y (bottom centre), w 300, bubbles true, steam, water colour |
| ocean | xy, color, amp 14, wavelength 170, calm (no motion) |
| planet | x, y, r 90, color (teal pink yellow purple green orange blue/#hex), ring, ring_color, tilt -18, bands true |
| qmark | x, y, size 200, color accent, wobble true, alpha (faint shapes under water) |
| bubble | text, x, y (centre), size 44, tail [x,y], w/h (auto), fill |
| cross | x, y, size 260, width, color red - draws stroke by stroke over `dur` |
| button | kind like/comment/subscribe, x, y (centre), w 540, h 118, text; stack 160 px apart, stagger `at` |
| stopwatch | x, y (dial centre), r 90, count (seconds shown as m:ss; number or keyframes [[s, v], ...]), text (e.g. "8 HRS"), hand (deg), color accent, hot (speech-time it turns red-orange, or keyframes [[s, 0..1], ...]) - readout pill below the dial |
| puffs | x, y (origin), angle (0 = right, 90 = down), length 320, size 30, spread 50, n 5, period 1.4 - little air clouds streaming out |
| tongue | x, y, r 190 - friendly mouth close-up with fizzing bubbles |
| airlock | xy [x0,y0,x1,y1] - doors slam shut over `dur`; `open: true` = empty frame (list before the kid) |
| icon | kind tank/filter/snow, x, y, size 120 - round badge |
| heat | x, y, w 420, h 520 - orange heat shimmer lines (fade in/out) |
| chamber | x, y (bottom centre), w 560, h 600 - cartoon vacuum chamber; window centre (x, y-0.5h) |
| arrow | thick orange arrow, #222 outline (ep15). x, y = pivot (`pivot` tail (default) / center / tip), angle 0 = down, clockwise (90 left, 180 up, -90 right), length 240, width 44 (shaft), scale 1; angle/scale/length take keyframes [[s, v], ...]; spin (deg/s). Ex: `{"type": "arrow", "x": 540, "y": 1120, "angle": 0, "length": 220, "at": "word:2"}`; spinning + shrinking: `"pivot": "center", "angle": [[2.6, 0], [6.3, 225]], "scale": [[2.6, 1], [6.3, 0.5]]`. With `from`/`to` it is still the plain stickman arrow |
| sunbeam | x, y (lit patch centre on the ground line), angle (deg from straight down, + = from upper right; keyframes), width 220 (beam cross-section), length 1700, depth 44, intensity, patch (0-1 or keyframes), pulse (speech time of one flash). Patch width = width/cos(angle) and it dims by cos(angle) (ep16 seasons). Checked box = the patch only (the beam is light that runs off-frame); list it before the kid |
| orbit | x, y, rx, ry, color white, width 6, dash, start; traces around over `dur` (`trace: false` + `anim: fade` for a ghost) |
| torch | x, y (spot on the paper), tilt (deg, keyframes), size - torch-on-paper: upright = small bright circle, tilted = long dim oval |
| snowfall | xy box, n 40, size 9, speed 110 - falling flakes (episode time, no jump at cuts). Keep the box out of the Shorts-button zone (split into two boxes) |
| still | ep19. Full-frame drawn backdrop, painted once: kind park / map (US East Coast) / city / pavement, mound (lower part only, the kid stands on it) / plain / dim (space); x, y = slide px (k), zoom (k, about `about` [540, 1290]), alpha (k). (k) = number or keyframes [[s, v], ...] |
| swap | ep19. Huge thing that shrinks into the orange marble: kind earth / solar / galaxy / cosmos (glowing bubble, soft rim); x, y, r (k), shrink = start second (always 1 s), to [540, 822]; photo + mix (k) cross-fades to a real photo (earth: "path\|cx\|cy\|r" as fractions of its width). List before the kid |
| marble | ep19. Always radius 42; x, y (k), color accent, glow (k, 0-1), burst = [seconds] of the "pop" strokes, toss = [[start s, height px, air s], ...] throw and catch (give the kid the same toss). In the hand of kid pose `marble`: (x + 0.274h, y - 0.952h) |
| pile | ep19. Grey-blue marbles: mode heap (exactly count 250; drop [first, last landing s]; fill = s when the rest of the frame fills) or endless (x, y (k) slide, dim (k)). List a `marble` after it |
| sundisc | ep19. Real Sun photo cut to a disc, d = diameter, bottom on y, photo "path\|cx\|cy\|r"; drops in and bounces over `dur`; with `out` give settled = a second after landing |
| grownup | ep19. Adult exactly h tall from sole (y) to hair; level = px of dashed "same height" line to the left; flip |
| pin | ep19. Map pin without text, tip at x, y; size 90. Place names to pixels: `cartoon.map_pt(lon, lat)` |
| jar | ep19. Imagined jar: x, y (bottom centre), w 400, h 480; dashed outline, pale marbles, question mark |
| streaks | ep19. Light streaks flying in to x, y: n 16, r 1100, start (s), period 0.75 |
| space | ep20. Drawn star field (backdrop, paints the whole frame): dark (k) 0 bright blue - 1 dark, sx / sy (k) = px the stars have slid, streak (k) = star streaks at light speed, zoom (k) 2.4 -> 1 = pull back, n 70, seed. Stars are faint behind the subtitles. Keep sx/sy/seed/n equal at a cut so the stars do not jump |
| flyer | ep20. Rocket with the kid in the window + the ORANGE TRAIL LINE (always the same thickness). x, y, size, angle (k; 0 = up, 90 = right); face smile/wow/up/right/left/worried/brace/peek or steps [[s, face], ...]; grip, shake (k), bob; lean = second the kid leans out and waves. Trail: out of the frame, to `trail_to` [x, y] (k), or along `path` [[x, y], ...] at u (k, 0-1); `path2` + morph (k) unbends it. The check uses the box over all keyframes: `"check": false` for big moves, then look at the frames |
| disc | ep20. Round world, x, y, r, alpha (k): kind globe (cartoon Earth) / spiral (our galaxy, `spin` deg/s) / photo ("path\|cx\|cy\|r" cut out; add a `credit` only while it is in frame - `--check` does not ask for one) |
| galaxies | ep20. Space stretching around x, y: grid + n galaxies move apart by grow (k), each keeps its size; grey (k) fades all but the 3 nearest |
| shade | ep20. Fades the lower part of a busy photo to a calm colour: color, y0, y1, strength. List it right after the photo |
| wall | ep20. Brick wall x, y (centre), w, h, drops in; `dashed: true` = outline with "?" ; puff = second it turns into clouds |
| dashloop | ep20. Dashed white line along `path`, drawn over `dur` or to u (k); head false = no arrow head |
| yearcount | ep20. Big counter: value (k) with commas, unit "YEARS" below, size 170 |
| sparkle / stopsign / bigbutton / passer | ep20. Twinkling star (x, y, size) / "LAST STOP?" bus sign (x, y, angle (k)) / red button (x, y top, h, press = second; kid poses `slam_up`, `slam` hit (x + 0.365h, y - 0.43h)) / satellite or comet moved with `drift` |
| fieldline | ep21. One orange wave across the full frame at y 850 (always 17 px thick, phase runs on episode time so cuts do not jump): amp (k) slow wave, rough (k) hard fast ripples, pulses [{at, x, both, speed, height, wave, sigma, glow}, ...] = single travelling ripples. No layout box: check its range with `cartoon.field_y` |
| cube | ep21. See-through box, x 240-840, y 570-1060. List twice: part "back" before the fieldline, "front" after the contents; anim scale / fade / none; fall = second the walls tip out and fade |
| lightdots / atom | ep21. Pale-yellow dot sheet packed in the cube (steps = 3 fade-in seconds, suck = [start, end, x, y]) / small blue atom (x, y, size (k); radius 36) |
| vacuum / metalplates | ep21. Grey vacuum cleaner, fixed place, nozzle at (455, 1030) / two upright plates in the cube (x, gap (k), arrows = second; part "plates" / "arrows") |
| signboard / magnifier / waterdrop / bluegals | ep21. White text sign that drops in (x, y, text, w, h) / magnifier on the fieldline (x (k), y, r) / drop falling y0 -> y1, gone at second `land` / small blue-white galaxies above y 1300 (zoom (k), n, seed) |
| shaft | ep22. Close view in a rock tunnel (backdrop), walls rush up: speed (k, px/s), s0 = start offset (carry over a cut with `cartoon.shaft_scroll(el, seconds)`), layers [[brown/red/yellow, second it comes in from below], ...] with hard edges, streaks (k) 0-1, turn (k, deg about [540, 840]), alpha (k). Light band behind the subtitles built in |
| surface | ep22. Photo + drawn ice floor + round hole x 400-680, y 1060 (backdrop): path (photo prepared at 1 px per frame px), origin [x, y], zoom (k), dim, hole = second it snaps open (-9 = open), turn (k), alpha (k). Add a `credit` yourself (`--check` does not ask) |
| cutearth | ep22. Whole Earth, centre (540, 850), r 340 (backdrop, after `space`): cut open with tunnel (k) 0-1 drawn from the top pole, heat (k) red glow; or kind "spin" = turning globe with a side-to-side tunnel, spin / sweep seconds, lon. alpha (k) |
| diver | ep22. Beanie kid falling / hanging / swinging: x, y (k) = body middle, h 280, tilt (k; 180 = upside down), looks [[s, {pose, mood, look, eyes, face: back/dizzy/wide}], ...], moves [[s0, s1, y0, y1, in/out/lin], ...], jump [period, height, second of a top], swing [start, seconds per pass, y0, y1] (cosine), clip: true = in and out of the hole, rim = white sticker edge, alpha (k) |
| pull | ep22. The orange gravity arrow, centre (230, 825): len (k) 380 full - 0 = round dot, angle (k) 0 down / 180 up |
| penguin | ep22. x (k), y 1060, h 210, look (k) -1..1, up (k) flippers, wave, lean (k), hops [[s, height, seconds], ...], blinks [s], turn (k), alpha (k). Black beak, pink feet |
| airburst / signpop / centerline / wallbump | ep22. Puffs out of both tunnel ends at `s` / white sign that pops in place (x, y, text, w, h) / dashed line across the tunnel, y (k) / round close-up of the kid bumping the wall at `hit` |
| hill | ep23. Pale blue-grey hill from y 1365 down, full width, empty behind the subtitles (backdrop; list after the sky / photo / `lowsun`) |
| gazer | ep23. Beanie kid, fixed at x 224, feet y 1365, h 300, always looking up, + the ORANGE LINE OF SIGHT from his eye (240, 1127): tip [[s, x, y], ...] turns about the eye (leave out = no line), line (k) alpha, looks [[s, {pose, mood, eyes, face: wide, flip}], ...], blinks [s], shades [on, off]. The line has no layout box. At a cut give both scenes the same tip |
| nightsky | ep23. Drawn sky (backdrop): field (k) 0-1 endless stars, near ones first; dust (k) faint specks; push (k) camera push; dim (k); trunks (k) stars stretch into a wall of trees; fill (k) star after star until solid pale yellow; wash (k) 1 = that yellow, back to dark at 0; glow (k) even violet; first [s0, s1] twelve lone stars switch on (positions `cartoon.FIRST_STARS`) |
| hitring / lowsun / crossout | ep23. White ring around a star, hits [[s, x, y], ...] / pale yellow Sun x, y (k), r 100, alpha (k), sinks behind a `hill` listed after it / sign (text, w, h) and / or black cross at second `cross`, alpha (k) fades both as one |
| starscale | ep23. White balance scale around x 640, y 565-960: one big star against far stars; tilt (k, deg), one = second, pour [s0, s1], alpha (k) |
| starlight / violetwave | ep23. Three outlined far stars at the right + light dots on the way to the kid (s0, speed, alpha (k)) / violet wave at y 700, x 450-920, lam (k) ripple length, alpha (k) |
| floor | ep24. Flat pale blue-grey panel (hill colour) from y 1365 down (backdrop); `y: 0` = whole frame. If it cuts something off on purpose, give it `"allow_overlap": true` |
| nasamoon | ep24. Real Moon photo cut to a disc: path, disc [cx, cy, r] in photo px, x, y (k), r 240, grow (k), bounce = second of a 4 % bump; flag {len, aim [x, y]} or {len, deg} = waving ORANGE FLAG in the middle; plains = JSON outlines (in disc radii) drawn in white during draw [s0, s1]. Add a `credit` yourself (`--check` does not ask) |
| watcher | ep24. Beanie kid whose eyes follow a point: x, y (feet), h 300, target [x, y] or [[s, x, y], ...], looks [[s, {pose, mood, wide, flip}], ...], blinks [s] |
| orbitview | ep24. Orbit from above the north pole: small Earth at (540, 850) + kid, Moon on a 320 px circle with the flag. lap [s0, s1, deg0, deg1, soft] (0 = right, bigger = anticlockwise); one turn per lap, or hold = deg: the Moon does not turn; ring (faint circle), trail (white dots), looks, blinks, hop = second |
| tidelock | ep24. Close view: Earth's edge + kid at the left, Moon (640, 850) r 180 spins `fast` turns a second; stretch, arrows [on, off], brake, lock = seconds. Keep tags outside the circle the flag sweeps (280 px); slide the stars with `space` sy |
| chairlap | ep24. Room from above, kid walks lap [s0, s1, -90, 270, soft] around a chair; door, window, clock, plant light up each quarter |
| farphoto | ep24. DSCOVR EPIC far side photo (backdrop): path, zoom (k) about the Moon, ring [s0, s1]. Add a `credit` yourself |
| hillsky | ep25. Sky of the grassy hill view (backdrop, list `grass` after it): sun "path\|cx\|cy\|r" = real Sun photo toned pale yellow (add a `credit` yourself), "drawn\|path\|cx\|cy\|r" = matching drawn Sun, none = no Sun; always (760, 820), r 150, with swaying pale rays. dark = second day turns to night once, 0.3 s (-9 = night); moon + moon_out, jupiter + swell |
| grass | ep25. Green strip y 1290-1365 + the pale panel below (backdrop). dark as in `hillsky`; glow [[s, size, alpha], ...] = orange patch at (330, 1330), glow_from = opens from the landing point; frost [s0, s1] creeps in from both edges |
| lastbeam | ep25. Orange last sunbeam on the fixed line Sun -> grass (400, 1325): ray true = whole steady line, else tail (k) = px from the Sun's middle (edge 150, landed 620), len 100. No layout box. Carry the same tail curve over a cut |
| sunkid | ep25. Beanie kid at (300, 1325), h 300: looks [[s, {pose, mood (+ grin), to [x, y], wide, shut}], ...], blinks, shades [on, up], drink (k, level) + sip [s0, s1], blanket, shiver (with breath puffs), shadow. New poses visor, grab, push, drink_up |
| suncloud / icedrink / rewindmark | ep25. Thought cloud with a small Sun that bursts at `pop`, trail bubbles / teal drink in the grass, freezes at `freeze` / small double arrow pointing left |
| sunclock | ep25. White clock: round dial (label, count (k) seconds, stop, alpha (k)) or kind "sign" (label, text_time "8:20", track, bump). clock true + v0 = ticks with the real video time; v0 = (frames of all earlier scenes) / 30, recompute when the timing changes |
| sunray | ep25. Space view: drawn Sun (look = a "drawn\|..." string) + pale light band to `to`; gone = second it shrinks to a dashed outline; beam [s0, s1, tip0, tip1] = the orange streak. No layout box |
| letgo | ep25. Earth + tiny kid circle the empty middle (540, 850) anticlockwise, r 320, 130 px/s; stop = second Earth is exactly at (860, 850): pull line vanishes and it goes straight up. beam = second the orange streak starts, pulse, looks, blinks; to_end = scene length for the layout box. Same moment for `stop` in two scenes = no jump |

`tag` (ep25): `r` = corner radius, for two-line tags.

Kid extras (ep16): `hat: "none"` (+ `hair` colour), `scarf: false`, `shades: true`, `shiver` (true or px). Cross: `outline_color` (e.g. white rim on a black cross).
Kid extras (ep14): `suit: true` (white spacesuit, glass helmet, backpack), `float: true` (bobs, no shadow; smooth across scenes),
`puff` 0-1 and `eyes` 1 (open) - 0 (closed), both a number or keyframes [[s, v], ...]; moods also `calm`, `puff`.
Keyframe times `s` = seconds after the line's speech start (same as a numeric `at`).

Kid extras (ep21): `look: "down"`.
Kid extras (ep19): pose `marble` (one hand raised), `marble_wave` (marble in one hand, the other waves). Any cached element: `drift`
[[s, dx, dy], ...] moves it along with something (tag + arrow on a sliding pile).

Colours: any #hex or ink, accent/orange, white, teal, red, blue, navy, skin,
water, ocean, grey, yellow, purple, green, pink, sand. Code: `pipeline/cartoon.py`.
Render speed (vertical, --ss 2): about 3-4 s of render per 1 s of video with a moving photo
(measured 2026-12-20 on ep15 p004/p007 after the photo-cache fix: 3.9 s/s; it was 11-23 s/s).
**Never use `ImageFilter` outlines** (MaxFilter/GaussianBlur on a layer or frame) on a per-frame
element: they cost seconds per frame (ep15 arrow stalled the render). Draw outlines as stroked shapes
(`pen.poly(..., ow=)`, `pen.oline`), or draw once on a cached (non-live) layer.

**Photo assets:** images-api.nasa.gov, science.nasa.gov and svs.gsfc.nasa.gov are blocked by the
proxy (403) - do not try them. Use Wikimedia Commons: the file URL on upload.wikimedia.org works.
Commons often returns HTTP 429: retry with backoff (3 tries, about 5/15/45 s) and a generic
User-Agent with no personal details. No photo -> draw a cartoon stand-in.

## 2. Check layout (fast) - repeat until 0 issues
```bash
python3 pipeline/render_scenes.py EP --check
```
Fix every ISSUE (overlaps, edges, elements appearing after the scene ends).
Also checked at every keyframe of a scene (each element's start, fully-in and
`until` time - not only the end frame; ep13 lessons): a `photo`/`panel`/`ground`/`ocean`
listed AFTER a foreground element it overlaps paints over it ("photo is drawn over
credit" -> list backdrops first), and a prop listed after a `kid` that covers >= 10%
of the kid's head box ("covers the kid's head"). A held object in the `hold` pose
(table above) passes. Waive a deliberate case with `"allow_overlap": true`.
`word:N` = just after the Nth word: real Whisper word times when `timing.json`
has `words` for the line (from voice QA), else an even spread. `word:<text>` for a word
not spoken in the line is an ISSUE.
**WARN lines** (`work/frames/layout-warnings.json`, not blocking - read and fix or accept each):
a pop whose text is spoken in its line but lands > 0.3 s outside that word (use
`"word:<word>"`, or `"sync": false` on an element deliberately shown away from its word);
a Shorts credit that animates; a line with no Whisper word times (`word:` times are estimates).
Then **Read `work/frames/contact-sheet-*.png` and look**: does each frame match
its Visual note? readable? balanced? Fix and re-check.

## 3. Render (heavy)
```bash
pipeline/heavy.sh python3 pipeline/render_scenes.py EP > EP/work/renders/render.log 2>&1
```
Resumable (skips existing). Re-render one scene: `--only p007 --force`.
Each scene prints its speed; after the first one the render prints an ETA and WARNs if the run
will pass ~540 s. A tool call times out at 600 s: render about **540 / (s per video s)** seconds
of video per call (at 3.5 s/s: about 150 s of video, so a whole Short fits) with `--only`, or run
the full render in the background through `pipeline/heavy.sh` with the log above.
Benchmark/A-B test into a scratch folder (not logged): `--only p004 --force --out /tmp/x`.
Draft speed: `--ss 1` (aliased edges, ~3x faster) - never for the final.
Done: `python3 pipeline/state.py EP step visuals done`.

## Extending the library
Cartoon/Shorts elements live in `pipeline/cartoon.py` (`SPECS`: bbox + draw on a
cached layer). New drawing needs -> add a `draw_<type>(cv, el, p, t)` to `pipeline/stickman.py`,
register in `DRAW`, add a bbox in `render_scenes.element_bbox` if it can
overlap text, test on a scratch scene, and document it in the table above.
