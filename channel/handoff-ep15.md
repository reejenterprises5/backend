# Hand-off: Episode 15 (written 2026-12-17 by the Ep 13/14 Channel Manager)

Owner asked: "Next episode in different session with the topic why are we alone in the
universe or are we alone in the universe?" The Ep 13/14 session hit the session depth limit,
so the owner starts the new session. Start it from the latest `ep13-work`; work and push on
`ep15-work` (create it from ep13-work).

## First
Read CLAUDE.md, channel/CONTEXT.md (Owner preferences; Ep 13-14), channel/hook-examples.md,
channel/lessons.md (Ep 14, 13, 12 + proposals + "Audience"), channel/handoff-ep14.md (same
defaults), the episode-pipeline and channel-style skills. Follow .claude/agents/yt-channel-manager.md.

## Topic (owner's choice - do not change it)
"Are we alone in the universe?" (owner's wording: "why are we alone in the universe or are we
alone in the universe?"). Create it with
`python3 pipeline/new_episode.py "Are We Alone in the Universe" --minutes 1 --vertical`, then go
straight to the outline (no topic question). Ask the owner only if the title wording needs a choice.

Outline notes for the idea-strategist:
- Honest framing: nobody knows yet. Do NOT claim "we are alone" or "aliens exist". The myth-first
  hook must flip a belief that really is wrong, e.g. "If aliens existed, we'd have found them by
  now. Right? Wrong. We've barely looked." (we have searched a tiny fraction of the sky/signals;
  SETI "glass of water from the ocean" comparison, if sourced). Alternative angle: the Fermi
  paradox ("Where is everybody?") with Drake-equation style reasoning.
- Facts only from strong sources: NASA (exoplanet count - check the current NASA Exoplanet Archive
  figure, habitable-zone planets), SETI Institute, ESA, peer-reviewed summaries. Give numbers as
  "more than X" and date them. Avoid UFO/UAP claims except "no confirmed evidence".
- Visuals: perfect for the NASA look - public-domain NASA imagery from channel/library/photos
  (Blue/Black Marble, earth_disc.png) plus any NASA space images from upload.wikimedia.org only;
  never propose network changes. One orange accent (e.g. Earth's "pale blue dot" or a signal ping).

## Defaults (same as Ep 14)
Myth-first hook (15-20 words, topic in second 1 + first frame, "Right? Wrong."). Short ~43-48 s,
~105-110 words incl. CTA "If that surprised you, like, comment, and subscribe for more."; 7
paragraphs; Pause 0.7 after p1-p6, 1.5 after CTA. Kokoro am_adam 0.85; full voice preview
(voice_preview.py --full). Map + cartoon look; nothing important in bottom 350 px; end-card
"Image: NASA" top-right; no still >1.5 s; keep animation keyframes modest (Ep 14 render was 4x
slower); don't flip cartoon_person figures (arms bug). make_scenes.py at episode root. Word
timestamps via check_voice.load_16k. Fact-check excerpt-only OK; re-run prep_script after edits.
Subagent briefs: one pipeline command per Bash call; only the manager runs state.py.
Ep 10 tool fixes: merge origin/ep10-work only if it has new pipeline commits (last: db174ac).

## Owner rules
4 gates (outline, script, voice_preview, final_watch) are the owner's; record exact words with
`state.py EP approve <gate> --note "..."`. No paid credits, no posting. One heavy job at a time
(pipeline/heavy.sh). Say Claude can't hear audio; send preview/final with SendUserFile (the owner
says "send me the final video when ready" - keep gate questions short). Commit + push after every
step. Keep CONTEXT.md Ep 15 row current. After final approval: retrospective, then cleanup;
packaging (final/metadata.md) when the owner asks ("Metadata").
