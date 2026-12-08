# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Episode 7 - Your Phone Can't Feel Gravity, vertical Short (2026-12-07)
- Time: about 19 h 0 min wall clock (state created 2026-12-06 18:35, owner final_watch 2026-12-07 13:36), but only about 53 min active production (idea 3 min + outline approval 09:20 to final_check 10:10). Ep 6 was about 4 h 30 min active. Owner time: 4 gates, each approved on the first one-line yes/no. Per step vs guide: idea 3 min (18:35-18:38) vs 10; outline gate wait 14 h 42 min (owner away overnight); script + fact-check + script gate 11 min (09:20-09:31) vs 20; voice 26 s; voice QA 26 s, then the manual preview build + preview gate 19 min (09:32-09:51); visuals 16 min (09:52-10:08, render 308 s) vs 60-120; assembly 40 s vs 20 min; final check 7 s automated + Claude frame review; final watch wait 3 h 26 min (10:10-13:36). Slowest step: visuals, because it needed new renderer elements (phone, hand, accel, plus sag/slide/combs_at keys). Nearly all wall-clock time was owner wait. The worker restarted several times overnight and lost nothing, because it committed after every step.
- Length: the Ep 6 word budget worked. 115 words incl. CTA in 7 paragraphs -> 38.1 s speech -> 48.5 s final (Ep 6: 130 words -> 57.5 s). The formula lead-in 0.5 s + speech + sum(pause_after) 9.9 s predicted the final length exactly (timing.json 48.54 s vs video 48.53 s). Hook p001 31 words = 9.8 s speech, 11.7 s on screen (under the 12 s rule).
- Voice: 0/7 lines retaken (qa.json error 0.0 on every line). The shortest line, p006 (10 words, 3.3 s), was fine. Raw narration -17.9 LUFS -> -14.0 LUFS / -1.9 dBTP after the assemble limiter (ceiling -8.2 dB). am_adam is quiet again (Ep 6 -18.5, Ep 4 -16.1).
- Voice preview: voice QA built the preview by hand with the REAL pause_after gaps (48.6 s = final length) instead of `voice_preview.py` (35 s cap, skips lines, 0.35 s gaps). This fixed the Ep 6 mismatch (preview 48.2 s vs final 57.5 s): the owner approved the real pacing. Claude cannot hear audio; the owner judged the sound at the voice and final gates.
- Visuals: layout-issues.json empty (0 issues). New library items: photo `astronaut_mccandless_eva_1984.jpg` (Commons original URL returned 429 rate limit; the 1920 px thumb on upload.wikimedia.org worked; licence taken as NASA public domain, not re-checked live) and template `accelerometer-chip.json`. faster-whisper word timestamps were used to time beats to words. The new renderer code was checked for backward compatibility by diff only (it triggers only on new keys); no pixel regression test against older scenes was run. Minor: the p002 corner inset box fades in about 0.1-0.3 s before its drawing (about 15 s); the owner accepted it.
- Final QA: PASS 13/13 (video = audio 48.53 s, plan 48.54 s, -14.0 LUFS, last cue 47.0 s). `final_check.py` still has no vertical mode, so the contact sheet was 16:9-cropped again; Claude reviewed full 1080x1920 frames p001-p007 plus extra frames. `assemble.py` printed "chapter shorter than 10 s" warnings, which mean nothing for a Short (7 chapters, all under 13 s).
- Fact-check: 16 claims (11 spoken, 5 visual), 0 errors, 2 CHECK: hook "completely different" is a slight overstatement (it is the owner's hook wording); "combs ... in three directions" simplifies the Z axis, which is often a see-saw plate. Offered at the script gate; the owner kept both ("Approve, keep combs"). www.grc.nasa.gov is not on the allow-list; sources were read from search excerpts only.
- Owner feedback: outline "Approve" (defaults accepted: unnamed orange weight, astronaut as a caption only, NASA photo); script "Approve, keep combs"; voice "Yes, approve voice"; final "Approve as is" (inset fade left).
- Process risk: an older session had made a 10-minute long-form Ep 7 on the same topic on branch ccr-bbd0266f-6gkcb0 (old rules). This Short reused its myth/twist ideas. The episode-number collision is still unsolved (Ep 6 proposal 4).
- Keep doing: the 115-word budget incl. CTA for Shorts; the length formula at the outline; a full-length preview with real gaps; offering fact-check CHECK items at the script gate with a recommendation; defaults stated in the outline question so one "Approve" settles them; commit after every step; saving new photos/templates to channel/library with credits; reviewing full-size vertical frames.
### Proposals for pipeline-optimizer
1. Make `voice_preview.py` build the preview the way voice QA did by hand: every line, the real `pause_after` gaps, no 35 s cap, and print the predicted final length. Evidence: the manual 48.6 s preview matched the 48.5 s final; Ep 6's tool preview was 48.2 s vs 57.5 s. Gain: the owner approves the real pacing without manual work (closes Ep 4 proposal 2 and Ep 6 proposal 1).
2. Add a length guard in `prep_script.py`/`build_timing.py`: predicted length = 0.5 + words / ~3.0 wps + sum(pause_after), warn above 55 s for vertical, and warn above 115 words incl. CTA. Evidence: the formula was exact for Ep 7. Gain: the budget is checked by the tool, not by hand.
3. Add a vertical/Short flag to state.json (still open from Ep 4/6) and read it in `final_check.py` (portrait contact sheet) and `assemble.py` (no "chapter < 10 s" warnings for Shorts, or skip chapters.txt). Evidence: 16:9-cropped sheet again; meaningless chapter warnings. Gain: no manual full-frame extraction; clean logs.
4. Episode-number reservation across branches (repeat of Ep 6 proposal 4): `state.py new` checks remote branches or a shared `channel/episodes-index` before assigning N. Evidence: a long-form Ep 7 exists on ccr-bbd0266f-6gkcb0. Gain: no two different "Ep 7"s.
5. Add a renderer regression test: render one reference frame from each `channel/library/scene-templates/*.json` and pixel-diff it against stored PNGs (the `*-preview.png` files) after any `render_scenes.py` change. Evidence: phone/hand/accel/sag/slide/combs_at were checked by diff reading only. Gain: catches silent breakage of older templates.
6. Inset/box timing: in the renderer, fade an inset frame in together with its content by default. Evidence: p002 inset box showed empty for about 0.1-0.3 s. Gain: removes a recurring cosmetic pop-in.
7. Library fetch helper (extends Ep 6 proposal 6): use upload.wikimedia.org thumb URLs (for example 1920 px) by default, retry with backoff on 429, and save the licence from the Commons API into CREDITS.md. Evidence: the original URL got 429 and the licence was not re-checked live. Gain: reliable fetches with recorded licences.
8. Make the word-timestamp beat timing (faster-whisper) a documented step in `build_timing.py` or the visual-artist skill. Evidence: visual-artist used it ad hoc in Ep 7 and the beats landed on the words (0 layout issues, frames matched the subtitles). Gain: the same beat timing every episode, without improvising it.
9. Owner decision: add www.grc.nasa.gov (and other primary physics sources) to the fact-check allow-list. Evidence: sources were search excerpts only. Gain: claims checked against full primary pages.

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
- 2026-12-08 (TENTATIVE - no numbers, Ep 7 under 48 h old; owner's impression only): Ep 6
  (seasons, universal + timely myth, topic word in the first second, matching Earth photo)
  did better than Ep 7 (phone accelerometer, niche tech, question lands at about 4-6 s over
  an Earth photo, jargon-heavy middle). Working rule until data says otherwise: prefer
  topics everyone has felt with a myth most people hold; name the topic in the first 3 s
  and show it in the first frame. Confirm with Studio numbers (see
  `channel/analytics/2026-12-08-ep06-vs-ep07.md`).
- 2026-12-08: vidIQ has no YouTube channel connected (`vidiq_user_channels` empty), and all
  per-video/own-channel vidIQ reads cost 5 credits. Free data path = owner pastes YouTube
  Studio numbers; otherwise owner connects the channel and approves the credit cost.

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
