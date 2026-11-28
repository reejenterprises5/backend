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
  {"type": "stickman", "x": 640, "y": 850, "h": 380, "pose": "think", "at": 0},
  {"type": "spark", "x": 1200, "y": 480, "r": 60, "at": "40%"},
  {"type": "label", "text": "electron", "x": 1200, "y": 330, "to": [1200, 430], "at": "word:9"}
]}}
```
Canvas 1920x1080. Keep everything inside x 40-1880, **y 40-860**: the bottom 220 px
is for burned-in subtitles (two-line cues start at about y 905; Episode 3 shaft
floors at y 900-920 were hidden behind them). Put ground lines / stickman feet at
y <= 860. The checker flags anything lower, including paths and arrows.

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
| image | path, x, y, w (use sparingly; must match the style) |
| cross | x, y, r, color (accent), width - hand-drawn X for "crossed out" (may overlap what it crosses) |
| scissors | x, y (pivot), size, angle (blade direction, 0 = right), open, snip (animate), arm (sleeve length; 0 = no hand) |
| wheel | x, y, r, spin (turns/s), spokes, groove - pulleys, governors, drums |
| gauge | x, y, r, start, value (needle sweeps over `dur`), mark (orange trip mark) |
| doors | xy, mode close/open (animated over `dur`) or closed/opened - sliding elevator doors |
| group | children, move [dx,dy], dur, move_at, motion out/linear/in, instant, clip [x0,y0,x1,y1] - things that slide together (a car + its ropes) |

Extra keys: `box`/`path` take `fill` and `dash`; `stickman` takes `angle` (90 = lying);
any element takes `allow_overlap: true` for deliberate overlaps (hat on a head, X over a stamp).

**Style rules:** off-white background, black ink, orange ONLY for the spark /
the one key idea; <= 3 labels on screen; big empty space; one new visual beat
every 5-8 s (split long paragraphs into several timed elements); keep a
recurring stickman character across the episode for continuity.
**No empty screens:** every scene has a first element at `at` <= 0.5 s (each
scene starts blank - nothing carries over from the previous one), and never
more than 5 s without something new appearing or moving. A small grey note
does not count as a beat (Episode 3: p039 blank for 2.1 s, p049 near-empty for ~6 s).

**Save mid-step (Episode 2 lost its whole visuals step when a session ended).**
`work/` is not saved, so commit + push `scenes.json` and any generator script
(and any renderer change) at three points: (1) as soon as the first draft
exists, (2) when `--check` reaches 0 issues, (3) before the full render.
```bash
git add EP/scenes.json pipeline/stickman.py pipeline/render_scenes.py
[ -f EP/build_scenes.py ] && git add EP/build_scenes.py    # the generator, if you use one
git commit -m "EP: visuals - <draft | layout check clean | before render>"
git push -u origin "$(git branch --show-current)"    # never force-push
```

## 2. Check layout (fast) - repeat until 0 issues
```bash
python3 pipeline/render_scenes.py EP --check
```
Fix every ISSUE (overlaps, frame edges, the subtitle area below y 860, elements
appearing after the scene ends) - issues block the render. Also fix every WARN
(empty start > 1.0 s, > 5 s with nothing new); a WARN doesn't block, but leave
one only if the stillness is deliberate and say why in your report. The first
run is kept in `work/frames/layout-issues-first.json` with counts per type -
mention any false-alarm type there in your report so the checker can be fixed.
Then **Read `work/frames/contact-sheet-*.png` and look**: does each frame match
its Visual note? readable? balanced? Fix and re-check.

## 3. Render (heavy)
```bash
pipeline/heavy.sh python3 pipeline/render_scenes.py EP > EP/work/renders/render.log 2>&1
```
Resumable (skips existing). Re-render one scene: `--only p007 --force`.
Draft speed: `--ss 1` (aliased edges, ~3x faster) - never for the final.
Done: `python3 pipeline/state.py EP step visuals done`.

## Reuse: scene generator template (Episode 3)
For more than ~20 scenes, write `scenes.json` with a small Python generator
instead of by hand. Start from
`episodes/ep03-why-elevators-can-t-just-plummet/build_scenes.py` (1,127 lines):
- helpers worth keeping: `A("phrase")` = time a phrase is spoken (same maths as
  the renderer; collects missing phrases and fails loudly), `END()`, short
  element makers `T L P B C AR X SM SP WH G`, `slide_in`, `walk`, `zigzag`,
  `tick`, `stamp`, `bubble`, `text_left`;
- mechanical builders: `shaft`, `ropes`, `car`, `moving_car`, `cw` (counterweight),
  `cw_rope`, `sheave`, `governor`, `full_shaft` - reuse for any shaft, lift,
  pulley or vehicle scene;
- usage: copy to `EP/build_scenes.py`, set the `EP =` line to
  `EP = Path(__file__).resolve().parent` (the Ep03 copy still says `parents[2]`,
  from when it lived in `work/scenes/`), delete the episode's `scene(...)` blocks,
  write new ones, run `python3 EP/build_scenes.py`.
- Its shaft bottom `SBOT = 920` and ground y 880 predate the y 860 rule - lower
  them (e.g. `SBOT = 850`) before reuse.
Commit the generator with `scenes.json` (see "Save mid-step").

## Extending the library
New drawing needs -> add a `draw_<type>(cv, el, p, t)` to `pipeline/stickman.py`,
register in `DRAW`, add a bbox in `render_scenes.element_bbox` if it can
overlap text, test on a scratch scene, and document it in the table above.
