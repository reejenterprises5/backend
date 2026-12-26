# Fact-check: 1 Year in a Hot Spring Shelter After the Sun Goes Out

**36 claims: 25 OK, 4 FIXED, 7 CHECK (owner decides).**

**How sources were read.** No original page was opened: this session's network
settings block every site tried (popsci.com, osha.gov, wikipedia.org, cpsc.gov,
livescience.com, ferrotec.com). Source codes in the table:
- **[S]** seen only as a web-search summary during this check
- **[O]** carried over from the outline's source list, not re-checked
- **[calc]** our own arithmetic, shown below, no published source

**Prep step.** `pipeline/prep_script.py` was NOT run (no shell in this session).
The same edits were made by hand in `script.json`, and the word count adjusted by
hand. Run the script before recording to confirm. `state.json` was not touched.

## Resolution (scriptwriter revision)

The script changed after this check. **One paragraph was added (p033, beans and
vitamin C), so old p033-p062 are now p034-p063.** Paragraph numbers elsewhere in
this file are the OLD ones. `pipeline/prep_script.py` has now been run, with 0 warnings.
The new wording has not been independently fact-checked.

| Item | Status | What changed (new paragraph numbers) |
|---|---|---|
| Owner 1, claim 13: drinking spring steam | RESOLVED | p017: steam dropped; stored pots of melted snow are the backup. Visual updated |
| Owner 2, claim 32: where the water went | RESOLVED | p041: you clear only the first few steps, and ice beyond has been there for months. p047: ice starts past there; the water goes out under the snow, then up through the floor. Visuals updated |
| Owner 3, claim 26: beans and vitamin C | RESOLVED | New p033: beans boiled hard weekly on the kitchen stove with the last firewood; vitamin C tablets |
| Owner 4, claim 30: drain reading of 54 | RESOLVED | p052: half the plates come off the pipe; one lamp is left and the lettuce goes dark. Visual updated |
| Owner 5, claim 33: hunger not shown | RESOLVED | p055: trousers held up with radio cable; you lose track of a chess game. Still severe rationing |
| Owner 6, claim 34: sea ice | RESOLVED | p056: "Much of the sea has grown a thick lid of ice" |
| Owner 7, claim 36: Earth hot for billions of years | OPEN | Kept as the fact-checker suggests; only popular sources found |
| Pool layout (Consistency check) | RESOLVED | p014: the room you keep is now "the one with the spring pool". Visual updated |

**New or changed claims to check**
- p017: steam from a hot spring can carry gas (this file's USGS source covers a hotter field).
- p033: some undercooked beans are poisonous, and 65 °C water can't make them safe (bean toxin source, claim 26).
- p033: weekly boiling for a year on the leftover firewood, and enough tablets for two people. Story assumptions, no source.
- p047: blocked spring water spreading and freezing under snow (reasoned; spring-ice sources, claim 31).
- p052: half the plates still run a fan, a radio and one lamp, on roughly 50 W. Our estimate.

## Claims

| # | Paragraph | Claim | Verdict | Source | Suggested wording / note |
|---|---|---|---|---|---|
| 1 | p001, p006 | Nothing freezes instantly | OK | [Popular Science](https://www.popsci.com/science/article/2013-07/if-sun-went-out-how-long-could-life-earth-survive/) [S] | Below 0 °F takes about a week as a global average |
| 2 | p002 | Last light takes about 8 min 20 s | OK | [NASA](https://science.nasa.gov/mission/voyager/voyager-1/voyager-1-what-is-a-light-day/) [S] | Real range about 8:10 to 8:27 |
| 3 | p003 | The moon goes dark too | OK | Basic astronomy; no source found in the search | |
| 4 | p004 | Same mass, same gravity, same orbit; real sun can't do this | OK | Basic physics | The stated fiction rule |
| 5 | p007 | Top few metres of sea hold as much heat as the atmosphere | OK (simplified) | [NOAA](https://www.climate.gov/news-features/understanding-climate/climate-change-ocean-heat-content), [WMO](https://wmo.int/resources/wmo-bulletin/vol-75-2/ocean-heat-reveals-earths-energy-imbalance) [S] | Two metres (NOAA); 2.5 m including land (WMO) |
| 6 | p005-p059 | Temperatures +4 to about -70 | OK (estimate) | Popular Science [S], [calc] A | Script already says one valley and "estimates vary" |
| 7 | p009 | Warm sea steams, heavy snow follows | OK (simplified) | Reasoned | |
| 8 | p013 | Heat from Earth's formation plus radioactive decay | OK (simplified) | [BCcampus geology](https://opentextbc.ca/physicalgeologyh5p/chapter/earths-interior-heat/) [S] | The rain that feeds a spring did need the sun, its heat did not |
| 9 | p014 | A bucket a minute can't warm the whole bathhouse | OK | [calc] B | |
| 10 | p016 | 65 °C water burns in seconds | OK | [CPSC](https://www.cpsc.gov/s3fs-public/5098-Tap-Water-Scalds.pdf) [S] | About 2 s at 150 °F (65.6 °C) |
| 11 | p016 | Cool water for twenty minutes | OK | Common first-aid advice; not looked up | |
| 12 | p017 | Hot spring water can carry arsenic | OK | [WHO/UNICEF](https://www.unicef.org/media/91296/file/UNICEF-WHO-Arsenic-Primer.pdf) [O] | |
| 13 | p017 | Drinking condensed spring steam | **CHECK** | [USGS](https://www.usgs.gov/publications/concentrations-arsenic-antimony-and-boron-steam-and-steam-condensate-geysers) [S] | See Owner 1 |
| 14 | p017 | Drinking melted clean snow | OK (simplified) | [CDC](https://www.cdc.gov/water-emergency/about/index.html) [S] | CDC's general advice is to boil non-bottled water |
| 15 | p021-p023 | Hydrogen sulfide smell fades while the gas is still there | OK | [OSHA](https://www.osha.gov/hydrogen-sulfide/hazards) [S] | Smell lost at about 100-150 ppm; 100 ppm is already immediately dangerous. Survival is luck, and the script says so |
| 16 | p023 | "brings up gas ... one of them" | **FIXED** | Grammar | "gases" |
| 17 | p024 | CO2 builds up in a sealed room | OK | [NIOSH](https://www.cdc.gov/niosh/idlh/124389.html) [O] | |
| 18 | p024 | Outside oxygen lasts far beyond a lifetime | OK | [Astrobiology Primer](https://arxiv.org/pdf/astro-ph/0610926) [S] | About 2 million years |
| 19 | p025 | Lid, gas pipe outside, high and low vents | OK (fiction) | [NCBI ventilation guide](https://www.ncbi.nlm.nih.gov/books/NBK143285/) [S] | Not a safe real-world design. The on-screen "never seal a room" note must stay |
| 20 | p027 | Vents don't work on still nights | **FIXED** | [NCBI](https://www.ncbi.nlm.nih.gov/books/NBK143285/), [Stack effect](https://en.wikipedia.org/wiki/Stack_effect) [S] | Warm air drives high and low vents without wind, more strongly in cold. Now frost blocks them (reasoned, no source) |
| 21 | p028 | About 100 W from dozens of plates | OK (optimistic) | [Ferrotec](https://thermal.ferrotec.com/technology/thermoelectric-reference-guide/thermalref13/) [O], [calc] C | A [65 °C spring test](https://journals.utm.my/aej/article/download/21792/8728/92664) [S] got only 0.3-0.4 W from 20 small cooling-type modules against 27 °C water |
| 22 | p030 | 320 kg in the pantry | **FIXED** | [calc] D | Now 280 kg |
| 23 | p030 | One person needs about 230 kg a year | OK | [calc] D | About 2,200 kcal a day |
| 24 | p031 | Several thousand watts to grow one person's food | OK | [Hohenheim wheat study](https://hohpublica.uni-hohenheim.de/bitstreams/6267699a-9a68-49c6-857d-8eea13c502cb/download) [S], [calc] E | About 5-11 kW |
| 25 | p032 | Mushrooms are mostly water; rice and beans keep you alive | OK | [USDA data](https://www.nutritionvalue.org/Mushrooms%2C_raw%2C_oyster_nutritional_value.html) [O] | |
| 26 | p030-p054 | A year on mostly rice and beans | **CHECK** | [Bean toxin](https://www.canada.ca/en/health-canada/services/food-nutrition/food-safety/chemical-contaminants/natural-toxins/lectins-legumes.html), [sprouted pulses](https://www.nature.com/articles/1600524.pdf) [S] | See Owner 3 |
| 27 | p034 | Winter diesel fails near -44 °C | OK | [DieselNet, EN 590](https://dieselnet.com/standards/eu/fuel_automotive.php) [S] | Coldest arctic class: wax from -34 °C, filter limit -44 °C |
| 28 | p036-p038 | 12 km in nine hours at -44 °C | OK | [Oceanwide](https://oceanwide-expeditions.com/blog/the-worst-journey-in-the-world-penguin-eggs-at-the-edge-of-the-world) [S] | 1.3 km/h. The 1911 winter party met about -60 °C. Hand injury is realistic |
| 29 | p038 | Warm, never hot, water for frozen fingers | OK | [CDC](https://cdc.gov/winter-weather/prevention/preventing-frostbite.html) [S] | 37-39 °C |
| 30 | p018-p053 | Drain readings 51, 38, 29, 54 | **CHECK** | [calc] B | Numbers work, 54 is tight. See Owner 4 |
| 31 | p046, p052 | Drain freezes back to the wall; short covered drain to a bank fixes it | OK (reasoned) | [USGS](https://www.usgs.gov/mission-areas/water-resources/science/what-does-groundwater-have-do-ice-alaska), [Yukon University](https://www.yukonu.ca/sites/default/files/inline-files/Controls%20on%20aufeis%20formation%20-%20lessons%20from%20a%20small%20Yukon%20stream.pdf) [S], [calc] F | Spring ice does block drains and cause floods. No documented case with hot water in a building |
| 32 | p040-p046 | Drain thins for two weeks before the flood | **CHECK** | [calc] F | See Owner 2 |
| 33 | p054 | "A little over half rations" for about 150 days | **CHECK** | [Minnesota experiment](https://en.wikipedia.org/wiki/Minnesota_Starvation_Experiment) [S], [calc] D | Maths right after the 280 kg fix. See Owner 5 |
| 34 | p055 | Seas have a thick ice lid, liquid below | **CHECK** | [Wonderopolis](https://wonderopolis.org/wonder/what-would-earth-be-like-without-the-sun) [S] | See Owner 6 |
| 35 | p055 | Air is nowhere near liquefying; label "about -195" | **FIXED** (label) | [HyperPhysics](https://hyperphysics.gsu.edu/hbase/thermo/liqair.html) [S] | First liquid at 81.6 K = -191.5 °C, so "about -190". Narration unchanged |
| 36 | p056, p057 | Spring water thousands of years old; Earth hot for billions of years | **CHECK** (second half) | [BGS](https://nora.nerc.ac.uk/538080/1/CR01263N.pdf), [Science Focus](https://www.sciencefocus.com/planet-earth/will-earths-interior-ever-become-solid) [S] | Water age OK (Bath 1,000-12,000 years). See Owner 7 |

## Fixes applied

| Paragraph | Before | After |
|---|---|---|
| p023 | "The spring brings up gas with its water, and one of them" | "The spring brings up gases with its water, and one of them" |
| p027 | "Those holes only work when the air moves, and on still nights it doesn't." | "Those holes slowly choke with frost, and some nights the air barely moves." |
| p027 visual | "the air lines at the wall hole droop and stop" | "pale blue frost closes in around the wall hole, and the air lines droop and stop" |
| p030 | "three hundred and twenty kilos" | "two hundred and eighty kilos" |
| p030 visual | "320 kg" | "280 kg" |
| p055 visual | "about -195" | "about -190" |

## For the owner

1. **Drinking the spring's steam (p017).** Steam can carry gas and some boron or
   arsenic along with it. The high USGS readings come from a much hotter steam
   field, so they are a warning, not proof about this spring. Safest is to drop it:
   "And when a storm buries the door, you live on the pots you filled before it."
   The Beat 3 visual would change to a row of filled pots.
2. **Where did the water go (p040-p046)?** The spring never weakens, yet the drain
   thins from day 196 and the flood comes on day 211. About 200 cubic metres would
   have to go somewhere. You also clear the drain weekly without noticing ice.
   One line fixes the water: replace "Behind it, the spring kept pushing." with
   "Behind it, the spring kept pushing, first out under the snow, and then up
   through your floor."
3. **Cooking and vitamins.** Water at 65 °C can't boil beans, and undercooked
   kidney beans are poisonous. Months without vitamin C also cause scurvy, and one
   tray of lettuce is thin cover. Optional line for p032: "You save the last
   firewood for boiling the beans, and you sprout a few for vitamins."
4. **The 54 reading (p053).** It works only if the plates and the small room
   together take about 8 kW. Optional: in p051, also disconnect some of the plates.
5. **Hunger (p054).** Rations come to about 1,300 kcal a day each for five months,
   below the 1,570 or so in the Minnesota experiment, where men lost about a
   quarter of their weight in 24 weeks. Survivable for healthy adults, but severe.
   Nothing in the script shows it. Optional: "Your clothes hang off you both."
6. **Sea ice (p055).** Warm tropical seas may take about a year or more to cool
   enough. Safer: "Much of the sea has grown a thick lid of ice".
7. **"Hot inside for billions of years" (p057).** Widely accepted, but we found
   only popular sources. We suggest keeping it.

## Arithmetic

**A. Temperature curve.** Average fall per day: about 2.4 °C (days 1-3: -3 to -9 is
3.0; days 3-10: 1.7), then 0.5 (days 10-30), 0.17 (30-99), 0.12 (103-196),
0.09 (196-365). Fast then steadily slower is the right shape, because heat loss
falls as the surface cools and the sea keeps supplying heat. Popular Science gives
a global average of about -18 °C in a week and -73 °C in a year. A real inland
valley could be colder than Noor's early numbers.

**B. Heat budget.** Assume a 10-litre bucket: 0.167 kg/s x 4,186 J/kg/K = about
0.70 kW per degree of cooling.

| Reading | Drop from 65 | Heat taken |
|---|---|---|
| 51 (day 30) | 14 | 9.8 kW |
| 38 (day 99) | 27 | 18.8 kW |
| 29 (day 170) | 36 | 25.1 kW |
| 54 (day 214) | 11 | 7.7 kW |

A 12 m2 room, 58 m2 of surface at about 0.25 W/m2/K, loses 14.5 W/K, and 10 l/s of
fresh air adds 12 W/K. At 15 °C inside and -57 °C outside that is about 1.9 kW; at
-55 °C it is much the same. So the room is easily heated, and the 25 kW peak means
most heat goes into plates, mushrooms, bare pipes and cold ground. That is
plausible for improvised plumbing. The order 51, 38, 29, 54 is consistent. After
the fix, 7.7 kW must cover the plates (about 5 kW, see C) and the room (about 2 kW).

**C. Plates.** At about 2% efficiency, 100 W needs about 5 kW of heat, a 7 °C drop.
At roughly 1-3 W per plate, that is about 40-100 plates.

**D. Food.** 230 kg / 365 = 0.63 kg a day, about 2,200 kcal at 3,500 kcal/kg.
The pantry is weighed around day 66.

| Step | Old 320 kg | New 280 kg |
|---|---|---|
| Left on day 103 | 297 kg | 257 kg |
| Two people, full rations, runs out | day 339 | day 307 |
| Needed at three-quarters to day 365 | 248 kg | 248 kg |
| Left on day 211, after losing 40 kg | 155 kg | 115 kg |
| Share of full rations to day 365 (194 kg) | 80% | 59% |

Only 280 kg matches "around day three hundred", "just about works" and "a little
over half". (320 kg works only if it was weighed on day 0.)

**E. Growing food.** 2,200 kcal a day is 107 W of food energy. LED wheat turns about
2-5% of electricity into plant matter, and we assume under half is grain, so about
1-2% overall: 5-11 kW.

**F. The drain.** 10 l/min is 14.4 m3 a day. At -55 °C, open water loses very
roughly 1-2 kW per m2, so even hot water reaches freezing within some tens of
metres of open channel. All of it becomes ice somewhere. What matters most is
where it freezes, so the short, covered drain to a bank is the real cure, with
hotter water helping. The script includes both. From day 196 to day 211 the spring
delivers about 216 m3.

## Consistency check

Days, distances and drain readings agree throughout. "Seven months" on day 211 is
right (6.9), and day 211 to day 214 fits the repair steps. The visuals put the pool
in the corner of the room (p021), while the narration says the room is "beside the
spring pool" (p014); the visual artist should pick one layout.
