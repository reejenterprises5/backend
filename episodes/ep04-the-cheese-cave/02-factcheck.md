# Fact-check: ep04 The Cheese Cave

**38 claims: 27 OK, 7 fixed in the script (eight paragraphs changed), 4 for the owner (C14, C23, X1, X2).**

How this was checked:
- Direct page access was blocked (hal.inrae.fr and 19january2021snapshot.epa.gov both failed to resolve). Sources were read only as **search-result summaries and excerpts**, not as full pages.
- "Own estimate" means a hand calculation, not a published figure. Airflow estimates could easily be out by a factor of two.
- `prep_script.py` was **not run** (no shell in this session).

## Claims listed in the script

| # | Paragraph | Claim | Verdict | Source | Change / notes |
|---|-----------|-------|---------|--------|----------------|
| C1 | Hook | Cheese stored in old Missouri limestone mines | OK | https://clui.org/projects/hollowed-earth/underground-storage-and-business-parks-former-limestone-mines/springfield | This cave is invented. |
| C2 | Hook; Food That Breathes | 25,000 blocks | OK | Arithmetic | 1,000,000 / 40. |
| C3 | House Made of Cheese | 1,800 kcal a pound; one block, one month | OK | 403 kcal/100 g: https://tools.myfooddata.com/nutrition-facts/173414/100g | 1,828 kcal/lb. 40 lb = about 73,000 kcal = 30 days at 2,400. |
| C4 | Hook; One Block Missing | 2,000 years; 400 years for five | OK (simplified) | Arithmetic | About 2,050 and 410. Ignores spoilage and trimming. |
| C5 | All logbook lines | Days to go = 365 minus day | OK | Arithmetic | 364, 352, 343, 324, 318, 316, 316, 120, 0 all correct. |
| C6 | House Made of Cheese | Rock "about sixty" | OK | 62 F: https://clui.org/projects/hollowed-earth/underground-storage-and-business-parks-former-limestone-mines/springfield ; 52-60 F: https://mdc.mo.gov/magazines/conservationist/2000-03/milestones-missouris-hidden-hollows ; 58 F: https://www.nps.gov/ozar/learn/education/visiting.htm | Sits between the mine figure and the cave figures. |
| C7 | House Made of Cheese; Food That Breathes | A degree a day, 52 F by day 13 | OK (own estimate) | No published warm-up rate found | Needs 16 F in 13-20 days. Chilled rock alone gives only about 0.4-0.6 F a day. Draught pre-warmed by half a mile of tunnel, plus heat from the cheese, can bring it to about 1. |
| C8 | House Made of Cheese | Cut away an inch, the rest is fine | **FIX** | https://www.fsis.usda.gov/es/node/3303 ; https://www.mayoclinic.org/healthy-lifestyle/nutrition-and-healthy-eating/expert-answers/food-and-nutrition/faq-20058492 | Advice is an inch around and below the mould spot, not off the whole block (that would waste half of it). Now "wherever it's furry" and "usually fine". One expert says a mostly covered block should be thrown out; he has plenty to choose from. Cheddar-type cheese is aged at up to 60 F: https://cdn.shopify.com/s/files/1/0150/0232/files/storage_temperatures_necessary_to_maintain_cheese_safety.pdf |
| C9 | House Made of Cheese | 300 blocks, six tons | OK | Block 14 x 11 x 7 in: https://regulations.justia.com/states/wisconsin/atcp/atcp-55-89/chapter-atcp-81/subchapter-iii/section-atcp-81-30 | 306 blocks for 208 sq ft; 12,000 lb = 6 US tons. |
| C10 | Day one | 160 steps | OK | Arithmetic | 7.5 inches a step. |
| C11 | Food That Breathes | About fifty candles a year | OK (own estimate) | Arithmetic | 304 candle-hours at about 6 hours each. |
| C12 | Food That Breathes | Candle dies at about 15 percent oxygen; says nothing reliable about CO2 | OK | Smith: https://helictite.caves.org.au/pdf1/34.2.Smith.pdf ; https://wasg.org.au/specialties/environmental-hazards/foul-air | Smith's advice is also to leave when a flame will not burn. |
| C13 | Food That Breathes | Cheese and mould use oxygen, give off CO2 | OK (simplified) | https://hal.inrae.fr/hal-02745956 | Oxygen use is mostly the surface mould. Bacteria deep in cheddar have almost no oxygen. |
| C14 | The Candles | One candle out on day 48, five by day 49 | **CHECK** | No cheddar rate found. Upper proxy, 10-15 mmol CO2/kg/day in semi-hard cheese at 25 C (secondary page): https://atamad.com/language/en/swiss-cheeses-and-the-formation-of-eyes/ | See "Air" below. |
| C15 | Food That Breathes | Bad air collects low and still | OK (simplified) | Ek and Gewelt: https://orbi.uliege.be/bitstream/2268/20707/1/C_Ek&M_Gewelt.pdf ; Badino: https://legacy.caves.org/pub/journal/PDF/v71/cave-71-01-100.pdf | Layering shows only in very still air; stillness matters more than weight. "In here" keeps the claim local, and the headache near the ceiling shows that high is not safe. |
| C16 | Other End; Four Plus One | Cold air in at the low gate, warm air out of the high shaft | OK | https://stacks.cdc.gov/view/cdc/222183/cdc_222183_DS1.pdf ; https://en.wikipedia.org/wiki/Ice_cave | Correct for winter. |
| C17 | Food That Breathes; Four Plus One | Ice at both ends | OK (simplified) | Physics | Strong warm flow would keep part of the grille clear, so a full freeze-over is generous. |
| C18 | The Candles | Nothing rushes past; the flame leans away from the crack | **FIX** (two) | Single high opening in winter: https://en.wikipedia.org/wiki/Ice_cave | A wide open shaft would let heavy cold air fall in and refresh the room. Added a grille "no bigger than a dinner plate". Lean direction is right. "No wider than a coin" is now "no thicker", because a wide crack would blow the candle out and let in too much air. |
| C19 | Alone | Gums bleed after a few months without vitamin C | OK | https://www.msdmanuals.com/professional/nutritional-disorders/vitamin-deficiency-dependency-and-toxicity/vitamin-c-deficiency | Pills cover it. |
| C20 | One Block Missing | About 900 mice | OK | Arithmetic | 907 at 20 g each. |
| C21 | One Block Missing | One a week means four people | OK | Arithmetic | Gaps of 7, 8 and 7 days = 4.1 a month. |
| C22 | The Other End | Family unresponsive after two days, recover in fresh air | **FIX** | EPA effects table: https://19january2021snapshot.epa.gov/sites/static/files/2015-06/documents/co2appendixb.pdf ; breathing rates: https://www.engineeringtoolbox.com/co2-persons-d_691.html | "Small garage" added. See "Family" below. |
| C23 | The Other End | Rescue method | OK on facts, **CHECK** on two details | Rescuers about 60 percent of deaths: https://www.cdc.gov/niosh/docs/86-110 | See "Rescue" below. |
| C24 | The Other End | Room clears after the wall opens | OK (own estimate) | Physics | With the small grille, nearer an hour than 20 minutes. The script gives no time. |
| C25 | Four Plus One | Fist-sized hole, seven candles the same night, six days | **FIX** | Own estimate | A fist-sized hole passes roughly 3,000 cubic m a day, too much to put any candle out. Seven on the first night was also faster than the full blockage on day 48. Now "walnut" and "two nights later". |
| C26 | Four Plus One; Day 365 | 47 days; 49 nights | OK | Arithmetic | Days 1-47 until the wall; days 1-49 inclusive. |
| C27 | Four Plus One | Walt worked there sixty years ago | OK | Arithmetic | Late seventies or older. |
| C28 | Premise | A year of darkness | OK (declared fiction) | None needed | |

## Other points found

| # | Paragraph | Claim | Verdict | Source | Change / notes |
|---|-----------|-------|---------|--------|----------------|
| X1 | Food That Breathes | Bare blocks grow mould and breathe | **CHECK** | https://www.sealedair.com/products/food-packaging/non-shrink-bags/cheese-pouch ; packaging stops respiration: https://www.researchgate.net/publication/251623993_Impact_of_packaging_on_the_quality_of_Saint-Nectaire_cheese | Real 40-lb blocks are usually vacuum-sealed in plastic. Cheese viewers will know this. Suggested: "But you've got twenty-five thousand of them, aged bare, with no plastic, and they're warming up." |
| X2 | Alone | A year on mostly cheese | **CHECK** (optional) | Sodium 653 mg/100 g: https://tools.myfooddata.com/nutrition-facts/173414/100g | About 1.3 lb a day = 3.9 g of sodium, well above the usual 2.3 g limit (limit from general knowledge). Not impossible. Optional joke: "and enough salt to worry a doctor". |
| X3 | Wrong Direction | One crate of gas for a year | **FIX** | Roughly 16 L boiled per 230 g can: https://www.rei.com/learn/expert-advice/how-much-stove-fuel-should-i-take-on-my-backpacking-trip.html | 2.5 L a day = about 900 L = about 60 cans, before cooking beans. Now "six crates". The picture note already shows crates. |
| X4 | The Wall; The Candles | Stove used as the draught stops | **FIX** | https://cpsc.gov/safety-education/safety-guides/carbon-monoxide/carbon-monoxide-fact-sheet | Cheese is now warmed "under the shaft", and day 48 has "a cold dinner", so no stove runs in still air and the headache is not carbon monoxide. |
| X5 | The Other End | Roped, and two hundred steps down | **FIX** | Arithmetic | That needs about 500 ft of rope, and is far for a cough to carry. Now "twenty steps, forty" (about 100 ft). |
| X6 | House Made of Cheese | Water from a limestone drip, boiled | OK | General knowledge | Hard water, but usable. |
| X7 | House Made of Cheese | Volcano, a week of moving, power fails "that week" | OK | Continuity | The elevator still works on the last trip and is dead by day one. |
| X8 | The Wall | "Saying hello to a mouse for a month" | OK | Arithmetic | Day 16 to night 46 = 30 days. |
| X9 | House Made of Cheese | Room size and "packed" | OK | Arithmetic | Two courts x 11 ft = about 1,750 cubic m; cheese fills about 440. See "Air". |
| X10 | Four Plus One | Six feet of ice overnight | OK (story stretch) | Physics | Very fast, but running water in deep cold does build ice in layers. |

## Air (C14, C18, C25)

**With the draught running, the air is fine.** A dinner-plate grille, about 40 m of height and a roughly 50 C temperature gap give around 0.3-0.4 cubic m a second, or about 30,000 cubic m a day. Even at the breathing rate the story needs, oxygen drops only about 0.1 percent.

**With it blocked, two days is possible but unproven.**
- Needed: about 75 cubic m of oxygen in 48 hours = about 0.11 g per kg per day (3.5 mmol).
- That is about a quarter to a third of the CO2 rate quoted for semi-hard cheese at 25 C. That figure is a generous comparison: warmer than here, and that cheese has gas-making bacteria that cheddar lacks.
- Bare, furry blocks might reach it. Plastic-wrapped cheddar would not.

**Suggested tweak:** "as big as two tennis courts" -> "as big as a tennis court".
- Free air falls from about 1,300 to 430 cubic m, so the cheese needs only about a third of the rate (0.04 g per kg per day).
- It also makes "packed" true. The house and candle stairs still fit.
- Best used together with the "aged bare" line in X1.

## Family (C22)

- Small garage, about 50 cubic m. Four resting people give off 13-20 L of CO2 an hour each. After 48 hours that is about 5-7.5 percent CO2, with oxygen down to roughly 13-16 percent, if nothing leaks. Blankets do leak, so this is the high end.
- Effects: headache and dizziness at 4-5 percent; unconscious or nearly so at 7-10 percent within minutes. "Not moving" fits only the top of the range.
- A flame shrinking to a bead at the blanket's edge fits.
- **Not verified:** that people recover this quickly. No case report of a fast, full recovery was found. Low oxygen can cause lasting harm. Optional line: "Their heads ache for a week."

## Rescue (C23)

Correct in the script: airflow restored first, nobody rushes in, blankets removed, he stays out until the air has moved.

Two details for the owner:
1. "The flame stands up straight. Then you go in" treats the candle as an all-clear, although the script says it cannot measure CO2. Suggested: "It takes ten minutes for the flame to stand up straight. You make yourself wait ten more. Then you go in."
2. "You sit him up": an unconscious person who is breathing should be laid on their side (standard first aid; no page checked here). Suggested: "You lay him on his side, with the cold on his face." The picture note would need the same change.

Suggested description line: "A candle is not a gas detector. Never enter bad air to rescue someone. Call emergency services. Never use a camping stove in an enclosed space."
