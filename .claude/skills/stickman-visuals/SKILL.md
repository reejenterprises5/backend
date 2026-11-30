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

## 0b. Apply fact-check rows that touch the screen (before any scenes / `scenes-src/`)
```bash
grep -n -i "visual\|label\|on screen\|on-screen\|optional" EP/02-factcheck.md
```
List every row in the `02-factcheck.md` table whose Paragraph column says
"(Visual)", or whose verdict / suggested wording mentions a Visual line, label,
caption or other on-screen text - including **OK rows with an "Optional:"
wording**. For each one, use the checked wording in the scene (or note why not
in your report). Script `visual` fields already include applied FIX rows; the
optional label wordings are NOT applied anywhere else. Ep02: row #64 ("over a
billion times heavier") was missed, so p035 had to be rendered twice.

## 1. Write `EP/scenes.json`
One key per paragraph id (`p001`...), read the `visual` field in `script.json`.
```json
{"p001": {"elements": [
  {"type": "stickman", "x": 640, "y": 880, "h": 380, "pose": "think", "at": 0},
  {"type": "spark", "x": 1200, "y": 480, "r": 60, "at": "40%"},
  {"type": "label", "text": "electron", "x": 1200, "y": 330, "to": [1200, 430], "at": "word:9"}
]}}
```
Canvas 1920x1080. Keep everything inside x 40-1880, y 40-1040, and out of the
subtitle box `render_scenes.SUB_BOX` (about x 404-1516, y 880-1017; derived from
the subtitle style in `pipeline/common.py`). In the centre that means y < 880.

**Timing** (`at`, optional `until`, `dur` = draw-in, default 0.5 s):
`1.5` = seconds after this paragraph's speech starts, `"40%"` = 40% through the
spoken line, `"word:9"` = around the 9th word. Make things appear when they're
said.

**Elements**
| type | keys |
|---|---|
| stickman | x, y (feet), h (height, 250-450), pose: stand wave point_right point_left think cheer shrug sit walk; mood: smile/surprised/none; flip |
| host | **Ada, the channel host (Episode 3+)** - same keys/poses as stickman (h 200-420); nerdy stick woman with round glasses, bun + pencil, skirt. Must be in the first and last scene and in >= 1 scene per chapter. See `channel/character.md` |
| spark | x, y, r, rays, pulse(bool), spin - the orange "thing we follow" |
| text | text, x, y (centre), size (64), color (ink/accent/muted/#hex), underline |
| label | like text, size 44, `to: [x,y]` draws a leader line |
| arrow | from [x,y], to [x,y], color, width, head |
| box | xy [x0,y0,x1,y1], label, size |
| circle | x, y, r, label |
| path | points [[x,y],...] drawn progressively (wires, paths, graphs) |
| image | path, x, y, w (use sparingly; must match the style) |

**Any element** can also take:
| key | meaning |
|---|---|
| `enter` | `"slide-left"` / `"slide-right"` / `"slide-up"` / `"slide-down"` = slides in already drawn, moving in that direction, from just off-frame, eased, 0.4 s (`enter_dur` to change). So `slide-left` comes in from the RIGHT edge. Clearer aliases: `"from-left"`, `"from-right"`, `"from-top"`, `"from-bottom"` (the edge it comes from). Without `enter`, elements draw in as before. Optional `enter_dist` (px) = slide distance; give every part of a multi-element diagram the same value so it slides in as one piece. |
| `sfx` | sound effect for this element's entrance: `"whoosh"`, `"swish"`, `"pop"`, `"ding"`, `"thud"`, `"scribble"`, `"marker"`, or `"none"` to silence an automatic one. A `"thud"` on a sliding element plays when it lands. |

**Slides and sound effects.** Use a slide for a whole diagram or panel arriving
(e.g. a box with its contents, a map), not for single labels. Sound effects
come automatically from `pipeline/sfx.py` and must be clearly audible (owner,
Ep03: at -18 dB he heard none; now ~9 dB under the voice, ~7-10 a minute):
- scene change = whoosh, chapter change = a longer swish (just before the cut);
- slide-in = whoosh; drop from the top (`from-top` / `slide-down`) = thud when it lands;
- spark / orange or underlined text = ding; text and labels = pop;
- a line / arrow / unlabelled box that draws in over >= 0.3 s and >= 150 px =
  pencil scribble (orange = marker), cut to the drawing's `dur`.
Silent: stickmen / host / circles / images, short strokes (dashes drawn one by
one), anything already there on the scene's first frame (the cut has its own
whoosh), and a shape re-shown at new positions (faked motion) or identical copies.
Rate limit: none within 2 s of another, at most 2 entrance cues per scene (cut
whooshes don't count); higher priority wins (chapter > slide/drop/ding > cut/pop >
scribble). Repeats use 3 round-robin variants. Use `sfx` for moments that
really earn a sound (e.g. `"thud"` when a cable hits the seabed) and `"none"` on
anything that would distract from the words. Explicit `sfx` cues are always kept,
so don't pile them up. Check the
list with `python3 pipeline/sfx.py cues EP` (needs `work/timing.json`).

**Style rules:** off-white background, black ink, orange ONLY for the spark /
the one key idea; <= 3 labels on screen; big empty space; one new visual beat
every 5-8 s (split long paragraphs into several timed elements); from Episode 3 the
recurring character is the host Ada (`host` element) - use plain `stickman`s only for
other people in the story; `--check` flags intro/outro scenes without her.
**No empty screens:** every scene has a first element at `at` <= 0.5 s (each
scene starts blank - nothing carries over from the previous one), and never
more than 5 s without something new appearing or moving. A small grey note
does not count as a beat (elevator Episode 3: a scene blank for 2.1 s, another near-empty
for ~6 s; water-tower Episode 3: a chapter opener empty for ~5 s). Not checked
automatically on this branch - look for it on the contact sheet.

**Save mid-step (Episode 2 lost its whole visuals step when a session ended).**
`work/` is not saved, so commit + push `scenes.json` and any generator script
(`scenes-src/`, and any renderer change) at three points: (1) as soon as the first
draft exists, (2) when `--check` reaches 0 issues, (3) before the full render.
```bash
git add EP/scenes.json pipeline/stickman.py pipeline/render_scenes.py
[ -d EP/scenes-src ] && git add EP/scenes-src    # the generator, if you use one
git commit -m "EP: visuals - <draft | layout check clean | before render>"
git push -u origin "$(git branch --show-current)"    # never force-push
```

## 2. Check layout (fast) - repeat until 0 issues
```bash
python3 pipeline/render_scenes.py EP --check
```
Fix every ISSUE (overlaps, edges, elements appearing after the scene ends,
unknown `enter` / `sfx` names).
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
