# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Hook rule (owner, 2026-11-28)
- Every video opens: "You've used X your whole life, but have you ever wondered...? Most people think..., but the reality is completely different." See `channel/hook-examples.md`. Applies from Episode 2 on; Episode 1 unchanged.

## Voice decision (2026-11-28)
- Owner listened to the cloned voice and prefers the original Episode 1 AI voice:
  **Kokoro `af_heart`, speed 0.85**. Use it for all episodes unless the owner says otherwise.
- Kokoro runs ~1 s per line on CPU (vs ~1 h per episode for Chatterbox), so step 3 now takes minutes.
- Kokoro is deterministic: retake a bad line by nudging speed or fixing the text, not by re-running.
- Whisper writes numbers as digits - the voice checker converts them before comparing.

## Audience
### First public check (2026-11-30, public page only - no Studio data yet)
Channel "Behind the walls." (@Behindthewalls-121), 4 long videos, all 14-15 min, all posted within ~2 days:
| Video | Age | Views | Thumbnail |
|---|---|---|---|
| You haven't really receiving electrons!! #electricity ... | 2d | 25 | auto frame from the video, no text |
| Why does our phone battery dies even when not used?? | 1d | 7 | AI photo style, not channel style |
| You'll never fear elevators after this!! #elevators ... | 1d | 9 | AI photo style |
| Why do we need water towers in modern day? #water ... | 10h | 4 | AI photo style |
- Too early to judge: YouTube needs ~1-2 weeks per video. Views per day are about the same across videos, so there is no real decline yet.
- Titles: fix grammar before upload (dies -> die, "haven't really receiving"), no hashtags or !!/?? in titles (hashtags go in the description), include the search phrase.
- Thumbnails: always make a custom one; never the auto frame. Match the video's look (stickman, off-white, orange spark): photo-real AI thumbnails promise a different video, and viewers who click leave early.
- Title and thumbnail must say the same promise (elevator: "never fear" vs "refuse to fall").
- Intro: get to the content within ~30 s; don't refer to earlier episodes in the hook.
- Next: connect the channel to vidIQ or send Studio numbers (impressions, CTR, avg view duration, retention) after 7 days.

## Episode 1 (from the production guide; the voice notes apply to the cloned voice, no longer used)
- **Voice sample sets the tone.** A sample read from a script gave a flat clone;
  settings could only partly fix it. Use a lively, unscripted 20-30 s sample.
- **Version 3 is the sweet spot.** Exaggeration 0.8 sounded right; 1.1 was over the top.
- **Time visuals to the final voice.** Animating to a placeholder voice forced a
  re-timing pass that sped scenes up by up to 1.5x.
- **Run one heavy job at a time.** Two jobs sharing the 4 CPU cores slowed both by more than 10x.
- **Share files via Google Drive** with "Anyone with the link"; private links can't be downloaded.
- **Download deliverables right away** - session files are deleted when the session
  ends, until GitHub access is fixed.
- **Very short lines** like "They spin." are the usual voice problem - merge or extend them.
