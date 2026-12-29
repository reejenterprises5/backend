# word times for every line -> work/words.json {id:[[word,start,end]...]} in FILM seconds, one entry per script word
import json,re,difflib,sys
from faster_whisper import WhisperModel
sys.path.insert(0,'../../pipeline')
from check_voice import load_16k
S=json.load(open('script.json'))['paragraphs'];T={s['id']:s for s in json.load(open('work/timing.json'))['segments']}
n=lambda w:re.sub(r'[^a-z0-9]','',w.lower());M=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4);O={}
for p in S:
    a=p['text'].replace('-','- ').split();r,_=M.transcribe(load_16k(f"work/voice/{p['id']}.wav"),word_timestamps=True,language='en')
    h=[(n(w.word),w.start,w.end) for s in r for w in s.words];t0=T[p['id']]['speech_start'];L=T[p['id']]['speech']
    tm=[None]*len(a)
    for i,j,k in difflib.SequenceMatcher(None,[n(x) for x in a],[x[0] for x in h],False).get_matching_blocks():
        for q in range(k):tm[i+q]=h[j+q][1:]
    miss=sum(x is None for x in tm)
    known=[(-1,(0,0))]+[(i,x) for i,x in enumerate(tm) if x]+[(len(a),(L,L))]
    for (i,x),(j,y) in zip(known,known[1:]):
        for q in range(i+1,j):f=(y[0]-x[1])/(j-i-1);s=x[1]+f*(q-i-1);tm[q]=(s,s+f)
    O[p['id']]=[[w,round(t0+s,2),round(t0+e,2)] for w,(s,e) in zip(a,tm)];print(p['id'],len(a),'guessed',miss,flush=True)
json.dump(O,open('work/words.json','w'))
