"""ep04 painted film. python3 film/film.py at 12.5,80 | sheet a b | eyes | video   (picks: film/picks.json shot -> seed)
Video renders in 20 s chunks to work/chunks, so it can stop and carry on."""
import sys,json,subprocess,math,glob,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,__file__.rsplit('/',1)[0] or '.');from edit import *
cv2.setNumThreads(1);W_,H_,FPS=1920,1080,24;SRC='work/images'
PICK=json.load(open('film/picks.json')) if os.path.exists('film/picks.json') else {}
NOBLINK=set(PICK.get('_noblink',[]))
def path(k):
    if k.startswith('stair'):return f'{SRC}/{k}'
    s=PICK.get(k)
    if s is None:s=2 if os.path.exists(f'{SRC}/{k}_2.png') else 1
    return f'{SRC}/{k}_{s}'
def hsh(s):return sum(ord(c)*(i+7)*31 for i,c in enumerate(s))
MOVES=[(1.03,1.14,30,0),(1.13,1.03,-40,0),(1.07,1.10,90,0),(1.04,1.15,0,-30),(1.07,1.10,-90,0),(1.15,1.04,20,20)]
SLOW='p046a p054a p060a p068a p076a p076c p079a p086a p075b p059a p022a p089a p091b'.split()
# clips: [shot, picture, start, zoom0, zoom1, panx, pany, focus x,y (0..1) or None, fx]; shots over 8.5 s get a closer second half
FOCUS={'p070b':(.72,.5),'p010a':(.42,.72),'p049b':(.5,.7)};CARDX={'p049b':1480}   # hand-set close-up centres; logbook card on the right
C=[]
for i,(k,t,pic,fx) in enumerate(SHOT):
    e=SHOT[i+1][1] if i+1<len(SHOT) else END;z0,z1,px,py=MOVES[(i*5+hsh(k)//97)%6]
    if k in SLOW:z0,z1,px,py=1.02,1.16,0,0
    if e-t>8.5:
        m=t+(e-t)*.52;C+=[[k,pic,t,1.02,1.10,px,0,None,fx],[k,pic,m,1.30,1.40,-px/2,0,'face',fx]]
    else:C.append([k,pic,t,z0,z1,px,py,None,fx])
def eyes(im,k):
    """black oval eyes on a white head -> [(cx,cy,w,h,skin)] at 1280x720"""
    if k in NOBLINK or k.startswith('stair'):return []
    g=im.max(2);n,_,s,c=cv2.connectedComponentsWithStats((g<70).astype(np.uint8),connectivity=4);o=[]
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if not(5<=w<=60 and 6<=h<=75 and .85<h/w<2.6 and .66<a/(w*h)<.9):continue
        r=max(2,int(w*.35));X0,Y0,X1,Y1=x-r-1,y-r-1,x+w+r+1,y+h+r+1
        if X0<0 or Y0<0 or X1>=1280 or Y1>=720:continue
        q=im[Y0:Y1,X0:X1].astype(float);ring=np.concatenate([q[0],q[-1],q[:,0],q[:,-1]]);md=np.median(ring,0)
        if md.min()<120 or md.max()-md.min()>75 or (np.abs(ring-md).max(1)<38).mean()<.72:continue
        o.append((x+w/2,y+h/2,w,h,tuple(md)))
    p=[]
    for i,a in enumerate(o):
        for b in o[i+1:]:
            dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]);m=(a[2]+b[2])/2
            if 1.3*m<dx<6.5*m and dy<.55*dx and .55<a[3]/b[3]<1.8 and .5<a[2]/b[2]<2:p+=[a,b]
    return list(dict.fromkeys(p))
@lru_cache(10)
def load(k):
    f=path(k);raw=cv2.imread(f+'.png');E=eyes(raw,k);im=cv2.resize(raw,(W_,H_),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    im=np.clip(im+.55*(im-cv2.GaussianBlur(im,(0,0),1.6)),0,255);dp=(path('p018b') if k.startswith('stair') else f)+'_depth.png'
    d=cv2.imread(dp,0).astype(np.float32);lo,hi=np.percentile(d,(2,98));d=np.clip((d-lo)/(hi-lo+1),0,1)
    d=cv2.GaussianBlur(cv2.dilate(d,np.ones((9,9))),(0,0),9);d=cv2.resize(d,(W_,H_))
    L=im.max(2);warm=np.clip((im[...,2]-im[...,0]-60)/110,0,1)*np.clip((L-170)/70,0,1);warm=cv2.GaussianBlur(cv2.resize(warm,(480,270)),(0,0),12);warm=cv2.resize(warm,(W_,H_))[...,None]
    white=((raw.min(2)>205)&(raw.max(2).astype(int)-raw.min(2)<28)).astype(np.uint8);n,_,s,c=cv2.connectedComponentsWithStats(white)
    F=(.5,.45)
    if n>1:
        i=1+int(np.argmax(s[1:,4]));
        if s[i,4]>2500:F=(c[i][0]/1280,c[i][1]/720)
    return im,d,warm,E,F
def shut(im,E,u):
    """u 0 open .. 1 closed"""
    im=im.copy();q=1.5
    for x,y,w,h,col in E:
        x,y,w,h=x*q,y*q,w*q,h*q;a=max(3,h*(1-u))
        cv2.ellipse(im,(int(x*8),int(y*8)),(int((w/2+3.5)*8),int((h/2+3.5)*8)),0,0,360,col,-1,cv2.LINE_AA,3)
        if u<.75:cv2.ellipse(im,(int(x*8),int(y*8)),(int(w/2*8),int(a/2*8)),0,0,360,(16,14,14),-1,cv2.LINE_AA,3)
        else:cv2.ellipse(im,(int(x*8),int((y-h*.12)*8)),(int(w*.62*8),int(h*.2*8)),0,15,165,(16,14,14),max(3,int(w*.2)),cv2.LINE_AA,3)
    return im
def blink(t,k):
    per=2.9+(hsh(k)%13)/10;v=(t+hsh(k)%7*.37)%per;return max(0,1-abs(v-.10)/.085) if v<.2 else 0
gx,gy=np.meshgrid(np.arange(W_,dtype=np.float32),np.arange(H_,dtype=np.float32))
vig=np.clip(1.08-.38*(((gx-W_/2)/(W_/2))**2+((gy-H_/2)/(H_/2))**2)/1.4,0,1)[...,None].astype(np.float32)
NOISE=[cv2.GaussianBlur(np.random.default_rng(i).standard_normal((H_,W_)).astype(np.float32),(0,0),.8)[...,None]*6 for i in range(4)]
Q={s:np.random.default_rng(s).random((400,4)) for s in(1,4,8)}
def bits(t,fx):
    L=np.zeros((H_//2,W_//2,3),np.uint8)
    def go(n,seed,vx,vy,r0,r1,col,wob=0,streak=0):
        for a,b,c,e in Q[seed][:n]:
            s=.4+c;x=((a*1.2+(vx*s*t+wob*math.sin(t*.7+e*6))/W_)%1.2-.1)*W_/2;y=((b*1.1+vy*s*t/H_)%1.1-.05)*H_/2;r=(r0+(r1-r0)*c)/2;kc=tuple(int(z*(.35+.65*c)) for z in col)
            if streak:cv2.line(L,(int(x),int(y)),(int(x-vx*s*streak/2),int(y-vy*s*streak/2)),kc,1,cv2.LINE_AA)
            else:cv2.circle(L,(int(x*8),int(y*8)),int(r*8),kc,-1,cv2.LINE_AA,3)
    if 'snow' in fx:go(170,1,-90,130,1.2,4.5,(225,215,210),40)
    if 'dust' in fx:go(45,4,9,-7,1.2,2.8,(80,125,165),60)
    if 'air' in fx:go(90,8,620,-30,1,2,(150,125,95),0,.11)
    return cv2.resize(cv2.GaussianBlur(L,(0,0),.7),(W_,H_)).astype(np.float32)
@lru_cache(96)
def sprite(s,size,col,font):
    F=ImageFont.truetype(f'film/{font}.ttf',size);x0,y0,x1,y1=F.getbbox(s);p=34;im=Image.new('RGBA',(int(x1-x0+2*p),int(y1-y0+2*p)))
    if sum(col)>200:
        ImageDraw.Draw(im).text((p-x0,p-y0+5),s,font=F,fill=(8,8,14,255),stroke_width=max(4,size//16),stroke_fill=(8,8,14,255));a=np.array(im);a[...,3]=np.maximum(a[...,3],(cv2.GaussianBlur(a[...,3],(0,0),10)*.7).astype(np.uint8));im=Image.fromarray(a)
    ImageDraw.Draw(im).text((p-x0,p-y0),s,font=F,fill=tuple(col)+(255,));return np.array(im).astype(np.float32)
def blit(f,sp,x,y,o=1.,k=1.):
    if k!=1:sp=cv2.warpAffine(sp,cv2.getRotationMatrix2D((sp.shape[1]/2,sp.shape[0]/2),0,k),(sp.shape[1],sp.shape[0]))
    h,q=sp.shape[:2];x0=int(np.clip(x-q/2,0,max(0,W_-q)));y0=int(np.clip(y-h/2,0,max(0,H_-h)));z=f[y0:y0+h,x0:x0+q];sp=sp[:z.shape[0],:z.shape[1]];al=sp[...,3:]/255*o;z[:]=z*(1-al)+sp[...,2::-1]*al
def label(f,x,t):
    s,X0,Y0,size,col,a,b,font=x;X0=side(x);u=min(1,(t-a+.05)/.22);k=1 if u>=1 else .75+.27*(1-(1-u)**3);blit(f,sprite(s,size,col,font),X0,Y0,min(1,u*1.6)*min(1,max(0,(b-t)/.2)),k)
@lru_cache(None)
def side(x):
    """keep short labels off the hero's face"""
    s,X0,Y0,size,col,a,b,font=x;w=sprite(s,size,col,font).shape[1]
    if X0!=960 or sum(col)<200 or Y0>300 or w>1150:return X0
    c=C[max(j for j,q in enumerate(STARTS) if q<=a+.05)]
    if c[1].startswith('stair') or c[7]:return X0
    fx=load(c[1])[4][0];return X0 if fx==.5 else (int(max(w/2+20,1920*.27)) if fx>.45 else int(min(1900-w/2,1920*.73)))
@lru_cache(4)
def paper(w,h,seed):
    r=np.random.default_rng(seed);im=Image.new('RGBA',(w+80,h+80));d=ImageDraw.Draw(im);e=[(40+x,40+r.integers(-4,5)) for x in range(0,w+1,40)]+[(40+w+r.integers(-4,5),40+y) for y in range(0,h+1,40)]+[(40+x,40+h+r.integers(-4,5)) for x in range(w,-1,-40)]+[(40+r.integers(-4,5),40+y) for y in range(h,-1,-40)]
    d.polygon([(x+8,y+12) for x,y in e],fill=(0,0,0,130));a=np.array(im);a[...,3]=cv2.GaussianBlur(a[...,3],(0,0),9);im=Image.fromarray(a);d=ImageDraw.Draw(im);d.polygon(e,fill=(244,232,204,255))
    a=np.array(im).astype(np.float32);n=cv2.resize(r.standard_normal((h//40+3,w//40+3)).astype(np.float32),(w+80,h+80),interpolation=cv2.INTER_CUBIC)*5;a[...,:3]=np.clip(a[...,:3]+n[...,None],0,255);return a
CN=cv2.imread
def card(f,l,t):
    c,g,a,b,e=l
    if not a-.35<=t<e:return
    u=min(1,(t-a+.35)/.3);u=1-(1-u)**3;v=min(1,max(0,(e-t)/.25));cx=430-int((1-u)*900);cy=800;k=[s[0] for s in SHOT if s[1]<=a+.3][-1]
    if k in CARDX:cx=CARDX[k]+int((1-u)*900)
    blit(f,paper(700,250,3),cx,cy,v)
    ink=(45,38,66);S=lambda s,z,col=ink,font=H:sprite(s,z,col,font)
    if u>.98:
        blit(f,S('Candles burning',60),cx-95,cy-55,v)
        if t>=at_n(a,.9):blit(f,S(str(c),104,(150,40,5) if c<10 else ink),cx+215,cy-58,v)
        if t>=b-.05:blit(f,S('Days to go',60),cx-153,cy+58,v)
        if t>=b+.65:blit(f,S(str(g),104),cx+190,cy+55,v)
def at_n(a,d):return a+d
def base(i,t):
    k,pic,a,z0,z1,px,py,fo,fx=C[i];b=C[i+1][2] if i+1<len(C) else END;u=np.clip((t-a)/(b-a),0,1.1);im,d,warm,E,F=load(pic)
    bl=blink(t,k) if E else 0
    if bl>.02:im=shut(im,E,bl)
    z=z0+(z1-z0)*u;q=u-.5;sx=sy=0
    if 'shake' in fx:sx,sy=5*math.sin(t*31),5*math.sin(t*27+1)
    else:sx,sy=2.2*math.sin(t*.9+i),1.8*math.sin(t*1.3+i*2)          # a hand-held breath
    cx,cy=W_/2,H_/2;ox=oy=0
    F=FOCUS.get(k,F)
    if fo:ox=np.clip(F[0]*W_-cx,-1,1e9) if 0 else F[0]*W_-cx;oy=F[1]*H_-cy;lim=(1-1/z)/2;ox=np.clip(ox,-lim*W_,lim*W_);oy=np.clip(oy,-lim*H_,lim*H_)
    Z=z*(1+.55*(z1-z0)*q*(d-.5));br=2.2*math.sin(t*1.9+i)*d
    mx=(gx-cx)/Z+cx+ox+px*q*(d-.35)+sx;my=(gy-cy)/Z+cy+oy+py*q*(d-.35)+sy+br
    f=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    wm=cv2.remap(warm,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)[...,None];fl=.10*math.sin(t*7.3)+.06*math.sin(t*17.1+2)+.05*math.sin(t*2.1);f=f*(1+wm*fl)+wm*np.array([2,8,16],np.float32)
    s=bits(t,fx);return 255-(255-np.clip(f,0,255))*(255-s)/255
STARTS=[c[2] for c in C];CHT=[c[1] for c in CH]
def frame(n):
    t=n/FPS;i=max(j for j,s in enumerate(STARTS) if s<=t+1e-6);f=base(i,t);dt=t-STARTS[i]
    new=any(abs(STARTS[i]-c)<.3 for c in CHT[1:])
    if i and not new and dt<.2 and C[i][0]!=C[i-1][0]:u=dt/.2;f=f*u+base(i-1,t)*(1-u)
    g=np.clip(f*vig,0,255);bl=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(g-165,0,90),(480,270)),(0,0),9),(W_,H_));f=g+bl*.30+NOISE[n%4]*(.4+.6*(1-g.mean(2,keepdims=True)/255))
    for title,c in CH[1:]:                         # dip to black between chapters
        if c-.45<=t<c+.6:f*=np.clip(max((c-.1-t)/.35,(t-c)/.5),0,1)
        if c+.3<=t<c+3.1:
            o=min(1,(t-c-.3)/.4)*min(1,(c+3.1-t)/.4);blit(f,sprite(title.upper(),64,WH,A),960,985 if 0 else 120,o)
    if PAPER[0]<=t<PAPER[1]:o=min(1,(t-PAPER[0])/.25)*min(1,(PAPER[1]-t)/.25);blit(f,paper(900,660,5),960,470,o)
    for x in X:
        if x[5]-.05<=t<x[6]:label(f,x,t)
    for l in LOG:card(f,l,t)
    f*=min(1,t/.5)*min(1,max(0,(END-t)/1.2));return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    m=sys.argv[1];N=int(END*FPS)
    if m=='at':
        for z in sys.argv[2].split(','):cv2.imwrite(f'work/frames/at_{float(z):07.1f}.jpg',frame(int(float(z)*FPS)))
    elif m=='sheet':                                   # one frame from every clip a..b, 4 across
        a,b=int(sys.argv[2]),int(sys.argv[3]);r=[]
        for i in range(a,min(b,len(C))):
            e=C[i+1][2] if i+1<len(C) else END;f=cv2.resize(frame(int((C[i][2]+(e-C[i][2])*.7)*FPS)),(480,270),interpolation=cv2.INTER_AREA);cv2.putText(f,f'{C[i][0]} {C[i][2]:.0f}s',(8,262),0,.6,(0,255,0),2);r.append(f)
        while len(r)%4:r.append(r[0]*0)
        cv2.imwrite(f'work/frames/sheet_{a:03d}.jpg',np.vstack([np.hstack(r[i:i+4]) for i in range(0,len(r),4)]))
    elif m=='eyes':
        for f in sorted(glob.glob(f'{SRC}/p*_[0-9].png')):print(os.path.basename(f)[:-4],len(eyes(cv2.imread(f),'')))
    else:
        from multiprocessing import Pool
        L=20*FPS;os.makedirs('work/chunks',exist_ok=True);todo=[a for a in range(0,N,L) if not os.path.exists(f'work/chunks/{a:06d}.mp4')];print(len(todo),'chunks to do',flush=True)
        def chunk(a):
            o=f'work/chunks/{a:06d}';p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W_}x{H_} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p {o}.tmp.mp4'.split(),stdin=subprocess.PIPE)
            for k in range(a,min(a+L,N)):p.stdin.write(frame(k).tobytes())
            p.stdin.close();assert p.wait()==0;os.rename(o+'.tmp.mp4',o+'.mp4');return a
        with Pool(4) as q:
            for i,a in enumerate(q.imap_unordered(chunk,todo)):print(i+1,'/',len(todo),a//FPS,'s',flush=True)
