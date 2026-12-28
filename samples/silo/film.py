"""v2: painted shots (images/) moved in 3D by their depth maps, on the same voice + sound.
python3 film.py sheet | at t1,t2 | video n of   (picks in picks.json: shot -> seed)"""
import json,sys,os,subprocess,math,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)));cv2.setNumThreads(1)
W,H,FPS=1920,1080,24;SRC=os.environ.get('SRC','work/silo-film-v2')
PICK=json.load(open('picks.json')) if os.path.exists('picks.json') else {}
T=json.load(open('timing.json'));G={s['id']:s for s in T['segs']};END=T['total'];ST={s['id']:(0 if s['id']=='s1' else s['start']-.15) for s in T['segs']}
def w(i,o):return G[i]['start']+o           # seconds after the line starts -> film time
Y,B_,WH,R=(255,194,26),(143,220,255),(255,255,255),(255,96,60)
# shot, start, zoom from->to, pan x/y (px, near things move most), effects
C=[('s1a',0,1.10,1.02,60,0,'snow'),('s1b',w('s1',3.6),1.02,1.13,-30,0,'snow'),('s1c',w('s1',6.8),1.10,1.03,0,60,'snow'),
('s2a',ST['s2'],1.02,1.10,40,0,'snow'),('s2b',w('s2',4.7),1.02,1.15,0,-20,'shake,ember'),('s2c',w('s2',10.2),1.03,1.12,20,0,'snow2'),
('s3b',ST['s3'],1.04,1.11,-40,0,'dust,warm'),('s3a',w('s3',3.4),1.01,1.07,0,0,'snow,warm'),('s3d',w('s3',5.3),1.04,1.13,30,0,'dust,warm'),('s3c',w('s3',8.0),1.18,1.04,50,0,'dust'),
('s4a',ST['s4'],1.02,1.16,0,40,'dust'),('s4b',w('s4',8.2),1.05,1.14,-20,0,'warm,dust'),
('s5a',ST['s5'],1.02,1.09,40,0,'warm,dust'),('s5b',w('s5',5.2),1.04,1.13,0,0,'warm,dust'),
('s6',ST['s6'],1.02,1.10,0,0,'warm'),
('s7a',ST['s7'],1.03,1.12,0,40,'dustc'),('s7b',w('s7',4.1),1.03,1.10,30,0,'warm,dust'),('s7c',w('s7',7.4),1.04,1.12,-20,0,'warm,dust'),
('s8a',ST['s8'],1.03,1.08,20,0,'warm,dust'),('s8b',w('s8',1.9),1.04,1.20,0,0,'warm,dust'),
('s9a',ST['s9'],1.04,1.13,0,0,'warm,tremble'),('s9b',w('s9',2.9),1.06,1.14,0,-50,'grain,tremble'),
('s10a',ST['s10'],1.10,1.02,50,0,'snow2'),('s10b',w('s10',4.0),1.04,1.15,-20,0,'snow2,grain,shake'),
('s11a',ST['s11'],1.03,1.12,0,0,'warm'),('s11b',w('s11',3.0),1.03,1.12,0,0,'grain'),
('s12a',ST['s12'],1.02,1.14,0,-30,'snow'),('s12b',w('s12',5.5),1.02,1.20,0,0,'grain')]
# text, x, y, size, colour, start, end, font
A,P='anton-latin-400-normal','patrick-hand-latin-400-normal'
X=[('300 TONS OF WHEAT',1450,880,115,Y,w('s1',8),ST['s2'],A),
('DAY 1',300,150,120,Y,w('s2',0),w('s2',4.6),A),('12:00 NOON',340,150,96,WH,w('s2',10.6),ST['s3'],A),('−40°',340,320,190,B_,w('s2',11.8),ST['s3'],A),
('6 FT WIDE',400,150,110,Y,w('s3',1.6),w('s3',3.4),A),('7 FT OF WHEAT',430,150,100,Y,w('s3',5.6),w('s3',7.9),A),('TRAPPED AIR',960,170,130,B_,w('s3',9.2),ST['s4'],A),
('AIR IN',380,170,110,B_,w('s4',.6),w('s4',4.7),A),('FUMES OUT',1500,170,110,R,w('s4',2.5),w('s4',4.7),A),('THE ONLY DOOR',960,170,120,WH,w('s4',7.0),w('s4',8.2),A),
('1,000 YEARS OF FOOD',960,110,110,Y,w('s5',3.8),w('s5',5.2),A),('FOOD = WALLS',480,150,140,Y,w('s5',7.1),ST['s6'],A),
('DAY 12',300,150,120,Y,w('s7',0),w('s7',4.1),A),('DAY 26',300,150,120,Y,w('s7',4.2),w('s7',7.4),A),('DAY 40',300,150,120,Y,w('s7',7.5),ST['s8'],A),
('NIGHT 41',1050,140,120,Y,w('s8',.5),w('s8',1.9),A),('ssssssss',1480,260,120,(236,206,140),w('s8',4.1),ST['s9'],P),
('SHOUT',340,170,170,Y,w('s11',.3),w('s11',3),A),('they know you exist',340,310,64,WH,w('s11',1.0),w('s11',3),P),('STAY QUIET',380,170,150,B_,w('s11',3.5),ST['s12'],A),('no walls by morning',380,310,64,WH,w('s11',4.8),ST['s12'],P),
('22 FT',1560,250,190,WH,w('s12',1.1),w('s12',2.4),A),('21 FT',1560,250,190,WH,w('s12',2.5),w('s12',3.5),A),('20 FT',1560,250,190,R,w('s12',3.6),w('s12',5.4),A),
('324 DAYS TO GO',960,860,120,R,w('s12',5.6),w('s12',7.1),A),('WHAT WOULD YOU DO?',960,850,140,Y,w('s12',7.2),END,A)]
@lru_cache(8)
def load(k):
    f=f"{SRC}/{k[:-1]}_{k[-1]}" if k[-1] in 'AB' else f"{SRC}/{k}_{PICK.get(k,1)}"
    im=cv2.resize(cv2.imread(f+'.png'),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    im=np.clip(im+.55*(im-cv2.GaussianBlur(im,(0,0),1.6)),0,255)
    d=cv2.imread(f+'_depth.png',0).astype(np.float32);lo,hi=np.percentile(d,(2,98));d=np.clip((d-lo)/(hi-lo+1),0,1)
    d=cv2.GaussianBlur(cv2.dilate(d,np.ones((9,9))),(0,0),9);d=cv2.resize(d,(W,H))
    warm=np.clip((im[...,2]-im[...,0])/110,0,1)*np.clip(im.max(2)/200,0,1);warm=cv2.GaussianBlur(cv2.resize(warm,(480,270)),(0,0),12);warm=cv2.resize(warm,(W,H))[...,None]
    return im,d,warm
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
vig=np.clip(1.08-.42*(((gx-W/2)/(W/2))**2+((gy-H/2)/(H/2))**2)/1.4,0,1)[...,None].astype(np.float32)
NOISE=[cv2.GaussianBlur(np.random.default_rng(i).standard_normal((H,W)).astype(np.float32),(0,0),.8)[...,None]*7 for i in range(4)]
def bits(t,fx):
    """falling snow / wheat / dust, as a soft light layer"""
    L=np.zeros((H,W,3),np.uint8);on=False
    def go(n,seed,vx,vy,r0,r1,col,streak=0,wob=0):
        q=np.random.default_rng(seed).random((n,4))
        for a,b,c,e in q:
            s=.4+c;x=((a*1.2+vx*s*t/W+wob*math.sin(t*.7+e*6)/W)%1.2-.1)*W;y=((b*1.1+vy*s*t/H)%1.1-.05)*H;r=r0+(r1-r0)*c;k=tuple(int(z*(.35+.65*c)) for z in col)
            if streak:cv2.line(L,(int(x),int(y)),(int(x-vx*s*streak),int(y-vy*s*streak)),k,max(1,int(r)),cv2.LINE_AA)
            else:cv2.circle(L,(int(x*8),int(y*8)),int(r*8),k,-1,cv2.LINE_AA,3)
    f=fx.split(',')
    if 'snow' in f:go(170,1,-70,130,1,4.5,(225,215,210),0,40);on=True
    if 'snow2' in f:go(330,2,-520,330,1,4,(230,222,215),.022);on=True
    if 'grain' in f:go(110,3,0,900,3,7,(70,165,235),.018);on=True
    if 'dust' in f:go(60,4,9,-7,1,2.6,(70,120,170),0,60);on=True
    if 'dustc' in f:go(80,5,5,16,1,2.8,(200,180,150),0,50);on=True
    if 'ember' in f:go(90,6,60,-190,1.2,3.6,(40,120,255),0,60);on=True
    return cv2.GaussianBlur(L,(0,0),1.1).astype(np.float32) if on else 0
@lru_cache(64)
def sprite(s,size,col,font):
    F=ImageFont.truetype(f'work/{font}.ttf',size);x0,y0,x1,y1=F.getbbox(s,stroke_width=0);p=34;im=Image.new('RGBA',(int(x1-x0+2*p),int(y1-y0+2*p)));paper=font[0]=='p' and sum(col)<350
    if not paper:
        ImageDraw.Draw(im).text((p-x0,p-y0+5),s,font=F,fill=(8,8,14,255),stroke_width=max(4,size//16),stroke_fill=(8,8,14,255));a=np.array(im);a[...,3]=np.maximum(a[...,3],(cv2.GaussianBlur(a[...,3],(0,0),10)*.7).astype(np.uint8));im=Image.fromarray(a)
    ImageDraw.Draw(im).text((p-x0,p-y0),s,font=F,fill=col+(255,));return np.array(im).astype(np.float32)
def put(f,s,x,y,size,col,a,b,font,t):
    u=min(1,(t-a)/.22);k=1+.0 if u>=1 else .75+.25*(1-(1-u)**3)*1.08;o=min(1,u*1.6)
    sp=sprite(s,size,col,font);M=cv2.getRotationMatrix2D((sp.shape[1]/2,sp.shape[0]/2),0,k);sp=cv2.warpAffine(sp,M,(sp.shape[1],sp.shape[0]))
    h,q=sp.shape[:2];x0=int(np.clip(x-q/2,0,W-q));y0=int(np.clip(y-h/2,0,H-h));al=sp[...,3:]/255*o;z=f[y0:y0+h,x0:x0+q];z[:]=z*(1-al)+sp[...,2::-1]*al
def base(i,t,extra=0):
    k,a,z0,z1,px,py,fx=C[i];b=C[i+1][1] if i+1<len(C) else END;u=np.clip((t-a)/(b-a),0,1.1);im,d,warm=load(k)
    if k=='s6' and t>=w('s6',2.8):im=load('s6A' if t<w('s6',5.0) else 's6B')[0]
    e=u;z=z0+(z1-z0)*e;q=e-.5;sx=sy=0
    if 'shake' in fx:sx,sy=5*math.sin(t*31),5*math.sin(t*27+1)
    if 'tremble' in fx:sx,sy=2.5*math.sin(t*61),2*math.sin(t*53+1)
    Z=z*(1+.05*(z1-z0)/.1*(e-.5)*(d-.5))      # near things grow faster than far ones
    mx=(gx-W/2)/Z+W/2+px*q*(d-.35)+sx;my=(gy-H/2)/Z+H/2+py*q*(d-.35)+sy
    f=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if 'warm' in fx:
        fl=.10*math.sin(t*7.3)+.06*math.sin(t*17.1+2)+.05*math.sin(t*2.1);f=f*(1+warm*fl)+warm*np.array([4,14,26],np.float32)
    s=bits(t,fx);return 255-(255-f)*(255-s)/255
def frame(n):
    t=n/FPS;i=max(j for j,s in enumerate(C) if s[1]<=t+1e-6);f=base(i,t)
    if i and t-C[i][1]<.25:u=(t-C[i][1])/.25;f=f*u+base(i-1,t)*(1-u)
    g=f*vig;g=np.clip(g,0,255);bl=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(g-150,0,105),(480,270)),(0,0),9),(W,H));f=g+bl*.35+NOISE[n%4]*(.4+.6*(1-g.mean(2,keepdims=True)/255))
    for x in X:
        if x[5]-.05<=t<x[6]:put(f,x[0],x[1],x[2],x[3],x[4],x[5]-.05,x[6],x[7],t)
    f*=min(1,t/.6)*min(1,max(0,(END-t)/.9));return np.clip(f,0,255).astype(np.uint8)
m=sys.argv[1]
if m=='at':
    for z in sys.argv[2].split(','):cv2.imwrite(f'work/v2_{float(z):06.1f}.jpg',frame(int(float(z)*FPS)))
elif m=='sheet':
    r=[];
    for i,s in enumerate(C):
        b=C[i+1][1] if i+1<len(C) else END;f=cv2.resize(frame(int((s[1]+(b-s[1])*.85)*FPS)),(640,360));cv2.putText(f,s[0],(8,350),0,.8,(0,255,0),2);r.append(f)
    while len(r)%4:r.append(r[0]*0)
    cv2.imwrite('work/v2_sheet.jpg',np.vstack([np.hstack(r[i:i+4]) for i in range(0,len(r),4)]))
else:
    n,of=int(sys.argv[2]),int(sys.argv[3]);N=int(END*FPS);a,b=N*n//of,N*(n+1)//of
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p work/v2part{n}.mp4'.split(),stdin=subprocess.PIPE)
    for k in range(a,b):p.stdin.write(frame(k).tobytes())
    p.stdin.close();p.wait()
