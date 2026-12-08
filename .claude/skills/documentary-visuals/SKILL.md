---
name: documentary-visuals
description: Step 5 for the Fault Line documentary channel - design scenes.json with photos (Ken Burns), maps, dam/structure diagrams, timelines, title/chapter cards, lower thirds, quotes/numbers and source credits; check layouts; render with pipeline/doc_render.py. Includes the full element reference. NOT for the stickman channel (use stickman-visuals).
---

# Documentary visuals (Fault Line, step 5)

Look rules: `channels/fault-line/style-guide.md`. Dark muted palette, ONE accent
(amber `#E8A33D` = "the fault", the one thing we follow). **Nothing in the bottom 140 px**
(subtitles). A new visual beat every 5-8 s. Every image must be logged in the episode's
`sources.md` (URL, author, licence) before it is used.

Output is the same as the stickman renderer: `EP/work/renders/scenes/<pid>.mp4`,
1920x1080, 30 fps, H.264 yuv420p, one clip per paragraph, exactly the segment length.
So `assemble.py` and `final_check.py` work unchanged (see `video-assembly`).

## 0. Time to the FINAL voice
```bash
EP=channels/fault-line/episodes/ep01-teton-dam
python3 pipeline/state.py $EP require voice_preview
python3 pipeline/build_timing.py $EP              # -> work/timing.json
python3 pipeline/state.py $EP step visuals running
```

## 1. Write `EP/scenes.json`
One key per paragraph id. Same timing language as the stickman pipeline:
```json
{"p004": {"elements": [
  {"type": "image", "path": "assets/teton-dam-1976.jpg", "zoom": [1.0, 1.15], "focus": [0.55, 0.62],
   "credit": "Photo: U.S. Bureau of Reclamation (public domain)"},
  {"type": "lower_third", "text": "Teton Dam, Idaho", "sub": "June 5, 1976", "at": "word:6"}
]}}
```
**Timing** - every element (and every map feature / diagram shape / timeline event) has `at`:
`1.5` = seconds after this paragraph's speech starts - `"40%"` of the spoken line -
`"word:9"` around the 9th word - `"scene:0.2"` from the clip start (counts the lead-in on p001) -
`"end-1.5"` 1.5 s before the clip ends. `until` (same formats) removes it (with a `fade_out`, 0.5 s).
Make things appear when they are said.

**Scene keys** (next to `elements`): `bg` (`"dark"` gradient default, or colour), `grain`
(film grain strength, default 8 with a photo else 3, 0 = off; applies to the whole clip),
`fade_in` / `fade_out` (seconds, to/from black), `duration` (only for `--standalone` tests).

**Colours**: palette names `bg bg2 panel ink muted dim line grid land land2 water water_light
water_dark earth earth_dark core rock rock2 concrete black white` + `accent`/`amber` (and
`accent_light`). `#rrggbb` works but the check warns: one accent only.

## Element reference
| type | keys (defaults) |
|---|---|
| image | `path` (episode folder or repo-relative), `fit` cover/contain (`contain` letterboxes portrait or odd shapes onto a blurred copy, `fill` "blur" or colour), Ken Burns: `zoom` [1.0, 1.08] + `focus` [fx, fy] (0-1 of the image) **or** `start`/`end` rects [x, y, w, h] (0-1 fractions, auto-fixed to 16:9), `desaturate` 0.35, `grade` "dark"/"none"/number, `brightness` 0.74, `contrast` 1.08, `vignette` 0.55, `grain` 8, `dur` fade-in 0.8, `credit` text (adds a credit), `credit_corner` |
| title | `text`, `sub`, `kicker` (small amber line above), `x` 960, `y` 440, `size` 132, `align`, `max_w`, `line_w` 200 (amber accent line), `scrim` (dark overlay when over a photo), `dur` 1.4 |
| chapter | like title: `number` -> kicker "CHAPTER n", `text`, size 104 |
| text | `text`, `x`, `y` (block centre), `size` 56, `weight` (light regular medium semibold bold black italic medium-italic), `color` ink, `align`, `max_w` 1500, `tracking`, `plate` (dark box), `anim` rise/fade/type/wipe, `cps` (type speed) |
| lower_third | `text`, `sub`, `x` 120 (left), `y` 900 (bottom of block, keep <= 920) - amber bar + wipe-in |
| quote | `text`, `sub` (attribution), `x`, `y`, `size` 60, `max_w` 1300 - amber quote mark |
| number | `text` (e.g. "1976", "3 days"), `sub`, `size` 220, `count` (true = counts up), `count_dur` 1.6 - amber big number |
| callout | `style` quote/number + the keys above |
| credit | `text`, `corner` br/bl/tr/tl (br sits just above the subtitle zone), `size` 22 |
| map | `bounds` [lon_min, lat_min, lon_max, lat_max] (omit = plain pixel coords), `area` [x0, y0, x1, y1] screen box (160,80,1760,900), `frame` (panel + border + clip - for insets), `clip`, `base_image` (graded photo/map under the drawing), `grid` (degrees; drawn inside `bounds` only), `drift` {zoom [1, 1.05], focus [x, y]}, `features` [...] |
| diagram | `origin` [x, y], `scale` 1, `drift`, `shapes` [...] (pixel coords, scaled about origin) |
| timeline | `x0` 200, `x1` 1720, `y` 520, `events` [{`date`, `label`, `at`, `pos` 0-1}], `axis_dur` 1, `current` (fixed index; default = latest revealed event is amber, earlier ones fade to grey), `date_size` 40, `label_size` 30 |

**Map features** (`kind`; all take `at`, `dur`, `until`; points are [lon, lat]):
`region` (points, fill land, outline line, `label`, `label_point`, `tracking`) -
`line` (river/road: points, color water, width 4, smooth, `anim` grow/fade/none, `dash` [on, off], `label`, `label_point`, `label_offset` [dx, dy]) -
`route` (like line, amber, grows with a moving head) -
`marker` (point, amber dot, `pulse_for` 3 s or "forever", `label`, `label_offset` [26, 0]) -
`label` (point, text, size, color, align) -
`box` (`rect` [lon0, lat0, lon1, lat1], `to` [x0, y0, x1, y1] = dashed connector lines to an inset map's `area`).

**Diagram shapes** (`kind`; all take `at`, `dur`, `until`):
`polygon` (points, fill earth, outline, `anim` fade/rise (fills bottom-up: water)/wipe (left-to-right)/none, `alpha`, `bleed` = allowed into the bottom zone) -
`rect` (`xy` [x0, y0, x1, y1], as polygon) -
`line` (points, color line, width 3, `dash`, `smooth`, `anim` grow/fade/none) -
`arrow` (`from`, `to` or `points`, color muted, width 4, head 18) -
`circle` (x, y, r, fill, outline) -
`label` (text, x, y, size 32, color muted, `to` [x, y] leader line, has a dark halo) -
`flow` = **the amber fault element**: points (smoothed), `width` 6 or [start, end] (it grows over the
clip: a seep enlarging), `dur` 2 (grows along the path), then particles flow along it (`speed` 90 px/s,
`spacing` 46, `particles` false = static line), `glow`.

Example dam cross-section (water rises, then the amber seep grows under the dam and flows out):
`.claude/skills/documentary-visuals/example-scenes.json` scene `t03-diagram` (copy of the ep01 test file;
image paths are relative to `channels/fault-line/episodes/ep01-teton-dam/`)
(map with inset: `t02-map`; timeline: `t04-timeline`; photo: `t05-photo`).

**Style rules**: amber ONLY for the thing we follow (seep, dam marker, current date, accent
lines); <= 3 labels on screen; labels muted, facts in lower thirds; photos graded dark and
desaturated so overlays read; slow moves only (zoom <= ~1.25 over a scene); credit on every
photo that needs attribution; nothing realistic that is AI-generated without disclosure.

## 2. Check layout (fast) - repeat until 0 issues
```bash
python3 pipeline/doc_render.py $EP --check
```
Checks: anything (text or shapes, except photos and `bleed` shapes) in the bottom 140 px,
text near the frame edge, text overlapping other text while both are on screen, elements
appearing after the clip ends, unknown types/colours, and warns when a scene goes > 8 s
without a new beat. It does NOT check text crossing lines/shapes - **Read the frames**:
`work/frames/<pid>-mid.png`, `-end.png`, `doc-contact-sheet-*.png`.

## 3. Render (heavy)
```bash
pipeline/heavy.sh python3 pipeline/doc_render.py $EP > $EP/work/renders/render.log 2>&1
```
Resumable (skips finished clips; writes `*.part.mp4` first). Re-render one: `--only p007 --force`.
Draft: `--ss 1` (no anti-aliasing on shapes; only a little faster - photo scaling and encoding dominate) - never for the final.
Speed (4 cores, `--ss 2`): ~0.7 min render per minute of video on the mixed test; photo
scenes and drifting maps ~1.1-1.2x real time, title/text scenes ~0.5x.
Done: `python3 pipeline/state.py $EP step visuals done`, then `video-assembly`.

## Testing without a voice
Give each scene a `"duration"` and run
```bash
pipeline/heavy.sh python3 pipeline/doc_render.py $EP --scenes $EP/work/test-scenes.json --standalone --preview
```
-> `work/renders/test-scenes/*.mp4` + `preview.mp4`. (`word:N` timing needs a script, so not here.)

## Extending
Add a `build_<type>(spec, ctx)` that returns an `Element` made of timed parts (use the
`text_part / line_part / poly_part / flow_part / marker_part` factories, give each part a `bbox`
so only that box is redrawn while it animates), register it in `BUILDERS`, test on a scratch
scene, and add it to the table above. Never edit `stickman.py`/`render_scenes.py` for this channel.
