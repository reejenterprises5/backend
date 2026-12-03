# Sound-effect library

Synthesized locally by `python3 pipeline/make_sfx.py` (numpy only: no downloads, no paid
services, no licensing). 48 kHz mono WAV, regenerated identically every run. Edit the
function for an effect in `make_sfx.py` and re-run to change its sound.

| name | sound | use for |
|------|-------|---------|
| tap | soft click + thump | finger / sausage tapping the screen |
| pop | bubble pop | something appearing |
| boop | two-note friendly blip | Pip landing / a reading registering |
| bzzt | buzzer | "nothing happens", wrong answer |
| boing | spring | hops, bounces |
| plop | water drop | raindrop landing |
| scratch | record scratch | the twist / "wait, what?" |
| whoosh | air sweep | fast movement, scene change |
| ding | bright bell | success, payoff |
| blip | tiny electronic blip | sensor reading |

`preview-all.wav` plays every effect in the order above with 0.6 s gaps.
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
Add a function returning a float numpy array to `make_sfx.py` and to `EFFECTS`, re-run, and add a row above.
