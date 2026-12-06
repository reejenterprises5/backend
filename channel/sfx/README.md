# Sound-effect library

Synthesized locally by `python3 pipeline/make_sfx.py` (numpy only: no downloads, no paid
services, no licensing). 48 kHz mono WAV, regenerated identically every run. Edit the
function for an effect in `make_sfx.py` and re-run to change its sound.

Every file peaks at -3 dBFS. "loud RMS" is the RMS of the samples above 10% of the peak, the
measure `assemble.py` uses to set the mix level, so in a video all effects sit at the same level
whatever their file RMS (the existing ten span -9.3 to -14.8 dB; the 2026-12-05 additions sit inside or
next to that range, and their K-weighted loudness after that scaling is within the existing spread).

| name | length | loud RMS | sound | use for |
|------|--------|----------|-------|---------|
| tap | 0.12 s | -12.9 dB | soft click + thump | finger / sausage tapping the screen |
| pop | 0.15 s | -11.2 dB | bubble pop | something appearing |
| boop | 0.25 s | -11.0 dB | two-note friendly blip | Pip landing / a reading registering |
| bzzt | 0.50 s | -9.3 dB | buzzer | "nothing happens", wrong answer |
| boing | 0.70 s | -11.6 dB | spring | hops, bounces |
| plop | 0.25 s | -12.1 dB | water drop | raindrop landing |
| scratch | 0.60 s | -13.3 dB | record scratch | the twist / "wait, what?" |
| whoosh | 0.60 s | -14.8 dB | air sweep | fast movement, scene change |
| ding | 0.80 s | -12.2 dB | bright bell | success, payoff |
| blip | 0.06 s | -10.8 dB | tiny electronic blip | sensor reading |
| slidewhistle | 1.10 s | -8.6 dB | slide whistle gliding down 1.7 kHz -> 380 Hz, fading | something falling (a dropped phone) |
| wind | 2.40 s | -15.0 dB | wind rush, swells over 0.9 s then fades out over 0.9 s | free fall, a long drop |
| hum | 2.00 s | -10.6 dB | buzzy 170 Hz vibration drone with a fast shimmer, 0.5 s fade out | a vibrating mass (gyroscope), a motor running |
| sproing | 0.45 s | -12.8 dB | short spring twang with a quick wobble (shorter, tighter than `boing`) | Wally wobbling on his springs, a spring stretching |
| thud | 0.35 s | -12.9 dB | dull low knock + tiny clatter | a phone/object landing on a hard floor |
| fwump | 0.40 s | -11.6 dB | soft, muffled, no click | landing on a pillow, couch, cushion |
| stamp | 0.25 s | -12.6 dB | rubber-stamp thunk | a stamped label ("NOT UP", "INERTIA") slamming in |
| beep | 0.28 s | n/a | two quick 2.7 kHz tones | payment terminal approves (Ep8; NEW, owner to listen) |
| chargeup | 0.80 s | n/a | rising whine 300 -> 1800 Hz with flutter | a capacitor filling (Ep8; NEW) |
| warble | 0.50 s | n/a | fast 16 Hz pitch flutter 600-900 Hz | load modulation (Ep8; NEW) |
| lockclick | 0.23 s | n/a | two tiny metal clacks | a key box shutting (Ep8; NEW) |

`wind` and `hum` are long: start them a little before the action (`at`), and use `gain` -3 if they
sit under a lot of speech. `preview-all.wav` plays every effect in the order above with 0.6 s gaps.
**Claude cannot hear audio - the owner must listen to these and say which to change.**

## Using them: `sfx` list in a scene of scenes.json
```json
"p012": {"elements": [...],
  "sfx": ["pop",
          {"cue": "boop", "at": "word:9"},
          {"cue": "bzzt", "at": 4.2, "gain": -3},
          {"cue": "whoosh", "at": "40%", "duck": false}]}
```
- `at`: same formats as elements (seconds after the line's speech starts, `"40%"`, `"word:N"`);
  omitted = the start of the scene.
- `gain`: dB relative to the default level (default 0). `duck: false` skips ducking under the voice.
- A name that has no file here is skipped with a warning; nothing fails.
- `assemble.py EP --no-sfx` ignores all cues.

## How they are mixed (assemble.py)
Each effect is scaled to about 9 dB below the voice's speaking level (RMS), never louder than 80%
of the voice peaks, and turned down a further 6 dB while the voice is speaking (smoothed over
about 0.25 s). The mix is then normalised to -14 LUFS like before, so `final_check.py` still passes.
Constants: `SFX_LEVEL_DB`, `DUCK_DEPTH` at the top of `pipeline/assemble.py`.
Use sparingly (a few per chapter); the default level is meant to be heard but not to compete.

## Adding an effect
Add a function returning a float numpy array to `make_sfx.py` and append it to the END of `EFFECTS`
(new effects use their own random stream via `own_rng(name)`, so the old files do not change), then write
only the new one and refresh the preview: `python3 pipeline/make_sfx.py --only NAME --preview`. Add a row above.

The `.wav` files are stored with Git LFS. In a fresh checkout they can be 130-byte pointer files that
ffmpeg cannot read: run `git lfs pull --include "channel/sfx/*"` (or `python3 pipeline/make_sfx.py`,
which rewrites byte-identical files) before assembling.
