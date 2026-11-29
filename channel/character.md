# The channel host - permanent character (owner's rule, 2026-11-28)

From **Episode 3 onward**, every video is explained by the same character.
Episodes 1 and 2 are NOT changed.

Settings live in `channel/character.json` (name, intro line, outro line).
Change them only when the owner asks.

## Who she is
- **Name:** Ada (in `character.json`; the owner can rename her).
- **Look:** a nerdy stick woman - big round glasses, hair in a bun with a pencil
  through it, short side locks, A-line skirt. Black ink only; orange is still
  reserved for the spark. Model sheet: `channel/assets/host-model-sheet.png`.
- **Voice:** she IS the narrator - Kokoro `af_heart`, speed 0.85.
- **Personality:** a curious, slightly geeky friend who loves "wait, why?"
  questions. She explains; she never lectures.

## How she appears
- Drawn with the `host` scene element (same keys and poses as `stickman`:
  stand wave point_right point_left think cheer shrug sit walk; mood; flip).
- She is on screen in the **intro, the outro and at least one scene per
  chapter**, usually at one side of the frame pointing at, reacting to, or
  holding up the spark. Other people in a story are plain `stickman`s.
- Keep her the same size range in an episode (h 300-420 when she is the focus,
  200-280 when she is beside a diagram).

## Intro (first chapter)
1. The owner's 3-beat hook first (`channel/hook-examples.md`) - unchanged.
2. Then the `intro_line` from `character.json`, joined to the hook paragraph or as
   the next paragraph (not as a short standalone line). Visual: Ada waves.
   Keep the hook + intro under ~15 seconds.

## Outro (last chapter, `## Outro`)
1. The payoff line that answers the hook.
2. The `outro_line` from `character.json` (asks viewers to subscribe).
   Visual: Ada waves goodbye, spark beside her.
The outro chapter must be at least 10 seconds (YouTube chapter rule).

## Checks
- `prep_script.py` warns if an episode >= `from_episode` is missing the intro
  line or the outro "subscribe".
- `render_scenes.py --check` reports an ISSUE if the first or last scene of such an
  episode has no `host`.
