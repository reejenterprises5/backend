# Fact-check: Episode 11 "Your Breath Isn't Steam" (vertical Short, 2026-12-14)

**Summary: 20 claims checked (12 spoken, 8 title/on screen). 1 FIX applied, 2 CHECK for the owner, 17 OK (some simplified).**
- FIX applied in `02-script.md` P5: "real clouds form **exactly** the same way." -> "real clouds form the same way." (one word fewer; total **115 -> 114 words**).
- CHECK 1 (#15): on-screen caption "SAME AS REAL CLOUDS" in P5. Recommend changing it to "HOW CLOUDS FORM" (or keep it, since it is only a small stretch now that the spoken "exactly" is gone).
- CHECK 2 (#1): the title says "steam", but the script never says it. Recommend keeping it. It is correct in the scientific sense (steam = invisible water vapour), and the hook already treats "vapour" as the myth.
- **`script.json` not regenerated:** this subagent had no shell, so `python3 pipeline/prep_script.py <episode folder>` still has to be run. `script.json` P5 still has "exactly" and still shows `word_count` 115.

**Source access:** WebSearch excerpts only. No pages were fetched (to save time). All the sources agree with each other.

Key sources:
- [S1] UIUC Physics Van, "Seeing Your Breath": https://van.physics.illinois.edu/ask/listing/738
- [S2] Science Notes, "Why Do You See Your Breath When It's Cold?": https://sciencenotes.org/why-do-you-see-your-breath-when-its-cold/
- [S3] Mental Floss (relative humidity decides it): https://www.mentalfloss.com/science/weather/why-you-can-see-your-breath ; Farmers' Almanac: https://www.farmersalmanac.com/why-can-you-see-your-breath ; NSTA Science 101: https://www.nsta.org/science-and-children/science-and-children-january-2020/q-why-can-i-see-my-breath-cold-days
- [S4] NOAA JetStream, "How clouds form": https://www.noaa.gov/jetstream/clouds/how-clouds-form
- [S5] Penn State METEO 3, "Clouds Made from Special Recipes" (mixing clouds: steam fog, exhaust clouds, contrails): https://courses.ems.psu.edu/meteo3/node/1983 ; "A Recipe for Making Clouds": https://courses.ems.psu.edu/meteo3/book/export/html/1982
- [S6] Wikipedia "Steam" / "Water vapor": https://en.wikipedia.org/wiki/Steam , https://en.wikipedia.org/wiki/Water_vapor ; LSBU Water Structure and Science, "Steam": https://water.lsbu.ac.uk/water/steam.html
- [S7] Royal Meteorological Society, "Why do clouds form? Part 2": https://rmets.org/metmatters/why-do-clouds-form-part-2-what-goes-must-cool-down

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|
| 1 | Title | "Your Breath Isn't Steam" | **CHECK** (minor). Correct in the scientific sense: steam is water vapour, an invisible gas, and the visible puff is droplets. In everyday English, though, "steam" means the white mist of droplets, and a pedant could answer "kettle steam is droplets too". The script lines up the title with the hook by treating "vapour" as the myth. | [S6] | **Recommend keeping it** (the owner approved it as title #1). Optional pinned comment: "Scientists' 'steam' = invisible water vapour." |
| 2 | P1 (spoken) | "See your breath on a cold morning? That's water vapour. Right? Wrong." stated as the myth | OK. A common belief, and the sources call the visible part droplets, not vapour. | [S1] [S2] | Keep |
| 3 | P1 (spoken) | "It's a tiny cloud." | OK (simplified). The puff is a small cloud of droplets. Penn State lists breath-like plumes (steam fog, exhaust) as "mixing clouds". | [S2] [S5] | Keep |
| 4 | P1 on screen | "WATER VAPOUR?" crossed out with an X, then "A TINY CLOUD" | OK | [S1] [S2] | Keep |
| 5 | P2 (spoken) | "Your warm breath is full of water vapour." | OK. Exhaled air is warm and nearly saturated with water vapour. | [S2] [S3] | Keep |
| 6 | P2 (spoken) | "But vapour is a gas, and it's invisible, like air." | OK. Water vapour is a transparent gas. | [S6] [S1] | Keep |
| 7 | P2 on screen | Grey "H2O" dots for the vapour, caption "Water gas = INVISIBLE" | OK. H2O is correct for water vapour molecules. The dots are a cartoon of the invisible gas, which is fine. | [S6] | Keep |
| 8 | P3 (spoken) | "Then your breath hits the cold air. It cools down fast" | OK. Breath cools quickly as it mixes with cold air. | [S2] [S5] | Keep |
| 9 | P3 (spoken) | "and the water can't stay a gas." | OK (simplified). In fact only the vapour above what the cooled mixture can hold condenses, and some stays a gas. "The water" is an acceptable simplification for a 50-second Short. | [S2] [S3] | Keep. Optional one-for-one swap if the owner wants it exact: "the" -> "some" ("and some water can't stay a gas"), still 114 words |
| 10 | P3 on screen | Thermometer drops, caption "Cools FAST" | OK | [S2] | Keep |
| 11 | P4 (spoken) | "It turns into countless tiny liquid droplets. They make that white puff." | OK (simplified). At normal winter temperatures the droplets are liquid. In severe cold some can be ice crystals, and leaving that out is fine. "Countless" avoids an unsourced number (matches the outline decision). | [S2] [S1] | Keep |
| 12 | P4 (spoken) | "Damp air makes it bigger." | OK (simplified). Humid air takes up less of the extra moisture, so the puff is bigger and lasts longer. In dry air it evaporates fast and you may see nothing. | [S3] | Keep |
| 13 | P4 on screen | "Gas → DROPLETS", puff swells on "Damp air" | OK | [S2] [S3] | Keep |
| 14 | P5 (spoken) | "real clouds form **exactly** the same way" | **FIX (applied).** Breath fog forms when warm, damp breath **mixes** with cold air. Most real clouds form when air **rises, expands and cools** (NOAA: rising air is the most common route). Only "mixing clouds" (steam fog, exhaust, contrails) form exactly like breath. The shared principle (warm damp air cools -> its water turns into droplets) is correct, but "exactly" overstates it. | [S4] [S5] [S7] | **"real clouds form the same way."** (-1 word; P5 now 19 words) |
| 15 | P5 on screen | Caption "SAME AS REAL CLOUDS"; dashed arrow "warm damp air → cools → droplets"; zoom circle on a cloud shows droplets | Arrow and droplets: OK. **Caption: CHECK** (same small stretch as #14, but on screen). | [S4] [S5] | **Recommend "HOW CLOUDS FORM"** (or "CLOUDS DO THIS TOO"). Keeping "SAME AS REAL CLOUDS" is acceptable now that the speech says "the same way" (same principle). |
| 16 | P5 (spoken) | "Warm, damp air cools, and its water turns into droplets." | OK (simplified). This is the core cloud recipe: moisture + cooling -> condensation onto particles. High clouds are ice, which is fine to leave out. | [S4] [S5] | Keep |
| 17 | P5 visual asset | Blue Marble (Apollo 17) / MODIS clouds as "real clouds" | OK. Both are NASA public-domain images and show real clouds. | - | Keep |
| 18 | P6 (spoken) | "So that puff isn't vapour at all. It's a little cloud, and you just made it." | OK (simplified). The visible part is droplets, not vapour (invisible vapour is still around it). | [S1] [S2] | Keep |
| 19 | P6 on screen | "Not vapour. A CLOUD." | OK | [S1] [S2] | Keep |
| 20 | P7 CTA | "If that surprised you, like, comment, and subscribe for more." | OK (no factual claim) | - | Keep |

## Word count after edits
By whitespace split, as in `prep_script.py`: P1 16 + P2 18 + P3 18 + P4 17 + P5 **19** (was 20) + P6 16 + P7 10 = **114 words** (was 115). It stays under the 115 limit. The myth-first hook is unchanged, and no technical terms or "steam"/"kettle" are spoken.

## Not changed / notes for other steps
- `script.json` must be regenerated with `python3 pipeline/prep_script.py <episode folder>`. It still has "exactly" and 115 words.
- The HTML comment in `02-script.md` still says "117 words incl. CTA" (outline-stage number). It was left as is because it is a planning note.
