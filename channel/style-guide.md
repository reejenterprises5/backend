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

## Deliverables
- episode.mp4 (burned subtitles), episode-no-subs.mp4, captions.srt, chapters.txt.

## Owner format preferences (set 2026-12-02, from Ep4 "New video type" and Ep5 planning)
- **One theme, exactly 3 surprising facts**, 10-12 min. Topic should be one few/no YouTube explainers cover (trend-scout checks; "not found" is never proof).
- **Fun and unique**: playful narration, surprises and a running visual gag, not a dry lecture.
- **Sound effects on as many beats as fit**: every paragraph gets a `Sound:` line (`name@word:N -6dB`, `@seconds` or `@NN%`, levels -6 to -20 dB, occasional `Pause: 1.5`). Sound effects only, no music unless the owner asks. Keep effects under the voice so narration stays clear.
- **Drawn clips** (silent 16:9 viewfinder-style clips, full or inset, >=25 s apart, credit "Drawn clip"): plan a few per episode.
- Chapter titles never spoil the twist.
- Pipeline tools for sfx/clips live with the Ep4 work; check they exist on the branch before starting voice/visuals.
- Never use paid credits (ElevenLabs video, vidIQ generation) without the owner's OK.
