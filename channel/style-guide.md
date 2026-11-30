# Channel style guide

Living document - `pipeline-optimizer` updates it when lessons or analytics
show something better.

## Host (Episode 3 onward)
- Permanent character **Ada** - nerdy stick woman, `host` element - explains every video.
- Intro: hook first, then Ada's intro line. Outro chapter: payoff + Ada asks viewers to subscribe.
- Details: `channel/character.md`, lines in `channel/character.json`, look in `channel/assets/host-model-sheet.png`.

## Story
- **Open with the owner's 3-beat hook** (see `hook-examples.md`): "You've used X your whole life, but have you ever wondered...? Most people think..., but the reality is completely different."
- Hook question in the first 10 seconds.
- "Follow one thing" through the whole story (an electron, a coin, a raindrop).
- Twist around 60-70% in.
- Payoff line that answers the hook.

## Narration
- AI voice: Kokoro "af_heart", speed 0.85 (Episode 1 voice, owner's choice). Friendly, like telling a friend something exciting.
- ~150 words/minute, short sentences, "you".
- Numbers written as words in the script.
- No lines under ~4 words standing alone.

## Visuals
- Stickman drawings, black ink #222222 on off-white #F7F4EC.
- One accent: orange #FF7A1A = "the spark" (what we follow / the key idea).
- Sparse frames, max ~3 labels, nothing in the bottom 140 px (subtitles).
- A new visual beat every 5-8 seconds; things appear when they're said.

## Sound
- **Sound effects yes, music never** (owner, 2026-11-30: videos felt hard to watch for long). No songs, melodic beds or tonal loops.
- Effects must be clearly audible (owner watched Ep03 with effects 18 dB under the voice and heard none): about 9 dB under the speech level (effects ~-23 dBFS in a -14 LUFS mix), true peak under -1 dBTP.
- Event-synced: whoosh on scene changes and slide-ins, a longer swish on chapter changes, pop on labels/text, ding on the spark, thud when something lands, pencil/marker scribble while lines draw. About 6-10 a minute, never two within 2 s.
- One system: `pipeline/sfx.py`, sounds made by code in `channel/sfx/`, levels in `channel/sfx/config.json`.

## Deliverables
- episode.mp4 (burned subtitles), episode-no-subs.mp4, captions.srt, chapters.txt.
