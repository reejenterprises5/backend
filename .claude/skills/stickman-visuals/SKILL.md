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
| stickman | x, y (feet), h (height, 250-450), pose: stand wave point_right point_left think cheer shrug sit walk; mood: smile/surprised/none; flip |
| spark | x, y, r, rays, pulse(bool), spin - the orange "thing we follow" |
| text | text, x, y (centre), size (64), color (ink/accent/muted/#hex), underline |
| label | like text, size 44, `to: [x,y]` draws a leader line |
| arrow | from [x,y], to [x,y], color, width, head |
| box | xy [x0,y0,x1,y1], label, size |
| circle | x, y, r, label |
| path | points [[x,y],...] drawn progressively (wires, paths, graphs) |
| image | path (absolute, or relative to the episode folder, e.g. `work/images/chip.jpg`), x, y (centre), w, optional h (cover-crop, aspect kept), caption, credit, tone (`natural`/`ink`), highlight [x0,y0,x1,y1] (fractions of the picture) + highlight_shape (`box`/`ellipse`), frame (default true; false = no mat, keeps transparency), at/dur (fade-in), move. See "Pictures" below |

### Rich elements (Ep8; all optional, older scenes unchanged) - code in `pipeline/stickman_rich.py`
| type | keys |
|---|---|
| stickman (new keys) | poses `reach tap surprised smug`; `mood` also `smug`/`meh`; `big_eyes`, `look` (left/right/camera), `props` list of `cap hoodie mask apron hair`, `shiver`, `shadow`, `head_fill` |
| scene_bg | `preset`: `shop` `night` `dusk_map` (gradient, vignette, lit props). Draw first |
| title_card | text (`\n` lines), `highlight` (the orange word), x, y, size, `dark`; slam-in, give `dur` 0.3 and `until` |
| caption_word | text, x, y, size, color, angle (white word with ink outline, pop) |
| smoke | x, y (base), r, dur (puff that fades by itself) |
| prop | `kind`: card terminal phone magnifier tick cross cat coffee lamp bubble tag stamp keybox chip coil house swing pile bank desk electron zip magnet wifi plug plant headphones; kind keys in the source (`tag` uses `xy`) |
| orbit | points (closed), n, r, speed, `fig`, `osc` (dots running round a loop) |
| bar | xy, f0, f1 (fill fraction tween over the draw-in) |
`stickman_rich.hand_xy(stickman_el)` gives the hand position to put a card/phone in it. Import `stickman` before `stickman_rich`.

### Pictures (the `image` element) - real things next to the stickman
Use pictures of real things (a MEMS chip, a phone rotating, a diagram) to vary the visuals, mixed with 2D
mechanism animations. Put the stickman beside the picture (pointing at it), not on it.
```json
{"type": "image", "path": "work/images/mems.jpg", "x": 1250, "y": 400, "w": 640, "tone": "ink",
 "caption": "Inside the chip", "credit": "Photo: A. Author, CC BY-SA 4.0",
 "highlight": [0.4, 0.35, 0.6, 0.6], "at": "word:6"}
```
- Drawn with an ink border, rounded corners and an off-white mat; caption (muted ink) and credit (tiny, grey)
  sit under the frame. `--check` treats frame + caption + credit as one box (frame edge, subtitle area, overlap
  with labels/text/boxes), also along a `move`. A missing file is an ISSUE naming the file (and a render error).
- `tone: "ink"` = duotone in ink/off-white so a colour photo sits in the channel style; `natural` keeps colours.
  Use `ink` for busy photos, `natural` when colour is the point. The highlight (orange) fades in with the picture.
- The scene cache includes the picture's bytes: replacing a file re-renders the scenes that use it.
- Keep captions short (one line, or `\n`); the box is centred on x, so check width with `--check`.
- **Licences**: only public domain, CC0, CC BY, CC BY-SA. Never NC/ND/GFDL-only/fair use/screenshots of other
  people's videos. Get pictures with `python3 pipeline/fetch_images.py EP list.json` (list = Commons file titles; it
  downloads ~1280 px into `EP/work/images/`, refuses other licences, writes `work/images/credits.json` with
  title, author, license, license_url, source_page, and prints a credits block for the video description).
  Put the credits block into the description (delivery step) and show the short `credit` on screen. Pictures made
  by us (drawn with PIL, own photos) need no credit. Claude cannot judge a photo's content reliably: look at the
  sample frame and check that the picture really shows what the caption says.

### Motion: the `move` tween (any element)
Add `"move"` to make an element travel from where it is drawn to other positions:
`{"to": [x,y]}` or `{"via": [[x,y],...]}` (waypoints, absolute positions of the element's
anchor: x,y; box = top-left; arrow = `from`; path = first point), `"at"` (when it starts; same
time formats as `at`; default = right after the draw-in), `"dur"` (seconds, default 1.0),
`"ease"` (`inout` default, `linear`, `out`), `"smooth": true` (round the corners, good for
hops/arcs), `"r_to"` (spark/circle radius at the end, e.g. Pip shrinking).
```json
{"type": "spark", "x": 200, "y": 460, "r": 60, "at": 0.2,
 "move": {"via": [[900,460],[1000,380],[1100,460],[1700,460]], "at": "word:3", "dur": 3, "smooth": true, "r_to": 30}}
```
The element keeps its look and shifts as a whole. `--check` tests the whole path (union of the boxes at the
start and every waypoint) against the frame edge and subtitle box, and flags a move that ends after the scene;
use `allow_overlap` on a moving label/text if the union box makes a false overlap warning. Moving scenes render
every frame (slower), so only move what matters. Keep a still moment so the narration lines up.
Elements without `move` render exactly as before.

### Sound effects (scene key `sfx`, not an element)
`"sfx": ["pop", {"cue": "boop", "at": "word:9", "gain": -3}]` next to `"elements"`; mixed by `assemble.py`.
Names, levels and ducking: `channel/sfx/README.md`. Unknown names are skipped. Claude cannot hear them.
**Density: about 2 cues per minute of narration** (Ep8 had about 40 in 9.6 min and was trimmed to 20 by hand). `assemble.py` prints the cues per minute and warns above 3/min.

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
overlap text, test on a scratch scene (and add a regression test in `pipeline/tests/`), and document it in the table above.
