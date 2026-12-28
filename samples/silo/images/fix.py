"""Story fixes on the painted shots: hero cut out of the forest and put in the steel room; cold thermometer; teal sleeve."""
import cv2,numpy as np,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../work/silo-film-v2')
rd=lambda k:(cv2.imread(k+'.png'),cv2.imread(k+'_depth.png',0))
def room(k,seed,rect,out,bgk,flip,tint):
    im,d=rd(f'{k}_{seed}');m=np.zeros(d.shape,np.uint8);cv2.grabCut(im,m,rect,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_RECT)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);x,y,w,h=rect
    a=np.isin(m,(1,3)).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9)));n,l,s,_=cv2.connectedComponentsWithStats(a);a=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
    if k=='s11a':z=im.astype(int);q=np.zeros_like(a);q[200:530,890:1070]=1;a[(q>0)&(z[...,0]>z[...,1]+8)&(z.max(2)<150)]=0;q[:]=0;q[335:440,902:1000]=1;a[(q>0)&(z.max(2)<125)]=0;a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5)))
    inv=1-a;n,l,s,_=cv2.connectedComponentsWithStats(inv)       # fill holes
    for i in range(1,n):
        if s[i,4]<6000:a[l==i]=1
    A=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.0)[...,None]
    b,bd=rd(bgk)
    if flip:b,bd=b[:,::-1],bd[:,::-1]
    b=cv2.GaussianBlur(b,(0,0),3.5).astype(np.float32)*tint
    cv2.imwrite(out+'.png',np.clip(im*A+b*(1-A),0,255).astype(np.uint8));cv2.imwrite(out+'_depth.png',np.where(a>0,np.maximum(d,190),bd//3).astype(np.uint8))
import sys
BG=cv2.imread('s9a_1.png')
# background plates: steel room with the hero's half replaced by its mirrored empty half
for src,name,half in(('s9a_1','plateA','L'),('s8b_1','plateB','R')):
    b,d=rd(src)
    e=b[:,:500] if half=='L' else b[:,760:];ed=d[:,:500] if half=='L' else d[:,760:]
    e=cv2.resize(e,(640,720));ed=cv2.resize(ed,(640,720));L=(e,e[:,::-1]) if half=='L' else (e[:,::-1],e)
    cv2.imwrite(name+'.png',np.hstack(L));cv2.imwrite(name+'_depth.png',np.hstack((ed,ed[:,::-1])))
b,d=rd('s7c_2');e,ed=(cv2.resize(z[:,:420],(640,720)) for z in(b,d));cv2.imwrite('plateC.png',np.hstack((e,e[:,::-1])));cv2.imwrite('plateC_depth.png',np.hstack((ed,ed[:,::-1])))
room('s11a',2,(100,5,1060,714),'s11a_9','plateA',0,np.array([.8,.95,1.15],np.float32))
room('s11b',1,(580,5,570,714),'s11b_9','plateB',0,np.array([1.1,.8,.65],np.float32))
room('s12b',2,(380,5,560,714),'s12b_9','plateC',0,np.array([1.1,.95,.85],np.float32))
# teal sleeve
im,d=rd('s6_1');h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);M=np.zeros(d.shape,np.uint8);cv2.fillPoly(M,[np.array([[1125,494],[1190,496],[1280,514],[1280,720],[1036,720],[1040,640],[1062,555]])],1)
s=(M>0)&(h[...,1]>70)&(h[...,2]>30);h[s,0]=86;h[s,1]=np.clip(h[s,1]*.95,90,170);cv2.imwrite('s6_9.png',cv2.cvtColor(h,cv2.COLOR_HSV2BGR));cv2.imwrite('s6_9_depth.png',d)
# minus forty: drain the thermometer
im,d=rd('s2c_1');col=im[185:200,988:1004].mean(0);im[204:350,988:1004]=col;cv2.imwrite('s2c_9.png',im);cv2.imwrite('s2c_9_depth.png',d)
# handwriting on the notebook pages, in the page's perspective: _A = first number, _B = both
from PIL import Image,ImageDraw,ImageFont
F=lambda n:ImageFont.truetype('../patrick-hand-latin-400-normal.ttf',n)
def write(im,quad,a,b,col):
    c=Image.new('L',(800,700),0);D=ImageDraw.Draw(c);D.text((400,190),a,font=F(135),fill=255,anchor='mm');D.text((400,400),b,font=F(260),fill=255,anchor='mm')
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[800,0],[800,700],[0,700]]),np.float32(quad));m=cv2.warpPerspective(np.array(c),M,(1280,720),flags=cv2.INTER_AREA)[...,None]/255*.9
    return (im*(1-m)+np.array(col)*m).astype(np.uint8)
im,d=rd('s6_9');A=write(im,[[130,362],[432,305],[690,600],[345,690]],'wheat above','30 ft',(60,40,48));B=write(A,[[450,300],[712,232],[790,370],[600,500]],'days to go','364',(30,45,190))
for n,x in(('A',A),('B',B)):cv2.imwrite(f's6_{n}.png',x);cv2.imwrite(f's6_{n}_depth.png',d)
b,d=rd('s5a_2');cv2.imwrite('s3d_1.png',b);cv2.imwrite('s3d_1_depth.png',d)
