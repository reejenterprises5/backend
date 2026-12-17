# Anime channel (new, separate from the stickman explainer channel)

Owner's own characters and story, animated by a free procedural engine built
here: characters are drawn in code (no AI image model, no art files, no GPU).

## Status
- **Prototype v1** (`demo/prototype-v1.mp4`, 6 s, no audio): placeholder
  character with blinking, simulated talking, breathing, hair sway, head tilt,
  eye look, drifting clouds and a slow camera push-in.

## Engine
- `engine/character.py` - the character drawn from traits (skin, hair, eyes,
  outfit, accent colour, bangs) and an animation state per frame.
- `engine/render_demo.py` - background, timing, camera, ffmpeg encode.
  Run: `pipeline/heavy.sh python3 anime/engine/render_demo.py OUT.mp4 --still OUT.png`

## Next
1. Owner's characters and story -> `story/` (story bible, character sheets).
2. Character traits from the sheets (hair styles, outfits, expressions).
3. Lip-sync to real voice audio, scene files, multiple characters, poses.
4. Same approval gates as the main channel; nothing is posted without the owner's OK.
