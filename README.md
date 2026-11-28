# YouTube channel agent system

A Claude Code setup that produces YouTube episodes following the
*YouTube Episode Production Guide*.

## Start
```bash
git clone <this repo> && cd backend
claude                                   # opens as the yt-channel-manager agent
# (or explicitly: claude --agent yt-channel-manager)
```
Accept the "trust this folder" prompt once so the pre-approved permissions apply.
Then just say: **"Make an episode about how batteries work, 10 minutes."**

First time only: "Run the one-time setup" (installs tools and the Kokoro voice).
Voice: Kokoro "af_heart" at speed 0.85 (the Episode 1 voice) - change in `channel/voice/config.json`.

## Agents (`.claude/agents/`)
| Role | Agent |
|---|---|
| Main / permissions / approvals | yt-channel-manager |
| Setup | setup-engineer |
| 1 Idea + outline | idea-strategist |
| 2 Script | scriptwriter, fact-checker |
| 3 Voiceover | voiceover-producer |
| 4 Voice check | voice-qa-inspector |
| 5 Visuals | visual-artist |
| 6 Assembly | video-assembler |
| 7 Final check + delivery | final-qa-inspector, delivery-manager |
| Extras | packaging-specialist, shorts-editor |
| Continuous improvement | retrospective-coach, pipeline-optimizer, performance-analyst, audience-listener, trend-scout |
| Cleanup (keep final only) | asset-cleaner |

## Your part (~20-30 min per episode)
1. Approve the outline. 2. Approve the script. 3. Listen to a 30 s voice
preview. 4. Watch the final video once before posting.

## Tools (`pipeline/`)
new_episode, state, prep_script, generate_voice, check_voice, voice_preview,
build_timing, render_scenes (+ stickman drawing library), assemble,
final_check, cut_short, cleanup, heavy.sh (one heavy job at a time), setup_env.sh,
check_env (readiness PASS/FAIL list).
