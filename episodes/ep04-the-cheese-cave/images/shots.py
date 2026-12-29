STYLE="Polished 2D cartoon illustration for an animated survival story, thick clean black ink outlines, richly detailed hand-painted background, dramatic cinematic lighting, soft shading, rich colours, high detail, widescreen. No text, no letters, no watermark. "
B="with a large perfectly round plain white head, two small solid black oval eyes, thin expressive black eyebrows, simple black line mouth, no nose, no ears, very thin black line arms and legs, round white mitten hands"
HERO=f"a simple cartoon stick-figure man {B}, no hair, wearing a bright orange knitted beanie with a white pom-pom and a dark teal winter parka with a cream fur collar"
WALT=f"an old cartoon stick-figure grandfather {B}, a big bushy white moustache, a brown flat cap and a mustard yellow winter coat"
ADA=f"a cartoon stick-figure woman {B}, dark brown hair tied in a bun, and a moss green winter coat"
TESS=f"a cartoon stick-figure teenage girl {B}, a long black ponytail, and a pale sky blue winter coat"
PIP=f"a small cartoon stick-figure six year old boy {B}, messy brown hair, and a bright red wool coat"
COLBY="a tiny cute grey mouse with one folded ear, a white belly and a thin orange wool scarf"
# The painter draws Swiss-cheese holes whenever it reads "cheese" (even "no holes"), so prompts never say it.
BLOCK="big smooth solid rectangular golden-orange blocks like giant bars of butter"
HOUSE="a cosy little house built like brickwork from "+BLOCK+", glowing warm from the lamp inside, standing in a huge dark blue-black limestone cave with thick rock pillars"
STAIRS="a staircase of ten big steps built from "+BLOCK+" rising to the rock ceiling, one lit white candle standing on every step"
SHOTS={
"cast_family":f"Four characters standing side by side facing the viewer in a dark limestone cave, warm lamp light, full body. From left to right: {WALT}; {ADA}; {TESS}; {PIP}.",
"cast_walt":f"Medium shot, {WALT}, grumpy but kind, holding a worn ice axe, in a dark limestone tunnel, warm lamp light.",
"cast_ada":f"Medium shot, {ADA}, tired serious face, a wrapped blanket on her shoulders, in a warm lamplit cave room with smooth golden-orange block walls.",
"cast_tess":f"Medium shot, {TESS}, playing a homemade string instrument made from a wooden crate, smooth golden-orange block wall behind, warm lamp light.",
"cast_pip":f"Medium shot, {PIP}, laughing, with {COLBY} standing on his mitten, warm lamp light, dark cave behind.",
"cast_colby":f"Close-up of {COLBY}, sitting on an upturned tin cup on a wooden crate table beside a warm hand-crank lamp, smooth golden-orange block wall behind.",
"cast_hero":f"Medium shot, {HERO}, holding a hand-crank lamp, with {COLBY} sitting on his shoulder, tall stacks of smooth rectangular golden-orange blocks like giant bars of butter behind, dark blue cave.",
"cast_house":f"Wide shot, {HOUSE}. {HERO} stands proudly in the doorway.",
"cast_stairs":f"Wide shot in a dark low stone cave, {STAIRS}. {HERO} stands beside it counting the flames with one mitten raised.",
"cast_hole":f"A tall wall of stacked smooth rectangular golden-orange blocks like giant bars of butter, laid like brickwork, with exactly one block missing, leaving one perfectly square black hole at knee height, cold blue light. {HERO} seen from behind holds up a small warm lamp toward it.",
}
# ---- the film: every Visual line of the script, split at " / "; id = paragraph + letter ----
import json,os,re
WHO=[('hero',r'\bhero\b','The hero is '+HERO),('Walt',r'\bWalt\b','Walt is '+WALT),('Ada',r'\bAda\b','Ada is '+ADA),('Tess',r'\bTess\b','Tess is '+TESS),('Pip',r'\bPip\b','Pip is '+PIP),('Colby',r'\bColby\b','Colby is '+COLBY)]
WHAT=[(r'block staircase|staircase of ten|candle stairs','The staircase is '+STAIRS.replace(', one lit white candle standing on every step',', with white candles standing on the steps')),
(r'(block|little|small|glowing) house|block room','The house is a small cosy room with straight walls built like brickwork from '+BLOCK),
(r'\bblocks?\b|golden (wall|stack|bar)|\bstacks?\b','All the blocks are smooth solid plain rectangular golden-orange bars like giant bars of butter, stacked neatly like bricks'),
(r'\bcave|chamber|aisle|stack|staircase|house|tunnel','The place is an old underground limestone mine with a flat low rock ceiling and thick square rock pillars, dark blue shadow'),
(r'logbook|note\b','The pages show only faint pencil scribbles, no readable words'),
(r'iron stair|shaft|grille','The shaft is a tall narrow square shaft cut in limestone with a rusty zigzag iron staircase')]
FIX={      # id -> replacement description, for shots the model misreads
"p001a":"Side view cross-section cut through the ground: on top a thin strip of dark snowy field under a night sky, below it thick solid blue-black rock filling most of the picture, and deep inside the rock one small rectangular room glowing warm amber, its walls built of golden blocks, seen from the side like a doll's house",
"p038a":"Straight-on view of a tall wall of neatly laid golden blocks filling the whole picture like brickwork. In the middle of the wall, two blocks are missing next to each other, leaving two deep square pitch-black openings like two small dark windows. Smooth white dust on the floor, cold blue light",
"p059a":"Extreme close-up of one slim white candle standing upright in the middle, its long flame blown strongly sideways to the right, almost flat, by a draught. On the left a smooth golden-orange wall with one thin jagged black crack. Dark blue background",
"p066a":"Lamplight falling into a small rock hollow with rough wooden bunk beds. Four people lie fast asleep with closed eyes drawn as short curved lines: Tess lying on the top bunk, Ada lying on the middle bunk, Walt lying on the bottom bunk, and Pip lying curled up on his side on the floor on a blanket",
"p074a":"Side view cross-section of one very long empty sloping tunnel cut through solid dark blue rock, from the top right corner down to the bottom left corner. A tiny man in a teal coat with an ice axe stands at the top end, a tiny old man in a mustard yellow coat with an ice axe stands at the bottom end, and a soft glowing ribbon of warm air flows between them",
"p083a":"Inside a rough empty rock tunnel that ends in a massive flat wall of solid blue ice from floor to ceiling, with one tiny round hole glowing white in the middle of it. Five small people in teal, mustard yellow, moss green, pale blue and red coats stand with their backs to us, staring at the ice",
"p089a":"Bright pale golden daytime scene, the first sunny day after a long winter. Five people stand side by side on an endless snowy field, smiling with faces lifted to a pale round sun in a hazy pale yellow sky, long soft shadows, a small concrete hut behind them. First on the left the hero, clean face. Second Walt. Third Ada. Fourth Tess. Fifth and smallest Pip",
}
CLEAN=[(r'cheese (house|room|staircase|stairs|steps|wall)',r'block \1'),(r'golden cheese blocks?','golden blocks'),(r'cheese blocks?','golden block'),(r'cheese stacks?','stack of golden blocks'),(r'stacks of golden cheese','stacks of golden'),(r'cheese headboard','golden block headboard'),(r'melted cheese','melted golden butter-like paste'),(r'small cubes of cheese','small golden cubes'),(r'\bthe cheese\b','the golden blocks'),(r'stacked cheese','stacked golden blocks'),(r'cheese','golden block')]
MOOD=[('terrified, eyes wide, eyebrows high, mouth open',r'frighten|panick|terrif|horrif|trembl|eyes huge|eyes going wide|desperate|listening'),
('worried, slanted eyebrows, mouth turned down',r'worried|nervous|confused|puzzled|serious|grim|staring|begging'),('angry, eyebrows pointing down',r'furious|glaring|suspicious|accusing'),
('ashamed and sad, eyebrows slanting up in the middle',r'ashamed|guilty|sad|confess|falling|hunched|drain|tears'),('happy, big open smile',r'cheer|smil|laugh|clapping|proud|beaming|charmed|hugging|satisfied|dancing|relie')]
def build():
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../script.json')
    for p in json.load(open(d))['paragraphs']:
        for i,v in enumerate(p['visual'].split(' / ')):
            k=p['id']+'abc'[i]
            if '(reuse)' in v:continue
            v=FIX.get(k,v)
            for a,b in CLEAN:v=re.sub(a,b,v)
            t=re.sub(r"(?<!the )(?<!The )\bhero\b",'the hero',v);t=t[0].upper()+t[1:]
            extra=[x for n,r,x in WHO if re.search(r,v)]+[x for r,x in WHAT if re.search(r,v)]
            m=next((' The faces are very expressive: '+a+'.' for a,r in MOOD if re.search(r,v) and re.search('hero|Walt|Ada|Tess|Pip|face',v)),'')
            SHOTS[k]=t+'.'+m+' '+''.join(x+'. ' for x in extra)
build()
from retakes import NEW
SHOTS.update(NEW)
