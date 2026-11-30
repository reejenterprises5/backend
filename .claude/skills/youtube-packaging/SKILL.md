---
name: youtube-packaging
description: Write YouTube packaging for an episode - title options, thumbnail concept (and image), description with chapters, tags and pinned-comment draft - into final/metadata.md. Use when the owner asks for titles, thumbnail, description or tags.
---

# YouTube packaging (optional extra)

Title pattern that works (see `channel/references/`, T5): curiosity + a famous name or
object + one concrete number, e.g. "How America Bought Louisiana - Napoleon's $15M Deal".
Or an odd pairing (T9): "Why They Put Tires on a Train" - the familiar thing next to
something that doesn't belong. One emoji at most in long-video titles; Shorts may use 1-2.

Inputs: `EP/final/script.md`, `EP/final/chapters.txt`, `01-outline.md` (if still
present), `channel/analytics/` for what has worked.

## `EP/final/metadata.md`
```markdown
# Title options
1. <recommended, <= 60 chars>   (score: x/100 if vidIQ available)
2. ...  3. ...  4. ...  5. ...

# Thumbnail
Concept: <one big stickman pose + the orange spark + <= 3 words of text>
Text on thumbnail: "<3 words>"
Why it works: ...

# Description
<2 lines hooking the question - first 150 chars matter most>

<3-5 lines what you'll learn>

Chapters:
<paste final/chapters.txt exactly>

Sources:
<from 02-factcheck.md, if available>

# Tags
<10-15 tags, most specific first>

# Pinned comment draft
<a question that invites replies>
```

## Thumbnail image (if asked)
Style: off-white background, one big expressive stickman (from Episode 3: Ada, the
`host` element - she is the channel's face, keep her recognisable), the orange spark,
<= 3 bold words, readable at 160x90. Options: draw with `pipeline/stickman.py`
(Canvas + draw functions, save a 1280x720 PNG), or Canva / vidIQ thumbnail tools
if connected (these may spend credits -> ask the manager first). Score with
`vidiq_score_thumbnail` if available.

Never publish or edit the live video - the owner does that.
