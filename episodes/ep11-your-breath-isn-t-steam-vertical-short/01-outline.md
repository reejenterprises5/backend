# Outline: Your Breath Isn't Steam (vertical Short, target ~43-48 s, hard max 60 s)

Format: STANDALONE vertical Short (9:16, 1080x1920). No channel intro. Voice: **Kokoro `am_adam`, speed 0.85** (channel default, `channel/voice/config.json`).
Word budget: **~110-120 words including the CTA line**. Draft below = **117 words in 7 paragraphs** (one paragraph = one scene).
Pauses: **0.7 s** after P1-P6 (owner preference from the Ep 10 voice gate), **1.5 s** before/with the end card (after P7).
Source: owner-picked topic (2026-12-14), `channel/ideas.md` #2. Hook = **MYTH FIRST** (channel default since 2026-12-14, `channel/hook-examples.md`). Not heat loss (variety rule after Ep 10). **Topic demand: estimated** (no vidIQ, no credits). Owner deadline: whole video by 10:45 PM Eastern tonight.

## Title options
1. **Your Breath Isn't Steam** (23 chars) - RECOMMENDED. "X Isn't Y" shape like Ep 6/8/10, names the thing everyone sees on a cold morning, short and true, and does not give away the "it's a cloud" reveal. "Steam" is safe in the title because in science "steam" means water vapour, and P2/P6 make the point (the puff is not the gas, it's droplets).
2. **Your Cold Breath Is a Tiny Cloud** (32) - states the payoff; clear and searchable ("cold breath"), but gives the answer away.
3. **You Make a Cloud Every Cold Morning** (35) - curiosity title; the topic noun "breath" is missing, so weaker for search.

(vidIQ title scoring not run because it costs credits.)

## Hook (paragraph 1, myth first)
"See your breath on a cold morning? That's water vapour. Right? Wrong. It's a tiny cloud."
- **16 words** (rule 15-20). `prep_script --estimate`: 16 words, 20 syllables (1.25/word) -> words/2.8 = 5.7 s, syllables/4.0 = 5.0 s. Under 1.35 syllables/word, so **speech ~5.0 s -> ~6.2 s on screen** (0.5 lead-in + 5.0 + 0.7 pause). Upper bound 6.9 s. Well under the 12 s cap (Ep 10 hook was 6.3 s).
- **"breath" is word 3 (~0.8 s)** and is shown in the first frame (a person blowing a big white puff).
- Myth wording: the script says **"water vapour"** (the belief), never "kettle steam" (the steam you *see* from a kettle is also droplets, so we avoid that comparison).
- A curious 14-year-old's question: "If water vapour is invisible, what's the white stuff I'm seeing?"

## The one thing we follow
**One puff of breath.** P1: it leaves the mouth as a big white puff (the myth picture). P2: inside the warm mouth/lungs it is invisible water gas (shown as faint dotted outline, no colour). P3: it meets the cold air and cools (blue chill lines around the outline). P4: the gas snaps into **orange droplets** (the only orange) that together make the white puff. P5 (twist): the same orange droplets appear inside a real cloud on a NASA satellite picture. P6: back to the person; the puff is labelled a cloud. P7: end card.

## Twist (P5, starts ~0:26 = 60%)
"Here's the twist: real clouds form exactly the same way. Warm, damp air cools, and its water turns into droplets."
Setup for it in P4: "Damp air makes it bigger." (why a damp, mild morning can show your breath while a cold, dry one shows less).

## Payoff (P6)
"So that puff isn't vapour at all. It's a little cloud, and you just made it." - answers the hook in one line.

## Paragraph / beat outline (draft wording guides the scriptwriter; numbers as words)
**Length estimate** (`python3 pipeline/prep_script.py --estimate` on all 7 lines): **117 words, 149 syllables, 1.27 syllables/word** -> words/2.8 = 41.8 s, syllables/4.0 = 37.2 s. Rule: syllables/word < 1.35, so speech = syllables/4.0 = **37.2 s**.
-> **length = 0.5 + 37.2 + (6 x 0.7 + 1.5 = 5.7) = 43.4 s** (target 43-48 s). Safe upper bound with words/2.8: 0.5 + 41.8 + 5.7 = **48.0 s**. Expect ~43-46 s (Ep 10 short-word script landed close to syllables/4.0). ~12 s margin under 60 s.

| # | Time (pred.) | Sec | Beat | Draft words | Words | Visual idea (map + cartoon look) |
|---|------|-----|------|-------------|-------|------------------|
| 1 | 0:00.0-0:06.2 | 6.2 | Hook: myth -> flip -> truth | "See your breath on a cold morning? That's water vapour. Right? Wrong. It's a tiny cloud." | 16 | **First frame:** full-bleed snowy NASA MODIS image (library `britain_snow_modis.jpg`, portrait), cartoon person in close-up (`cartoon-you-cold.png` + `beanie.png`, scarf) breathing out a BIG white puff. Caption mid-screen "WATER VAPOUR?". On "Wrong." a white X stamps over it; on "tiny cloud" the caption swaps to "A TINY CLOUD" and a few orange dots sparkle in the puff. |
| 2 | 0:06.2-0:12.9 | 6.7 | What's really in your breath | "Your warm breath is full of water vapour. But vapour is a gas, and it's invisible, like air." | 18 | Inside view: the person's chest/mouth with a faint dotted outline of breath (no colour, almost see-through), tiny grey "H2O" dots drifting. Caption "Water gas = INVISIBLE". |
| 3 | 0:12.9-0:18.4 | 5.5 | It hits the cold | "Then your breath hits the cold air. It cools down fast, and the water can't stay a gas." | 18 | Breath leaves the mouth into the cold: the snowy map darkens to a blue tint, chill lines around the dotted outline, a small library thermometer (`thermometer-post.png`) dropping. Caption "Cools FAST". |
| 4 | 0:18.4-0:26.1 | 7.7 | Gas -> droplets = the white puff | "It turns into countless tiny liquid droplets. Together, they make that white puff. Damp air makes it bigger." | 19 | **Signature frame:** zoom into the puff: the dots snap into **orange droplets** (the only orange), then zoom out so together they read as the white puff. On "Damp air" the puff swells (small "damp" water-drop icon). Caption "Gas -> DROPLETS". |
| 5 | 0:26.1-0:33.3 | 7.2 | **TWIST:** real clouds, same way | "Here's the twist: real clouds form exactly the same way. Warm, damp air cools, and its water turns into droplets." | 20 | **Signature twist frame:** cut to a full-bleed NASA image with real clouds from space (library `blue_marble_apollo17.jpg`, or the clouds in `snow_central_europe_modis.jpg`). A zoom circle on one cloud shows the same orange droplets. A dashed arrow "warm damp air -> cools -> droplets". Caption "SAME AS REAL CLOUDS". No pins/place labels. |
| 6 | 0:33.3-0:38.5 | 5.2 | **Payoff** | "So that puff isn't vapour at all. It's a little cloud, and you just made it." | 16 | Back to the hook person and puff; a small cloud-shaped outline drawn around the puff, orange droplets glinting. Caption "Not vapour. A CLOUD." with "CLOUD" in orange. |
| 7 | 0:38.5-0:43.4 | 5.0 | CTA | "If that surprised you, like, comment, and subscribe for more." | 10 | `channel/library/scene-templates/end-cta.json` (LIKE / COMMENT / SUBSCRIBE, orange SUBSCRIBE pressed) over the snowy satellite image, the person waving with a small puff. Retime to the words; 1.5 s hold. |

**Total: 117 words incl. CTA; predicted 43.4 s** (upper bound 48.0 s). Hook 6.2 s. Twist at ~60%.
Per-line times use syllables/4.0 per line + 0.7 s pauses (P1 adds 0.5 s lead-in; P7 has 1.5 s).
**Trim plan** (if fact-check adds words or > ~53 s): P4 "Together," -> drop (-1); P5 "exactly" -> drop (-1); P2 ", like air" -> drop (-2). Never cut the hook, the twist line, the payoff, or the CTA.
**Padding plan** (if the voice is under ~43 s and the owner wants more): P1 pause 1.0 s and P4 pause 1.0 s (no extra words).
Jargon: "vapour" is said 3x and explained at once as "a gas ... invisible". No "condensation", "dew point", "saturation" spoken.

## Chapters (Shorts: pipeline table only, no published chapter markers)
| # | Chapter | Covers | Sec |
|---|---------|--------|-----|
| 1 | Hook | "That's water vapour. Right? Wrong. A tiny cloud." | 6.2 |
| 2 | Invisible gas | Breath holds water as an invisible gas | 6.7 |
| 3 | Into the cold | Breath cools fast; water can't stay a gas | 5.5 |
| 4 | Droplets | Gas -> tiny liquid droplets = white puff; damp air = bigger puff | 7.7 |
| 5 | Twist | Real clouds form exactly the same way | 7.2 |
| 6 | Payoff | Not vapour; a little cloud you just made | 5.2 |
| 7 | CTA | Like, comment, subscribe + end card | 5.0 |
| | **Total** | | **43.5** (43.4 s rounded per line) |

## Visual ideas (free/local only)
Map + cartoon look: full-bleed NASA imagery, flat cartoon person, bold white captions centred mid-screen (max ~3 labels), ONE orange #FF7A1A accent = **the droplets in the puff** (and "CLOUD" in the payoff caption). **Nothing important in the bottom 350 px** (subtitle band ~y 1420-1540; keep the person's face, the puff and all captions above ~y 1380). No map pins or place labels (nothing here needs a place).
- **Signature 1 - big white breath puff on a snowy satellite map** (first frame): reuse `channel/library/drawings/cartoon-you-cold.png` + `beanie.png` on `britain_snow_modis.jpg`.
- **Signature 2 - invisible gas -> orange droplets zoom** (P2-P4): new reusable template; save as `channel/library/scene-templates/breath-droplets.json` + preview (useful for fog/dew/frost topics later).
- **Signature 3 - real clouds from space with a droplet zoom circle** (P5): `blue_marble_apollo17.jpg` (already in library, NASA public domain).
- **Signature 4 - cloud outline around the puff** (P6), then the end card.
- Reuse: `end-cta.json`, `map-cartoon-demo.json`, `heat-to-sky.json` (dot style), `thermometer-post.png`. Any new photo: free NASA/USGS/NOAA public domain only, from **upload.wikimedia.org** (never thumb.wikimedia.org), recorded in `channel/library/photos/CREDITS.md`. Library images should be enough, so no download is planned.

## Risks / facts to verify (fact-checker)
1. **"Water vapour is invisible"** / the white puff is liquid droplets (P1, P2, P4): standard physics. CHECK wording "a gas ... invisible, like air".
2. **"The water can't stay a gas"** (P3): simplification - when breath mixes with cold air it becomes supersaturated and some vapour condenses; not *all* of it. Fine for a Short; scriptwriter may say "some of the water" if the fact-checker wants (+3 words).
3. **"countless tiny liquid droplets"** (P4): the owner brief said "billions"; I avoided a number because the count in one puff is unverified (cloud droplet densities of ~100-1,000 per cm3 suggest millions rather than billions for a ~1 L puff). Use "billions" only if the fact-checker finds a source.
4. **"Damp air makes it bigger"** (P4): breath fog depends on ambient humidity as well as cold (mixing of two unsaturated air masses can give a saturated mix; damper ambient air makes it easier). So a damp, mild morning (~40-45 F) can show breath while a very dry cold day shows less. CHECK.
5. **"Real clouds form exactly the same way. Warm, damp air cools, and its water turns into droplets"** (P5): clouds form when moist air cools (mostly by rising) and vapour condenses on tiny particles. Breath fog is cooling by **mixing**, clouds mostly by **rising** - the same physics (cool -> condense) but not the same cooling route. "Exactly" may be too strong; fallback "real clouds form the same way" (-1 word). Fog/contrails/"mixing clouds" are the closest exact match. CHECK.
6. **Title "Steam"**: in science "steam" = water vapour (invisible); everyday "steam" = the visible mist. The script never says "steam", so the title is the only place; the video's point (the puff is droplets, not the gas) makes it true.

## Defaults chosen (one "Approve" accepts all)
1. Title #1 "Your Breath Isn't Steam". 2. Hook as above (16 words, myth first). 3. "countless" instead of "billions". 4. Library images only (no downloads). 5. 0.7 s pauses, 1.5 s before the end card.

**Owner decision:** Approve title #1 "Your Breath Isn't Steam" with the 117-word draft (~43-48 s), or reply "Billions" to keep the word "billions" in P4 if the fact-checker can source it.
