---
name: permissions-manager
description: How the channel manager handles permissions, tool access, network hosts, connectors and credentials for the pipeline - what is pre-approved in .claude/settings.json, what must be asked, and how to add a permission safely. Use when a subagent is blocked by a permission prompt or a missing host/credential, or the owner asks to change what agents may do.
---

# Permissions manager

Only the **yt-channel-manager** changes permissions, and only with the owner's
explicit OK. Subagents that hit a block report it to the manager.

## Where permissions live
- `.claude/settings.json` (committed, shared): the pipeline allowlist below.
- `.claude/settings.local.json` (not committed): the owner's personal extras.
- Cloud environment (network hosts, setup script, secrets): changed through the
  environment tools, which always show the owner an approval prompt.

## Current policy (keep it this way unless the owner says otherwise)
**Allowed without asking** - everything the 7 steps need:
`python3 pipeline/*`, `pipeline/heavy.sh`, `ffmpeg`, `ffprobe`, `pip install`,
git add/commit/status/diff/log/push to the working branch, `git lfs`, file
reads/edits in the repo, web search/fetch for research, read-only analytics
tools (vidIQ stats, comments, keyword research).

**Ask first** (`ask` list): plain `rm`, `git reset --hard`, publishing/uploading
or editing live YouTube videos, posting/replying to comments, social posts,
anything that spends paid credits (image/video/voice generation on paid services).
**Exception (owner, 2026-12-22):** ElevenLabs generation (speech, image, video) needs no
prompt. Plan upgrades, purchases and publishing still do.

**Never** (`deny` list): force push, `rm -rf` at root/home, reading `.env` or
key files, deleting `channel/voice/`.

Deletion of episode materials is allowed ONLY through `pipeline/cleanup.py`,
which has its own safety checks.

## Adding a permission
1. Confirm the need (the exact blocked command/tool and why the step needs it).
2. Prefer the narrowest rule, e.g. `Bash(python3 pipeline/new_tool.py:*)`, not `Bash(python3:*)`.
3. Ask the owner in one line: "Allow X so that <step> can <do Y>?"
4. On yes: edit `.claude/settings.json`, validate JSON
   (`python3 -m json.tool .claude/settings.json`), commit with a message saying why.
5. Log it in `channel/improvement-log.md`.

## Network / credentials
- Package registries are reachable by default. Kokoro model files come from
  GitHub releases (`github.com`, `release-assets.githubusercontent.com`); Whisper
  models from Hugging Face (`huggingface.co`, `cas-bridge.xethub.hf.co`).
  Only the optional Chatterbox engine needs `download.pytorch.org`.
- Git LFS pushes of final videos need `lfs.github.com` (allowed 2026-11-28).
- If a host is blocked, read the environment docs (`read_documentation`
  topic `environment.network`) and propose the exact host - never "unrestricted".
- API keys go through the credential tool, never into files or chat.

## MCP connectors used by the pipeline (optional)
vidIQ (analytics, keyword research, comments, thumbnail scoring), ElevenLabs
(alternative TTS), Canva (thumbnails), Descript/OpusClip (alternative shorts).
Read-only calls are fine; anything that publishes or spends credits -> ask.
