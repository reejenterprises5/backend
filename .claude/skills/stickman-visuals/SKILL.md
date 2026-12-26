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

**Timing** (`at`, optional `until`, `dur` = draw-in, default 0.5 s):
`1.5` = seconds after this paragraph's speech starts, `"40%"` = 40% through the
spoken line, `"word:9"` = around the 9th word. Make things appear when they're
said.

**Elements**
| type | keys |
|---|---|
| stickman | x, y (feet), h (height, 250-450), pose: stand wave point_right point_left think cheer shrug sit walk shiver lie kneel crouch crawl lean; mood: smile/surprised/none + worried/sad/scared/tired/pained/sleep; flip; head, scarf, coat, hood, sledge (see "Faces and clothing") |
| spark | x, y, r, rays, pulse(bool), spin - the orange "thing we follow" |
| text | text, x, y (centre), size (64), color (ink/accent/muted/#hex), underline |
| label | like text, size 44, `to: [x,y]` draws a leader line |
| arrow | from [x,y], to [x,y], color, width, head |
| box | xy [x0,y0,x1,y1], label, size |
| circle | x, y, r, label |
| path | points [[x,y],...] drawn progressively (wires, paths, graphs) |
| image | path, x, y, w (use sparingly; must match the style) |

| polygon | points, fill, color + width (outline, optional), round - snow, rock, walls, furniture |
| glow | soft light: x, y, r (lamp) / xy (window) / points + width (hot pipe); color (accent), strength (0.6), spread |
| flow | points in flow direction, width (16), color (accent), color_end (cools along the way), speed (140 px/s, 0 = stopped), round (30), gap, dash |
| water | xy (container), level: 0-1 or [from, to] with start/end, color (accent), surface (line colour), wave (4, 0 = flat) |
| snow | xy region, count (70), speed (70), size (4), drift, seed, floor: [[x,y],...] left to right = where flakes land |
| stars | xy region, count (90), size (1), seed |
| steam | x, y (base), w, h (rise), size, puffs, strength (0.35), speed |

Extra keys (all optional):
- box and circle: `fill`, `fill_opacity`; `"width": 0` = no outline.
- `fill` on polygon and box can be `["#top", "#bottom"]` for a vertical gradient.
- path and polygon: `round` = corner radius, for soft snowdrifts.
- any element: `opacity` 0-1 (not text fade-ins, those are automatic).
- any element: `move: {"to": [x,y], "start": 1, "end": "60%"}` (or `"by": [dx,dy]`; `"ease": true`;
  a list = several legs). `start` defaults to `at`, `end` to the scene end. With pose `walk` the
  legs swing only while moving, so nobody skates.
- stickman poses `shiver` (arms hugged, trembling) and `lie` (x = middle of body, y = surface,
  head left, `flip` = head right, face defaults to `sleep`). `sit` puts the hip 0.45 x h above y: for a seat at
  height Y use y = Y + 0.45 h.
- `hud: true` = stays put while the camera moves (day counter).
- `allow_overlap`, `allow_edge` silence the checker (e.g. someone walking into frame).

## Faces and clothing (all optional, on a stickman)
```json
{"type": "stickman", "x": 700, "y": 850, "h": 300, "head": 1.3, "pose": "walk",
 "mood": [["smile", 0], ["worried", "40%"]],
 "scarf": "#1FA6A0", "coat": "#5A6C96", "hood": true, "sledge": true,
 "move": {"by": [400, 0]}}
```
- `mood`: one name, or a list of [name, time] to change face mid-scene without a redraw.
- `head`: size multiplier with a finer outline. **Use 1.3 on everyone in a scene that relies on
  faces** - moods then read at h 205 (cutaway size) and up. At the normal head size use h 300+.
- `scarf`: colour. Hangs when still, streams behind while a `move` is running, follows every pose.
  **Noor = teal `#1FA6A0`, in every scene.** "You" never wears one.
- `coat`: colour of a knee-length polar coat with sleeves and mittens. `hood`: true (= coat
  colour) or a colour. Polar suit = `#5A6C96`.
- `sledge`: true, or the load's colour. Pulled behind: direction comes from `move`, else `flip`.
  It reaches 1.2 x h behind the figure; the checker counts it. Flat ground only; ignored when lying.
- `hood_face`: `"clear"` lets the room show through the hood - **use it indoors and in front of
  snow** - or give a colour. Default = the scene's background colour (right under a night sky).
- `mask`: true or a colour, covers the mouth (the eyes still carry the mood). `snowshoes`: true or
  a colour, shown in upright poses only. Noor's walk = scarf + coat + hood + mask + snowshoes + sledge.
- Bent poses `kneel`, `crouch`, `crawl`, `lean` face right; `flip` or a `move` to the left turns them.
  x = the hips, y = the floor. `crawl` moves arms and legs only during a `move`. `lean` rests its
  hands on a surface 0.43 x h high, 0.3-0.5 x h in front (put the table top there); `tilt` (35)
  changes how far the back bends, and moves the hands with it.
- Tiny figure in a wide shot: h 70 still reads with scarf, hood and sledge; faces need about h 150+.

## Dark, full-colour scenes (opt-in, per scene)
Put these next to `"elements"`. Without them a scene is off-white, as always.
```json
{"p001": {"background": ["#03050D", "#1D3160"],
          "camera": {"from": [960,540,1], "to": [985,560,1.09]},
          "fade_in": 0.8, "fade_out": 0.8,
          "elements": []}}
```
- `background`: one colour or a top-to-bottom list. On a dark one, `ink` and `muted` turn light by
  themselves; `"ink": "#hex"` overrides.
- `camera`: [centre x, centre y, zoom 1-2]; optional start, end, ease. Keep zoom under ~1.15 for a slow push.
- **Worked example:** `examples/dark-cutaway.json` in this skill (the Episode 3 bathhouse).
  Copy it and change the counter, level or people rather than starting from nothing.
- Draw order = list order. Put still things first and moving ones (flow, stickmen, steam, snow)
  last: the still part at the back is drawn once and reused, which keeps rendering quick.
- Subtitle area (x 420-1500, y 880-1010): plain dark ground only. Bring pipes in at x < 420 or > 1500.
- `--check` also tests contrast on scenes with a `background`, pipes crossing text or subtitles, and
  positions every 0.5 s when something moves. It ignores polygons, paths, glow, snow and water, so
  look at the frames too. It draws the end of each scene only.

**Style rules** (default look; for the dark look see `channel/style-guide.md`): off-white background, black ink, orange ONLY for the spark /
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
Time: about 0.6-0.7 s per second of video for the usual style, about 2 s for a dark scene
with camera, snow and steam all moving. Draft speed: `--ss 1` (aliased edges, ~3x faster) - never for the final.
Done: `python3 pipeline/state.py EP step visuals done`.

## Extending the library
New drawing needs -> add a `draw_<type>(cv, el, p, t)` to `pipeline/stickman.py`,
register in `DRAW`, add a bbox in `render_scenes.element_bbox` if it can
overlap text, test on a scratch scene, and document it in the table above.
