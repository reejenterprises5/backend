# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Episode 6 - Winter Isn't Because the Sun Is Far Away, vertical Short (2026-12-06)
- Time: about 8 h 15 min wall clock (state created 10:19, owner final_watch 18:32); production active about 4 h 30 min (to final_check 14:47). Owner time: 4 gates, each approved on the first reply. Per step vs guide: idea 3 min logged (10:19-10:21; trend-scout research ran first, not logged) vs 10; outline gate wait 2 h 0 min (10:21-12:21); script + fact-check 69 min (12:21-13:30) vs 20, including the owner's mid-script reference Short and CTA request (prep_script re-run 7 -> 8 paragraphs); voice 27 s; voice QA 36 s + preview gate 13 min; visuals 58 min (13:46-14:44, render itself 4 min 20 s) vs 60-120; assembly 45 s; final check 48 s; final watch wait 3 h 46 min. Slowest step: visuals, because the new look (owner reference Short 2e4q9UJfJt0) needed new renderer elements (cartoon_person, sun, poly, pin, snow, button, icon), 5 NASA photos and 2 templates; script was second (new rules arrived mid-step). Permission prompts stalled voice QA and the visual artist twice until the owner approved.
- Voice: 0/8 lines retaken (qa.json all ok, error 0.0 on every line; numbers written as words - "twenty-three and a half", "three percent" - passed via digit conversion). Shortest line p007 "So winter isn't distance. It's angle." (2.4 s, 6 words) was fine. am_adam 0.85 now the channel default, no voice redo (Ep 4 lesson applied).
- Length: 130 words incl. CTA -> preview 48.2 s, but the final is 57.5 s: build_timing pause_after/beat timing adds about 9 s over the preview's 0.35 s gaps. Only 2.5 s under the 60 s Short limit; owner approved the voice without hearing the real pacing.
- Visuals: layout-issues.json empty (0 issues). Claude reviewed 15 full 9:16 frames (contact sheet still 16:9-cropped). Commons thumb.wikimedia.org is blocked; upload.wikimedia.org works. Reusable assets saved to channel/library (5 NASA public-domain photos with credits, templates end-cta.json, map-cartoon-demo.json).
- Assembly: raw narration -18.5 LUFS; assemble needed the limiter/loudnorm to reach -14.0 LUFS (qa pass). am_adam is consistently quiet (Ep 4 -16.1).
- Owner feedback: outline "Approve"; script "Approve, Many people" (hook Most -> Many per fact-check); voice "Yes"; final posted by owner ("you did a nice job"). Mid-script standing rules: like/comment/subscribe ending on every video; map/satellite background + flat cartoon characters. Claude viewed only free thumbnails of the reference (vidIQ transcript/watch tools cost credits; vidIQ demand numbers were estimates). An ambiguous "Yh I'm done with it" (meant Ep 5) was asked about, not recorded (Ep 4 lesson applied); Ep 5's archived session was unarchived to relay it.
- Risk: other sessions are making Ep 7/Ep 8 on another branch - episode numbers can collide.
- Keep doing: fixing the voice before the build; asking on ambiguous replies; fact-check wording changes offered to the owner at the script gate; saving reusable art/templates to channel/library; reviewing full-size vertical frames; free/public-domain imagery with credits.
### Proposals for pipeline-optimizer
1. Make `voice_preview.py` use the same pause_after/beat gaps as `build_timing.py` (or print the planned video length next to the preview) - preview 48.2 s vs final 57.5 s; owner approves the real pacing and a Short cannot silently pass 60 s.
2. Short length guard: `prep_script.py`/`build_timing.py` warn when a vertical plan exceeds about 55 s; budget about 110-115 words incl. the CTA line - 130 words gave 57.5 s.
3. Pre-approve the routine tools for subagents in `.claude/settings.json` (voice QA scripts, render_scenes, image fetch to channel/library) - two permission stalls blocked work until the owner was back. Owner must approve this settings change.
4. Episode-number reservation: `state.py new` checks all branches (git ls-tree on remotes) or a shared `channel/episodes-index` before assigning N - Ep 7/8 are being made in parallel on another branch.
5. Log every sub-step in state.json (research, fact-check, reference review, permission waits) so time per step is measurable; Ep 6 idea showed 3 min although research ran earlier.
6. Library fetch helper: rewrite thumb.wikimedia.org URLs to upload.wikimedia.org and write CREDITS automatically.
7. Apply a fixed pre-gain for am_adam (about +4 dB) before loudnorm, or confirm the limiter is always on - raw -18.5 LUFS (Ep 4 -16.1).
8. Still open from Ep 4: portrait contact sheet in `final_check.py` (sheet was 16:9-cropped again) and a stored vertical flag in state.json.

## Owner rule: keep reusable material (2026-12-05)
- "Do not delete or remove anything I might need in my other videos or other channel vids."
- `pipeline/cleanup.py` now keeps `assets/` and all small text/spec files (outline, script, fact-check, script.json, scenes.json); it deletes only bulky work files (work/ renders, voice clips, frames).
- Reusable photos, drawings and scene templates go to `channel/library/` (with CREDITS) so they outlive any episode.
- New sessions: read `channel/CONTEXT.md` first (owner preferences, where things are, episode status).

## Episode 4 - How GPS Really Finds You, vertical Short (2026-12-04)
- Time: about 2 h 45 min wall clock (08:59 to 11:44 final watch), roughly 1 h of it redo. First full build with af_heart finished at 09:33 (about 35 min: render 12 min, assembly and checks 2 min). Owner changed the voice at 09:53; the redo (voice, QA, timing, render 10:02, assembly, final check) ended 11:42. Slowest step: the voice-change redo, because the voice choice came after a full build. Assembly shows 10:02 to 11:41 in the log, which is mostly idle wait, not compute. Owner gates: outline 2 min, script 2 min, voice preview twice (09:18 af_heart, 09:58 Adam), final watch about 2 h after assembly started.
- Ep 3 note: `episodes/ep03-beyond-dimensions-what-a-fourth-dimension-really-m` is an abandoned, unfinished standalone-short (outline + draft script, state "script", no voice). Its outline approval was recorded on a misreading (see Owner feedback). Owner then asked for a new video, which became Ep 4. Ep 3 has not been delivered or cleaned.
- Voice: 0/5 lines retaken (qa.json all ok, worst error 0.042 on "three hundred metres" heard as "300 meters", a number format only). Voice was generated twice: af_heart, then am_adam (male) at speed 0.85, Ep 4 only. Short lines were not a problem; paragraphs were 6 to 11 s.
- Speech pace: Kokoro runs about 125-130 wpm, so 118 words = about 41-44 s speech and 49.2 s with pauses. The hook (p001) is about 11 s of audio, and about 14 s on screen, over the 12 s rule; owner left it. Loudness with am_adam was -16.1 LUFS (af_heart -14.9); passes the +-2.5 tolerance but is outside the requested -14 +-2.
- Visuals: layout-issues.json is empty (0 issues). Vertical was not supported: needed `render_scenes.py --vertical` (common.VIDEO via YT_VIDEO_SIZE) and `assemble.py` vertical subtitle size (FontSize=6, MarginV=5 autodetected). The final_check contact sheet is 16:9-style tiles, so Claude reviewed full-size frames instead. `voice_preview.py` has a 35 s cap that cuts the last line of a ~44 s Short.
- Fact-check: 11 claims, 0 errors, 3 CHECK (hook "most people think", "one millionth = 300 m" wording, "fourth satellite fixes the clock"); owner kept the script as is. gps.gov was not on the network allow-list (NOAA, Penn State, EBSCO used). vidIQ was unavailable, so topic demand was estimated.
- Owner feedback: outline OK (title 2, no relativity); script "approved as is"; voice changed to Adam after hearing the first build; final approved (49.2 s, Adam version). First request was "a short for beyond dimensions"; the manager asked clarifying questions; owner later said "script" meant "new video". Replies "already done" and "try a new script" were taken as an outline approval for Ep 3, which was wrong.
- Lessons:
  - Never record a gate from an ambiguous reply. Ask a one-line yes/no ("Approve this outline for Ep N?") first.
  - For a Short, ask the owner which voice at the start, or play the voice preview before building visuals. A voice change after a build costs a full redo.
  - Stale files trap: after the voice change, picture.mp4, narration.wav and final/ from the old voice looked fresh (51.3 s vs correct 49.2 s). Delete stale outputs before rebuilding and check the duration against the new voice.
  - Channel default stays af_heart 0.85 unless the owner says otherwise. Open question for the owner: should Adam (am_adam) become the default?
  - Budget about 118 words for a 45-50 s Short and keep the hook under about 30 words to stay near 12 s.
- Keep doing: fact-check table with owner decisions; Claude reviewing full-size frames and saying it cannot hear audio; commits after every step; voice QA catching nothing needed fixing for plain-prose Shorts.
### Proposals for pipeline-optimizer
1. Make `final_check.py` Short-aware (portrait contact sheet, tile size from the video, loudness hint) - the contact sheet was 16:9-style tiles and frames were downscaled - saves manual frame extraction.
2. Make `voice_preview.py` Short-aware: raise or remove the 35 s cap when the plan is under 90 s, or play the full narration - the cap cuts the last line of a ~44 s Short and the owner could not judge it.
3. Stale-output guard in `build_timing.py`, `render_scenes.py` and `assemble.py`: warn or refuse when voice wavs or settings.json are newer than timing, picture.mp4, narration.wav or final/ - the Adam switch left 51.3 s outputs that looked fresh vs the correct 49.2 s; saves a silent wrong delivery.
4. Add a `--short`/`--vertical` project flag stored in state.json so `render_scenes.py`, `assemble.py`, `final_check.py` and `voice_preview.py` all read it, instead of passing `--vertical` and YT_VIDEO_SIZE by hand; document in the skills (setup-engineer / video-assembler).
5. Voice choice at the start: add a "voice for this episode" question to the idea/outline gate, and to `state.py` approval notes, so the voice is fixed before the first build (saves about 1 h of redo, as in Ep 4).
6. Add an auto-gain/loudnorm step in assemble.py targeting -14 LUFS (am_adam gave -16.1, af_heart -14.9).
7. Add a hook-length check in `prep_script.py` (warn if p001 is over about 12 s, i.e. over about 30 words at 125-130 wpm) and a Short word budget (about 110-120 words).
8. `state.py approve`: require a confirmation phrase or a `--quote` of the owner's exact words, and refuse approvals for an episode whose outline was never shown; prevents the Ep 3 misrecorded outline approval.
9. Add www.gps.gov (and other primary-source hosts, e.g. nist.gov) to the fact-check network allow-list, or note primary-source gaps in the report; vidIQ was also unavailable, so have idea-strategist mark topic demand as "estimated" when so.
10. Ask the owner whether Adam should become the default voice; if yes, update `channel/voice/config.json` (owner decision, not an automatic change).

## Owner rules (2026-12-06)
- Every video ends with a like/comment/subscribe line + animated end card.
- New visual look from Ep 6: satellite/map background + flat cartoon characters (reference Short 2e4q9UJfJt0); free imagery only.

## Voice decision (2026-12-06)
- Owner made **Kokoro `am_adam` 0.85** the channel default ("Adam, make default"), after using it in Ep 4 and Ep 5. `af_heart` 0.85 remains available with `--voice af_heart`.

## Hook rule (owner, 2026-11-28)
- Every video opens: "You've used X your whole life, but have you ever wondered...? Most people think..., but the reality is completely different." See `channel/hook-examples.md`. Applies from Episode 2 on; Episode 1 unchanged.

## Voice decision (2026-11-28)
- Owner listened to the cloned voice and prefers the original Episode 1 AI voice:
  **Kokoro `af_heart`, speed 0.85**. Use it for all episodes unless the owner says otherwise.
- Kokoro runs ~1 s per line on CPU (vs ~1 h per episode for Chatterbox), so step 3 now takes minutes.
- Kokoro is deterministic: retake a bad line by nudging speed or fixing the text, not by re-running.
- Whisper writes numbers as digits - the voice checker converts them before comparing.

## Audience
_(filled in from analytics)_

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
