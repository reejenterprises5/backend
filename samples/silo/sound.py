# Mix: narration + synthesised wind, drone music, heater, grain hiss and hits. No samples, no licences.
import json,numpy as np,soundfile as sf
SR=48000;T=json.load(open('timing.json'));N=int(T['total']*SR);t=np.arange(N)/SR;rg=np.random.default_rng(1)
S={s['id']:s for s in T['segs']}
def at(i,w,n=1):
    m=[x for x in S[i]['words'] if x[0].lower().startswith(w)]; return S[i]['start']+m[min(n,len(m))-1][1]
def band(lo,hi,n=N):
    f=np.fft.rfft(rg.standard_normal(n));q=np.fft.rfftfreq(n,1/SR);f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);x=np.fft.irfft(f,n);return x/np.std(x)*.2
def env(a,b,fi=1.,fo=1.):return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
E=T['total'];s=lambda i:S[i]['start'];mix=np.zeros(N)
out=env(0,s('s3')+1)+.25*env(s('s3'),s('s10'))+env(s('s10')-.3,s('s11')+.4,.4)+.45*env(s('s11'),E)
mix+=band(180,700)*(.55+.45*np.sin(2*np.pi*.11*t+1)*np.sin(2*np.pi*.043*t))*out*.42
mix+=band(40,130)*.22*env(0,E,2,2)
cr=np.zeros(N)
for p in rg.uniform(s('s3'),s('s9'),420):
    i=int(p*SR);L=int(rg.uniform(60,500));cr[i:i+L]+=(rg.standard_normal(L)*np.exp(-np.arange(L)/L*5)*rg.uniform(.02,.12))[:max(0,N-i)]
mix+=cr*.6
h=at('s8','hiss')-1.2; mix+=band(2500,8000)*(env(h,E,2.5,2)*.10+env(at('s9','moving'),E,1,2)*.06+env(s('s10')-.2,s('s11')+.2,.3,.3)*.14)
def chord(fs,a,b,g):
    e=env(a,b,2.5,2.5);x=0
    for f in fs:
        for d in(-.35,.3):x=x+np.sin(2*np.pi*(f+d)*t)+.35*np.sin(4*np.pi*(f+d)*t)
    return x*e*g/len(fs)
A=[(55,110,130.8,164.8),(43.65,87.3,130.8,174.6),(49,98,123.5,146.8),(55,82.4,110,164.8)];c0=0;k=0
while c0<s('s8'):
    b=min(c0+9.5,s('s8')+1);mix+=chord(A[k%4],c0-1,b+1,.030);c0+=8.5;k+=1
mix+=chord((55,58.27,110,116.5),s('s8'),s('s11')+1,.05);mix+=chord((41.2,82.4,87.3,123.5),s('s11'),E,.06)
def hit(p,f=52,g=.5,L=1.6):
    i=int(p*SR);n=min(int(L*SR),N-i);u=np.arange(n)/SR;mix[i:i+n]+=g*np.sin(2*np.pi*(f*u+18*(1-np.exp(-u*9))/9))*np.exp(-u*3.2)
hit(at('s2','week')-.35,38,.8,3);i=int((at('s2','week')-.35)*SR);n=5*SR;mix[i:i+n]+=band(30,240,n)*np.exp(-np.arange(n)/SR*.7)*1.0
for p in(s('s2')+.1,at('s7','26'),at('s7','40'),s('s8')+.1,at('s12','22'),at('s12','21'),at('s12','20'),at('s12','324')):hit(p,56,.28)
hit(at('s12','what')-.3,40,.6,3)
p=s('s11')
while p<E-1.5:hit(p,46,.22,.3);hit(p+.22,42,.15,.3);p+=.95-.25*(p-s('s11'))/(E-s('s11'))
for a,b in((s('s6')+.1,s('s6')+.7),(at('s6','above')-.4,at('s6','30')+.6),(at('s6','days'),at('s6','364')+.6)):mix+=band(3000,6500)*env(a,b,.05,.05)*(np.sin(2*np.pi*5.5*t)>-.2)*.05
v=np.zeros(N)
for g in T['segs']:
    x,sr=sf.read(f"work/{g['id']}.wav");y=np.interp(np.arange(0,len(x)/sr,1/SR),np.arange(len(x))/sr,x);i=int(g['start']*SR);v[i:i+len(y)]+=y[:N-i]
q=np.convolve(np.abs(v),np.ones(4800)/4800,'same');duck=1-.45*np.clip(q/.04,0,1)
v/=np.abs(v).max();m=v*.85+mix*duck*.55;m*=env(-1,E,.1,1.2);m/=max(1,np.abs(m).max()/.97)
sf.write('work/mix.wav',np.stack([m,m],1),SR);act=q>.02;print('voice/bed dB',20*np.log10(np.std(v[act]*.85)/np.std((mix*duck*.55)[act])))
# subtitles
def ts(x):return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
def st(x):return f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(x%1*1000):03d}"
L=["[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: D,Inter,56,&H00FFFFFF,&H00100B0B,&H00000000,-1,1,4,0,2,200,200,38\n[Events]\nFormat: Layer,Start,End,Style,Text"];srt=[];k=1
import re
for g in T['segs']:
    w=g['text'].split();parts=[];cur=[]
    for x in w:
        cur.append(x)
        if len(' '.join(cur))>30 and x[-1] in ',.?!' or len(' '.join(cur))>46 or x[-1] in '.?!' and len(cur)>2:parts.append(' '.join(cur));cur=[]
    if cur:parts.append(' '.join(cur))
    tot=sum(len(x)+4 for x in parts);ws=g['words'];p=0;a=g['start']
    for j,x in enumerate(parts):
        p+=len(x)+4;est=g['start']+g['speech']*p/tot
        b=g['start']+g['speech'] if j==len(parts)-1 else min((g['start']+z[2] for z in ws),key=lambda z:abs(z-est))
        L.append(f"Dialogue: 0,{ts(a)},{ts(b+(.3 if j==len(parts)-1 else 0))},D,{x}");srt.append(f"{k}\n{st(a)} --> {st(b)}\n{x}\n");k+=1;a=b
open('work/subs.ass','w').write('\n'.join(L));open('work/captions.srt','w').write('\n'.join(srt))
