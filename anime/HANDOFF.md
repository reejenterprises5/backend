# HOSHINO anime channel - handoff (2026-12-18)

## Owner verdict on Episode 1 (latest)
"that was the shittiest animation I've ever seen." -> final_watch NOT approved. Do not post.
Earlier rejections: code-drawn characters ("funky"), motion-manga ("wasn't really animation"),
vidIQ / Wan 2.2 / LTX video gen ("not clean", "worse").

## What Episode 1 was (don't repeat it as-is)
Key-frame cut-out method: Animagine XL 4 + OpenPose drawings made on free Kaggle (account LordShadow12),
cut out with rembg, animated locally (depth parallax backgrounds at 24 fps, characters at 12 fps with
sway/breathing, 6-drawing run/walk cycles, painted mouth flaps + blinks). The drawings themselves look good;
the MOTION is what fails: characters are still images sliding/swaying, no real in-betweens, no acting.

## Assets that are still useful
- Approved: outline, script (74 shots, 6 min), voices (Kokoro) - anime/episodes/ep01-the-city-that-forgets/
  (02-script.md, work/voice/, state.json; approvals recorded with pipeline/state.py).
- Character refs: anime/characters/*/ref.png; picked drawings: work/assets/.
- Engine: anime/engine/ (shot_render.py, parallax.py, face_variants.py), assemble.py (synth SFX/music, subs).
- Final (rejected) video: anime/episodes/ep01-the-city-that-forgets/final/.

## Constraints
Free tools where possible; owner has only a phone; no posting/paid credits without OK (vidIQ 27 credits
unspent); secrets only via request_credential; allowed hosts include www.kaggle.com / www.kaggleusercontent.com.

## Next step
Ask the owner what "real animation" looks like to them (a reference clip/show), and decide on an approach
that produces true frame-by-frame motion (e.g. image-to-video models conditioned on the existing drawings,
ToonCrafter-style in-betweening between key drawings on Kaggle, or AnimateDiff with a character LoRA) -
test on ONE 5-second shot and get the owner's OK before redoing the episode.

## Owner decisions (2026-12-18, later)
- Format: a 10-minute fully animated film once a month, made with ONE free Google Flow account
  (owner makes the clips; ~5 Veo 3.1 Lite clips/day = ~150/month). End card: ask viewers to like,
  subscribe, share and comment to support the channel so we can post more often.
- Declined (by Claude, firmly): using several Gmail accounts to stack free Flow credits (against Google's terms).
  OK: a real collaborator making clips in their own account.
- ElevenLabs free = 10,000 chars/month (~10 min speech); Kokoro remains free and unlimited.
- Owner may work from a PC: options under discussion = Claude desktop Remote Control + free desktop tools
  (Blender scripted by Claude; VRoid Studio + Mixamo for toon-shaded 3D anime; ComfyUI local video if the GPU allows).
- Story: the OWNER writes the storyline; Claude only polishes it (keep the owner's plot, characters and
  twists; fix pacing, dialogue, clarity, fit to 10 min). Never replace their story with our own.
- Owner PC: i5-7400, 8 GB RAM, Intel HD 630 (no dedicated GPU), SSD. Plan: owner builds characters in
  VRoid Studio (.vrm) on the PC; Claude renders Blender toon shots in the cloud. Test = 1 character, 5 s.
- Length target (owner, 2026-12-18): 13-20 minutes per monthly film ("20 would be awesome"). 10 min is the
  safe floor; confirm feasibility from the render speed of the 5-second test.
- Next session: owner returns next Friday on the PC with their storyline. Then: polish story -> owner OK ->
  VRoid character -> 5 s Blender test.
