# Channel style guide

Living document - `pipeline-optimizer` updates it when lessons or analytics
show something better.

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
- Subtle, event-synced effects on every episode: paper whoosh on scene changes, a longer swish on chapter changes, soft pop/tick when dots and labels appear, pencil/marker scribble while lines draw, a stronger "reveal" accent for sparks, MYTH stamps and big orange text.
- Narration always dominant: effects about 25 dB under the voice in pauses and ~31 dB under while it speaks (sidechain ducking); a very quiet room tone (~35 dB under) fills the gaps.
- All sounds are synthesised locally from noise (`pipeline/sfx_library.py`); levels in `channel/sfx/config.json`.

## Deliverables
- episode.mp4 (burned subtitles), episode-no-subs.mp4, captions.srt, chapters.txt.
