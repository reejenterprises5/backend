#!/usr/bin/env python3
"""Builds flow-prompts.md (daily batches) and shotlist.md (timeline) from one list.
Edit descriptions here once, rerun, and every prompt changes together."""
import re, pathlib
H = pathlib.Path(__file__).parent
F = "an adult male southern cassowary (glossy black shaggy feathers, bright blue neck, two long red wattles, tall brown casque on its head, thick grey legs, no visible wings)"
FW = F[:-1] + ", dripping wet)"
CH = "(fluffy, long cream and dark brown stripes along the body, plain brown head, no casque, thin legs)"
C3 = f"three tiny cassowary chicks {CH}, one of them clearly smaller than the other two"
C2 = f"two tiny cassowary chicks {CH}"
C1 = f"one tiny cassowary chick {CH}"
S = "one single very small cassowary chick (tiny, fluffy, long cream and dark brown stripes along the body, plain brown head, no casque, thin legs)"
D3 = "three lean short-haired wild dogs (one tan, one black, one white, no collars)"
T, B, W = (f"one lean short-haired {c} wild dog (no collar)" for c in ("tan", "black", "white"))
J = "a half-grown young cassowary (plain dull brown shaggy feathers, no stripes, no bright colours, very small casque)"
STYLE = "Photorealistic wildlife documentary, tropical rainforest in Queensland, Australia, {light}, realistic animal movement and anatomy, 16:9. No people, no text, no captions, no blood, no injury, no music."
DAY = "overcast natural light"
# key: (title, priority day-order handled below, camera+action, light)
C = {
'reveal': ("Father steps out", f"{F} steps out of dense ferns onto a muddy forest trail and lifts its head, alert. Low angle, slow tilt up from the feet to the head.", DAY),
'family': ("Family on the trail", f"{F} walks slowly along a muddy rainforest trail towards the camera, followed in a line by {C3}. The smallest chick is last. Wide shot, camera at chick height, still.", DAY),
'small_alone': ("Smallest chick alone", f"{S} stands alone in the middle of a wide muddy rainforest trail and looks around. No other animals. Low camera at chick height, slow push-in, shallow depth of field.", DAY),
'dogs': ("The three dogs", f"{D3} stand side by side, half hidden in dense green ferns, staring forward, ears up, completely still. Slow push-in at dog eye level, shallow depth of field.", DAY),
'chase': ("The chase", f"{F} sprints along a muddy rainforest trail, {D3} chasing a few metres behind, mud flying. Fast side tracking shot, telephoto lens.", DAY),
'hidden': ("The hidden chick (key shot)", f"A patch of brown fallen leaves and small ferns in broken sunlight on the rainforest floor. {S[0].upper()+S[1:]} lies flat and completely still among the leaves, almost invisible. For the first four seconds nothing moves. Then the chick lifts its head, stands up and steps forward. Locked-off static camera, no camera movement, medium shot.", "dappled broken sunlight"),
'front': ("Smallest walks in front (last shot)", f"{S[0].upper()+S[1:]} walks proudly in front along a muddy rainforest trail towards the camera. Behind it, out of focus, walk {C2} and {F}. Low camera at chick height moving slowly backwards.", "warm golden evening light"),
'turn': ("He turns around", f"{FW} stands on a muddy river bank with its back to the camera, then slowly turns around to face the camera, standing tall. Medium shot, slow push-in, tense.", DAY),
'standoff': ("The stand-off", f"{FW} stands tall on a muddy river bank in the foreground, facing {D3} who spread out in front of it, heads low. Nobody attacks. Wide shot from behind the bird, camera almost still.", DAY),
'kick': ("The kick", f"{FW} leaps straight up and kicks both feet forward into the empty air, landing in a big splash of mud. A tan wild dog several metres away jumps back. They do not touch. Side view, slight slow motion.", DAY),
'small_last': ("Smallest falls behind", f"{S[0].upper()+S[1:]} hurries alone along a muddy trail, trying to catch up, stops for a moment, then runs again. Low side tracking shot at chick height.", DAY),
'eyes': ("Shapes behind the ferns", "Dark shapes of dogs move slowly behind a wall of dense green ferns, almost fully hidden, only an ear and one eye visible for a moment. Slow push-in, mysterious.", DAY),
'nest_sit': ("Father sits down on the nest", f"{F} carefully lowers itself onto a shallow nest of dry leaves holding four large olive-green eggs on the rainforest floor, and settles. Medium shot, camera still.", "soft morning light"),
'egg_move': ("An egg moves", "Four large olive-green eggs in a shallow nest of dry leaves on the forest floor. One egg rocks gently and a small crack appears in its shell. Macro close-up, camera still.", "soft warm light"),
'small_hatch': ("The smallest hatches", f"{S[0].upper()+S[1:]}, damp and newly hatched, pushes out of a broken olive-green egg shell in a nest of dry leaves, lifts its head and opens its beak to call. Close-up, camera still.", "soft warm light"),
'whistle': ("The whistle", f"Close-up of {S}. It stretches its neck up, opens its beak and calls, then listens. Eye-level, blurred green forest behind.", DAY),
'find_small': ("Father finds the smallest", f"{F} steps out from misty trees, walks up to {S} and gently lowers its head beside it. Medium wide shot, camera still.", "soft misty light"),
'stop': ("The father stops", f"{F} walks along a trail, suddenly stops, lifts its head high and stands completely still, listening. Medium shot, camera still.", DAY),
'tan_run': ("The tan dog runs", f"{T[0].upper()+T[1:]} bursts out of the ferns and sprints along a muddy trail towards the camera. Low telephoto shot, slight slow motion.", DAY),
'charge': ("Father charges in", f"{F} crashes at full speed through ferns onto a muddy trail, leaves and mud flying, and stops hard in the middle of the trail. Low angle, camera still.", DAY),
'run_away': ("He runs", f"{F} turns and runs away from the camera down a long muddy rainforest trail, fast. Wide shot, camera still at ground level.", DAY),
'leap': ("The jump", f"{F} runs up to a huge fallen mossy tree trunk, leaps over it and lands running. Low camera beside the trunk, slight slow motion.", DAY),
'plunge': ("Into the river", f"{F} runs off a muddy bank straight into a wide calm dark green river with a big splash and starts swimming. Side view, wide shot.", DAY),
'swim': ("Father swims", f"{F} swims steadily across a calm dark green river, body low in the water, neck and head up. Camera at water level, tracking alongside.", DAY),
'climb_out': ("Climbs out", f"{FW} climbs out of a dark green river onto a muddy bank, shakes water from its feathers and walks forward. Medium wide shot, low camera.", DAY),
'retreat': ("The dogs back away", f"{D3}, wet, hesitate on a muddy river bank, lower their heads, step backwards and turn away. Medium wide shot at dog eye level.", DAY),
'claw': ("The claw", "Extreme close-up of a cassowary's thick grey scaly foot with three toes on wet mud. The inner toe has one long straight dagger-shaped claw. The foot lifts slightly and presses down into the mud. Macro lens, camera still.", DAY),
'root_find': ("Chick one, under the root", f"{FW} lowers its head beside a large tree root and {C1} comes out from under the root and stands beside its leg. Medium close shot, camera still.", DAY),
'fern_find': ("Chick two, in the ferns", f"{C1[0].upper()+C1[1:]} pushes out of thick green ferns and runs to the legs of {FW}. Low camera at chick height.", DAY),
'reunion': ("Three chicks", f"{F} stands still on a forest trail with {C3} gathered around its feet. It slowly lowers its head to them. Medium wide shot, slow push-in.", "soft warm light"),
'chase_off': ("He chases them away", f"{F} runs a few steps at {J}, which runs away into the forest. They do not touch. Wide shot, camera still.", DAY),
'evening': ("Evening trail", f"{F} and {C3} walk together along a wide rainforest trail, seen from behind, going away into the mist. Wide static shot.", "warm golden evening light"),
'swallow': ("Swallowing fruit", f"Close-up of {F} picking up a round bright blue fruit from fallen leaves, tossing its head back and swallowing the fruit whole.", DAY),
'forage': ("Looking for fruit", f"{F} pushes leaves aside with its beak on the forest floor while {C3} stand close and watch. Medium shot at chick height.", DAY),
'close_legs': ("Two chicks at his legs", f"{C2[0].upper()+C2[1:]} walk close beside the thick grey scaly legs of an adult cassowary with black shaggy feathers. Low tracking shot at chick height, only the legs of the adult visible.", DAY),
'scatter': ("The chicks scatter", f"{C2[0].upper()+C2[1:]} run quickly in two different directions off a muddy trail into the green undergrowth. Low camera at chick height, camera still.", DAY),
'root': ("Under the root", f"{C1[0].upper()+C1[1:]} runs under a large twisted tree root, crouches in the shadow and stays completely still. Close-up, camera still.", DAY),
'fern': ("Into the ferns", f"{C1[0].upper()+C1[1:]} squeezes into thick green ferns until only a little of its stripes can be seen, then keeps still. Close-up, camera still.", DAY),
'dogs_front': ("Dogs running", f"{D3} run fast along a muddy rainforest trail towards the camera, side by side. Low telephoto shot, slight slow motion.", DAY),
'dogs_swim': ("Dogs in the river", f"{D3} swim across a calm dark green river, only their heads above the water. Camera at water level.", DAY),
'call': ("Father calls", f"{F} stands on a forest trail, tucks its head down, puffs out its neck and makes a deep call, then lifts its head and listens. Medium shot, camera still.", "soft misty light"),
'search': ("Walking up and down", f"{F} walks up an empty misty trail, stops, looks into the bushes, turns and walks back. No other animals. Wide static shot.", "soft misty light"),
'dog_track': ("Following the scent", f"{D3} walk in a line along a muddy trail with their noses close to the ground. Side tracking shot.", "cool early morning light"),
'black': ("Black dog moves left", f"{B[0].upper()+B[1:]} creeps silently to the left through dense green undergrowth, body low. Side tracking shot, telephoto, leaves in the foreground.", DAY),
'white': ("White dog moves right", f"{W[0].upper()+W[1:]} creeps silently to the right through dense green undergrowth, body low. Side tracking shot, telephoto, leaves in the foreground.", DAY),
'tan': ("Tan dog waits", f"{T[0].upper()+T[1:]} crouches low behind ferns and stares forward without moving. Close-up on the face, slow push-in.", DAY),
'press': ("Two chicks press close", f"{C2[0].upper()+C2[1:]} press themselves against the thick grey scaly legs of an adult cassowary with black shaggy feathers and look out. Close-up at chick height, camera still.", DAY),
'log_dogs': ("Dogs over the tree", f"{D3} scramble over a huge fallen mossy tree trunk and keep running. Low camera beside the trunk.", DAY),
'bank': ("The river", f"A wide calm dark green river cuts through dense rainforest. {F[0].upper()+F[1:]} runs out of the trees to the edge of the bank. High wide shot.", DAY),
'nest_eggs': ("The nest", "Four large olive-green eggs in a shallow nest of dry leaves on the rainforest floor, ferns all around. Slow push-in, low camera. No animals.", "soft morning light"),
'mother': ("The mother leaves", "An adult female southern cassowary (glossy black shaggy feathers, bright blue neck, two long red wattles, tall brown casque, larger body) walks away from the camera through tall ferns and disappears into the forest. Wide static shot.", "soft morning light"),
'rain': ("Sitting in the rain", f"{F} sits low on a nest of leaves on the forest floor in heavy tropical rain, water running off its feathers, not moving. Medium shot, camera still.", "dark rainy light"),
'heat': ("Sitting in the heat", f"{F} sits low on a nest of leaves on the forest floor, beak slightly open, sunbeams and drifting insects around it. Medium shot, slow push-in.", "hot bright sunbeams"),
'two_nest': ("Two chicks and one egg", f"{C2[0].upper()+C2[1:]} sit in a nest of dry leaves beside one unhatched olive-green egg. Close-up, camera still.", "soft warm light"),
'fruit_fall': ("Fruit falls", "Ripe bright blue and red round fruits drop from above onto brown leaves on the rainforest floor and roll to a stop. Close-up at ground level, slight slow motion. No animals.", DAY),
'beetle': ("Chick and beetle", f"{S[0].upper()+S[1:]} tilts its head and watches a shiny green beetle walking across a fallen leaf. Macro shot at chick height.", DAY),
'aerial': ("Rainforest from above", "Slow aerial flight over an endless green rainforest canopy with low mist between the hills. No animals.", "soft early light"),
'seedling': ("A new plant", "A small bright green seedling stands among brown fallen leaves on the rainforest floor, a drop of water falls on it. Macro close-up, slow push-in. No animals.", "soft dappled light"),
'mist': ("Empty misty forest", "Misty rainforest trees and tall ferns, completely still, only thin mist moving. No animals. Static wide shot.", "soft misty light"),
'far_view': ("What the dogs see", f"{S[0].upper()+S[1:]} walks alone on a trail far away, seen through a gap in dark ferns in the foreground. Long telephoto lens, very shallow focus, camera slightly moving.", DAY),
'feet': ("Feet in the mud", "Close-up of a cassowary's thick grey scaly legs and three-toed feet running fast through wet mud, splashes flying. Low tracking shot, only the legs visible.", DAY),
'above': ("Chase from above", f"High aerial view straight down through gaps in the rainforest: {F} runs along a narrow trail with {D3} running behind. Camera follows from above.", DAY),
'dogs_out': ("Dogs leave the water", f"{D3} climb out of a dark green river onto a muddy bank, wet, and shake off water. Medium wide shot at dog eye level.", DAY),
'tan_step': ("Tan dog steps closer", f"{T[0].upper()+T[1:]}, wet, takes slow careful steps forward over a muddy river bank, head low. Front view, telephoto, slight slow motion.", DAY),
'vanish': ("The forest takes them", f"{D3} walk away from the camera one after another into dark green ferns and disappear. Wide static shot.", DAY),
'two_look': ("Two chicks, one missing", f"{F} stands on a trail with {C2} at its feet and looks from side to side, searching. Medium wide shot, camera still.", "soft misty light"),
'stripes': ("Stripes close up", f"Macro close-up slowly moving along the cream and dark brown striped back of {S}, among leaves in broken sunlight.", "dappled broken sunlight"),
'young': ("Growing up", f"Three half-grown young cassowaries (plain dull brown shaggy feathers, no stripes, no bright colours, very small casques) walk together through ferns. Medium wide tracking shot.", DAY),
'young_alone': ("On its own", f"{J[0].upper()+J[1:]} stands alone at the edge of the forest, looks back once, then walks forward. Medium wide shot, camera still.", "soft morning light"),
'father_alone': ("Father watches", f"{F} stands alone on an empty forest trail, looking into the distance, not moving. Wide shot, slow pull-back.", "soft evening light"),
'portrait': ("Father portrait", f"Close-up of the head of {F}. It turns its head slowly and looks at the camera with an orange-brown eye.", DAY),
'leave_nest': ("Leaving the nest", f"{F} stands up from a nest of leaves and walks away slowly, {C3} stumbling after it. Medium wide shot at chick height.", "soft morning light"),
'road': ("Forest road", "An empty wet road through dense rainforest at dawn, mist over the asphalt, a single pair of blurred car headlights far away. Static wide shot. No animals, no signs.", "cool early morning light"),
'young_fruit': ("Finding its own fruit", f"{J[0].upper()+J[1:]} picks up a small red fruit from the forest floor and swallows it. Medium shot, camera still.", DAY),
}
ORDER = list(C)                       # order made: first = most important
MUST = ORDER[:ORDER.index('nest_eggs')]
NICE = {  # if days run short: skip, and use this instead
'nest_eggs':'egg_move','mother':'nest_sit','rain':'nest_sit','heat':'nest_sit','two_nest':'egg_move','fruit_fall':'swallow','beetle':'small_alone',
'aerial':'mist','seedling':'forage','mist':'search','far_view':'small_alone','feet':'chase','above':'dogs_front','dogs_out':'dogs_swim','tan_step':'tan',
'vanish':'retreat','two_look':'search','stripes':'hidden','young':'chase_off','young_alone':'chase_off','father_alone':'evening','portrait':'reveal',
'leave_nest':'family','road':'dog_track','young_fruit':'swallow'}
PARTS = [("1 Something is watching",[("1","family"),("2-3","close_legs"),("4","small_last"),("5-6","eyes"),("7-8","dogs"),("9","tan"),("10","far_view"),("11-12","reveal")]),
("2 The father",[("13","portrait"),("14","reunion"),("15-16","nest_eggs"),("17-18","mother"),("19","nest_sit"),("20","heat"),("21","rain"),("22","nest_sit"),("23","heat"),("24","egg_move"),("25-26","two_nest"),("27-28","egg_move"),("29-30","small_hatch")]),
("3 Learning the forest",[("31-32","leave_nest"),("33","forage"),("34","fruit_fall"),("35","forage"),("36","swallow"),("37","search"),("38","seedling"),("39","aerial"),("40-41","close_legs"),("42","beetle"),("43","small_alone"),("44","whistle"),("45","mist"),("46-48","find_small")]),
("4 The pack",[("49","family"),("50","dog_track"),("51","road"),("52","small_last"),("53","dog_track"),("54","black"),("55","white"),("56","tan"),("57-59","stop"),("60-61","press"),("62","small_alone"),("63","tan_run")]),
("5 The chase",[("64","charge"),("65","scatter"),("66a","root"),("66b","fern"),("67","hidden"),("68","stop"),("69","run_away"),("70","chase"),("71","feet"),("72","dogs_front"),("73","above"),("74-75","leap"),("76","log_dogs"),("77-78","bank"),("79","plunge"),("80","swim"),("81","dogs_swim")]),
("6 The twist",[("82","climb_out"),("83","turn"),("84","dogs_swim"),("85","root"),("86","fern"),("87","run_away"),("88","chase"),("89","above"),("90","turn"),("91","claw"),("92","dogs_out"),("93","standoff"),("94","tan_step"),("95","kick"),("96-97","retreat"),("98","vanish")]),
("7 Counting chicks",[("99","swim"),("100","root_find"),("101","fern_find"),("102","two_look"),("103a","call"),("103b","search"),("104","call"),("105","mist"),("106-107","hidden"),("108","hidden"),("109","stripes"),("110","dogs_front"),("111","reunion")]),
("8 The last lesson",[("112-113","young"),("114","father_alone"),("115","chase_off"),("116","young_alone"),("117","aerial"),("118","young_fruit"),("119","seedling"),("120-121","evening"),("122","close_legs"),("123","evening"),("124","front")])]
num = {k:i+1 for i,k in enumerate(ORDER)}
slots = [(p,l,k) for p,ss in PARTS for l,k in ss]
use = {k:[i+1 for i,s in enumerate(slots) if s[2]==k] for k in ORDER}
# checks
assert all(use.values()), [k for k in ORDER if not use[k]]
assert set(NICE)==set(ORDER)-set(MUST) and set(NICE.values())<=set(ORDER)
script = (H/'script.md').read_text(); lines = dict((int(a),b) for a,b in re.findall(r'^(\d+)\. (.*)',script,re.M))
cov=[]
for _,l,_ in slots:
    a,*b=re.sub('[ab]','',l).split('-'); cov+=range(int(a),int(b[0] if b else a)+1)
assert sorted(set(cov))==sorted(lines), set(lines)^set(cov)
def prompt(k):
    t,a,li=C[k]; return a[0].upper()+a[1:]+" "+STYLE.format(light=li)
n=len(ORDER); days=-(-n//5); must_days=-(-len(MUST)//5)
o=[f"""# Google Flow prompts - {n} clips in {days} daily batches

Settings every time: Veo 3.1 Lite, landscape 16:9, 8 seconds, 1 output (check that it says 10 credits before you press generate).
File names: `clip01.mp4`, `clip02.mp4` and so on. Made in order: the most important clips come first.

- **Day 1 is a test.** Send me those 5 clips before you make more. If something looks wrong, I change it once and all prompts update.
- **To keep the animals looking the same:** pause a good clip, take a screenshot, and add it in Flow as an "Ingredient" for the next clips. Best pictures: father from clip 01, smallest chick from clip 03, dogs from clip 04.
- **Make a clip again** if it has too many legs, wings on the father, a wrong number of chicks or dogs, or any text.
- Days 1-{must_days} are must-have. Later clips are nice to have, and each one names a clip we can use instead.
"""]
for d in range(days):
    ks=ORDER[d*5:d*5+5]; o.append(f"\n## Day {d+1}" + (" - quality test" if d==0 else "") + ("" if any(k in MUST for k in ks) else " (nice to have)"))
    for k in ks:
        r=f" Used {len(use[k])} times." if len(use[k])>1 else ""
        s=f" If skipped, use clip {num[NICE[k]]:02d}." if k in NICE else ""
        o.append(f"\n### Clip {num[k]:02d} - {C[k][0]}\nShots {', '.join(map(str,use[k]))}.{r}{s}\n\n```\n{prompt(k)}\n```")
(H/'flow-prompts.md').write_text('\n'.join(o)+'\n')
s=[f"""# Shot list - {len(slots)} shots from {n} clips

Average shot: about {600/len(slots):.0f} seconds. Exact cuts are made to the final voice.
"Reused" means a different part of the same 8-second clip, or the same moment shown again.
Minimum version: the {len(MUST)} must-have clips ({must_days} days), with the replacements named in `flow-prompts.md`. It would repeat shots more often.
Prompts are in `flow-prompts.md`. Both files are made by `build_shots.py`: edit that, not these.
"""]
seen={};i=0
for p,ss in PARTS:
    s.append(f"\n## Part {p}\n| Shot | Script line | Clip | What we see | |\n|---|---|---|---|---|")
    for l,k in ss:
        i+=1; seen[k]=seen.get(k,0)+1
        s.append(f"| {i} | {l} | {num[k]:02d} | {C[k][0]} | {'reused' if seen[k]>1 else ('must' if k in MUST else 'nice')} |")
s.append("\n**Key shot:** clip 06. The first half (nothing seems to be there) plays during the chase at line 67. It plays again at line 106, and this time the chick stands up. Worth several tries.")
(H/'shotlist.md').write_text('\n'.join(s)+'\n')
print(len(slots),'shots',n,'clips',len(MUST),'must',must_days,days,'max prompt',max(len(prompt(k)) for k in C), 'max use',max(map(len,use.values())))
