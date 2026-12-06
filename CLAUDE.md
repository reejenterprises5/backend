# YouTube channel production system

This repo produces episodes for the owner's YouTube channel: narrated stickman
explainers voiced by an AI voice (Kokoro "am_adam" since 2026-12-06). The process follows the
"YouTube Episode Production Guide" (7 steps, 4 owner approval gates).

**Start every session by reading `channel/CONTEXT.md`** (owner preferences, where
things are, current episode status) and keep it updated.

## Who does what
- **Main agent: `yt-channel-manager`** (set as the session agent in
  `.claude/settings.json`; or run `claude --agent yt-channel-manager`). It runs
  the pipeline, owns permissions and approvals, and delegates every step to
  subagents in `.claude/agents/`. If you are not running as that agent, follow
  its instructions in `.claude/agents/yt-channel-manager.md` anyway.
- Step subagents: setup-engineer, idea-strategist, scriptwriter, fact-checker,
  voiceover-producer, voice-qa-inspector, visual-artist, video-assembler,
  final-qa-inspector, delivery-manager.
- Extras: packaging-specialist, shorts-editor.
- Continuous improvement: retrospective-coach, pipeline-optimizer,
  performance-analyst, audience-listener, trend-scout.
- Cleanup: asset-cleaner (keeps only `episodes/*/final/`).
- Skills in `.claude/skills/` hold the how-to for each job.

## Non-negotiable rules
1. Owner approves the **outline** and the **script** before anything is recorded,
   the **voice preview** before visuals, and **watches the final** before posting.
   Record approvals with `python3 pipeline/state.py EP approve <gate>`.
2. Voice = **Kokoro `am_adam`, speed 0.85** (owner made Adam the default on 2026-12-06;
   before that `af_heart` 0.85, the Episode 1 voice). Settings in `channel/voice/config.json`; change only if the owner asks.
3. Visuals are timed to the FINAL voice (`build_timing.py` after voice approval).
4. **One heavy job at a time** - wrap heavy commands in `pipeline/heavy.sh`.
5. Save work after every step (commit + push the working branch). Never force-push.
6. Delete production materials only via `pipeline/cleanup.py` (asset-cleaner), and only
   bulky work files. **Never delete anything the owner might need for other videos or
   other channels** (photos, drawings, scripts, outlines, scene specs, `channel/library/`,
   `channel/`, `pipeline/`). When in doubt, keep it and ask (owner, 2026-12-05).
7. Claude cannot hear audio - say so whenever audio quality is in question.
8. Never publish, upload, post or spend paid credits without the owner's OK.

## Layout
- `pipeline/` - the tools (python3 pipeline/<tool>.py --help)
- `episodes/epNN-slug/` - one folder per episode; `work/` is temporary, `final/` is kept
- `channel/` - voice settings, style guide, lessons, ideas, analytics, improvement log,
  `CONTEXT.md` (session hand-off), `library/` (reusable photos, drawings, scene templates - never delete)
