# Voice every line with the channel voice, then word-time it with Whisper.
import json,os,re,numpy as np,soundfile as sf,difflib
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
d=os.path.expanduser('~/.cache/kokoro/')
k=Kokoro(d+'kokoro-v1.0.onnx',d+'voices-v1.0.bin'); w=WhisperModel('small',device='cpu',compute_type='int8')
t=0.8; out=[]
for i,txt,pause in json.load(open('script.json')):
    a,sr=k.create(txt,voice='af_heart',speed=0.85,lang='en-us'); f=f'work/{i}.wav'; sf.write(f,a,sr)
    x16=np.interp(np.arange(0,len(a)/sr,1/16000),np.arange(len(a))/sr,a).astype('float32'); seg,_=w.transcribe(x16,language='en',word_timestamps=True); ws=[(x.word.strip(),round(x.start,2),round(x.end,2)) for s in seg for x in s.words]
    dur=len(a)/sr; out.append(dict(id=i,text=txt,start=round(t,3),speech=round(dur,3),len=round(dur+pause,3),words=ws)); t+=dur+pause
    print(i,round(out[-1]['start'],1),round(dur,1),' '.join(x[0] for x in ws))
json.dump(dict(total=t,segs=out),open('timing.json','w')); print('total',t)
