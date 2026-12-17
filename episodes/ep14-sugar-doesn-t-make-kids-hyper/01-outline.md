# Outline: Sugar Doesn't Make Kids Hyper (vertical Short, target ~43-48 s, hard max 60 s)

Format: STANDALONE vertical Short (9:16, 1080x1920). No channel intro. Voice: **Kokoro `am_adam`, speed 0.85** (channel default, `channel/voice/config.json`).
Word budget: **~105-115 words including the CTA line**. Draft below = **110 words in 7 paragraphs** (one paragraph = one scene).
Pauses: **0.7 s** after P1-P6 (Shorts default), **1.5 s** before/with the end card (after P7).
Source: owner-picked topic "Sugar & hyper kids (Recommended)" (2026-12-17), `channel/ideas.md` #4 (ranking row 4, "TOP"). Hook = **MYTH FIRST** (channel default, `channel/hook-examples.md`). **Topic demand: estimated** (no vidIQ, no credits). Timely: holiday parties through New Year (~1 Jan), then evergreen-ish (birthdays, Halloween).
Health honesty: the script says "**no clear effect**" / "no clear change", never "zero" or "never". No diet advice, no ADHD claims, no food-dye claims. One short honest spoken line keeps sugar's real downside: "**Sugar still matters for teeth, though.**" (P6).
Look: a party topic, indoors, so the map fit is weak. The backdrop is NASA's **Black Marble night lights** (holiday-season lights at night) with the party drawn flat on top, as Ep 11-13 drew driveways and streets on satellite views. It must look different from Ep 13 (no car, no snow; warm night lights instead).

## Title options
1. **Sugar Doesn't Make Kids Hyper** (30 chars) - RECOMMENDED. Same "X Doesn't Y" shape as Ep 10 and Ep 13. It names the myth almost every parent repeats at every party, and it matches the search phrase ("does sugar make kids hyper"). It is honest because the video says "no clear effect" in the hook.
2. **The Sugar Rush Is a Myth** (24) - short and punchy with a well-known phrase ("sugar rush"), but "myth" sounds absolute and the hook hedges, so title 1 fits the script better.
3. **Why Parents See a Sugar High That Isn't There** (45) - pure curiosity and teases the 1994 twist, but it gives the twist away and is weaker for search.

(vidIQ title scoring not run because it costs credits.)

## Hook (paragraph 1, myth first)
"Sugar makes kids hyper. Just look at any holiday party. Right? Wrong. Studies find no clear effect."
- **17 words** (rule 15-20). `prep_script --estimate`: 17 words, 26 syllables (1.53/word, a long-word line: "holiday", "studies", "effect") -> words/2.8 = 6.1 s, **syllables/4.0 = 6.5 s**, words/2.7 (Ep 13 measured rate) = 6.3 s. -> **~7.3-7.7 s on screen** (0.5 lead-in + 6.1-6.5 + 0.7 pause). Well under the 12 s cap (Ep 10-13 hooks: 6.3 / 6.2 / 7.4 / ~6.7 s).
- **"Sugar" is word 1 (~0.5 s)** and is shown in the first frame (a party table with one orange-frosted cupcake and candy canes, kids bouncing; caption "SUGAR = HYPER?").
- The truth teaser is hedged on purpose ("no clear effect"), as `channel/ideas.md` asks.
- A curious 14-year-old's question: "If sugar does nothing, why does every party go wild?"
- Alternatives (only if the owner wants one):
  - A. "Give kids sugar and they bounce off the walls. Right? Wrong. Studies find no clear effect." (16 words; "sugar" at ~0.5 s; more visual, drops the party, which P6 then has to introduce.)
  - B. "Sugar makes kids hyper. Just watch any Christmas party. Right? Wrong. Tests keep finding no clear effect." (17 words; the `ideas.md` wording; "Christmas" is narrower than "holiday" and dates the video.)

## The one thing we follow
**One cupcake** - a flat cartoon cupcake whose **frosting is the ONLY orange (#FF7A1A)**. Orange = sugar. P1: it sits in the middle of the party table while kids bounce around it. P2: a "test" table: two identical cups, one with an orange sugar swirl, one grey ("SUGAR-FREE"), each hidden behind a "?" card. P3: the cupcake sits beside a stack of sixteen study papers; a stamp "NO CLEAR CHANGE" lands. P4 (twist): a mother is told "he had sugar" - her thought bubble shows the orange cupcake, but her son's real cup is grey (no orange at all). P5: she rates him "HYPER!" on a clipboard while he sits calmly; the orange cupcake in her thought bubble is all that is "sugary". P6: back at the party - music notes, presents, balloons fill the frame and the kids bounce; the cupcake sits untouched, orange still, while the party (not the cupcake) gets the motion lines. P7: end card with the cupcake beside the buttons.

## Twist (P4-P5, P4 starts ~0:20.4 = ~43%; "The boys had none" ~54%; the reveal "rated their sons as more hyper anyway" lands at ~58-62%)
"Here's the twist: in one test, mothers were told their sons had sugar. The boys had none. But those mothers rated their sons as more hyper anyway. They saw what they expected."
Setup: P1-P3 say the studies find no clear effect. The twist answers "then why does everyone see it?": the hyper kid is partly in the parent's eye. No jargon: "placebo" is never said ("sugar-free fake" in P2, "had none" in P4). The year 1994 is on screen only (a small "1994" tag), not spoken - spoken years split subtitle cues (Ep 12 lesson).

## Payoff (P6)
"So the wild kids at a party? That's mostly the party, not the cupcake. Sugar still matters for teeth, though." - answers the hook in one line ("sugar makes kids hyper?" -> "it's mostly the party"), then one honest health line.

## Paragraph / beat outline (draft wording guides the scriptwriter; numbers as words)
**Length estimate** (`python3 pipeline/prep_script.py --estimate` on all 7 lines): **110 words, 151 syllables, 1.37 syllables/word** -> words/2.8 = 39.3 s, syllables/4.0 = 37.8 s, **words/2.7 = 40.7 s** (Ep 13's measured am_adam rate on a 1.38 syl/word script - this one is 1.37, almost the same mix).
-> length (words/2.8) = 0.5 + 39.3 + 5.7 (6 x 0.7 + 1.5) = **45.5 s**
-> length (syllables/4.0) = 0.5 + 37.8 + 5.7 = **44.0 s**
-> length (words/2.7) = 0.5 + 40.7 + 5.7 = **46.9 s**
Per-line max values add to 39.9 s speech -> 46.1 s. Lessons Ep 13: both formulas ran 1.7-3.0 s short and am_adam ran ~2.7 words/s, so **expect ~46-47 s** (honest range 44-48 s). Target 43-48 s: inside on all three; ~13 s under the 60 s cap.
The mix is uneven: P1/P5 are long-word lines (1.47-1.53 syl/word), P4/P6 short-word (1.18-1.30). Times below use words/2.7 per line (the Ep 13 rate).

| # | Time (pred., words/2.7) | Sec (2.7 / max) | Beat | Draft words | Words | Visual idea (map + cartoon look) |
|---|------|-----|------|-------------|-------|------------------|
| 1 | 0:00.0-0:07.5 | 7.5 / 7.7 | Hook: myth -> flip -> truth | "Sugar makes kids hyper. Just look at any holiday party. Right? Wrong. Studies find no clear effect." | 17 | **First frame:** full-bleed NASA Black Marble night lights (library `black_marble_americas_night.jpg`, portrait crop on a lit-up region, slow zoom-in starting at frame 0) with a flat cartoon party table drawn on top: **NEW `cupcake.png`** (orange frosting) in the centre, candy canes, **NEW `kids-party.png`** (2-3 bouncing cartoon kids with party hats, motion lines). Caption mid-screen "SUGAR = HYPER?"; on "Wrong." a white X stamps over it; on "no clear effect" caption -> "STUDIES: NO CLEAR EFFECT". Kids bounce from frame 0 (no still start). |
| 2 | 0:07.5-0:14.5 | 7.0 / 6.8 | How they tested it | "Scientists tested it. Some kids got sugar, some got a sugar-free fake, and nobody was told which." | 17 | **Test table:** two identical cups slide in from left and right (motion within 0.5 s); one has an orange swirl ("SUGAR"), one grey ("SUGAR-FREE"); "?" cards drop over both on "nobody was told which" and shuffle. A cartoon scientist (reuse `cartoon-people.png`, white coat tint) holds a clipboard. Max 2 labels. |
| 3 | 0:14.5-0:20.4 | 5.9 / 5.7 | The big review | "Then a review of sixteen studies found no clear change in how kids behaved." | 14 | Study papers drop one by one into a stack while a counter runs 0 -> **16** (reuse `scene-templates/big-counter.json`; "16" in white, not orange); white stamp "NO CLEAR CHANGE" slams on the stack. Small grey source chip "JAMA, 1995" above y 1570. The cupcake sits beside the stack. |
| 4 | 0:20.4-0:27.4 | 7.0 / 6.8 | **TWIST** setup: mothers told "sugar" | "Here's the twist: in one test, mothers were told their sons had sugar. The boys had none." | 17 | **Signature twist frame:** a cartoon mother (**NEW `mom-and-son.png`**, reusable parent + young boy) is whispered "HE HAD SUGAR"; her thought bubble fills with the **orange cupcake**. On "The boys had none" the boy's cup flips round to show "SUGAR-FREE" (grey, zero orange) and a small "1994" tag pops top-left. Motion from frame 0 (bubble grows) - no sepia hold (Ep 13 freeze advisory). |
| 5 | 0:27.4-0:33.6 | 6.3 / 6.2 | **TWIST** reveal: they saw what they expected | "But those mothers rated their sons as more hyper anyway. They saw what they expected." | 15 | **Signature split frame** (reuse `scene-templates/split-compare.json`, both halves above y 1380): top "WHAT MOM SAW" - the boy drawn wild with motion lines, her clipboard needle swings to "HYPER!"; bottom "WHAT HAPPENED" - the same boy sitting calmly with the grey cup. Max 3 labels (two headers + "HYPER!"). The orange cupcake only lives in her thought bubble (top half). |
| 6 | 0:33.6-0:41.7 | 8.1 / 7.8 | **Payoff** + honest health line | "So the wild kids at a party? That's mostly the party, not the cupcake. Sugar still matters for teeth, though." | 20 | Back to the party over the Black Marble lights: balloons, presents, music notes and friends pour in and the kids bounce - motion lines move from the cupcake to the PARTY. Caption "IT'S MOSTLY THE PARTY" ("PARTY" in white; the orange stays on the cupcake). On "teeth" a small cartoon tooth with a frown pops beside the cupcake (caption "STILL BAD FOR TEETH", replaces the first caption; max 2 text items). |
| 7 | 0:41.7-0:46.9 | 5.2 / 5.1 | CTA | "If that surprised you, like, comment, and subscribe for more." | 10 | `channel/library/scene-templates/end-cta.json` (LIKE / COMMENT / SUBSCRIBE, orange SUBSCRIBE pressed) over the night-lights backdrop, the cupcake beside the buttons. Retime to the words; 1.5 s hold. **"Image: NASA" credit top-right** (as Ep 12-13; the template still puts it at the bottom - move it). |

**Total: 110 words incl. CTA; predicted 44.0 s (syllables/4.0) / 45.5 s (words/2.8) / 46.9 s (words/2.7)**, per-line max 46.1 s. Hook 7.3-7.7 s. Twist starts at ~43%, "The boys had none" ~54%, the reveal line ~58-72%.
Per-line times use per-line words/2.7 + 0.7 s pauses (P1 adds the 0.5 s lead-in; P7 has 1.5 s). Per-line `--estimate` (words, syllables, max s): P1 17/26/6.5, P2 17/24/6.1, P3 14/19/5.0, P4 17/20/6.1, P5 15/22/5.5, P6 20/26/7.1, P7 10/14/3.6.
Spelling: no British spellings spoken (no "behaviour" - P3 says "behaved"; no "colour"). "sugar-free" is hyphenated; Whisper may hear "sugar free" (1 word in 17 = 0.06 < 0.08, passes; Ep 13 "car makers" pattern). Numbers as words: "sixteen" only.

**Trim plan** (cut in this order if the fact-check adds words or timing runs long):
1. P6 ", though" -> drop (-1).
2. P2 "and nobody was told which" -> "in secret" (-3) - also the fallback if the fact-checker can't confirm every study was blinded.
3. P1 "Just look at any holiday party." -> "Think holiday parties." (-3; keeps the party in the hook).
4. P5 "anyway" -> drop (-1).
Never cut: the hook myth + "Right? Wrong.", "no clear effect", the twist (P4 + "rated ... more hyper"), "mostly the party", the teeth line, or the CTA.
**If the fact-checker wants a hedge** (e.g. P6 "That's mostly" -> "That's likely mostly", P5 "rated" -> "reported", P3 "sixteen studies" -> "over a dozen studies", +0-2 words), take the words from trim steps 1-2 so the total stays <= 115.

## Chapters (Shorts: pipeline table only, no published chapter markers)
| # | Chapter | Covers | Sec |
|---|---------|--------|-----|
| 1 | Hook | "Sugar makes kids hyper? Right? Wrong. Studies find no clear effect." | 7.5 |
| 2 | The test | Sugar vs sugar-free fake, nobody told which | 7.0 |
| 3 | The review | Sixteen studies: no clear change in behaviour | 5.9 |
| 4 | Twist | 1994: mothers told "sugar", the boys had none | 7.0 |
| 5 | Expectation | Mothers rated them more hyper anyway | 6.3 |
| 6 | Payoff | It's mostly the party; sugar still matters for teeth | 8.1 |
| 7 | CTA | Like, comment, subscribe + end card | 5.2 |
| | **Total** | | **46.9** (words/2.7 per line; syllables/4.0 44.0; words/2.8 45.5) |

## Visual ideas (free/local only)
Map + cartoon look: full-bleed NASA satellite imagery, flat cartoon characters, bold white captions centred mid-screen (max ~3 labels per frame), ONE orange #FF7A1A accent = **the cupcake's frosting / sugar** (the "SUGAR" cup swirl in P2 is the same orange; the sugar-free cup is grey). Kids' party hats and clothes use other colours (teal, purple, yellow), never orange. The CTA's pressed button is the only other orange (template). **Nothing important in the bottom 350 px** (subtitle band ~y 1420-1540; keep the table, faces, cups, clipboard and captions above ~y 1380). **No map pins or place labels** (the 1994 study was at the University of Kentucky, but a pin adds nothing to the story; optional only if the owner asks). **No still stretch > 1.5 s**: every scene starts with motion inside 0.5-1 s (bounce, slide-in, bubble grow, papers dropping) - Ep 13 freeze advisory.
- **Signature 1 - the party table with one orange-frosted cupcake and bouncing kids over the night lights** (first frame, again in P6). **NEW reusable drawings:** `channel/library/drawings/cupcake.png` (flat cartoon cupcake, frosting layer separable or tintable so the orange can be removed/added) and `channel/library/drawings/kids-party.png` (2-3 cartoon kids, party hats, Ep 11-13 style faces). Useful for any food/party/kids topic.
- **Signature 2 - the two mystery cups with "?" cards** (P2) - simple shapes in `make_scenes.py`; save as a new template `channel/library/scene-templates/blind-test.json` + preview (reusable for any "fair test" myth).
- **Signature 3 - mother's orange thought bubble vs the grey sugar-free cup** (P4) - twist frame. **NEW drawing:** `channel/library/drawings/mom-and-son.png` (cartoon parent + young boy, separable if possible) - the library has adults (`cartoon-people.png`, `cartoon-you-cold.png`) but no child.
- **Signature 4 - "WHAT MOM SAW" vs "WHAT HAPPENED" split** (P5), reusing `split-compare.json` (made in Ep 13).
- Reuse: `cartoon-people.png` (scientist), `big-counter.json` (0 -> 16), `split-compare.json`, `end-cta.json`, stamps as in Ep 12/13 ("NO CLEAR CHANGE", "HYPER!").
- Backgrounds: library first - `black_marble_americas_night.jpg` (NASA Black Marble, night lights; holiday-season nights) and `nasa_black_marble_world_night.jpg`; both NASA public domain, credit "Image: NASA" top-right. Crop a region with dense lights and keep upscale <= 1.5x if possible (Ep 12 lesson: soft upscaled crops); a dark overlay band behind the table keeps the cartoons readable. No downloads needed; no network changes proposed.

## Sources / planned source per factual beat (search excerpts, 2026-12-17; no pages fetched)
| Beat | Claim | Planned source(s) |
|---|---|---|
| P1, P3 | Studies find no clear effect of sugar on kids' behaviour | **Wolraich, Wilson & White 1995, JAMA 274(20):1617-21**, "The effect of sugar on behavior or cognition in children. A meta-analysis" - "sugar does not affect the behavior or cognitive performance of children"; the authors say a small effect or effects on subsets "cannot be ruled out" (hence "no clear") ([PubMed 7474248](https://pubmed.ncbi.nlm.nih.gov/7474248/), [JAMA](https://jamanetwork.com/journals/jama/article-abstract/397955)); **AAP / HealthyChildren.org** "when put to the test, the sugar-behavior link does not hold up" ([HealthyChildren.org](https://www.healthychildren.org/English/health-issues/conditions/adhd/Pages/Allergies-and-Hyperactivity.aspx)) |
| P2 | Tests gave sugar or a sugar-free substitute, and people were not told which (blinded) | Wolraich 1995 (meta-analysis of sugar vs placebo/sweetener trials) - **CHECK** that the included studies were blinded; [Medical News Today](https://www.medicalnewstoday.com/articles/medical-myths-does-sugar-make-children-hyperactive); [Live Science](https://www.livescience.com/55754-does-sugar-make-kids-hyper.html). Fallback trim 2 ("in secret"). |
| P3 | "sixteen studies" | Live Science and a 2016 paper citing the meta-analysis: "16 studies"; **Medical News Today: "23 experiments across 16 scientific papers"** - so "sixteen studies" = 16 papers. **CHECK**; fallback "over a dozen studies". |
| P4 | 1994 test: mothers told their sons had sugar; the boys actually had none (all got aspartame, a sugar-free sweetener) | **Hoover & Milich 1994, J Abnormal Child Psychology 22:501-515**, "Effects of sugar ingestion expectancies on mother-child interactions" - 35 boys aged 5-7, mothers called them "sugar sensitive"; every child got aspartame ([PubMed 7963081](https://pubmed.ncbi.nlm.nih.gov/7963081/), [UKnowledge](https://uknowledge.uky.edu/psychology_facpub/13)) |
| P5 | Those mothers rated their sons as more hyperactive | Secondary summaries of Hoover & Milich: "mothers in the sugar expectancy condition rated their children as significantly more hyperactive" ([Big Think](https://bigthink.com/neurobonkers/believe-it-or-not-sugar-doesnt-cause-hyperactivity), [PopSci](https://www.popsci.com/does-sugar-make-kids-hyper)); [University of Utah Health, 2025](https://healthcare.utah.edu/the-scope/kids-zone/all/2025/08/debunking-old-wives-tales-why-your-child-isnt-actually-sugar-high) (parents told "high dose of sugar" reported "significantly more hyperactive"). **The PubMed abstract stresses the mothers' own behaviour** (more control, criticism) - **CHECK**; hedge "rated" -> "saw" if needed. |
| P5 | "They saw what they expected" (expectation) | Wolraich 1995 authors: parents' belief may be due to "expectancy and common association" ([Snopes/UT Think Twice summaries](https://sites.utexas.edu/think-twice/2021/10/18/does-sugar-make-kids-hyperactive/)); Utah Health (expectations, social reinforcement); [The Conversation](https://theconversation.com/no-sugar-doesnt-make-your-kids-hyperactive-229107) |
| P6 | Party excitement explains much of it ("mostly the party") | **AAP / HealthyChildren.org**: overactivity after a birthday party or Halloween "may be due more to the stimulation of the event than the sugar"; [Eatright.org](https://www.eatright.org/health/wellness/healthful-habits/sugar-does-it-really-cause-hyperactivity) (parties, holidays add excitement); [CBC](https://amp.cbc.ca/lite/story/1.3306486) (pediatrician: changes in routine, parties). Hedged "mostly". |
| P6 | Sugar still matters for teeth | Eatright.org / AAP summaries (tooth decay, empty calories). No sugar limits or diet advice spoken. |
| not used | AAP added-sugar limits (none under 2, <= 25 g/day age 2-18); ADHD; food dyes; "brain needs glucose" (Utah) | Left out: diet advice, contested (dyes), or off-story. |

## Risks / facts to verify (fact-checker)
1. **Health topic honesty**: the hook says "Wrong" to "sugar makes kids hyper" and the truth is "no clear effect" (not "no effect"). The 1995 authors say a small effect or a sensitive subset can't be ruled out; one expert in The Conversation says a slight effect can't be ruled out. The script never says "zero" or "never". CHECK that "Wrong." + "no clear effect" reads as fair; fallback flip "Right? Not really." (+1 word).
2. **"sixteen studies"** (P3): 16 papers / 23 experiments; CHECK; fallback "over a dozen studies".
3. **"nobody was told which"** (P2): describes blinded trials in general; CHECK the meta-analysis inclusion (sugar vs placebo, blinded); fallback "in secret" or "and the kids weren't told which".
4. **"mothers rated their sons as more hyper"** (P5): the rating result is in secondary summaries and the Utah page, not in the PubMed abstract excerpt (which stresses the mothers' controlling behaviour). CHECK; fallback "But those mothers saw their sons as more hyper anyway."
5. **"The boys had none"** (P4): all boys got aspartame (sugar-free). True as "no sugar"; the on-screen cup says "SUGAR-FREE", not "WATER".
6. **Small study**: 35 boys aged 5-7 with "sugar-sensitive" labels. "In one test" signals one study; no numbers spoken.
7. **"That's mostly the party"** (P6): AAP says "may be due more to the stimulation of the event". "Mostly" is a fair plain-words version; fallback "That's likely the party".
8. **Excerpt-only** (Ep 12/13 lesson): every source above was read from search excerpts; no page was fetched. The fact-checker should label verdicts "excerpt only".
9. **No diet/medical advice**: no sugar limits, no ADHD, no dyes. The teeth line is a fact, not advice. A YouTube health panel may appear on the Short - nothing to do.
10. **Mother vs parent wording**: the 1994 study only had mothers and boys, so the script says "mothers"/"sons" (accurate); the P5 split header says "WHAT MOM SAW" (matches). The title stays "Kids".
11. **Map fit is weak** (party is indoors): the night-lights backdrop is mood, not a claim; no pins, no place labels.
12. **Spelling/ASR**: "sugar-free" may be heard as "sugar free" (passes at 1/17). No UK spellings spoken.

## Defaults chosen (one "Approve" accepts all)
1. Title #1 "Sugar Doesn't Make Kids Hyper". 2. Hook as above (17 words, myth first, hedged "no clear effect"). 3. One spoken honest line ("Sugar still matters for teeth, though."); no diet advice. 4. Year 1994 and "JAMA, 1995" on screen only, not spoken. 5. Library NASA Black Marble backdrop + new cartoon drawings (cupcake, party kids, mom and son); no downloads. 6. No map pins. 7. 0.7 s pauses, 1.5 s before the end card.

## What the owner decides
- **Approve** title #1 with the 110-word draft (~46-47 s) (Recommended), or
- **"Teeth as caption"**: drop the spoken teeth line and show "STILL BAD FOR TEETH" on screen only (-6 words, ~-2 s, ~104 words), or
- pick hook alternative A or B.
