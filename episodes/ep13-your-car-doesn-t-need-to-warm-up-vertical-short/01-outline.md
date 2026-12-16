# Outline: Your Car Doesn't Need to Warm Up (vertical Short, target ~43-48 s, hard max 60 s)

Format: STANDALONE vertical Short (9:16, 1080x1920). No channel intro. Voice: **Kokoro `am_adam`, speed 0.85** (channel default, `channel/voice/config.json`).
Word budget: **~105-115 words including the CTA line**. Draft below = **110 words in 7 paragraphs** (one paragraph = one scene).
Pauses: **0.7 s** after P1-P6 (Shorts default), **1.5 s** before/with the end card (after P7).
Source: owner-picked topic "Car warm-up (Recommended)" (2026-12-16), `channel/ideas.md` #3 (ranking row 3, "TOP"). Hook = **MYTH FIRST** (channel default, `channel/hook-examples.md`). **Topic demand: estimated** (no vidIQ, no credits). Timely: re-reported every cold snap; good through February.
Safety line: the script never says "never idle" and gives no driving advice beyond "wait about thirty seconds, then drive gently". It says out loud to **clear your icy windows** first. Electric cars and bitter cold get an honest on-screen note (see P6), not a spoken claim.
Look: a "warming" topic, but not body heat. The look must differ from Ep 10 (no glowing person; the orange glow lives inside a machine, the engine).

## Title options
1. **Your Car Doesn't Need to Warm Up** (32 chars) - RECOMMENDED. "X Doesn't Y" shape like Ep 10, names the habit millions of people follow every cold morning, and matches the search phrase ("do you need to warm up your car"). It is true in the everyday sense: about thirty seconds, then gentle driving. The video says so in the hook, so the title is not a lie.
2. **Stop Idling Your Car to Warm It Up** (34) - a clear instruction with search words, but it sounds like a lecture, and "stop" invites "but my windows are iced" pushback.
3. **Why Your Grandpa Warmed Up His Car** (34) - teases the carburettor twist and is pure curiosity, but "warm up" alone is weaker for search, and it spoils the twist.

(vidIQ title scoring not run because it costs credits.)

## Hook (paragraph 1, myth first)
"Let your car warm up on cold mornings. Right? Wrong. Thirty seconds, then just drive gently."
- **16 words** (rule 15-20). `prep_script --estimate`: 16 words, 20 syllables (1.25/word) -> words/2.8 = 5.7 s, **syllables/4.0 = 5.0 s**. Short-word line (< 1.35 syl/word), so expect ~5.0 s speech -> **~6.2 s on screen** (0.5 lead-in + 5.0 + 0.7 pause); upper bound 6.9 s. Well under the 12 s cap (Ep 10-12 hooks: 6.3 / 6.2 / 7.4 s).
- **"car" is word 3 (~0.4 s)** and is shown in the first frame (a car idling on a snowy driveway, exhaust puffs, caption "WARM UP YOUR CAR?").
- A curious 14-year-old's question: "If the engine is cold, why is thirty seconds enough?"
- Alternatives (only if the owner wants one):
  - A. "Cold morning? Start the car and let it warm up. Right? Wrong. Just drive gently." (16 words; "car" at ~0.8 s, drops the "thirty seconds" truth to P4.)
  - B. "Your car needs ten minutes to warm up. Right? Wrong. It needs about thirty seconds." (15 words; a sharper number contrast, but "ten minutes" is a made-up typical figure with no source - only use it as "minutes" without a number.)

## The one thing we follow
**One car's engine** - drawn as a see-through hood with the engine block inside; its **warm glow is the ONLY orange (#FF7A1A)**. P1: the car idles on a snowy driveway, engine glow faint. P2: a thermometer shows the engine cold; it sits still and the glow creeps up slowly. P3: split frame, the same car idling (glow barely grows, a fuel gauge drops, "0 MPG") vs driving gently down a snowy street (glow fills faster). P4: the owner's manual opens: "about thirty seconds", a small timer, the car pulls away gently. P5 (twist): flashback, an old boxy carburettor car on the same driveway coughs and stalls ("STALL!"); then back to today's car, which starts and runs smoothly. P6: the cartoon person clears the icy windshield, then drives off; on the road the engine glow goes full orange. P7: end card with the car parked beside the buttons.

## Twist (P5, starts ~0:24-0:26 = ~55%; the reveal word "carburettor" lands at ~60%)
"Here's the twist: that habit comes from old carburettor cars. Their fuel mixer made cold engines stall. Modern engines don't."
Setup: P1-P4 prove idling is the slow way and carmakers say thirty seconds. P5 answers "then why does everyone do it?": the habit was right once, for a machine almost nobody drives now. One technical word, explained in the next breath ("carburettor" -> "their fuel mixer"). "Fuel injection" is NOT spoken (caption only, optional).

## Payoff (P6)
"So clear your icy windows, then go. Your engine warms up on the road, not in the driveway." - answers the hook in one line ("let it warm up?" -> "it warms up on the road").

## Paragraph / beat outline (draft wording guides the scriptwriter; numbers as words)
**Length estimate** (`python3 pipeline/prep_script.py --estimate` on all 7 lines): **110 words, 152 syllables, 1.38 syllables/word** -> words/2.8 = 39.3 s, **syllables/4.0 = 38.0 s**.
-> **length (words/2.8) = 0.5 + 39.3 + 5.7 (6 x 0.7 + 1.5) = 45.5 s**
-> **length (syllables/4.0) = 0.5 + 38.0 + 5.7 = 44.2 s** (lessons Ep 10-12: syllables/4.0 has been the accurate one; words/2.8 overestimated short-word scripts by ~3 s).
Per-line max values add to 46.5 s (upper bound). Target 43-48 s: inside on both formulas, ~14 s under the 60 s cap. Expect **~44 s**.
The mix is uneven: P2/P6 are very short words (1.1-1.3 syl/word), P3/P5 long words ("idling", "gallon", "carburettor", 1.5-1.6).

| # | Time (pred., syl/4.0) | Sec (syl / max) | Beat | Draft words | Words | Visual idea (map + cartoon look) |
|---|------|-----|------|-------------|-------|------------------|
| 1 | 0:00.0-0:06.2 | 6.2 / 6.9 | Hook: myth -> flip -> truth | "Let your car warm up on cold mornings. Right? Wrong. Thirty seconds, then just drive gently." | 16 | **First frame:** full-bleed snowy satellite backdrop (library `britain_snow_modis.jpg`, portrait, slow camera zoom-in as if dropping onto a street); NEW flat cartoon car (see Visual ideas) on a snowy driveway with grey exhaust puffs (reuse `breath-puff.png`, tinted grey); cartoon person in a beanie waiting beside it (reuse `cartoon-you-cold.png` + `beanie.png`). Engine glow faint orange through the see-through hood. Caption mid-screen "WARM UP YOUR CAR?"; on "Wrong." a white X stamps over it; on "Thirty seconds" caption -> "30 SECONDS. THEN DRIVE." |
| 2 | 0:06.2-0:11.2 | 5.0 / 6.1 | Yes, it's cold - but idling is slow | "A cold engine does need to warm up. But standing still is the slow way." | 15 | Camera pushes into the hood: engine block in ink lines, a small thermometer (reuse `thermometer-post.png` style) reading low; the orange glow rises very slowly (a snail-speed fill bar). Caption "IDLING = SLOW WARM-UP". |
| 3 | 0:11.2-0:18.6 | 7.5 / 7.4 | Idling vs driving | "An idling car gets zero miles per gallon. Driving gently warms the engine faster, and your heater too." | 18 | **Signature split frame** (top/bottom, both above y 1380): top - the car parked, fuel gauge needle dropping, big counter "0 MPG" (reuse `scene-templates/big-counter.json`; "0" in white, not orange); bottom - the same car moving left-to-right on a snowy street (aerial strip from the same NASA backdrop), its glow filling faster, a little heat-wave icon at the cabin. Caption "DRIVING WARMS IT FASTER". No numbers on the warm-up speed (no source gives one). |
| 4 | 0:18.6-0:24.1 | 5.4 / 5.4 | What carmakers say | "That's why most carmakers say: wait about thirty seconds, then drive off gently." | 13 | An owner's-manual book pops open beside the car ("ABOUT 30 SECONDS" on the page); a round timer ticks 0 -> 30; the person buckles up and the car pulls away slowly (`move`, gentle ease). Small grey footnote "Source: fueleconomy.gov (US DOE)" above y 1570. |
| 5 | 0:24.1-0:32.5 | 8.4 / 8.4 | **TWIST:** the habit is from carburettor cars | "Here's the twist: that habit comes from old carburettor cars. Their fuel mixer made cold engines stall. Modern engines don't." | 20 | **Signature twist frame:** sepia "flashback" tint over the same driveway; NEW old boxy car with a big "OLD FUEL MIXER" label on a cut-away carburettor; it coughs puffs and a white stamp "STALL!" slams on; driver taps the dash. Sepia wipes back to colour: today's car starts first time, glow steady. Captions max 2: "CARBURETTOR = OLD FUEL MIXER", then "TODAY'S ENGINES: NO PROBLEM". (Optional small caption "fuel injection" only; no year on screen unless the fact-checker sources one.) |
| 6 | 0:32.5-0:39.0 | 6.5 / 7.1 | **Payoff** (+ honest exceptions) | "So clear your icy windows, then go. Your engine warms up on the road, not in the driveway." | 18 | The person scrapes the windshield (reuse `car-frosty.png` frost texture on the NEW car's glass; frost wipes away), then the car drives off along a dashed line across the snowy satellite backdrop; engine glow goes **full orange**. Caption "IT WARMS UP ON THE ROAD" ("ROAD" in orange). Small honest note under it (caption only, no spoken words): "Electric car or extreme cold? Check your manual." Max 2 text items. |
| 7 | 0:39.0-0:44.0 | 5.0 / 5.1 | CTA | "If that surprised you, like, comment, and subscribe for more." | 10 | `channel/library/scene-templates/end-cta.json` (LIKE / COMMENT / SUBSCRIBE, orange SUBSCRIBE pressed) over the snowy backdrop, the car parked beside the buttons. Retime to the words; 1.5 s hold. **"Photo: NASA" credit top-right** (as Ep 12; the template still puts it at the bottom). |

**Total: 110 words incl. CTA; predicted 44.2 s (syllables/4.0) / 45.5 s (words/2.8)**, per-line upper bound 46.5 s. Hook 6.2-6.9 s. Twist line starts at ~55%, its reveal word at ~60%.
Per-line times use the per-line `--estimate` speech + 0.7 s pauses (P1 adds the 0.5 s lead-in; P7 has 1.5 s).
Spelling: the only British spelling spoken is **"carburettor"** (P5, once). Whisper will likely hear "carburetor" (one word in 20 = 0.05 < 0.08, passes; see Ep 12 "rumour"). No second UK spelling anywhere in P5 (no "colour", "tyre", etc.); "driveway", "gallon", "miles" are US-neutral.

**Trim plan** (cut in this order if the fact-check adds words or timing runs long):
1. P3 ", and your heater too" -> drop (-4 words, -5 syllables) - first cut, and REQUIRED if the fact-checker cannot source "heat to the cabin sooner".
2. P2 "does need to warm up" -> "needs warming" (-3).
3. P4 "That's why most carmakers say:" -> "Most carmakers say:" (-2).
4. P6 "not in the driveway" -> "not the driveway" (-1).
Never cut: the hook, "clear your icy windows", the twist line, the payoff line, or the CTA.
**If the fact-checker wants a hedge** in P5 ("could make" / "often made", +1 word) or a spoken exception (e.g. P6 + "Electric cars differ." +3), take the words from trim steps 1-2 so the total stays <= 115.

## Chapters (Shorts: pipeline table only, no published chapter markers)
| # | Chapter | Covers | Sec |
|---|---------|--------|-----|
| 1 | Hook | "Let your car warm up? Right? Wrong. Thirty seconds, then drive gently." | 6.2 |
| 2 | Cold engine | It does need to warm up, but idling is slow | 5.0 |
| 3 | Idling vs driving | Zero mpg parked; gentle driving warms engine and heater faster | 7.5 |
| 4 | The manual | Most carmakers: about thirty seconds, then drive gently | 5.4 |
| 5 | Twist | The habit comes from carburettor cars that stalled cold | 8.4 |
| 6 | Payoff | Clear your windows; it warms up on the road | 6.5 |
| 7 | CTA | Like, comment, subscribe + end card | 5.0 |
| | **Total** | | **44.0** (syllables/4.0 per line; whole-script 44.2; upper bound 46.5) |

## Visual ideas (free/local only)
Map + cartoon look: full-bleed NASA satellite imagery, flat cartoon characters, bold white captions centred mid-screen (max ~3 labels per frame), ONE orange #FF7A1A accent = **the engine's warm glow** (and "ROAD" in the payoff caption). Exhaust is grey, the person's clothes are not orange, the CTA's pressed button is the only other orange (template). **Nothing important in the bottom 350 px** (subtitle band ~y 1420-1540; keep the car, faces, gauges and captions above ~y 1380). **No map pins or place labels** (nothing in the story needs a place).
- **Signature 1 - cartoon car idling on a snowy driveway, see-through hood with a faint orange engine glow** (first frame). **NEW reusable drawing:** `channel/library/drawings/car-cartoon.png` - a flat cartoon car (coloured body, e.g. teal/blue, simple windows, round headlights, a hood panel that can be shown see-through) plus a matching `car-cartoon-engine.png` overlay (engine block + glow layer, so the glow can be animated with opacity). The existing `car.png` (plain ink) and `car-frosty.png` (red) are the old stickman style; the new one matches the Ep 11/12 cartoon look and is useful for any car/winter/road topic.
- **Signature 2 - idling vs driving split frame** (P3): "0 MPG" via `scene-templates/big-counter.json`, fuel gauge, two glows filling at different speeds. Save as a new template `channel/library/scene-templates/split-compare.json` + preview (reusable for any "A vs B" myth).
- **Signature 3 - sepia flashback: old boxy car + "OLD FUEL MIXER" + "STALL!" stamp** (P5) - twist frame. **NEW drawing:** `channel/library/drawings/car-old-boxy.png` (1970s-style boxy sedan with a cut-away carburettor). Stamps as in Ep 12 ("HEARSAY") - lessons: stamps beat characters for disputed/simplified facts.
- **Signature 4 - windshield scrape, then the car drives off along a dashed line, glow goes full orange** (P6).
- Reuse: `cartoon-you-cold.png`, `beanie.png` (Ep 11 winter person), `cartoon-people.png` (Ep 12 style), `breath-puff.png` (grey exhaust), `thermometer-post.png`, `car-frosty.png` (frost texture), `big-counter.json`, `end-cta.json`, `map-cartoon-demo.json` (dashed line).
- Backgrounds: library first - `britain_snow_modis.jpg` (portrait snowy satellite, 1920x2806, good full-bleed with a slow zoom) and `snow_central_europe_modis.jpg`; both NASA public domain, credit "Photo: NASA". These are regional satellite views, not street level, so the driveway/street are drawn flat on top (cartoon ground strip), as in Ep 11. **Optional only:** a public-domain NASA/USGS/NOAA aerial of a snowy US neighbourhood, from **upload.wikimedia.org** only (never thumb.wikimedia.org), licence checked and logged in `channel/library/photos/CREDITS.md`. If none is found quickly, the library images are enough. No network changes proposed.

## Sources / planned source per factual beat (search excerpts, 2026-12-16; no pages fetched)
| Beat | Claim | Planned source(s) |
|---|---|---|
| P1, P4 | Modern cars: about thirty seconds, then drive off gently; "most manufacturers/carmakers" say so | **US DOE / ORNL fueleconomy.gov** cold-weather tips ("Most manufacturers recommend driving off gently after about 30 seconds. The engine will warm up faster being driven") [fueleconomy.gov/feg/coldweather.shtml](https://fueleconomy.gov/feg/coldweather.shtml); **AAA** ([AAA autorepair](https://www.aaa.com/autorepair/articles/How-Long-To-Warm-Up-The-Engine-Before-Driving), [AAA Northeast](https://magazine.northeast.aaa.com/daily/life/cars-trucks/how-long-should-you-warm-up-your-car/), [AAA Mountain West](https://mwg.aaa.com/via/car/warm-up-car-before-driving)); [Fox Weather](https://foxweather.com/lifestyle/should-you-warm-up-your-car-cold-days-before-driving) (AAA ~30 s) |
| P2, P3 | Driving warms the engine faster than idling; idling is the slow way | fueleconomy.gov (above); ORNL's Stacy Davis, fueleconomy.gov lead: "cars warm up faster when driven, and idling gets zero miles per gallon" ([ORNL "Easy pedals"](https://www.ornl.gov/news/transportation-easy-pedals)); AAA ("driving normally... will warm up the engine faster than leaving it idle") |
| P3 | "An idling car gets zero miles per gallon" | ORNL / fueleconomy.gov (Davis quote above); fueleconomy.gov "idling gets 0 miles per gallon" |
| P3 | "...and your heater too" | fueleconomy.gov cold-weather page (search summary: driving "gets heat to the cabin sooner") - **CHECK, wording seen only in a summary**; drop it (trim 1) if not confirmed |
| P5 | The habit comes from carburettor cars; they needed warming / could stall or run poorly when cold | **AAA** ("older cars, especially those with carburetors, required longer warm-up periods to ensure proper fuel mixture and lubrication"); [Motor1](https://www.motor1.com/news/814216/why-modern-cars-dont-need-to-warm-up-before-driving/) (citing AAA: carbureted engines "could stall out or run poorly"); [Cars.com](https://www.cars.com/articles/should-you-warm-up-your-car-in-winter-429809); [Jalopnik on chokes](https://jalopnik.com/2070836/when-did-cars-stop-using-manual-chokes/) (background) |
| P5 | Modern engines (fuel injection + sensors) don't need it | AAA Northeast (fuel injection + synthetic oil ended long warm-ups); fueleconomy.gov (above) |
| P6 | Clear icy/snowy windows before driving | AAA Mountain West/Colorado: a little longer idle is OK while you clear snow and ice from the windshield and car |
| P6 caption | Electric cars differ (pre-heat while plugged in) | [energy.gov](https://www.energy.gov/node/4822381) / fueleconomy.gov cold-weather EV tips (preheat the cabin while plugged in to extend range) |
| P6 caption | Extreme cold: block heaters | [Natural Resources Canada](https://natural-resources.canada.ca/sites/www.nrcan.gc.ca/files/oee/pdf/transportation/fuel-efficient-technologies/autosmart_factsheet_3_e.pdf) (block heater on a timer ~2 h before leaving at -20 C; "the best way to warm it up is to drive it") - **not** one of the US sources in the brief; the caption says only "check your manual", so no block-heater claim is spoken or shown unless the owner wants it |
| not used | Idling fuel burn rate (quarter to half gallon per hour) | Found only via Kelley Blue Book / DOE Clean Cities ("up to .5 gallon per hour"), not on a fueleconomy.gov page in the excerpts; left out (no single-source numbers). "Zero miles per gallon" makes the waste point without a rate. |

## Risks / facts to verify (fact-checker)
1. **"Thirty seconds"** (P1, P4): fueleconomy.gov says "about 30 seconds" (manufacturers); AAA via Fox Weather/Motor1 says ~30 s; some outlets say 30 s to 1-2 minutes. Script says "about thirty seconds" in P4; the hook says "Thirty seconds" flat - acceptable as the hook's truth teaser, but CHECK; fallback hook "About thirty seconds, then drive gently." (same 16 words if "just" is dropped).
2. **"Most carmakers say"** (P4): fueleconomy.gov's own wording is "most manufacturers recommend". CHECK it is still on the live page (excerpt only); fallback "experts say".
3. **"Standing still is the slow way"** (P2): sources say driving warms faster than idling; the script says "the slow way", not "slowest" (no source ranks it). OK.
4. **"Their fuel mixer made cold engines stall"** (P5): AAA/Motor1 say carbureted engines "could stall out or run poorly" without warm-up. "Made... stall" may be too strong; hedge "could make cold engines stall" (+1 word) if the fact-checker wants. Calling a carburettor a "fuel mixer" is a fair plain-words gloss (it mixes fuel with air).
5. **"Modern engines don't"** (P5): true for normal cold; extreme cold and manufacturer advice vary - covered by the P6 caption "Extreme cold? Check your manual."
6. **Year carburettors ended** (not spoken): sources disagree (late 1980s / early 1990s / 1994 forum claim). Keep any year OFF screen.
7. **Electric cars** (caption only): EVs have no engine to warm; pre-heating while plugged in helps range. Caption "Electric car... check your manual" is honest and makes no claim.
8. **Excerpt-only** (Ep 12 lesson 5): every source above was read from search excerpts; no page was fetched. The fact-checker should label verdicts "excerpt only".
9. **Engine damage claims** (not used): some news articles say long idling "can damage your engine" (oil washing, etc.). Left out - not in the brief's allowed sources and not needed.
10. **Spelling**: "carburettor" (UK) once; expect Whisper "carburetor" -> passes at 1/20. Captions use the same UK spelling as the script (channel style); owner may prefer US "carburetor" on screen for US viewers.

## Defaults chosen (one "Approve" accepts all)
1. Title #1 "Your Car Doesn't Need to Warm Up". 2. Hook as above (16 words, myth first). 3. One spoken safety line ("clear your icy windows"); electric cars / extreme cold as a caption only. 4. No idling fuel-rate number. 5. Library images + new cartoon car drawings (no downloads unless a PD aerial turns up quickly). 6. 0.7 s pauses, 1.5 s before the end card.

## What the owner decides
- **Approve** title #1 with the 110-word draft (~44 s) (Recommended), or
- **"Say EVs"**: speak the exception instead of captioning it (P6 + "Electric cars differ.", +3 words; trim step 1 drops "and your heater too" to stay at ~109 words), or
- pick hook alternative A or B.
