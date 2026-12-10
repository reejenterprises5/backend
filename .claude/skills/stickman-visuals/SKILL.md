---
name: stickman-visuals
description: Step 5 - design scenes.json for every paragraph in the channel's stickman style (off-white, black ink, orange spark), timed to the final voice, check layouts with sample frames, and render. Includes the full scene element reference. Use after the voice preview is approved.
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
Vertical Short (`--vertical`): 1080x1920, keep the bottom 140 px empty, and keep
important drawing out of the burned-subtitle band (about y 1420-1540, x 210-870 since
2026-12-09). Since 2026-12-10 `--check` flags anything in x 190-890, y 1400-1560 (`SUB_BOX`).

**Timing** (`at`, optional `until`, `dur` = draw-in, default 0.5 s):
`1.5` = seconds after this paragraph's speech starts, `"40%"` = 40% through the
spoken line, `"word:9"` = around the 9th word. Make things appear when they're
said.

**Elements**
| type | keys |
|---|---|
| stickman | x, y (feet), h (height, 250-450), pose: stand wave point_right point_left think cheer shrug sit walk; mood: smile/surprised/none; flip |
| spark | x, y, r, rays, pulse(bool), spin - the orange "thing we follow" |
| text | text, x, y (centre), size (64), color (ink/accent/muted/#hex), underline, plate (true = off-white tag behind it - use on photos) |
| label | like text, size 44, `to: [x,y]` draws a leader line |
| arrow | from [x,y], to [x,y], color, width, head |
| box | xy [x0,y0,x1,y1], label, size; `fill` (colour) + `fill_opacity` (0-1) = filled panel/haze (a `bg` panel over a photo makes a drawing readable), `radius` (rounded), `width: 0` = no outline |
| car | x (centre), y (ground line under the wheels), w (700), flip (faces left), spin (wheel spokes turn, true), fill, color, width - ink side-view car; the cabin is open glass, so a stickman drawn BEFORE the car shows through the window (Ep 5 p003). Library PNG: `channel/library/drawings/car.png` |
| circle | x, y, r, label |
| path | points [[x,y],...] drawn progressively (wires, paths, graphs) |
| image | path, x, y, w (use sparingly; must match the style) - photo options below |
| airfoil | x, y (mid-chord), chord (600), angle (angle of attack, deg, + = leading edge up, air from the left), thickness (0.12), camber (0.04), fill (bg), color, width |
| flow | airflow streamlines with travelling dots - see below |
| force_arrow | from [x,y], to [x,y], color (ink), width (34), label, size (52), label_at [x,y], pulse (true), pulse_amount (0.06), pulse_period (1.2) - grows in, then gently pulses |
| counter | x, y, from, to, decimals (0), prefix, suffix, size (96), color, ease (out); counts over `dur` - set `dur` (e.g. 1.5) |

### Map + cartoon look (added for Ep 6) - owner's new look from Ep 6
All optional and new types; old scenes render pixel-identically (268 frames of ep02/04/05 + templates checked).
Changing the renderer? `pipeline/heavy.sh python3 pipeline/render_regress.py` diffs old vs new frames for every
template and episode scene (exit 1 + side-by-side PNGs when anything differs).
Working examples: `channel/library/scene-templates/map-cartoon-demo.json`, `end-cta.json` (the end card every
video ends with), and `episodes/ep06-*/scenes.json`.

| type | keys |
|---|---|
| cartoon_person | flat coloured cartoon person (round head, outlined tunic). x, y (feet), h (360; incl. head), shirt, pants, skin, shoe (hex), hat `beanie`/`sunhat`/`cap`, hat_color, scarf (colour or true), sunglasses, belt (colour), mood `happy`/`cold` (chattering + red nose)/`surprised`/`angry`/`neutral`, pose (stickman poses), flip, shiver (true = shakes). Pops in with a small overshoot. Keep ONE recurring "you" character per episode (Ep 6: blue coat; winter = red beanie + scarf; summer = orange cap) |
| sun | cartoon sun: x, y, r (90), face, rays (12), spin (1; 0 = still), fill (yellow) |
| poly | filled shape: points, fill (accent), fill_opacity, color + width (outline, 0 = none). Use it for beams, spots, and full-frame background colours (backgrounds as `poly` are not layout-checked; a full-frame `box` is flagged) |
| pin | map pin: x, y = the tip (the place), size (56), color (red), label (bold sans = Inter, like captions and subtitles, white with ink outline; `label_font: "serif"` = the old Ep 6-9 look), label_pos above/left/right/below, label_size (46 - use 52+). Drops in |
| snow | falling flakes in xy [x0,y0,x1,y1]: n, size (9), speed (90; 0 = still stars, with `outline: false`), seed |
| button | end-card pill: x, y, w, h, text, icon `like`/`comment`/`bell`, fill, text_color, size; pops in; `press_at` (time formats) = pressed (scales down and back); `pressed_fill` |
| icon | like / comment / bell: x, y, size, fill, `ring: true` (bell wobble from when it appears) |

| phone | (Ep 7) cartoon smartphone: x, y (centre), w (200), h (2w), case, screen, content `up` (tiny upright picture + UP arrow) / `chip` (weight on springs), content_scale; `body: false` = only the screen content (give it its own `rotate` so the picture snaps upright after the phone turns). Pops in |
| hand | (Ep 7) flat cartoon hand, palm up, holding from below: x, y = top of the palm, w (220), arm (forearm length), sleeve (the "you" colour), skin. Draw hand, then the held thing, then the same hand with `thumb: true` |
| accel | (Ep 7) accelerometer (MEMS) cutaway: x, y, w (760), h (0.8w), frame (grey; false = none), fill, orange weight with eyes on 4 zig-zag springs; `combs` + `combs_at` (comb fingers slide in), `glow` (narrowed gaps light up); `sag` (+ down) / `slide` (+ right) px, a number or keyframes like `rotate`. Template: `scene-templates/accelerometer-chip.json` |

| heat | (Ep 8) orange heat-glow dot: x, y, r (24), opacity (faint returning heat e.g. 0.6, no outline), halo (true), pulse (true), color. Pops in; send it with `move` (add `until` + `fade_out` to let it fade at the top) |
| frost | (Ep 8) white frost crystal ferns growing inside a glass polygon: points, n (12), seed, haze (0.55 white fill), width (3.5), scale (fern length, 1; 0.55 = many short ferns), color. Grows over `dur`. Car glass polygon = the `car` cabin (see `car_glass()` in ep08 `work/make_scenes.py`) |
| tree | (Ep 8) flat cartoon tree: x, y (ground), h (700), w (crown width), trunk (share below crown, 0.25), crown `round` (leafy evergreen) or fir tiers (default), fill/shade/trunk_color. Pops in. Not layout-checked unless `check: true`. PNGs: `drawings/tree.png`, `tree-fir.png` |
| thermometer | (Ep 8) cartoon thermometer: x, y = bulb centre, h (300), w, level (0-1), fill (red), ticks, post (px post below = weather station, + roof). PNG: `drawings/thermometer-post.png` |
| clock | (Ep 9) clock face with the orange **daylight bar** (arc from sunrise to sunset on a 12-hour dial): x, y, r (200), rise/set (hours, 7.13 / 16.47), date (text in the face), hands (time in hours), ghost [rise, set] (dashed outline of the earlier bar; with `noon` also a dashed tick where the Sun's highest point was), noon (small sun on the bar's middle) + noon_label/noon_size, numerals, face, bar; `days` [{date, rise, set}, ...] sweeps day by day over `dur` (no pop-in; show_date false hides the date); `scale` (number or rotate-style keyframes) grows it (pair with `move`; the layout check uses the start scale and the move end). Template: `scene-templates/daylight-clock.json`, PNG `drawings/daylight-clock.png` |

New keys (Ep 9): pin `icon: "clock"` (+ `hands`, time in hours) / `icon: "calendar"`; cartoon_person `hold: "bag"` (briefcase; hold_hand, hold_color).
Real globes with a true day/night line: `episodes/ep09-*/globe.py` `render_globe()` (orthographic, NASA flat day map + Black Marble
lights, orange sunset glow; `project()` gives pin positions; `terminator()` in ep09 `make_scenes.py` gives the dashed line).
Drawings: `drawings/office-door.png`, `home-door.png`, `sunset-window.png` (ep09 `make_scenes.py` `door()` / `window()`).

New keys (Ep 8): cartoon_person `arms` (limb angle overrides, e.g. {"lu": -120, "ll": -62}; 0 = down, 90 = right, 180 = up), `hold: "scraper"` + `hold_hand` left/right + `hold_color`, `scrub` (deg, holding forearm wiggles); pin `icon: "thermo"` (thermometer in the pin head); counter `sign` (+3 / 0 / -2, no "-0"), `font`, `stroke` (outlined text on photos). Template: `scene-templates/heat-to-sky.json`. Elements visible at frame 0.0 need `at` a bit before the first frame (p001: at -0.6 with the 0.5 s lead-in; others -0.05), else they pop in on frame 1.

New keys on existing types: text/label `font: "serif"|"sans"`, `stroke` (outline colour, e.g. "ink") +
`stroke_width` - real alpha fade, reads on photos (white text + ink stroke = the reference look);
path `dash: [on, off]` (dashed travel lines / orbits), `march` (px/s, dashes crawl).
Tips: a beam that changes angle = a stepped series of `poly` beams with at/until windows (each with its
foot on the ground) + the sun gliding with `move` (see `sweep()` in Ep 6) - `rotate` on a beam tilts its
foot under the ground. Space background = `poly` in #0B1426 + `snow` speed 0. Captions are burned by
assemble.py at y ~1653-1751 (x 248-830) on vertical - keep characters' feet above ~1620.

### Motion, airflow, camera and photos (added for Ep 5)
All optional; scenes without these keys render exactly as before.

**`move`** (any element) - glide from one point to another. `to` is where the
element's anchor (x,y; arrows: `from`; boxes: centre; paths: first point) ends up;
`from` (optional) is where it starts; `by: [dx,dy]` instead of `to`; `at` (same
formats as the element's `at`, default = when it appears), `dur` (1.0 s), `ease`
(`inout` default, `out`, `in`, `linear`). A list = several moves in a row.
```json
{"type": "image", "path": "channel/assets/plane.png", "x": 200, "y": 700, "w": 520, "at": 0,
 "move": {"from": [-300, 820], "to": [760, 620], "at": 0.3, "dur": 3.0}}
{"type": "stickman", "x": 540, "y": 1600, "h": 380, "at": 0, "move": [{"by": [200, 0], "dur": 1}, {"to": [300, 1600], "at": 2, "dur": 1}]}
```
The layout check also checks where it ends up; set `"offscreen_ok": true` if it
is meant to fly off screen.

**`rotate`** (any element) - degrees, + = counter-clockwise (nose up for something
pointing right). A number = fixed tilt; or animate it: `{"from": 0, "to": 12, "at": 1.5, "dur": 1.5, "ease": "inout"}`
(a list = several steps). Turns around the anchor (after `move`) or `pivot: [x,y]`.
```json
{"type": "airfoil", "x": 540, "y": 900, "chord": 620, "angle": 7, "rotate": {"from": 0, "to": 4, "at": 1, "dur": 2}}
```
Note: `rotate` turns the drawing only - a `flow` around an airfoil does not
re-compute; for a different angle of attack use a second scene/airfoil+flow pair.

**`flow`** - streamlines with dots (or dashes) travelling along them, forever.
Around an airfoil (real potential-flow streamlines: they hug the wing, rise
ahead of it and the dots run faster over the top; dots start in vertical
columns, so you can SEE the top air arrive first):
```json
{"type": "flow", "airfoil": {"x": 540, "y": 900, "chord": 620, "angle": 7}, "n": 11, "spread": 900, "span": [40, 1040], "highlight": 4, "downwash": 0.6, "at": 0, "dur": 1}
```
Put an `airfoil` element with the SAME x/y/chord/angle(/thickness/camber) after it
(it covers the lines). Or your own curves: `"lines": [[[60,600],[400,600],[1020,760]], ...]`.
Options: `n` (9 lines), `spread` (px, top-to-bottom at the left edge), `span`
[x_start, x_end], `highlight` (index or list, counted from the top: that line +
its dots go orange), `downwash` (0-1: streams leaving the wing bend down; with
`lines`, from `downwash_x`, default mid-way), `style` dots/dashes, `speed` (260 px/s),
`gap` (90 px between dots), `dot` (9), `dash` (30), `width` (3), `line_color`
(light grey), `dot_color` (ink), `lines_visible` (true), `stagger` (false).
Lines that would stall on the wing's nose are dropped - nudge `spread`/`n` if a gap shows.

**`camera`** (per scene, next to `elements`) - zoom/pan keyframes over the whole
drawing, eased between them; `t` uses the `at` formats; `x,y` = point to centre on
(clamped so the view never leaves the frame); zoom >= 1 (keep <= 2).
```json
"p004": {"camera": [{"t": 0, "zoom": 1}, {"t": 1.0, "zoom": 1}, {"t": 3.0, "zoom": 1.6, "x": 470, "y": 880}], "elements": [...]}
```
Zoomed scenes are drawn at 3x supersampling so lines stay sharp (about 3x slower
per frame - use the camera for a few key moments, not every scene). The layout
check flags anything the zoom pushes into the subtitle zone; subtitles are burned
on top of the final video so they are never zoomed.

**Photos (`image`)** - real photos, FREE + local files only (public domain /
CC with attribution; NASA, Wikimedia Commons, own photos). Save in
`EP/work/assets/` (or `channel/library/photos/` if reused). Commons files: `python3 pipeline/commons_fetch.py
"File:<name>" <out> [--width 2400]` fetches a standard thumb size, backs off on HTTP 429, writes the licence row
to CREDITS.md next to the file, and queues failures in `channel/library/fetch-queue.json` (exit 3; retry with
`--queue`). New options:
`fit: "cover"` (fill the frame, or the box `xy: [x0,y0,x1,y1]`, cropping) /
`"contain"`; `kenburns: true` or `{"zoom": [1.0, 1.15], "focus": [[0.5,0.5],[0.6,0.4]], "dur": 6, "ease": "inout"}`
(focus = point inside the photo 0-1; default runs to the end of the scene);
`frame: true` or `{"width": 8, "radius": 28, "color": "ink"}` (rounded inked border);
`radius` (rounded corners without border); `tint: "paper"` (ink/off-white duotone -
the most on-style look), or `"accent"` / `{"color": "bg", "amount": 0.15}` (colour wash);
`opacity` (0-1); `credit: "Photo: NASA"` (tiny caption on an off-white tag in a corner
of the photo, always kept above the subtitles), `credit_pos` br/bl/tr/tl, `credit_size` (22).
```json
{"type": "image", "path": "EP/work/assets/sky.jpg", "fit": "cover", "kenburns": true, "credit": "Photo: NASA (public domain)", "at": 0}
{"type": "image", "path": "EP/work/assets/wing.jpg", "fit": "cover", "xy": [140, 1120, 940, 1640], "frame": true, "tint": "paper", "credit": "Photo: Wikimedia / CC BY 2.0", "credit_pos": "bl", "at": 1}
```
Put a full-frame photo FIRST in `elements` (it is the background). Drawings on
top of a busy photo get hard to read - prefer a framed photo, `tint: "paper"`, or a
photo scene with just a title, and give text on a photo `"plate": true`
(`{"type": "text", "text": "Air gets pushed down", "x": 540, "y": 260, "plate": true}`). Photo scenes cost ~0.25-0.4 s/frame (vs ~0.13 for
drawings); files are opened and scaled once per scene, not per frame.

**`fade_out`** (any element with `until`) - seconds before `until` over which it fades out
(images/text fade, lines un-draw) instead of vanishing on a hard cut. Handy for photo -> drawing
hand-offs and for a camera zoom where one drawing replaces another (Ep 5 p004/p007).

Draw order = list order. There is no grouping: to move a whole drawing (e.g. a
plane), use one PNG `image` with `move`/`rotate`, or give every part the same `move`.

**Style rules:** off-white background, black ink, orange ONLY for the spark /
the one key idea; <= 3 labels on screen; big empty space; one new visual beat
every 5-8 s (split long paragraphs into several timed elements); keep a
recurring stickman character across the episode for continuity.

## 2. Check layout (fast) - repeat until 0 issues
```bash
python3 pipeline/render_scenes.py EP --check
```
Fix every ISSUE (overlaps, edges, elements appearing after the scene ends).
Then **Read `work/frames/contact-sheet-*.png` and look**: does each frame match
its Visual note? readable? balanced? Fix and re-check.

## 3. Render (heavy)
```bash
pipeline/heavy.sh python3 pipeline/render_scenes.py EP > EP/work/renders/render.log 2>&1
```
Resumable (skips existing). Re-render one scene: `--only p007 --force`.
Draft speed: `--ss 1` (aliased edges, ~3x faster) - never for the final.
Done: `python3 pipeline/state.py EP step visuals done`.

## Extending the library
New drawing needs -> add a `draw_<type>(cv, el, p, t)` to `pipeline/stickman.py`,
register in `DRAW`, add a bbox in `render_scenes.element_bbox` if it can
overlap text, test on a scratch scene, and document it in the table above.
