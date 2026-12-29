# Mix: George + a sound bed made from maths (wind, cave air, drips, pads, soft plucks). No samples, no licences. -> work/mix.wav
import sys,numpy as np,soundfile as sf
from math import gcd
from scipy.signal import resample_poly,fftconvolve
sys.path.insert(0,'film');from edit import *
SR=24000;N=int(END*SR)+SR;rg=np.random.default_rng(4);bed=np.zeros((N,2),np.float32);S=lambda p:SEG[f'p{p:03d}']['start'];A_=lambda p,w:at(f'p{p:03d}',w)
def noise(lo,hi,L=60):
    n=L*SR;q=np.fft.rfftfreq(n,1/SR);o=[]
    for _ in(0,1):
        f=np.fft.rfft(rg.standard_normal(n));f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);x=np.fft.irfft(f,n);o.append(x/np.std(x))
    return np.stack(o,1).astype(np.float32)          # loops by construction
def add(x,a,b,g,fi=1.5,fo=1.5,lfo=0):
    i,j=max(0,int(a*SR)),min(N,int(b*SR));t=np.arange(i,j)/SR;e=np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)*g
    if lfo:e=e*(.62+.38*np.sin(2*np.pi*lfo*t+1)*np.sin(2*np.pi*lfo*.37*t))
    bed[i:j]+=(x[np.arange(i,j)%len(x)]*e[:,None]).astype(np.float32)
wind,deep,air,room=noise(180,750),noise(35,120),noise(260,1500),noise(90,420)
add(deep,0,END,.030);add(room,0,END,.010)
for i,(k,t,_,fx) in enumerate(SHOT):                 # blizzard / outside
    if 'snow' in fx:add(wind,t-.3,(SHOT[i+1][1] if i+1<len(SHOT) else END)+.5,.075,.6,.8,.11)
# the draught: a soft moving-air sound all the time - it STOPS when the wall goes up and comes back with the first broken block
add(air,S(9),A_(48,"It's the best"),.017,4,5,.07);add(air,A_(62,'the cave takes'),A_(83,'freezes'),.022,.5,3,.07);add(air,A_(62,'the cave takes')-.1,S(63)+1,.13,.7,4)
add(air,A_(85,'your axe goes'),A_(85,'your axe goes')+7,.16,.15,4);add(air,A_(85,'your axe goes'),S(92),.02,2,3,.07)
add(air,S(44),A_(45,'All you have'),.05,1.2,2);add(air,S(24),S(25),.05,1,1.5)
IR=np.stack([rg.standard_normal(int(2.6*SR))*np.exp(-np.arange(int(2.6*SR))/SR*2.6) for _ in(0,1)],1)*.020;wet=np.zeros((N,2),np.float32)
def put(x,p,g,pan=0.,w=.7):
    i=int(p*SR);x=x[:max(0,N-i)];
    if i<0 or not len(x):return
    st=np.stack([x*(1-pan)*.7,x*(1+pan)*.7],1)*g;bed[i:i+len(x)]+=st.astype(np.float32);wet[i:i+len(x)]+=(st*w).astype(np.float32)
def drip(p,g=.12):
    u=np.arange(int(.22*SR))/SR;f=rg.uniform(900,1500);put(np.sin(2*np.pi*(f*u+f*.9*u*u*4))*np.exp(-u*26),p,g,rg.uniform(-.6,.6),3.)
p=S(15)
while p<S(92):
    quiet=S(28)<p<S(30) or S(79)<p<S(80);drip(p,.17 if quiet else .05);p+=rg.uniform(1.6,3.2) if quiet else rg.uniform(4,11)
def hit(p,f=50,g=.32,L=1.8):u=np.arange(int(L*SR))/SR;put(np.sin(2*np.pi*(f*u+16*(1-np.exp(-u*9))/9))*np.exp(-u*3),p,g,0,.6)
for w in[(2,'one block'),(34,"there's a hole"),(38,'a second block'),(39,'a third'),(40,'There are four'),(42,'somebody coughs'),(50,'Nine'),(55,'The dark is'),(57,'at your wall'),(65,'And the flame'),(75,'We did'),(83,'water breaks'),(78,'You heard Pip')]:hit(A_(*w)-.1)
hit(A_(60,'And you bricked')-.15,36,.6,3.5);hit(A_(3,'a volcano')+.1,33,.55,4);add(deep,A_(3,'a volcano'),A_(3,'a volcano')+5,.22,.1,4.5)
def chop(p,g=.10):n=int(.09*SR);put(rg.standard_normal(n)*np.exp(-np.arange(n)/SR*60),p,g,.2,1.5)
for a,b in((A_(23,'and chip'),S(24)-.3),(A_(74,'and Walt chipped'),A_(74,'If either')),(S(80)+.5,A_(80,'Walt comes')),(S(84)+.3,A_(84,'and Pip')),):
    q=a
    while q<b:chop(q);q+=rg.uniform(.75,1.1)
hz=lambda m:440*2**((m-69)/12)
def pad(ms,a,b,g):
    n=int((b-a)*SR);t=np.arange(n)/SR;e=np.clip(t/2.8,0,1)*np.clip(((b-a)-t)/2.8,0,1);L_=0;R_=0
    for m in ms:
        f=hz(m)
        for d,s in((-.0022,0),(.0021,1),(0,2)):
            x=np.sin(2*np.pi*f*(1+d)*t+m)+.32*np.sin(4*np.pi*f*(1+d)*t+1)+.10*np.sin(6*np.pi*f*t)
            if s!=1:L_=L_+x
            if s!=0:R_=R_+x
    x=np.stack([L_,R_],1)*(e*(.85+.15*np.sin(2*np.pi*.13*t)))[:,None]*g/len(ms)/2;i=max(0,int(a*SR));x=x[:N-i].astype(np.float32);bed[i:i+len(x)]+=x;wet[i:i+len(x)]+=x*.5
def pluck(m,p,g):
    u=np.arange(int(2.4*SR))/SR;f=hz(m);put((np.sin(2*np.pi*f*u)+.45*np.sin(4*np.pi*f*u)*np.exp(-u*3)+.18*np.sin(8*np.pi*f*u)*np.exp(-u*9))*np.exp(-u*2.3)*np.clip(u/.004,0,1),p,g,rg.uniform(-.5,.5),1.4)
Am,F,C_,G,Dm,Em,E7=(45,57,60,64),(41,53,57,60),(48,55,60,64),(43,55,59,62),(50,57,62,65),(40,55,59,64),(40,52,56,62)
low,dis=(33,45,52,57),(33,45,46,52)
SEC=[(0,[Am,F,Dm,E7],.055,.030),(S(8),[C_,Am,F,G],.050,.045),(S(19),[Dm,Am,F,E7],.050,.022),(S(28),[Em,C_,Am,Em],.042,.020),(S(34),[low,dis],.055,0),(S(42),[low,dis,low,dis],.050,0),(S(50),[dis,low],.060,0),
(A_(59,'It leans'),[Am,F],.055,.018),(S(61),[low,Am,Dm,dis],.055,0),(A_(69,'And then he coughs'),[C_,G,Am,F],.060,.045),(S(75),[Am,Em],.040,.012),(A_(76,'It says'),[F,C_,G,Am],.055,.040),(S(78),[Em,Am],.040,0),(S(80),[C_,F,Am,G],.055,.045),
(S(83),[Dm,low,dis],.055,0),(A_(85,'your axe goes'),[F,C_,G,C_],.065,.05),(S(87),[C_,F,G,C_],.050,.040),(A_(88,'And the light'),[F,C_,G,C_],.080,.055),(S(91),[Am,F,C_,G],.06,.045),(S(92),[low,Am],.05,.012)]
for (a,pr,g,h),nx in zip(SEC,[s[0] for s in SEC[1:]]+[END]):
    q=a;k=0
    while q<nx-1:
        b=min(q+9.5,nx+1.4);pad(pr[k%len(pr)],q-(.8 if k else 0),b,g*2.0)
        if h:
            r=q+.4
            while r<min(q+8.6,nx-.3):
                if rg.random()<.72:pluck(rg.choice(pr[k%len(pr)][1:])+12,r,h*1.2)
                r+=rg.choice([.9,1.8,.9,2.7])
        q+=8.6;k+=1
def beat(a,b,g0,g1,per=1.05):
    q=a
    while q<b:
        g=g0+(g1-g0)*(q-a)/(b-a);u=np.arange(int(.32*SR))/SR
        for d,z in((0,1),(.23,.65)):put(np.sin(2*np.pi*(46*u+6*(1-np.exp(-u*20))/20))*np.exp(-u*11),q+d,g*z,0,.2)
        q+=per
beat(A_(40,'One block a week'),S(41),.05,.12);beat(S(42)+4,A_(42,'somebody coughs')-1,.06,.18);beat(S(55),S(59),.05,.16,1.15);beat(S(68),A_(69,'And then he')-1.4,.06,.18,1.0)
for s_,e_ in((A_(42,'somebody coughs')-.9,A_(42,'somebody coughs')),(A_(69,'Nothing happens')+.7,A_(69,'And then he')-.05),(A_(59,'It gets'),A_(59,'It leans'))):   # hush
    i,j=int(s_*SR),int(e_*SR);bed[i:j]*=.25;wet[i:j]*=.25
for c in(0,1):bed[:,c]+=fftconvolve(wet[:,c],IR[:,c])[:N].astype(np.float32)
v=np.zeros(N*2,np.float32)
for s in TM['segments']:
    x,sr=sf.read(f"work/voice/{s['id']}.wav",dtype='float32');x=x if x.ndim==1 else x.mean(1);g=gcd(48000,sr);x=resample_poly(x,48000//g,sr//g);i=int(s['speech_start']*48000);v[i:i+len(x)]+=x[:len(v)-i]
v/=np.abs(v).max();h=2400;q=np.sqrt(np.convolve((v*v)[::20],np.ones(h//4)/(h//4),'same'));act=np.repeat(q>.02,20)[:len(v)]
du=np.convolve(np.clip(q/.05,0,1),np.hanning(600)/np.hanning(600).sum(),'same');duck=1-.42*np.interp(np.arange(len(v)),np.arange(len(q))*20,du).astype(np.float32)
B=np.stack([resample_poly(bed[:,c],2,1)[:len(v)] for c in(0,1)],1)*duck[:,None]
G=np.sqrt((v[act]**2).mean())/np.sqrt((B[act]**2).mean())*10**(-19/20);B*=G                 # bed sits 19 dB under the voice while he speaks
m=v[:,None]*.85+B;t=np.arange(len(m))/48000;m*=np.clip((END-t)/2,0,1)[:,None].astype(np.float32);m=m[:int(END*48000)];m/=max(1,np.abs(m).max()/.97);sf.write('work/mix.wav',m,48000)
print('bed gain',round(float(G),2),'length',len(m)/48000)
