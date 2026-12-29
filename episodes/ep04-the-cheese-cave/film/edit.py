# The edit: where each shot starts (first words it is shown on), effects, labels. Times come from work/words.json.
import json,re,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
W=json.load(open('work/words.json'));TM=json.load(open('work/timing.json'));SEG={s['id']:s for s in TM['segments']};END=TM['total']+1.5
P=json.load(open('script.json'))['paragraphs'];n=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
def at(pid,phrase,end=False):
    a=[n(x[0]) for x in W[pid]];b=[n(x) for x in phrase.replace('-','- ').split()]
    for i in range(len(a)-len(b)+1):
        if a[i:i+len(b)]==b:return W[pid][i+len(b)-1][2] if end else W[pid][i][1]
    raise SystemExit(f'{pid}: "{phrase}" not found')
CUT={ # paragraph: first words of shot b, shot c
1:['When the sun','You take the elevator'],2:["And you're the only"],3:["It's lunchtime"],4:['The city offers'],5:['At parties'],6:['and load your truck'],7:['Then the doors open'],
8:['Everything beyond it'],9:['For forty years'],10:['Down here'],11:['You cut an inch'],12:['So one forty-pound'],13:["That's six tons"],14:['You could eat'],15:['You boil it'],
16:['The logbook entry','After that'],17:['You shut the steel'],18:['The candles need'],19:["But you've got twenty-five"],20:['and you can\'t smell'],21:['Each evening','A year of that'],22:["So by the time"],23:['So every morning'],
25:['You decide'],26:['Never sleep on','By the weekend'],27:['Candles burning'],28:['You start having'],29:['So you take'],30:['He was born'],31:['Colby sits','Some evenings'],32:['You decide it'],
34:['there\'s a hole'],35:["You're a grown adult"],36:['Colby would need'],37:['Anybody who walks'],38:["And there's one set"],39:['You lie awake','And then on'],40:["This isn't somebody"],41:['Candles burning'],
42:['somebody coughs'],43:['And then just for'],44:["There's no rock"],45:['And you think about'],46:['And you stand up'],47:['When you push'],48:['and press it',"It's the best"],49:['You take it as'],
50:['You lower a match'],51:['And the shaft is'],52:['The way out'],53:['You haul your'],54:['Then you spend'],55:['The dark is coming'],56:['Candles burning'],57:["And he isn't"],58:['The mortar has'],60:['The fresh air never'],
61:['So you pull'],62:['You wedge the door'],64:["So you don't run"],65:["Then there's a hollow",'You slide the candle'],66:['And a small boy'],67:['and you flap','And on the highest'],68:['Then you go in'],69:['And then he coughs'],70:['The woman wakes'],
71:['They came in'],72:['And Walt nods'],73:['Cold air comes'],74:['For forty-seven'],75:['We did she'],76:['It says dear','And then underneath'],77:['So they left','They took that'],78:['You could call'],80:['Walt comes'],81:['In the morning'],
82:['Tess stretches','By day two hundred'],83:['Two nights later'],84:['and Pip in charge',"When Walt's hands"],85:['Five people stand'],87:['So five of you'],88:['and it gives','And the light out'],90:['And you never once'],91:['People in the cave'],92:['a child laughs']}
REUSE={'p021c':'p018b','p027b':'p018a','p034b':'p002a','p090a':'p018b','p090b':'p074a','p092a':'p042a','p092b':'p043a',
 'p050a':'stair9','p055a':'stair5','p062b':'stair6','p083b':'stair7'}   # stairN = the ten-candle stairs with only N alight (film/stairs.py)
SHAKE='p017b p038b p051a p061a p067b p085a'.split();SNOWY='p003a p003b p004b p001b p006a p006b p071b p078a p080a p074b p017b'.split();AIR='p044a p044b p062a p067a p085a p085b p060b p024a p045a'.split()
SHOT=[]
for p in P:
    i=int(p['id'][1:]);v=p['visual'].split(' / ');c=CUT.get(i,[]);assert len(c)==len(v)-1,(i,len(v),c)
    for j in range(len(v)):
        k=p['id']+'abc'[j];t=SEG[p['id']]['start']-.12 if j==0 else at(p['id'],c[j-1])-.12;fx=['dust']
        if k in SHAKE:fx.append('shake')
        if k in SNOWY:fx=[f for f in fx if f!='dust']+['snow']
        if k in AIR:fx=[f for f in fx if f!='dust']+['air']
        SHOT.append([k,max(0,t),REUSE.get(k,k),fx])
ls=[b[1]-a[1] for a,b in zip(SHOT,SHOT[1:])]
Y,B_,WH,R=(255,194,26),(143,220,255),(255,255,255),(255,96,60);A,H='anton-latin-400-normal','patrick-hand-latin-400-normal'
def L(s,p,frm,to=None,x=960,y=150,size=110,col=Y,font=A,hold=2.2):
    pid=f'p{p:03d}';a=at(pid,frm);b=at(pid,to,True)+.5 if to else a+hold;return (s,x,y,size,col,a,b,font)
X=[L('1,000,000 LB OF CHEESE',1,'a million pounds','cheese in it'),L('2,000 YEARS OF FOOD',1,"There's enough","thousand years"),L('25,000 BLOCKS',2,'twenty-five thousand'),L('−1',2,'gone as neatly',"pulled tooth",y=300,size=190,col=R),
L('12:00 NOON',3,"It's lunchtime",hold=3.2),L('100 FT DOWN',5,'a hundred feet',x=430),L('36°F',9,'thirty-six degrees',hold=1.8,col=B_,size=150),L('60°F, FOREVER',9,'about sixty',hold=3,x=400),L('−30° OUTSIDE',10,'minus thirty',col=B_,hold=2),
L('1 BLOCK = 1 PERSON, 1 MONTH',12,'one forty-pound',"about a month"),L('300 BLOCKS. 6 TONS.',13,'It takes three','six tons'),L('“FINALLY.”',16,'Finally',hold=2,font=H,size=150),L('160 STEPS',17,'a hundred and sixty'),
L('CARBON DIOXIDE SINKS HERE',20,'the bad air',"in a bath",col=B_,y=130),L('10 CANDLES, 5 MINUTES',21,'you light all','blow them out'),L('A LATE WARNING',22,"It's a warning",'late one',col=R),L('−40°',24,'minus forty',col=B_,size=170,hold=1.8,x=330),
L('1. NEVER SLEEP ON THE FLOOR',26,'Never sleep','on the floor',y=130,size=84),L('2. NEVER SKIP THE SHAFT',26,'Never skip','the shaft',y=130,size=84),L('3. NEVER TRUST A HEADACHE',26,'Never trust','a headache',y=130,size=84),
L('DAY 13',27,'By day',hold=2),L('DAY 16',30,'On day',hold=2),L('COLBY',30,'You name him',hold=2.2),L('DAY 19',32,'On day',hold=2),L('DAY 22',33,'On day',hold=2),L('NIGHT 23',34,'on night',hold=2.4,col=B_),
L('900 MICE',36,'nine hundred',hold=2),L('NIGHT 30',38,'On night',hold=2.4,col=B_),L('NIGHT 38',39,'On night',hold=2.2,col=B_),L('4 PEOPLE',40,'There are four','of them',size=170,col=R),L('NIGHT 45',42,'On night',hold=2,col=B_),L('NIGHT 46',42,'on night forty-six',hold=2.2,col=B_),
L('DAY 47',47,'day forty-seven',hold=2),L('DAY 48',50,'Day forty-eight',hold=1.8),L('−50°',51,'minus fifty',col=B_,size=150,hold=1.6),L('10 MORE MINUTES',68,'ten more',hold=2),
L('“THAT’S BRIAN.”',69,"that's Brian",hold=2.4,font=H,size=150,x=560),L('47 DAYS',74,'For forty-seven',hold=3),
L('Dear upstairs,',76,'dear upstairs','for the air',x=960,y=230,size=74,col=(40,34,60),font=H),L('We have taken one cheese. Sorry.',76,'We have taken','for the air',y=335,size=70,col=(40,34,60),font=H),L('There are four of us.',76,'There are four','for the air',y=430,size=70,col=(40,34,60),font=H),
L('You keep the top open,',76,'You keep the top','for the air',y=525,size=70,col=(40,34,60),font=H),L("we'll keep the bottom.",76,"and we'll keep",'for the air',y=610,size=70,col=(40,34,60),font=H),L('Thank you for the air.',76,'Thank you','for the air',y=705,size=70,col=(40,34,60),font=H),
L('do you have any crackers?',76,'do you have','any crackers',y=180,size=110,font=H,col=WH),L('6 AM. EVERY DAY.',80,'at six every',hold=2.4),L('Dear downstairs. No crackers.',81,'Dear downstairs','No crackers',y=140,size=96,font=H,col=WH),L('Yes to everything else.',81,'Yes to everything','else',y=140,size=96,font=H,col=WH),
L('DAY 200',82,'day two hundred',hold=2),L('DAY 239',83,'on day two hundred',hold=2.4),L('6 FT OF ICE',83,'six feet',col=B_,hold=2),L('DAY 245',85,'on day two hundred',hold=2.2),L('DAY 365',87,'Day three',hold=2.8,size=170),
L('PEOPLE IN THE CAVE: 5',91,'People in the cave','five',font=H,size=120),L('+ COLBY',91,'And Colby',hold=2.8,font=H,size=140,y=260,x=520),L('WOULD YOU HAVE BUILT THE WALL?',92,'Would you have','in the comments',y=880,size=120)]
PAPER=(at('p076','dear upstairs')-.35,at('p076','for the air',True)+.55)
LOG=[]                                                    # logbook card: candles / days, shown while George reads the numbers
for p in P:
    t=p['text'].replace('-',' ');m=re.search(r'Candles burning, (\w+)\. Days to go, (.+?)\.',t)
    if m:
        U=dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(),range(20)));U.update(dict(zip('twenty thirty forty fifty sixty'.split(),range(20,70,10))))
        q=0
        for w in m[2].split():
            if w=='hundred':q*=100
            elif w!='and':q+=U[w]
        a=at(p['id'],'Candles burning');LOG.append((U[m[1]],q,a,at(p['id'],'Days to go'),SEG[p['id']]['end']-.1 if p['pause_after']>1 else at(p['id'],'Days to go')+4.5))
CH=[(c['title'],c['start']) for c in TM['chapters']]
X=[x for x in X if x[0]!='DAY 365']                        # that chapter's title already says it
X=[x[:2]+(290,)+x[3:] if x[2]<250 and any(x[5]<c+3.1 and x[6]>c for _,c in CH[1:]) else x for x in X]   # below the chapter title, not on it
if __name__=='__main__':
    print(len(SHOT),'shots; longest',sorted(((round(d,1),s[0]) for d,s in zip(ls,SHOT)),reverse=True)[:14],'shortest',sorted((round(d,1),s[0]) for d,s in zip(ls,SHOT))[:8]);print(LOG);print(CH)
