# Hand-off: Episode 14 (written 2026-12-17 by the Ep 13 Channel Manager)

Owner asked: "Start new video in a different session". No topic named yet.
Start the new session from branch `ep13-work` and work/push on `ep14-work`.

## First
Read CLAUDE.md, channel/CONTEXT.md (Owner preferences; Ep 11-14), channel/hook-examples.md,
channel/lessons.md (Ep 13, 12, 11 + "Audience"), channel/ideas.md, the episode-pipeline and
channel-style skills. Follow .claude/agents/yt-channel-manager.md.

## Topic
Ask the owner (AskUserQuestion, recommended first). Done: Poinsettias, Breath, Car warm-up.
Recommend #4 "Sugar Doesn't Make Kids Hyper" (holiday window to ~1 Jan); alternatives:
"Snow Isn't White", "The Great Wall Isn't Visible From Space"; optional "Research first"
(trend-scout, free tools only). Then `python3 pipeline/new_episode.py "<topic>" --minutes 1 --vertical`.

## Defaults (same as Ep 13)
- Ep 10 tool fixes still NOT on origin/ep10-work (db174ac); merge only if new pipeline commits
  appear; otherwise apply defaults by hand. No pipeline/ changes mid-episode.
- Myth-first hook (topic noun in second 1 and first frame, "Right? Wrong.", truth; 15-20 words).
- Short ~43-48 s, aim ~105-110 words incl. CTA "If that surprised you, like, comment, and
  subscribe for more."; 7 paragraphs; Pause 0.7 after p1-p6, 1.5 after CTA. (Ep 13: am_adam
  ~2.7 words/s; estimates ran 1.7-3 s short.)
- Voice Kokoro am_adam 0.85; full preview with real gaps (voice_preview.py --full).
- Map + cartoon look, public-domain NASA/USGS/NOAA (library first; only upload.wikimedia.org;
  never propose network changes - owner denied 2026-12-14). One orange accent. Nothing important
  in bottom 350 px; end-card "Image: NASA" top-right. No still stretch > 1.5 s. make_scenes.py
  committed at the episode root. Word timestamps via check_voice.load_16k.
- Facts: sourced only; health: "studies find no clear effect", no diet advice; excerpt-only OK.
  Re-run prep_script after fact-check edits.
- Voice QA: hand-accept compound splits / US spellings with a qa.json note; tell owner where to listen.
- Subagent briefs: one pipeline command per Bash call; only the manager runs state.py.

## Owner rules
4 gates (outline, script, voice_preview, final_watch) are the owner's; record exact words with
`state.py EP approve <gate> --note "..."`. No paid credits, no posting. One heavy job at a time
(pipeline/heavy.sh). Say Claude can't hear audio; send preview/final with SendUserFile. Commit +
push after every step (not a running agent's half-written files). Keep CONTEXT.md Ep 14 row
current. After final approval: retrospective, then cleanup; packaging only when asked.
