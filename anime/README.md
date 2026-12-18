# Anime channel (new, separate from the stickman explainer channel)

Owner's own characters and story, animated by a free procedural engine built
here: characters are drawn in code (no AI image model, no art files, no GPU).

## Status
- **Prototype v1** (`demo/prototype-v1.mp4`, 6 s, no audio): placeholder
  character with blinking, simulated talking, breathing, hair sway, head tilt,
  eye look, drifting clouds and a slow camera push-in.

## Engine
- `engine/character.py` - the character drawn from traits (skin, hair, eyes,
  outfit, accent colour, bangs) and an animation state per frame.
- `engine/render_demo.py` - background, timing, camera, ffmpeg encode.
  Run: `pipeline/heavy.sh python3 anime/engine/render_demo.py OUT.mp4 --still OUT.png`

## Next
1. Owner's characters and story -> `story/` (story bible, character sheets).
2. Character traits from the sheets (hair styles, outfits, expressions).
3. Lip-sync to real voice audio, scene files, multiple characters, poses.
4. Same approval gates as the main channel; nothing is posted without the owner's OK.

## Akari sample (2026-12-17)
- `samples/akari/akari-sample.mp4` (23 s): 3 anime images from vidIQ (36 credits),
  animated with `engine/motion_manga.py` (camera moves, hairpin glow, sparks,
  flash cut, shake, subtitles, title card) + free Kokoro voices (af_heart for
  Akari, am_onyx for the spirit) + wind/drone ambience. Rebuild:
  `pipeline/heavy.sh python3 anime/engine/motion_manga.py anime/samples/akari/spec.json OUT.mp4`
- `kaggle/akari_sample_kaggle.ipynb`: the free route - same 3 scenes with the
  open-source Animagine XL 4.0 model on Kaggle's free GPU. Owner runs it; not
  yet tested on Kaggle.
- The code-drawn engine (`character*.py`, `render_*.py`) was a dead end for
  real-anime quality; kept for reference.
- `kaggle/akari_clip_ltx_kaggle.ipynb`: free real-animation test - LTX-Video
  animates the spirit image into a ~4 s clip on Kaggle's free GPU (untested).
- vidIQ animated test (6 s, MiniMax H3, 36 credits, 2026-12-17): job
  job_25e05e1c-341f-43a0-b0e4-8b65dece86f6.
- vidIQ backflip test (6 s, MiniMax H3, 36 credits, 2026-12-17): job
  job_79e4461c-02ed-4664-b09b-dcfe75afa1fe. 27 credits left until 2027-01-06.
  Clips can't be saved here: videogen.vidiq.com is blocked (owner declined to allow it).
- Kaggle automation (2026-12-17): owner's Kaggle account LordShadow12 is connected
  (KGAT bearer token saved as an environment network secret for www.kaggle.com).
  Use the REST API on www.kaggle.com (the 2.x CLI needs api.kaggle.com, blocked).
  Push: POST https://www.kaggle.com/api/v1/kernels/push with the body built for
  `kaggle/jobs/akari_backflip_ltx.ipynb`. First push refused: "Your account is
  too new to run notebooks" - retry later / after phone verification.
- Kaggle backflip result (2026-12-17, v3, free T4): `samples/akari-kaggle/`
  2 clips, 672x384, 3.4 s, ~8 min each. Neither does a backflip: seed 7 melts
  into motion blur; seed 21 turns/spins with smearing. LTX-Video can't do
  complex full-body action. Needed host www.kaggleusercontent.com (allowed).
- **Wan 2.2 backflip (2026-12-17) - first free result that works.** Kaggle job
  `kaggle/jobs/akari_backflip_wan22.ipynb` (Wan2.2-TI2V-5B, fp16 compute + fp8
  storage, 480x832, 33 frames, 30 steps): 3 shots, ~7 min each on the free T4.
  bf16 ran out of memory on the T4 (no fast bf16 attention). Shots cut together
  with `engine/action_cut.py` (spin + speed lines + smear, impact flash + shake,
  whoosh/thump) -> `samples/akari-wan22/akari-backflip-cut.mp4` (4.5 s).
  Shots B/C are text-to-video, so Akari's look drifts (no red streak/jacket).

## Key-frame backflip (2026-12-18) - owner's idea: make a few frames, then animate them
- Pose skeletons: `engine/poses.py` (6 key poses, drawn upright; the flip rotation is added later).
- Key drawings: Kaggle job `kaggle/jobs/akari_backflip_keyframes.ipynb` (Animagine XL 4 + xinsir OpenPose
  ControlNet + IP-Adapter on the s2 close-up), 3 seeds per pose + 2 rooftop backgrounds, ~17 min on the free T4.
  All 18 drawings: `samples/akari-keyframes/all-keyframes-sheet.png`; chosen ones in `picked/`.
- Animation: `engine/flip_anim.py` - cut-outs (rembg isnet-anime), jump arc + rotation, ground poses on twos,
  flight on ones with rotational smear and trails, impact frame, shake, dust, rim light, sound.
  `python3 engine/flip_anim.py --keys samples/akari-keyframes/picked --bg samples/akari-keyframes/picked/bg.png
   --fix b_crouch=0.93,c_takeoff=1.2,d_tuck=1.12,e_open=0.7,f_land=0.95 --out ...`
- Result: `samples/akari-keyframes/akari-backflip-keyframes.mp4` (4.5 s). Cost: free.

## 10-pose backflip v2 (2026-12-18)
- Poses: `POSES10` / `EXTRA10` in `engine/poses.py`; job `kaggle/jobs/akari_backflip_keyframes_v2.ipynb` (4 seeds x 10 poses, ~40 min on the T4).
- Lesson: SDXL's CLIP reads only 77 tokens - the first v2 run (and the v1 crouch) lost the pose words at the end
  of a 108-token prompt. Now pose words go first and the prompt is checked to fit (max 76).
- Animate: `python3 engine/flip_anim.py --version 2 --keys samples/akari-keyframes-v2/picked --bg samples/akari-keyframes-v2/picked/bg.png
  --fix p02_crouch=0.85,p03_takeoff=1.1,p04_arch=1.1,p05_tuck_in=1.1,p07_untuck=1.1,p09_land=0.85 --out ...`
- Result: `samples/akari-keyframes-v2/akari-backflip-10poses.mp4` (4.9 s). Cost: free.

## Detailed backflip (2026-12-18) - 7-shot 1080p sequence
- Extra drawings: `kaggle/jobs/akari_backflip_keyframes_v2.ipynb`-based job `kaggle/jobs/akari_backflip_detailed.ipynb`
  (push-off pose, two close-ups, moon sky, HD rooftop; ~30 min on the T4). Picks in `samples/akari-detailed/`.
- Editor: `engine/backflip_detailed.py` - wide ready / CU "Watch this." / wide crouch-push-take-off /
  low-angle spin against the moon (alternating tuck drawings, backlit) / wide landing with impact frames /
  CU smirk "Hmph. Too easy." / wide recovery. Voice: Kokoro af_heart 0.85.
- Run: `python3 engine/backflip_detailed.py --keys samples/akari-keyframes-v2/picked --extra samples/akari-detailed --out ...`
- Result: `samples/akari-detailed/akari-backflip-detailed.mp4` (9.1 s, 1080p). Cost: free.
