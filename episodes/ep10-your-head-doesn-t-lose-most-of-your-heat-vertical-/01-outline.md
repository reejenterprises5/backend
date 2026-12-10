# Outline: Your Head Doesn't Lose Most of Your Heat (vertical Short, target ~48-50 s, hard max 60 s)

Format: STANDALONE vertical Short (9:16, 1080x1920). No channel intro. Voice: **Kokoro `am_adam`, speed 0.85** (channel default, `channel/voice/config.json`).
Word budget (owner, 2026-12-10): **~105-110 words including the CTA line**. Draft below = **110 words in 7 paragraphs** (one paragraph = one scene).
Source: owner-chosen topic (2026-12-10), `channel/ideas.md` rank 1. Built on the tentative Ep 6 vs Ep 7 lessons (`channel/analytics/2026-12-08-ep06-vs-ep07.md`): H1 a myth almost everyone was told as a child, felt every cold morning, timely (hat season); H2 "hat" and "head" spoken in the first ~2.3 s and shown in the first frame; H3 a concrete middle (one cartoon person, bare skin, a hat, gloves), no technical term spoken. **Topic demand: estimated** (no vidIQ, no credits).
**Hook style: "Myth first" - NEW, for Ep 10 only (owner, 2026-12-10).** The channel default in `channel/hook-examples.md` is unchanged.
**Variety:** heat-loss family (allowed after Ep 9). Ep 11 must not be heat-loss (ideas.md: breath, snow, Great Wall).

## Title options
1. **Your Head Doesn't Lose Most of Your Heat** (40 chars) - RECOMMENDED. "X Doesn't Y" shape, names the belief viewers were taught as kids, true, and does not give away the twist (the bare-headed Arctic tests).
2. **You Don't Lose Half Your Heat Through Your Head** (47) - matches the hook word "half" and the exact phrase people search for; a little longer.
3. **Your Head Isn't Special in the Cold** (35) - curiosity title that echoes the payoff line; vaguer, and it misses the words "heat" and "hat" that people search for.

(vidIQ title scoring not run because it costs credits.)

## Hook (paragraph 1, "Myth first" style)
"Wear a hat. Your head loses half your body heat. Right? Wrong. It's about a tenth."
- **16 words** (owner range 15-20). Predicted ~5.7 s speech, **~7.6 s on screen** (0.5 lead-in + speech + 1.4 pause). The "Right? Wrong." beat may add ~0.5 s of internal pause, so allow ~8 s. That is inside the 6-8 s aim and well under the 12 s cap.
- **"hat" is word 3 (~1.0 s) and "head" is word 5 (~2.3 s)**, so both are said in the first 3 s. **First frame (0.0 s) shows the topic:** a flat cartoon person with a bare head glowing orange, holding a woolly hat, on a snowy NASA satellite background. Caption "HALF YOUR HEAT?" appears at once.
- Shape follows the owner's example ("Snow is white, right? Wrong. Snow is actually clear, like ice."): the myth stated as a fact, then "Right? Wrong.", then the reality in a few words.
- No "You've ... your whole life, but have you ever wondered" pattern (owner: not for Ep 10).
- The myth is real and very common: parents' "wear a hat, you lose half your heat through your head". The 2008 BMJ myth review, The Conversation, Live Science and Cleveland Clinic all treat it as a myth. A curious 14-year-old would ask: "if the head is so small, how can half the heat leave there?"

## The one thing we follow
**The orange heat glow** leaving one cartoon person (the only orange element until the end card). P1: only the bare head glows (the myth picture). P2: a "heat camera" view shows the glow coming from ALL the skin, and the head lights up as just one tenth (1 of 10 squares). P3: the face glows with small "brrr" shiver lines: it *feels* coldest. P4-P5 (twist): the 1950s test person in a puffy Arctic suit; the suit blocks the glow, so the only glow left is the bare head. P6: the person puts on a hat AND gloves; the glow gets smaller everywhere they cover. P7: end card.

## One thing the viewer takes away
Heat leaves through any bare skin. Your head is about a tenth of your skin, so it loses about a tenth of your heat. The "half" figure came from tests where people wore warm suits but no hats. A hat still helps, but so does covering any other bare part.

## Twist (P5, starts ~0:27 = 54%; the reveal "but nothing on their heads" lands ~0:30-0:31 = ~61%)
"Here's the twist: in the nineteen-fifties, people wore warm Arctic suits, but nothing on their heads. So of course most heat escaped there."

## Payoff
"A hat still helps, just like gloves do. Your head isn't special. It's just the part you left bare." This answers the hook (why "half" is wrong, and what to do about it), and it says plainly that a hat still helps (owner rule: never "hats are useless").

## Paragraph / beat outline (one paragraph = one scene; draft wording guides the scriptwriter; numbers as words)
**Length estimate (Ep 9 lesson):** length = 0.5 s lead-in + speech + sum(pause_after); speech = **words / 2.8** (the `prep_script.py` value, not 3.0); pause_after = 1.4 s per paragraph (each is its own chapter) and 1.5 s after the last.
-> **0.5 + 110 / 2.8 (39.3) + (6 x 1.4 + 1.5 = 9.9) = 49.7 s.**
Cross-check with syllables / 4.0: 138 syllables (vowel-group count), **1.25 syllables per word** (Ep 7/8 1.32-1.34, Ep 9 1.50). These are short words, so speech is ~34.5 s and the length is **~44.9 s**. The words/2.8 figure errs long here, which is the safe side. **Expect ~46-50 s**, plus up to ~0.5 s for the "Right? Wrong." pause. Plan on 49.7 s, well under 60 s.

| # | Time (pred.) | Sec | Beat | Draft words | Words | Visual note (map + cartoon look) |
|---|------|-----|------|-------------|-------|------------------|
| 1 | 0:00.0-0:07.6 | 7.6 | Hook: myth, then the flip | "Wear a hat. Your head loses half your body heat. Right? Wrong. It's about a tenth." | 16 | **First frame:** full-bleed snowy NASA MODIS image (library `britain_snow_modis.jpg` or `snow_central_europe_modis.jpg`). A flat cartoon person (Ep 6 winter person, coat and scarf, **no hat**) stands centre, with a big orange glow on the bare head, holding a woolly hat out. Bold white caption mid-screen: "HALF YOUR HEAT?" (with a small "50%" arrow from the head). On "Wrong." a big white X stamps over "HALF". On "a tenth" the caption swaps to "ABOUT 1/10" (`counter` 50% -> ~10%). |
| 2 | 0:07.6-0:15.1 | 7.5 | Reality: the head is a tenth of your skin | "Your head is only about a tenth of your skin. And heat escapes through all of it." | 17 | **Signature "heat camera" frame:** same person, the background dims (navy tint), and the glow now comes from the whole body outline (soft orange on face, neck, hands, and through the coat, fainter). Beside the person, a 10-square bar; 1 square fills orange with a label "head = 1/10 of your skin". Caption "Heat leaves ALL your skin". No "surface area" spoken. |
| 3 | 0:15.1-0:21.8 | 6.7 | Why it feels true | "It just feels like more, because your face and head are extra sensitive to cold." | 15 | Close-up of the cartoon face, cheeks/nose pink, wobbly "brrr" shiver lines, small snowflakes. Caption "FEELS colder ≠ loses more". The orange glow on the face stays the same size, so the eye sees "feels" vs "loses". |
| 4 | 0:21.8-0:26.8 | 5.0 | Setup: where did "half" come from? | "So where did half come from? Old army cold tests." | 10 | Map look: zoom out to a snowy satellite map (library `snow_central_europe_modis.jpg` or another free NASA snow/ice image), a map pin "1950s cold tests" (no place named), a dashed travel line to a small flat tent/test hut. Caption "Where did 'half' come from?" ("Manual" option: see the owner decisions). |
| 5 | 0:26.8-0:36.4 | 9.6 | **TWIST:** suits on, heads bare | "Here's the twist: in the nineteen-fifties, people wore warm Arctic suits, but nothing on their heads. So of course most heat escaped there." | 23 | **Signature twist frame:** a cartoon test person in a big puffy Arctic suit (padded, hood DOWN, colourful), standing in the snow. Over the suit, the glow is blocked (thin grey); the ONLY orange is the bare head, glowing brightly. Caption "Suit ON. Hat OFF." then "Of course the head 'won'". Optional small "1950s" date stamp on the caption, top-left. |
| 6 | 0:36.4-0:44.6 | 8.2 | **Payoff:** a hat helps; the head isn't special | "A hat still helps, just like gloves do. Your head isn't special. It's just the part you left bare." | 19 | Back to the hook person: they pull the woolly hat on, then gloves. The head glow and the hand glows shrink as they are covered, and the remaining glow is spread evenly over the face. Bold white caption "A hat still helps" -> "Your head isn't special", with "bare" in orange. |
| 7 | 0:44.6-0:49.7 | 5.1 | CTA | "If that surprised you, like, comment, and subscribe for more." | 10 | `channel/library/scene-templates/end-cta.json` (LIKE / COMMENT / SUBSCRIBE, orange SUBSCRIBE pressed). Background = the same snowy satellite image, with the now fully dressed cartoon person waving. Retime it to the words. |

**Total: 110 words incl. CTA (top of the 105-110 range); predicted 49.7 s** (words/2.8) / ~44.9 s (syllables/4.0). Hook 16 words, ~7.6 s on screen. Twist reveal at ~61%. There is about 10 s of margin under the 60 s cap.
**Trim plan** if the fact-check adds words or the voice runs long (> ~53 s): P6 "just like gloves do" -> drop (-4, keep the gloves visual); P5 "So of course most heat escaped there." -> "So that's where it escaped." (-3); P3 "extra" -> drop (-1). Never cut the hook's myth/"Right? Wrong."/flip, the twist line, "A hat still helps", or the CTA.
**Padding plan** if the voice comes in under ~46 s and the owner wants ~48-50 s: raise the P5 pause_after to 1.8 s and the P1 pause to 1.6 s (no extra words).
A new visual beat comes every 5-8 s (the hook has 3 internal beats: hat/glow, the X on "Wrong.", the "1/10" swap).
Jargon: no technical term is spoken. "Thermoregulation", "conduction", "surface area", "radiation" and "vasoconstriction" never appear. "Arctic suits" is the only specific term, and the picture shows it.

## Chapters (pipeline table; Shorts are exempt from the 0:30 rule, and no chapter markers are published)
| # | Chapter | Covers | Sec |
|---|---------|--------|-----|
| 1 | Hook | Myth "half your heat through your head" -> Right? Wrong. -> about a tenth | 7.6 |
| 2 | A tenth of your skin | Heat leaves all bare skin; head = ~1/10 of skin | 7.5 |
| 3 | Why it feels true | Face and head are extra sensitive to cold | 6.7 |
| 4 | Where "half" came from | Old army cold tests (setup) | 5.0 |
| 5 | Twist | 1950s: Arctic suits on, heads bare, so heat left via the head | 9.6 |
| 6 | Payoff | A hat still helps (like gloves); the head isn't special, just bare | 8.2 |
| 7 | CTA | Like, comment, subscribe + end card | 5.1 |
| | **Total** | | **49.7** |

## Visual ideas (map + cartoon look; free/local only)
Full-bleed real satellite imagery behind flat cartoon characters (coloured clothes, simple faces), map pins + dashed lines, bold white captions centred mid-screen (max ~3 labels), ONE orange #FF7A1A accent = the heat glow (and "bare" in the payoff caption). **Nothing important in the bottom 350 px** (the subtitle band is about y 1430-1540, and the Shorts UI sits below it). Keep the person's feet/glow and all captions above about y 1380.
- **Signature 1 - bare head glowing, hat in hand** (first frame, hook): the Ep 6/8 winter cartoon person (`channel/library/drawings/cartoon-people.png`) on `britain_snow_modis.jpg` / `snow_central_europe_modis.jpg` (already in the library, NASA public domain).
- **Signature 2 - "heat camera" body glow + 10-square bar** (P2): the whole outline glows evenly; 1 of 10 squares is orange. A new reusable template; save it as `channel/library/scene-templates/body-heat-glow.json` + preview (useful for metal-vs-wood and wind chill later).
- **Signature 3 - the Arctic-suit test person, head-only glow** (P5, twist): new flat drawing (puffy suit, hood down); save it to `channel/library/drawings/arctic-suit-person.png`.
- **Signature 4 - hat + gloves go on, glows shrink** (P6 payoff), then the end card.
- Reuse: `end-cta.json`, `map-cartoon-demo.json` (pins, dashed line, cartoon person, white outlined text), `heat-to-sky.json` (Ep 8 heat glow/dots style), the `counter` element for 50% -> ~10%, and the Ep 8 thermometer/fir drawings if a scene needs filler.
- Any new photo: free NASA/USGS public domain only, from **upload.wikimedia.org** standard 1920 px thumbs (**never thumb.wikimedia.org**), recorded in `channel/library/photos/CREDITS.md`. Expect Commons 429s (Ep 7-9), so prefer the library images first.

## Key facts (checked 2026-12-10 via WebSearch excerpts; fact-checker to confirm on primary pages)
- 2008 BMJ "Festive medical myths" (Vreeman & Carroll): the head loses roughly in proportion to its share of skin, about **7-10%** of body heat. Had the subjects worn only swimming trunks, about 10% would have left through the head ([NPR 2008](https://www.npr.org/2008/12/24/98453682/scientists-shed-light-on-festive-medical-myths), [grough 2008](https://www.grough.co.uk/magazine/2008/12/19/hats-heads-and-heat-medics-debunk-decades-old-myth), [Live Science](https://www.livescience.com/34411-body-heat-loss-head.html), ideas.md sources).
- Origin: **1950s** military cold experiments; the subjects wore **Arctic survival suits** but their heads were bare, so most measured heat loss came from the head. A later **US Army field manual** (1970s; the exact year is not confirmed, some sources say 1970) said "40-45%" of body heat is lost from the head.
- The BMJ authors: "Any uncovered part of the body loses heat"; a hat is not useless. The face, head and chest are more sensitive to temperature changes, which is why the myth *feels* true.

## Risks / facts to verify (fact-checker)
1. **"It's about a tenth" / "your head is only about a tenth of your skin"** (P1, P2): adults' head is about 7-10% of the skin (the rule of nines gives the head + neck ~9%). Fine for adults. **Babies and small children have much bigger heads relative to their bodies** (~15-20% for infants), so their share is higher. The script says "you" (the viewer), so no hedge is needed in speech. Optional small caption "(adults)" in P2. CHECK.
2. **"Heat escapes through all of it"** (P2): heat leaves through all skin, but clothes slow it. The picture shows the glow fainter through the coat. Fair simplification.
3. **"Your face and head are extra sensitive to cold"** (P3): BMJ 2008 says the face, head and chest are more sensitive to temperature changes. Confirm the wording.
4. **"Old army cold tests" / "in the nineteen-fifties, people wore warm Arctic suits, but nothing on their heads"** (P4, P5): confirm "army" vs "military" (US military / Army research). If it was not specifically the Army, say "Old military cold tests" (same word count). Confirm the 1950s date.
5. **"So of course most heat escaped there"** (P5): BMJ says that with only the head exposed, most heat was lost through the head. Confirm "most" against the original wording.
6. **Myth wording "half"** (hook) vs title "most": the manual said 40-45%, and popular versions say "half" or "most". Both are fair forms of the myth. CHECK that "half" is not a straw man (it is the common phrasing).
7. **"A hat still helps"** (P6): must stay. Owner rule: never imply hats are useless. When the rest of you is well wrapped, the bare head is a bigger share, which is exactly the twist.
8. **No medical advice** beyond "a hat still helps, so does covering any bare skin". No hypothermia numbers.

## Defaults chosen (one "Approve" accepts all; the owner can change any)
1. **Title** - #1 "Your Head Doesn't Lose Most of Your Heat".
2. **Hook** - "Wear a hat. Your head loses half your body heat. Right? Wrong. It's about a tenth." (16 words, Myth-first.)
3. **Number** - spoken only as "about a tenth"; on screen "ABOUT 1/10" (no 7-10% range on screen).
4. **Twist place/source** - no place or manual named; spoken "Old army cold tests" + "nineteen-fifties"; map pin "1950s cold tests".
5. **Background** - library NASA snow images (`britain_snow_modis.jpg` / `snow_central_europe_modis.jpg`); no new downloads unless the visual-artist needs one.

## What the owner decides
- **"Approve"** - accept the outline and all the defaults above; the scriptwriter finalises the 110-word script.
- **"Manual"** (ready-made alternative, one word) - also show the source of the myth on screen in P4: a small flat "US ARMY FIELD MANUAL" book prop next to the map pin, with a caption "'40-45% from the head'". **No extra spoken words**, so the length stays ~49.7 s; it makes the "where did half come from?" beat more concrete. (The fact-checker confirms the figure and the decade first; the year is shown only if confirmed.)
- Or change anything else (title, hook wording, the "about a tenth" line) in one line.
