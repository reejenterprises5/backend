# Fact-check: ep03 The Silo

**30 claims: 21 OK, 6 fixed in the script, 3 for the owner (C6, X7, X8).**

How this was checked:
- Direct page access was blocked in this session (extension.psu.edu and en.wikipedia.org both failed to resolve). Sources were read only as **search-result summaries and excerpts**, not as full pages.
- Arithmetic was redone by hand; no calculator or script was available.
- "Own estimate" means a calculation, not a published figure.
- `prep_script.py` was **not run** (no shell in this session), so `script.json` still holds the old wording.

## Claims listed in the script

| # | Paragraph | Claim | Verdict | Source | Suggested wording / notes |
|---|-----------|-------|---------|--------|-------------------|
| C1 | Hook; Wrong Direction | 20 ft x 40 ft = 300 tons | OK | Own arithmetic; bushel constants (1.2445 cu ft, 60 lb) are standard but not sourced here | 12,566 cu ft = 10,097 bu = 605,800 lb = 303 US tons. The room removes only about 2 percent. |
| C2 | Hook; Three Rules | 1.5 lb a day, a thousand years | OK (simplified) | 327 kcal/100 g: https://getfoodfacts.com/food/wheat-hard-red-winter-168890 (cites USDA) | 1.5 lb = about 2,225 kcal; 606,000 / 1.5 / 365 = about 1,107 years for one person. Ignores spoilage. |
| C3 | Wrong Direction | "About three days of food" in a city | **FIX** | 3-4 days (opinion piece): https://www.resilience.org/stories/2011-11-08/fear-and-three-day-food-supply/ ; 4-5 days: https://impact.wharton.upenn.edu/?p=6177 | No study found for exactly three. Now "a few days of food". |
| C4 | Burying a Room | Wheat insulates about as well as solid wood | OK | Dry wheat about 0.117 W/mK: https://d.lib.msu.edu/etd/46810/FULL_TEXT/download ; durum/bulgur 0.16-0.20: https://www.osti.gov/scitech/biblio/638422 ; softwood 0.13: https://www.open.edu/openlearn/nature-environment/energy-buildings/content-section-2.2.3 | Same range. |
| C5 | All notebook lines | Days to go = 365 minus day | OK | Arithmetic | 364, 352, 325, 324, 290, 201, 0 all correct. 201 belongs to day 164, "the next night". |
| C6 | Three Rules; Girl on the Wheat | Helpless in 5 s, gone in 20 s; do not pull; ring of panels, scoop inside; one hour | OK on facts, **CHECK** on disclaimer | Times: https://www.extension.purdue.edu/extmedia/S/S-77.html , https://extension.psu.edu/hazards-of-flowing-grain ; pull force 283 lbf at the waist, 397 lbf at the underarms: https://www.mdpi.com/2313-576X/3/1/11 ; spine risk: https://docs.lib.purdue.edu/dissertations/AAI10246732 ; plywood or sheet metal around victim: https://extension.okstate.edu/fact-sheets/grain-bin-entrapment-dont-let-it-happen-to-you.html | See "Rescue" below. |
| C7 | Three Rules | Airborne grain dust can explode | OK | https://www.osha.gov/grain-handling | |
| C8 | Three Rules | Ash snow can carry fluoride and acid; melting does not remove them | OK | Acid coating and fluoride: https://webarchive.library.unt.edu/web/20130215072040/http:/volcanoes.usgs.gov/ash/water/index.html ; boiling: https://www.politifact.com/factchecks/2023/jun/06/facebook-posts/boiling-tap-water-transforms-fluoride-and-makes-th/ | Boiling does not remove fluoride and slightly concentrates it. Ordinary carbon filters do not remove it either (vendor sources only). |
| C9 | Burying a Room; Three Rules | Hand pump at 90 ft, forty strokes a day | OK | https://practicalpreppers.com/wp-content/uploads/2012/08/63bc9ec027cde8bf069da04c_Simple-Pump-Co-Brochure_2021-10.pdf ; https://www.lehmans.com/product/brass-water-well-cylinder | At 8.5-20 oz a stroke, forty strokes = about 2.7-6.3 gallons. Plenty for one person. |
| C10 | Three Rules | Sprouts make a little vitamin C, dry grain has none | **FIX** | https://pmc.ncbi.nlm.nih.gov/articles/PMC7278661 and https://wholegrainscouncil.org/node/26089 were among the results; the summary did not say which one gave the "barely detectable" finding | Dry grain is "barely detectable", not zero. Now "almost none". |
| C11 | Burying a Room; Alone | CO has no smell; a CO alarm ignores CO2 | OK | CO: https://www.cdc.gov/co/ ; alarms: https://www.kidde.com/home-safety/en/us/co-safety/carbon-monoxide-alarm-faqs/ | Alarm point is general knowledge; no official page stating it outright was found. |
| C12 | Alone; Four in a Room | Headache after a night alone; "a couple of hours" for four | OK | EPA review, headache and breathlessness after several hours at 2 percent: https://19january2021snapshot.epa.gov/sites/static/files/2015-06/documents/co2appendixb.pdf ; rates: https://pmc.ncbi.nlm.nih.gov/articles/PMC5907511 (table not readable here) | Own estimate for 7.1 cubic metres: 18 L an hour alone = 2 percent in 8 h; about 70 L an hour for four = 2 h. An open shaft hatch would add time. |
| C13 | Alone | Breath moisture freezes the pipe shut | OK | Same effect in plumbing vents: https://nvlpubs.nist.gov/nistpubs/Legacy/BMS/nbsbuildingmaterialsstructures142.pdf , https://www.ag.ndsu.edu/news/newsreleases/2009/jan-15-2009/check-your-sewer-vents | |
| C14 | Night Forty-One | One foot every ten minutes | OK | Side openings flow at 37-50 percent of floor openings: https://agris.fao.org/search/en/records/65deafaa0f3e94b9e5d07a3d ; 8-inch tube about 4,590 bu/h: https://www.scribd.com/document/521013212/mechanicalgrainconveying | Needs about 1,515 bu/h. An 8-inch side gate gives very roughly 1,700-2,300 bu/h (own extrapolation). Gravity does the work, so opening the gate is enough. |
| C15 | Girl on the Wheat | Frozen lump blocks outlet, then collapses | OK | https://extension.psu.edu/hazards-of-flowing-grain ; https://www.ag.ndsu.edu/news/newsreleases/2020/feb-10-2020/difficult-harvest-creates-grain-storage-hazards | Loosening crusted or frozen grain is a documented cause of entrapment. |
| C16 | Four in a Room; Coldest Week | 900 sacks = 3 ft; 3,000 sacks = 10 ft | OK | Arithmetic | 303 sacks a foot: 2.97 ft and 9.9 ft. About 25 a day fits "forty on a good day". About 4,850 sacks spilled, so there is enough to recover. |
| C17 | Coldest Week | About 200 W through the walls | OK (own estimate) | Conductivity sources in C4 | Sides 1.7-2.0 W/K plus top, floor and shaft = about 3.0-3.5 W/K. At 67 C difference: 200-235 W. |
| C18 | Coldest Week | Fresh air costs about 150 W; total 350 W | OK (own estimate) | Physics | 4 L/s = about 320 W, half recovered = about 160 W. Air would be stuffy, about 0.5 percent CO2, close to the 5,000 ppm workday limit: https://www.cdc.gov/niosh/npg/npgd0103.html |
| C19 | Coldest Week | "Four people. About four hundred watts." | **FIX** | Adult about 100 W, child about 75 percent of a man: https://www.globalspec.com/reference/64921/203279/3-5-factors-for-load-components , https://www.engineeringtoolbox.com/metabolic-heat-persons-d_706.html | Nell is seven, so four hundred is too high. Now about 360 W. See "Heat" below. |
| C20 | Coldest Week | Alone, the room slowly freezes | OK (own estimate) | Physics | 100 W over 3-3.6 W/K holds only about 28-33 C above outside, far below freezing. |
| C21 | Coldest Week | 64, 58, 54, 51, 50; wheat holds warmth for weeks | OK (simplified) | Diffusivity: https://d.lib.msu.edu/etd/46810/FULL_TEXT/download | Shrinking drops are the right shape. Really there would be a slow tail for weeks (time constant about 50 days), which the script covers by waiting two months. |
| C22 | Premise | Year-long dark winter | OK (declared fiction) | https://www.usgs.gov/faqs/do-volcanoes-affect-weather | USGS: Tambora cooled the globe by as much as 3 C; other estimates are nearer 1 C. |

## Other points found

| # | Paragraph | Claim | Verdict | Source | Suggested wording / notes |
|---|-----------|-------|---------|--------|-------------------|
| X1 | Coldest Week | Day 163 is "the middle of June" | **FIX** | Arithmetic | The story opens in January and building takes six days, so day one is 7 January at the earliest and day 163 is 18 June or later. Now "it's June", true for any day one up to 19 January. |
| X2 | Burying a Room | Six days to build and move the wheat | OK (plausible) | Own estimate | About 10,100 bushels out and back; feasible with a powered farm auger. |
| X3 | Night Forty-One; Girl on the Wheat | An hour from twenty to fourteen feet; "more than an hour" | OK | Arithmetic | 6 ft = 60 min; 22 to 14 ft = 80 min. |
| X4 | Coldest Week | Patched burner used one hour a day | **FIX** | https://www.cdc.gov/nceh/pressroom/2006/cowarning.htm ; https://www.cpsc.gov/s3fs-public/5052.pdf | The script already shuts it off at once and keeps an alarm. Ventilation was missing, so "with the vent wide open" was added. Real advice: never run a damaged heater. |
| X5 | Burying a Room; Alone | Heater has only a fume pipe | **FIX** | Physics | A heater burning room air would use up a sealed room long before breathing did, and its flue would be a second opening. Now it has its own air pipe and fume pipe, so night 33 works. |
| X6 | Burying a Room; Day 365 | Two drums last a year | OK (own estimate) | Arithmetic | 110 gallons averages about 500 W all year. |
| X7 | Four in a Room | Nine days outside the gates at about minus forty to fifty, with a seven-year-old | **CHECK** | No source checked | Hard to believe without shelter. Option: "and waited nine days in a frozen bus outside its gates." |
| X8 | Four in a Room | Chest-high panels become adult bunks | **CHECK** | Geometry | A chest-high panel is about four and a half feet, short for Sam. Easy fix: "The panels that saved Nell, and some shelf boards, become two more bunks". |

## Rescue (C6)

- Correct in the script: flow stopped first, nobody pulls, boards spread the weight, hero is roped, panels form a wall, grain is scooped from inside, flame put out.
- One hour is plausible for this case. Eight one-foot panels enclose about 4.8 sq ft. Chest to knees on a small child is about 10 cu ft, or 465 lb. That is about 145 saucepans, two or three a minute.
- An adult buried in a real bin is a bigger job. No reliable average rescue time was found.
- Extension guidance says untrained people should not enter. The hero has no one to call, but viewers do. Suggested description line: "Never enter a grain bin to free someone. Shut off the equipment and call emergency services."

## Heat (C17-C21)

- Needed: about 350 W. Given off: about 360 W. It balances, but only just.
- Part of body heat leaves as moisture, so the usable heat is nearer 280-300 W. One hour of cooking a day adds roughly 60 W averaged out. Together they still land close to fifty degrees.
- The thermostat clue works. At sixty-four degrees inside and minus fifty outside, the room needs about 340 W, so with everyone home the heater has almost nothing to do.
