# Outline: The sun goes out and you survive one year beside a hot spring (18 min)

Target: 18:00, about 2,700 words at 150 wpm. One second-person story with the
days counting up. Each survival problem is solved with real science, and each
solution causes the next problem.

**Owner decisions in this outline**
1. **Look (a change from our usual style):** dark, full-colour scenes instead of
   black ink on off-white. Orange #FF7A1A is reserved for heat. Needs your OK,
   plus some renderer work (see "Renderer limits").
2. **Format:** a survival story, not our usual explainer.

**The fictional rule (said once, early):** the sun goes dark but its mass stays.
Gravity is unchanged, so Earth keeps its orbit. The real sun can't do this.

**The setup:** you are the winter caretaker of a small, closed bathhouse in a
remote valley. It has a hot spring (65 °C, about one litre a second), a workshop,
and a pantry stocked for the season. No secret bunker, no billionaire gear.

**The other character:** Noor, alone at a weather station 12 km away. You know
her only as a voice on the radio, reading out the temperature every evening.

## Title options
1. **1 Year in a Hot Spring Shelter After the Sun Goes Out** (53 chars).
   Recommended. The shelter comes first, the time span is clear, and the missing
   sun is the stakes.
2. **This Hot Spring Is Your Only Heat. The Sun Is Gone.** (51 chars). More
   dramatic and personal, but doesn't promise a full year.
3. **Could a Hot Spring Keep You Alive Without the Sun?** (50 chars). Closest to
   our question style, but sounds less like a story.

(Unscored: vidIQ is out of credits.)

## Hook (first 10 s)
"You've seen the sun your whole life, but have you ever wondered if you'd survive
without it? Most people think everything would freeze instantly, but the reality
is completely different."

(30 words, about 12 s, the limit in our hook rule. The myth is disproved in
chapter 2; the payoff answers the question.) Then straight into Day Zero.

## The one thing we follow
**The heat in the spring water** (always orange, and the only orange on screen).
- **Arrives:** old rain, warmed by deep rock, rises into your bathhouse.
- **Works:** it warms the floor, makes clean water, and runs a few lights.
- **Threatens:** the same water brings gas and can scald you.
- **Is shared:** it keeps Noor alive too.
- **Backs up:** its way out freezes, and it starts to flood your home.
- **Leaves:** you learn to let it go, and that is what saves you.

## Twist
(Starts at about 11:30, 64% in.)

**The heat isn't running out. It's trapped.** The flow at the outside drain
shrinks to a trickle, and you think the Earth itself is dying. Then hot water
rises through the floor. The spring never weakened. You took so much heat from
the water, for extra pipes, the mushroom room and Noor's bunk, that it reached
the drain too cool and froze there. Behind the ice, the spring keeps pushing.

The reframe: you spent months trying to keep heat in. Survival depends on keeping
it **moving**. The air worked the same way in chapter 4.

## Payoff
"So could you survive without the sun? For a year, beside the right spring, maybe.
Not by holding on to the heat, but by letting it flow through."

## Chapters
| # | Chapter | Covers | Min |
|---|---------|--------|-----|
| 1 | Day 0: The light goes out | Hook. The sun has already gone dark, but its last light takes about 8 min 20 s to arrive. The rule: dark sun, same gravity. The moon vanishes too, because it only reflected sunlight; the stars stay. Noor's first radio call. | 1.25 |
| 2 | Days 1-10: The slow freeze | **Myth broken:** nothing freezes instantly. Air, ground and above all oceans hold stored heat. Noor's readings fall day by day. Frost, then heavy snow. Your firewood won't last, but the spring still steams. | 2.00 |
| 3 | Days 11-30: A house built around heat | Why the spring is hot: heat left from Earth's formation plus radioactive decay, not sunlight. You shrink your home to one insulated room and run spring water under the floor. A splash shows that 65 °C water burns in seconds. Don't drink it: you condense its steam on a cold plate instead. | 2.25 |
| 4 | Days 31-60: The air that nearly kills you | You seal every crack. You wake with a headache, and the rotten-egg smell has *gone*, which is the bad sign: hydrogen sulfide can numb your nose. Carbon dioxide is building up too. The world has plenty of oxygen; your room has bad air. You cap the pool, pipe its gas outside, and let warm air out on purpose. First hint of the twist. | 2.00 |
| 5 | Days 61-100: Light and food | Hot water on one side, bitter cold on the other: thermoelectric plates give a trickle of power for a fan, radio and LEDs. Honest food maths: LEDs can't grow your full diet, and mushrooms are mostly water. The stored rice and beans keep you alive; greens and mushrooms help morale. | 2.25 |
| 6 | Days 101-170: Noor's walk | Noor's fuel turns to wax in the cold and her heater dies. Your food was counted for one. You tell her to come. She walks 12 km in total darkness, the radio cuts out, and you keep one lamp in the window. She makes it. You add pipes to warm a second bunk. | 1.75 |
| 7 | Days 171-215: The spring is dying | **Twist.** The drain slows to a trickle. You both think the Earth's heat is failing. Noor, who has logged numbers all year, sees that the pool is *rising*. The drain has frozen, and hot water and gas are coming up through the floor. | 2.25 |
| 8 | Days 216-300: Let it go | You go out to break the ice while Noor watches the pool. The fix hurts: remove the extra pipes, live colder, and send hotter water down a short, covered drain. The level drops. You now share one room, less heat and half rations. | 2.00 |
| 9 | Days 301-365: One year of night | What has and hasn't happened: the sea has an ice lid with liquid water below, and the air is still air. Why the spring still runs: its water may have fallen as rain thousands of years ago. Earth's inner heat lasts billions of years; your pantry doesn't. | 1.50 |
| 10 | Payoff | Day 365. Noor reads out the temperature, now from across the table. You open the drain hatch and watch the steam rise past the stars. Payoff line. | 0.75 |
| | **Total** | | **18.00** |

## Visual ideas
1. **The cutaway (signature shot):** a small lit room under deep snow, dark blue
   outside. An orange line of water enters from below, loops under the floor and
   leaves by the drain. It changes with every chapter and carries the day counter.
2. **The falling thermometer:** Noor's readings drawn as a line that slopes down
   rather than dropping off a cliff. This is the myth-breaker.
3. **The walk:** a tiny Noor on a huge dark snowfield under stars, with one
   orange window far away.
4. **The frozen drain:** the cutaway again, with the orange line blocked by pale
   blue ice and the level climbing towards two stickmen on the bunks.
5. **The long trip of the rain:** a drop falls long ago, sinks for kilometres,
   turns orange beside hot rock, and rises to your floor.

### Renderer limits (checked in `pipeline/stickman.py`)
Doable now: stickmen, outlines, lines, arrows, text and labels, with custom
colours per element. Not possible now:
- **Dark background:** the colour is one global setting, with no per-scene option.
  Default ink #222222 would be nearly invisible, so scenes need light ink.
- **Filled shapes:** boxes and circles are outlines only. Snow, rock, water and
  lit rooms need a new filled-polygon element. This is essential.
- **Glow, gradients, see-through steam:** no support. Flat bands of colour can
  stand in.
- **Movement:** elements draw in but can't travel. Walking swings the legs on the
  spot. Flowing water, rising water, snowfall and Noor's walk need a simple
  move/flow feature, or step-by-step redraws.
- **Camera zoom, scene fades, clothing, and shivering or lying poses:** none.
- **Layout checker:** ignores paths and images, so check busy cutaways by eye.

Smallest useful upgrade: per-scene background, filled polygon, and moving
elements. Fallback: the same story in our usual off-white style.

## Risks / facts to verify
Most sources below were read as search summaries, not full pages (two direct page
fetches were blocked). The fact-checker should open the originals.
"Our estimate" means our own rough calculation, with no published source.

1. **Cooling curve (highest risk).** We found no climate model of a fully dark sun.
   - [Caltech](https://experts.caltech.edu/news/caltech-question-month-if-sun-ceased-exist-right-now-how-long-would-mankind-survive-would):
     surface below seawater's freezing point in days to a week; about 200 K
     (-73 °C) after a year or so.
   - [Popular Science](https://www.popsci.com/science/article/2013-07/if-sun-went-out-how-long-could-life-earth-survive/):
     global average below 0 °F (-18 °C) within a week.
   - [Live Science](https://www.livescience.com/planet-earth/what-would-happen-to-earth-if-the-sun-suddenly-vanished):
     about 20 °C a day at first. This looks too fast as a global average: our
     estimate for the whole air column is about 2 °C a day, though land surfaces
     can cool faster.
   - Real comparison: Vostok, Antarctica, averages about -68 °C in August
     ([Turner et al. 2009](https://core.ac.uk/download/382257.pdf)).
   - Script: present Noor's numbers as one inland valley's readings, reaching
     "around minus seventy" by day 365, and say that estimates vary.
2. **Air freezing.** Nitrogen and oxygen would not condense in year one. Our
   estimate is that they need about -195 °C or colder at their normal share of
   the air. Popular articles say CO2 snows out at -78 °C, but that is for *pure*
   CO2; at its tiny share of our air we estimate about -140 °C.
   [Background](https://arxiv.org/abs/1412.5859). Script: no dry-ice snow.
3. **The twist.**
   - *Rejected version:* the spring runs dry because rain stops. Not defensible
     in one year for a deep spring. Bath's water is estimated at 1,000 to 12,000
     years old ([GOV.UK](https://www.gov.uk/government/publications/geochemical-techniques-to-define-deep-thermal-spring-protection-zones/geochemical-techniques-to-define-deep-thermal-spring-protection-zones-summary)).
     Shallow springs could weaken, so ours must be described as deep-fed.
   - *Support for steady flow:* Axel Heiberg springs in the Arctic flow all year
     through 400-600 m of permafrost, in winters below -50 °C
     ([Andersen thesis](https://escholarship.mcgill.ca/downloads/ng451j031)).
     They are cold, salty springs, so this is an analogy, not proof.
   - *Support for the frozen outlet:* spring water freezing at the surface builds
     thick ice called aufeis
     ([USGS](https://www.usgs.gov/mission-areas/water-resources/science/what-does-groundwater-have-do-ice-alaska)),
     and pressurised groundwater can cause local flooding
     ([Alaska DGGS](https://dggs.alaska.gov/hsg/alaska-hydrology.html)).
   - *Gap:* we found no documented case of hot spring water backing up into a
     building this way. It is a reasoned scenario; ask an expert if possible.
4. **Gas.** Hydrogen sulfide is heavier than air, collects in confined spaces and
   dulls smell; above 700 ppm it can kill in a breath or two
   ([OSHA](https://www.osha.gov/SLTC/hydrogensulfide/hazards/)). Three workers died
   near a hot spring source in Japan in 2015
   ([Japan Times](https://japantimes.co.jp/news/2015/03/19/national/three-die-in-japan-hot-spring-gas-poisoning)).
   CO2 is immediately dangerous at 40,000 ppm
   ([NIOSH](https://www.cdc.gov/niosh/idlh/124389.html)). Your survival in
   chapter 4 is luck, and the script should say so.
5. **Oxygen.** One estimate is about 2 million years to lose it all without
   photosynthesis ([Astrobiology Primer](https://arxiv.org/pdf/astro-ph/0610926)).
   Script: "far longer than your lifetime."
6. **Earth's heat.** About 47 TW, roughly half from radioactive decay
   ([overview](https://en.wikipedia.org/wiki/Earth%27s_internal_heat_budget),
   [Berkeley Lab](https://newscenter.lbl.gov/2011/07/17/kamland-geoneutrinos/)).
   Averaged over the globe it is about 0.09 W per square metre, over 2,000 times
   weaker than absorbed sunlight (our estimate). It can't warm the surface; it only helps where
   water concentrates it. "Billions of years" needs a direct source, and any
   single spring may not last that long.
7. **Scalding and water.** Water at 60 °C burns in about 6 seconds
   ([CPSC](https://www.cpsc.gov/s3fs-public/5098-Tap-Water-Scalds.pdf)); ours is
   hotter. Geothermal water can carry high arsenic
   ([WHO/UNICEF](https://www.unicef.org/media/91296/file/UNICEF-WHO-Arsenic-Primer.pdf)).
   Check that condensing steam is safe when the spring also releases gas. Mineral
   scale and corrosion in pipes still need a source.
8. **Power.** Thermoelectric plates convert about 3% at a 100 °C difference
   ([Ferrotec](https://thermal.ferrotec.com/technology/thermoelectric-reference-guide/thermalref13/)),
   and less at ours. Script: "a hundred watts or so," from dozens of plates. How
   a bathhouse has them needs a line of setup. Larger plants do run on 74 °C water
   at Chena, Alaska ([NREL](https://nrel.gov/docs/fy17osti/67403.pdf)), but
   that is industrial equipment.
9. **Food.** One person needs about 230 kg of dry rice and beans a year (our
   estimate). Growing a full diet under LEDs would take roughly 5-10 kW per person
   nonstop (our estimate; no direct source). Oyster mushrooms have about 33 kcal
   per 100 g ([USDA data](https://www.nutritionvalue.org/Mushrooms%2C_raw%2C_oyster_nutritional_value.html)).
   The pantry must plausibly stretch to two people.
10. **Noor's walk.** Ordinary diesel starts to wax near -10 °C, winter grades lower
    ([overview](https://en.wikipedia.org/wiki/Winter_diesel_fuel)). Check that her
    station's fuel would fail at the temperature we give, and that 12 km on foot is
    survivable then. If not, move the walk earlier.
11. **Sea ice.** Caltech says the deepest water takes about 1,000 years to freeze;
    Popular Science says hundreds of thousands. Script: "still liquid below."
12. **Light delay.** About 8 min 20 s is an average. With the mass still there,
    gravity never changes, so don't say Earth flies off.
13. **Safety.** Add a short on-screen note: never seal a room over a hot spring.
14. **Originality.** We know the owner's three reference videos only by title,
    thumbnail and view count. No headlamp hero, no "secret bunker" title.
