# Outline: Poinsettias Aren't Poisonous (vertical Short, target ~43-48 s, hard max 60 s)

Format: STANDALONE vertical Short (9:16, 1080x1920). No channel intro. Voice: **Kokoro `am_adam`, speed 0.85** (channel default, `channel/voice/config.json`).
Word budget: **~110-115 words including the CTA line** (`prep_script` soft limit 115). Draft below = **115 words in 7 paragraphs** (one paragraph = one scene).
Pauses: **0.7 s** after P1-P6 (Shorts default), **1.5 s** before/with the end card (after P7).
Source: owner-picked topic "Poinsettias (Recommended)" (2026-12-15), `channel/ideas.md` #1 (trend-scout's top pick; timely until ~25 Dec). Hook = **MYTH FIRST** (channel default, `channel/hook-examples.md`). **Topic demand: estimated** (no vidIQ, no credits).
Safety line: the script says **"aren't deadly"**, never "harmless" or "safe to eat". It names the real (mild) effects and says "keep them out of reach". Nothing encourages eating it.

## Title options
1. **Poinsettias Aren't Poisonous** (28 chars) - RECOMMENDED. "X Isn't Y" shape like Ep 6/8/10/11, names the plant on every holiday table this week, and states the myth people search for ("are poinsettias poisonous"). True in the everyday sense (not deadly); the video says plainly it can still upset a stomach.
2. **The Poinsettia Poison Myth Started With One Rumour** (51) - curiosity about the 1919 story; longer, and "Rumour" is UK spelling (US viewers search "rumor").
3. **Is Your Christmas Poinsettia Deadly?** (36) - question title, strong search phrase, but gives less of the "you were wrong" pull.

(vidIQ title scoring not run because it costs credits.)

## Hook (paragraph 1, myth first)
"Keep that poinsettia away from the kids. It's deadly poison. Right? Wrong. It's barely a tummy ache."
- **17 words** (rule 15-20). `prep_script --estimate`: 17 words, 25 syllables (1.47/word) -> words/2.8 = 6.1 s, syllables/4.0 = 6.2 s; at >= 1.35 syllables/word speech = max = **6.2 s -> ~7.4 s on screen** (0.5 lead-in + 6.2 + 0.7 pause). Well under the 12 s cap.
- **"poinsettia" is word 3 (~0.8 s)** and is shown in the first frame (big red poinsettia in a pot).
- A curious 14-year-old's question: "If it's so deadly, why is it in every house at Christmas?"

## The one thing we follow
**One red poinsettia leaf** (the orange accent). P1: on the plant a parent lifts away from a toddler. P2: the same leaf drifts across the map to Hawaii, 1919, with a "?" story bubble. P3: the leaf lands on a big tally board of 22,793 cases, all ticked "no death". P4: a cartoon kid nibbles the leaf corner: small "bleh" face, sore mouth, upset tummy, a drop of milky sap on a hand. P5 (twist): the leaf goes back to Hawaii and the 1919 story card is stamped "HEARSAY". P6: the leaf back on the plant, now on a high shelf; the kid and parent relaxed. P7: end card.

## Twist (P5, starts ~0:29.6 = ~60%)
"Here's the twist: that death was never confirmed. The doctor who wrote it down later admitted it was hearsay."
Setup: P2 tells the 1919 story as the story people heard ("a child died from a poinsettia leaf"); P3-P4 show the records don't match it; P5 reveals the story itself was never true.

## Payoff (P6)
"So poinsettias aren't deadly. Keep them out of reach, but relax. It's a rumour with leaves." - answers the hook in one line ("deadly poison?" -> "a rumour with leaves").

## Paragraph / beat outline (draft wording guides the scriptwriter; numbers as words)
**Length estimate** (`python3 pipeline/prep_script.py --estimate` on all 7 lines): **115 words, 167 syllables, 1.45 syllables/word** -> words/2.8 = 41.1 s, syllables/4.0 = 41.8 s. Rule: syllables/word >= 1.35, so speech = max = **41.8 s**.
-> **length = 0.5 + 41.8 + (6 x 0.7 + 1.5 = 5.7) = 48.0 s** (target 43-48 s, top of range). Per-line max values add to 48.9 s (upper bound). ~11 s margin under 60 s. Note: "poinsettia" (4 syllables, said 3x) and "nineteen nineteen" (x1 spoken; 2nd mention is "that death") push syllables up; this script is long-word like Ep 9 (1.50), so syllables/4.0 should be close; expect ~45-48 s.

| # | Time (pred.) | Sec | Beat | Draft words | Words | Visual idea (map + cartoon look) |
|---|------|-----|------|-------------|-------|------------------|
| 1 | 0:00.0-0:07.4 | 7.4 | Hook: myth -> flip -> truth | "Keep that poinsettia away from the kids. It's deadly poison. Right? Wrong. It's barely a tummy ache." | 17 | **First frame:** full-bleed snowy satellite view (library `britain_snow_modis.jpg` or `snow_central_europe_modis.jpg`, portrait crop) as a "winter town" backdrop; flat cartoon parent (reuse `cartoon-people.png` style) lifting a BIG poinsettia in a pot away from a toddler. Bracts drawn in **orange #FF7A1A** (the only orange). Caption mid-screen "DEADLY POISON?"; on "Wrong." a white X stamps over it; on "tummy ache" caption -> "A TUMMY ACHE". |
| 2 | 0:07.4-0:14.9 | 7.5 | Where the scare started | "The scare began with a story from Hawaii in nineteen nineteen: a child died from a poinsettia leaf." | 18 | Zoom out to a NASA world/Pacific view (library `nasa_blue_marble_world_day.jpg`, cropped to the Pacific); **map pin "HAWAII"** + dashed line from the winter town; one orange leaf floats along the line. Paper "story card" pops up: "1919: child dies?" with a question mark. Caption "HAWAII, 1919". |
| 3 | 0:14.9-0:22.1 | 7.2 | What the records show | "But poison control centers checked nearly twenty-three thousand cases. Not one death. Most had no symptoms." | 16 | Big counter rolls to "22,793 cases" (caption) over a pale USA crop of the same NASA map (no pins needed); a tally board of tiny leaf icons, all ticked. Caption 2 "0 DEATHS" (zero in orange). Small grey "US poison centers, 1985-1992" footnote placed above y 1570. |
| 4 | 0:22.1-0:29.6 | 7.5 | If you nibble it | "Nibble a leaf, and you might get a sore mouth or an upset tummy. The sap can irritate skin." | 19 | Close-up cartoon kid nibbling a leaf corner: "bleh" face, small red mouth mark, tummy wobble lines; then a white drop of sap on a hand with a little itch zigzag. Captions "Sore mouth / upset tummy" then "Sap = itchy skin". Kept light (no hospital imagery). |
| 5 | 0:29.6-0:37.3 | 7.7 | **TWIST:** the story was never true | "Here's the twist: that death was never confirmed. The doctor who wrote it down later admitted it was hearsay." | 19 | **Signature twist frame:** back to the Hawaii pin; the 1919 story card from P2; a cartoon doctor with an old book shrugs; a big white stamp "HEARSAY" (or "NEVER CONFIRMED") slams on the card; the orange leaf flutters free. |
| 6 | 0:37.3-0:43.8 | 6.5 | **Payoff** | "So poinsettias aren't deadly. Keep them out of reach, but relax. It's a rumour with leaves." | 16 | Back to the P1 living room / winter backdrop: the poinsettia now on a high shelf, parent and toddler relaxed. Caption "Not deadly. A RUMOUR WITH LEAVES." ("LEAVES" in orange). |
| 7 | 0:43.8-0:48.9 | 5.1 | CTA | "If that surprised you, like, comment, and subscribe for more." | 10 | `channel/library/scene-templates/end-cta.json` (LIKE / COMMENT / SUBSCRIBE, orange SUBSCRIBE pressed) over the snowy backdrop, poinsettia beside the buttons. Retime to the words; 1.5 s hold. Move the "Photo: NASA" credit above y 1570 if possible (Ep 11 advisory). |

**Total: 115 words incl. CTA; predicted 48.0 s** (per-line upper bound 48.9 s). Hook 7.4 s. Twist at ~60%.
Per-line times use the per-line `--estimate` speech + 0.7 s pauses (P1 adds 0.5 s lead-in; P7 has 1.5 s).

**Trim plan** (if fact-check adds words, or to land nearer 45 s): P3 "nearly twenty-three thousand" -> "over twenty thousand" (-1 word, -3 syllables); P4 "and" -> drop ("Nibble a leaf? You might get...") (-1); P2 "with a story" -> "with a story" kept but "from Hawaii in nineteen nineteen" -> "in Hawaii, nineteen nineteen" (-1); P6 "but relax" -> drop (-2). Never cut the hook, the twist line, the payoff line, "out of reach", or the CTA.
**Padding plan**: none needed (already at the top of the range).
Jargon: "hearsay" is the only less-common word; fallback "just a rumour" (+1 word) if the owner prefers. No "toxic", "latex", "euphorbia", "bracts" spoken.

## Chapters (Shorts: pipeline table only, no published chapter markers)
| # | Chapter | Covers | Sec |
|---|---------|--------|-----|
| 1 | Hook | "Deadly poison. Right? Wrong. Barely a tummy ache." | 7.4 |
| 2 | The 1919 story | Hawaii, 1919: a child's death blamed on a leaf | 7.5 |
| 3 | The records | ~23,000 poison-control cases, no deaths, most no symptoms | 7.2 |
| 4 | A nibble | Sore mouth / upset tummy; sap can irritate skin | 7.5 |
| 5 | Twist | The death was never confirmed; "hearsay" | 7.7 |
| 6 | Payoff | Not deadly; keep out of reach; a rumour with leaves | 6.5 |
| 7 | CTA | Like, comment, subscribe + end card | 5.1 |
| | **Total** | | **48.9** upper bound (whole-script estimate 48.0) |

## Visual ideas (free/local only)
Map + cartoon look: full-bleed NASA imagery, flat cartoon characters, bold white captions centred mid-screen (max ~3 labels), ONE orange #FF7A1A accent = **the poinsettia leaf/bracts** (and "0" / "LEAVES" in captions). **Nothing important in the bottom 350 px** (subtitle band ~y 1420-1540; keep faces, the plant, pins and captions above ~y 1380).
- **Signature 1 - parent lifting a big orange-red poinsettia away from a toddler** (first frame). New reusable drawing: save `channel/library/drawings/poinsettia-pot.png` (useful for any holiday topic).
- **Signature 2 - Hawaii pin + dashed line + "1919?" story card** (P2, P5), on library `nasa_blue_marble_world_day.jpg` (Pacific crop).
- **Signature 3 - 22,793-case counter + "0 DEATHS"** (P3). New template candidate `channel/library/scene-templates/big-counter.json` (reusable for stats).
- **Signature 4 - "HEARSAY" stamp on the story card** (P5) - twist frame.
- Reuse: `end-cta.json`, `map-cartoon-demo.json` (pins/dashed lines), `cartoon-people.png`, `home-door.png`. Library photos should be enough (no Hawaii/Mexico close-up exists; a Pacific/Americas crop of `nasa_blue_marble_world_day.jpg` works). If a closer Hawaii image is wanted: a NASA public-domain image from **upload.wikimedia.org** only (never thumb.wikimedia.org), credited in `channel/library/photos/CREDITS.md`. No download planned; no network changes proposed.
- **Mexico**: not in the spoken script (cut for length). Optional small pin "MEXICO (native home)" on the P2 map only if the fact-checker sources it; otherwise no pin.

## Risks / facts to verify (fact-checker)
1. **The 1919 Hawaii story** (P2, P5): commonly given as a 1919 rumour that an army officer's two-year-old child died in Hawaii after eating a poinsettia leaf; a botanist's 1920 article and H. L. Arnold's 1944 book "Poisonous Plants of Hawaii" repeated it (Fort Shafter, Oahu - some say Kauai). Script names only "Hawaii" and "nineteen nineteen". Sources: [NYBG](https://nybg.org/blogs/science-talk/2019/12/dispelling-a-seasonal-myth-the-poinsettia-is-not-a-toxic-plant), [Snopes](https://www.snopes.com/fact-check/poinsetting-it-out/), [hoaxes.org](https://hoaxes.org/weblog/comments/poisonous_poinsettia). CHECK the year and that "Hawaii" is safe as the map pin (pin "HAWAII" only, not an island).
2. **"Never confirmed" / "the doctor who wrote it down later admitted it was hearsay"** (P5): hoaxes.org says Arnold, contacted by Ohio State researchers in 1970, admitted the story was hearsay; another account says a 1972 follow-up found the doctor's son called it nonsense. CHECK who/when; fallback wording "it was only ever a rumour" if the Arnold detail can't be confirmed.
3. **"Nearly twenty-three thousand cases. Not one death. Most had no symptoms."** (P3): Krenzelok, Jacobsen & Aronis 1996, Am J Emerg Med 14(7):671-4, ["Poinsettia exposures have good outcomes... just as we thought"](https://pubmed.ncbi.nlm.nih.gov/8906768/): **22,793** exposures (1985-1992, US poison centers), **no fatalities**, **92.4%** no toxicity, 96.1% not treated in a health care facility. Do NOT use "96% no symptoms" (that is the home-treatment rate; a Utah summary uses 96% for holly). "Most" = 92.4% - OK. On-screen footnote "US poison centers, 1985-1992".
4. **Mild effects** (P1 "barely a tummy ache", P4 "sore mouth or upset tummy; the sap can irritate skin"): poison-centre and extension sources describe mouth irritation, nausea/vomiting at most, and skin irritation from the milky sap ([Utah Poison Control](https://poisoncontrol.utah.edu/news/2023/11/are-my-holiday-plants-poisonous), [MU Extension](https://extension.missouri.edu/news/toxic-poinsettias-a-myth)). CHECK "barely a tummy ache" isn't overstated (most exposures had no symptoms, so "at most" is fair).
5. **Pets** (not spoken): ASPCA lists poinsettia as toxic to cats/dogs but "generally over-rated in toxicity" - drooling, vomiting ([ASPCA](https://www.aspca.org/pet-care/animal-poison-control/toxic-and-non-toxic-plants/poinsettia)). Script says "aren't deadly" + "keep them out of reach", which stays true for pets. No pet visual implies "safe".
6. **Native to Mexico** (optional pin only; not spoken): Euphorbia pulcherrima, native to Mexico and Central America (Joel Poinsett brought it to the US in the 1820s). Needs a source before any pin.
7. **Rat feeding study** (not used): Ohio State 1970s rats at doses equal to ~500-600 leaves with no ill effects; and "POISINDEX: a 50-lb child would need 500+ bracts". Not in the script (numbers vary between sources).
8. **Spelling**: "rumour" (UK, channel style) may be scored as "rumor" by `check_voice.py` (same false-fail as "vapour" in Ep 11; spelling normalisation is still pending). Accept by hand if so, or use the title spelling the owner prefers.

## Defaults chosen (one "Approve" accepts all)
1. Title #1 "Poinsettias Aren't Poisonous". 2. Hook as above (17 words, myth first). 3. "aren't deadly" + "keep them out of reach" (never "harmless"). 4. Mexico not spoken (no pin unless sourced). 5. Library images only (no downloads). 6. 0.7 s pauses, 1.5 s before the end card.

**Owner decision:** Approve title #1 "Poinsettias Aren't Poisonous" with the 115-word draft (~48 s) (Recommended), or reply "Shorter" to apply the trim plan now (~111 words, ~46 s).
