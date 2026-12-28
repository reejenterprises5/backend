STYLE="Polished 2D cartoon illustration for an animated survival story, thick clean black ink outlines, richly detailed hand-painted background, dramatic cinematic lighting, soft shading, warm orange lamplight against cold dark blue darkness, high detail, widescreen. No text, no letters, no watermark. "
B="with a large perfectly round plain white head, two small solid black oval eyes, small simple mouth, no nose, no ears, very thin black line arms and legs, round white mitten hands"
HERO=f"a simple cartoon stick-figure man {B}, no hair, wearing a bright orange knitted beanie with a white pom-pom and a dark teal winter parka with a cream fur collar"
WALT=f"an old cartoon stick-figure grandfather {B}, a big bushy white moustache, a brown flat cap and a mustard yellow winter coat"
ADA=f"a cartoon stick-figure woman {B}, dark brown hair tied in a bun, and a moss green winter coat"
TESS=f"a cartoon stick-figure teenage girl {B}, a long black ponytail, and a pale sky blue winter coat"
PIP=f"a small cartoon stick-figure six year old boy {B}, messy brown hair, and a bright red wool coat"
COLBY="a tiny cute grey mouse with one folded ear, a white belly and a thin orange wool scarf"
HOUSE="a cosy little house built like brickwork from big rectangular golden-orange cheddar cheese blocks, glowing warm from the lamp inside, standing in a huge dark blue-black limestone cave with thick rock pillars"
STAIRS="a staircase of ten big steps built from rectangular golden-orange cheddar cheese blocks rising to the rock ceiling, one lit white candle standing on every step"
SHOTS={
"cast_family":f"Four characters standing side by side facing the viewer in a dark limestone cave, warm lamp light, full body. From left to right: {WALT}; {ADA}; {TESS}; {PIP}.",
"cast_walt":f"Medium shot, {WALT}, grumpy but kind, holding a worn ice axe, in a dark limestone tunnel, warm lamp light.",
"cast_ada":f"Medium shot, {ADA}, tired serious face, a wrapped blanket on her shoulders, in a warm lamplit cave room with golden cheese block walls.",
"cast_tess":f"Medium shot, {TESS}, playing a homemade string instrument made from a wooden crate, golden cheese block wall behind, warm lamp light.",
"cast_pip":f"Medium shot, {PIP}, laughing, with {COLBY} standing on his mitten, warm lamp light, dark cave behind.",
"cast_colby":f"Close-up of {COLBY}, sitting on an upturned tin cup on a wooden crate table beside a warm hand-crank lamp, golden cheese block wall behind.",
"cast_hero":f"Medium shot, {HERO}, holding a hand-crank lamp, with {COLBY} sitting on his shoulder, tall stacks of rectangular golden-orange cheddar blocks behind, dark blue cave.",
"cast_house":f"Wide shot, {HOUSE}. {HERO} stands proudly in the doorway.",
"cast_stairs":f"Wide shot in a dark low stone cave, {STAIRS}. {HERO} stands beside it counting the flames with one mitten raised.",
"cast_hole":f"A tall wall of stacked rectangular golden-orange cheddar cheese blocks like brickwork, with exactly one block missing, leaving one perfectly square black hole at knee height, cold blue light. {HERO} seen from behind holds up a small warm lamp toward it.",
}
# ---- the film: every Visual line of the script, split at " / "; id = paragraph + letter ----
import json,os,re
WHO=[('hero',r'\bhero\b','The hero is '+HERO),('Walt',r'\bWalt\b','Walt is '+WALT),('Ada',r'\bAda\b','Ada is '+ADA),('Tess',r'\bTess\b','Tess is '+TESS),('Pip',r'\bPip\b','Pip is '+PIP),('Colby',r'\bColby\b','Colby is '+COLBY)]
WHAT=[(r'cheese staircase|staircase of ten|candle stairs','The cheese staircase is '+STAIRS.replace(', one lit white candle standing on every step',', with white candles standing on the steps')),
(r'(cheese|little|small|glowing) house|cheese room','The house is a small cosy room built like brickwork from big rectangular golden-orange cheddar cheese blocks'),
(r'cheese|golden|stack','All cheese is plain rectangular golden-orange cheddar blocks stacked like bricks, never wedges, no holes in the cheese'),
(r'logbook|note\b','The pages show only faint pencil scribbles, no readable words'),
(r'iron stair|shaft|grille','The shaft is a tall narrow square shaft cut in limestone with a rusty zigzag iron staircase')]
FIX={}      # id -> replacement description, for shots the model misreads
def build():
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../script.json')
    for p in json.load(open(d))['paragraphs']:
        for i,v in enumerate(p['visual'].split(' / ')):
            k=p['id']+'abc'[i]
            if '(reuse)' in v:continue
            v=FIX.get(k,v);t=re.sub(r"(?<!the )(?<!The )\bhero\b",'the hero',v);t=t[0].upper()+t[1:]
            extra=[x for n,r,x in WHO if re.search(r,v)]+[x for r,x in WHAT if re.search(r,v)]
            SHOTS[k]=t+'. '+''.join(x+'. ' for x in extra)
build()
