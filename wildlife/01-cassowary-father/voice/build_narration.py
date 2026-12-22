#!/usr/bin/env python3
"""raw/partN.mp3 + words.json + script.md -> narration.mp3 (with quiet moments) + lines.json (exact line times)."""
import re,json,difflib,subprocess,pathlib
import numpy as np
H=pathlib.Path(__file__).parent; SR=44100
parts=(H.parent/'script.md').read_text().split('\n## ')[1:]; words=json.loads((H/'words.json').read_text())
norm=lambda s:re.sub(r"[^a-z0-9' ]",' ',s.lower()).split()
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def cut(a,lo,hi):  # quietest 40 ms between two spoken lines
    lo,hi=int(lo*SR),int(hi*SR); w=int(.04*SR)
    if hi-lo<=w: return (lo+hi)//2
    e=np.convolve(a[lo:hi]**2,np.ones(w),'valid'); return lo+int(e.argmin())+w//2
out=[];t=0;times=[]
for i,p in enumerate(parts,1):
    h=re.search(r'\((\d+):(\d\d)-(\d+):(\d\d)\)',p); target=int(h[3])*60+int(h[4]); 
    items=re.findall(r'^(?:(\d+)\. (.*)|\[quiet (\d+)s\])$',p,re.M)
    a=load(H/f'raw/part{i}.mp3'); sw=[];ln=[]
    for n,x,q in items:
        if n: k=norm(x); ln.append((int(n),len(sw),len(sw)+len(k),x)); sw+=k
    ws=[(w,s,e) for w,s,e in words[str(i)] for w in norm(w)]
    m={}
    for A,B,L in difflib.SequenceMatcher(None,sw,[w[0] for w in ws],False).get_matching_blocks():
        for k in range(L): m[A+k]=ws[B+k]
    st=[m[min(k for k in m if k>=s)][1] for _,s,_,_ in ln]; en=[m[max(k for k in m if k<e)][2] for _,_,e,_ in ln]
    c=[0]+[cut(a,en[k]-.05,max(st[k+1],en[k])+.25) for k in range(len(ln)-1)]+[len(a)]
    quiet=sum(int(q) for _,_,q in items if q); gap=max(.15,(target-t-len(a)/SR-quiet)/len(ln)); k=0; f=np.linspace(0,1,int(.008*SR))
    for n,x,q in items:
        if q: d=float(q); out.append(np.zeros(int(d*SR),np.float32)); t+=len(out[-1])/SR; continue
        s=a[c[k]:c[k+1]].copy(); s[:len(f)]*=f; s[-len(f):]*=f[::-1]
        times.append({'line':int(n),'start':round(t,3),'end':round(t+len(s)/SR,3),'text':x}); z=np.zeros(int(gap*SR),np.float32); out+=[s,z]; t+=(len(s)+len(z))/SR; k+=1
    print(f'part {i} ends {int(t//60)}:{t%60:04.1f}, extra gap per line {gap:.2f}s')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','volume=7dB,alimiter=limit=0.84:level=false','-b:a','160k',str(H/'narration.mp3')],input=np.concatenate(out).astype(np.float32).tobytes(),check=True)
(H/'lines.json').write_text(json.dumps(times,indent=1))
