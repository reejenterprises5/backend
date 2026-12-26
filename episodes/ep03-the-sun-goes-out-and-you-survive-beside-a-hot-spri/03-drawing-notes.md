# Drawing notes for the visual artist (Episode 3)

Look: dark full-colour. Orange = heat only. Noor always wears scarf #1FA6A0; you never do.
Start from `.claude/skills/stickman-visuals/examples/dark-cutaway.json`; options are in the stickman-visuals skill.
Build recurring props once in a helper script (radio, log book, chessboard, sacks, thermometer, bunk, drain, cutaway).
Draft first: p047 (key cutaway) and the p005-style split screens. Check changes partway through a scene with a draft render, not only `--check`.

## Workarounds for what the renderer can't draw
- Sky/room colour change: start with the first colour, fade a full-frame polygon in; swap ink with until/at, dur 0.01.
- Dashed lines: `flow` with line = background colour, light dash_color, speed 1.
- Fade out: fade a background-coloured patch over it.
- Colour change on an object: fade the new colour over the old shape.
- Split screen: two filled halves + divider; keep elements inside their half (nothing is clipped).
- Long tilt/zoom: camera zoom 1.8, one move per scene.
- Rotation (clock, fan, dials, tipping king): 3-6 drawn positions swapped with at/until. Never use `spark` (always orange).
- Holding objects: draw the prop at the hand, same `move` as the figure. Digging/hammering: alternate two poses.
- Missing gestures: nearest pose + mood (shiver, think, lie + move for a fall).
- Sitting sideways / in bed: `sit`, then draw table or blanket over the legs.
- Close-ups: polygons and thick paths; faces = stickman h 780, head 1.3.
- Gas/draughts: curved paths or tinted `steam`; gas layer = green `water` with opacity.
- Frost/ice growth: thick pale blue path, long dur.
- Pipe thinning/stopping: swap to a second, thinner or stopped `flow`.
- Curved water: polygons (`water` is rectangles only).
- Rain: fast pale blue `snow`. Flames: two orange polygons alternating.
- Counters: one text per value with at/until, dur 0.01.

Hand positions as fractions of h from x,y (sideways, up): point_right .40,.75; wave .22,1.06;
think .21,.80; kneel .39,.37; crouch .50,.28; lean .47,.43.
