STYLE="Polished 2D cartoon illustration for an animated survival story, thick clean black ink outlines, richly detailed hand-painted background, dramatic cinematic lighting, soft shading, warm orange lamplight against cold dark blue darkness, high detail, widescreen. No text, no letters, no watermark. "
HERO="the hero: a simple cartoon stick-figure man with a large perfectly round plain white head, two small solid black oval eyes, thin black eyebrows, small simple mouth, no nose, no ears, no hair, very thin black line arms and legs, round white mitten hands, wearing a bright orange knitted beanie with a white pom-pom and a dark teal winter parka with a cream fur collar"
ROOM="a tiny cozy square steel bunker room with riveted metal walls, a narrow bunk with a red blanket and pillow, wooden shelves full of food jars and cans, a small glowing iron heater with a black stove pipe, a hanging warm lamp, a metal ladder on the right wall, a tin bucket"
SHOTS={
"t_room":f"Cutaway cross-section view of {ROOM}, completely buried inside a huge mass of golden wheat grains that fills the frame on both sides and above. Inside the room sits {HERO}, on the bunk holding a steaming bowl with a small smile.",
"t_out":f"Wide shot, a snowy empty prairie at noon under a black volcanic ash sky with a thin burning orange line on the horizon. On the right a huge old round concrete grain silo, icicles, snow on the roof. An old orange pickup truck with headlights on. In front stands {HERO}, looking up at the sky, breath fogging, worried.",
"t_close":f"Close-up at night inside a dark steel room, {HERO}, pressing one mitten hand flat against a riveted steel wall, wide frightened eyes, mouth open, lit from below by dim orange heater glow.",
"t_chute":f"Night, snowstorm, at the base of a huge concrete grain silo a rusty metal chute is open and golden wheat pours out into a large glowing pile on the snow. Three ragged cartoon stick-figure survivors with round white heads, thin black limbs, wearing hooded patched coats in purple, brown and dark red, fill sacks beside a wooden sled, lit by one warm lantern.",
}
# ---- the sample film, shot by shot (id = scene + letter) ----
SURV="three ragged cartoon stick-figure survivors with round plain white heads, small black oval eyes, very thin black limbs and white mittens, one tall in a purple hooded coat, one in a brown hooded coat, one small child in a dark red hooded coat"
SILO="one huge tall old round concrete grain silo with rust streaks, icicles and a snowy domed roof"
SHOTS.update({
"s1a":"Wide aerial view at dusk under a black volcanic ash sky with a burning orange horizon, a long traffic jam of cars with glowing red tail lights on a snowy highway driving toward a distant dark city skyline with a few lit windows.",
"s1b":"Wide shot, one single old orange pickup truck with bright headlights driving alone on an empty snowy road, away from the viewer toward "+SILO+" standing alone on the horizon, black ash sky, thin orange glow, falling ash.",
"s1c":f"Low angle view, {HERO}, climbing a rusty ladder up the side of {SILO}, carrying a big backpack, black ash sky above.",
"s2a":SHOTS["t_out"],
"s2b":"An enormous volcano erupting at night, glowing lava rivers, a gigantic towering ash plume with lightning spreading across the whole sky, tiny village lights below.",
"s2c":f"Medium shot, {HERO}, shivering and hugging himself in heavy snowfall, frost on his beanie, breath fogging, frozen thermometer on the wall beside him, dark sky behind although it is midday.",
"s3a":f"Tall cutaway cross-section of {SILO}: the concrete shell is cut open to show it filled with golden wheat, and at the very bottom {ROOM} glowing warm orange, very small, buried in the wheat. A narrow shaft with a ladder goes from the small room up to the roof. Dark blue night and snow outside.",
"s3b":f"{HERO}, inside a grain silo wearing a head torch, bolting together riveted steel wall panels of a small square room, tools on the ground, surrounded by towering slopes of golden wheat.",
"s3c":"Extreme macro close-up of golden wheat grains packed together, small dark pockets of air between the grains, warm rim light, shallow depth of field.",
"s4a":f"Looking up from inside {ROOM}: two metal pipes and a ladder rise through the ceiling into a dark narrow steel shaft, frost at the top, tiny circle of blue light far above.",
"s4b":f"{HERO}, sitting on a bunk in a cozy steel bunker room, giving an embarrassed sideways look at an ordinary tin bucket with a wooden lid standing in the corner behind a small curtain.",
"s5a":SHOTS["t_room"],
"s5b":f"Close-up of {HERO}, holding out both white mittens cupped full of glowing golden wheat grains, thoughtful worried face, warm lamp light, golden wheat behind a small window.",
"s6":"Close-up from above of an open worn paper notebook with blank cream pages lying on a wooden table, a pencil held by a round white cartoon mitten hand, warm lamp light, a steaming tin mug beside it.",
"s7a":f"{HERO}, climbing a ladder inside a narrow dark round steel shaft completely covered in thick white frost and ice crystals, cold blue light, scraping ice from an air pipe.",
"s7b":f"{HERO}, sitting on the floor of a cozy steel bunker room cross-legged facing a small glowing iron heater, smiling and chatting to the heater as if it were a friend, two mugs of tea on the floor.",
"s7c":f"{HERO}, slumped and bored on the floor of a steel bunker room, flat unimpressed face, staring at a small glowing iron heater, wall behind covered in many small scratched tally marks.",
"s8a":f"Night, very dark steel bunker room, {HERO}, asleep in a narrow bunk under a red blanket, eyes closed, faint orange heater glow.",
"s8b":f"Very dark steel bunker room at night, {HERO}, suddenly sitting upright in the bunk clutching a red blanket, huge wide frightened eyes looking at the wall, dim orange heater glow.",
"s9a":SHOTS["t_close"],
"s9b":"Cross-section close-up: a riveted steel wall in the middle with a dark orange-lit room on the right, and on the left a fast avalanche of golden wheat grains sliding downward, motion streaks, dust.",
"s10a":SHOTS["t_chute"],
"s10b":f"Close-up in a snowstorm at night, {SURV}, desperately pulling with all their strength on a big rusty lever of a jammed metal chute, golden wheat blasting out of the chute around them, panicked faces, lantern light.",
"s11a":f"Dramatic close-up of {HERO}, shouting upward with a wide open mouth, both mittens cupped around his mouth, fiery red and orange light.",
"s11b":f"Dramatic close-up of {HERO}, pressing both white mittens over his mouth to stay silent, wide scared eyes, cold deep blue light, golden wheat grains falling around him.",
"s12a":f"Tall cutaway cross-section of {SILO} at night in a snowstorm: the shell is cut open, it is only half full of golden wheat with a deep funnel-shaped hole sinking on one side, a tiny glowing orange room buried at the bottom, wheat pouring out of a chute at the base into a big pile beside tiny people with a lantern.",
"s12b":f"Dramatic front close-up portrait of {HERO}, looking straight at the viewer, frightened, half the face lit orange and half in blue shadow, dark background with falling golden wheat.",
})
FILM=[k for k in SHOTS if k.startswith('s')]
