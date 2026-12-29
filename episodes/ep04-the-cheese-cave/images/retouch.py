# Small repairs painted by hand: seed 9 = a retouched copy of the seed 2 picture
import cv2,numpy as np
D='work/images/';k=1.28
P=lambda p:(np.array(p)*k).astype(np.int32)
im=cv2.imread(D+'p010a_2.png');m=np.zeros(im.shape[:2],np.uint8)      # a second, bare figure stood in the warm cave
for p in([(632+73*np.cos(a),329+69*np.sin(a)) for a in np.linspace(0,6.3,40)],[(588,380),(684,380),(686,470),(666,514),(590,514),(598,470),(588,440)]):cv2.fillPoly(m,[P(p)],255)
def fill(im,m):
    o=im.astype(np.float32).reshape(720,1280,-1);r=o.copy();rng=np.random.default_rng(1)
    for y0,y1 in((0,600),(600,720)):                                    # wall and floor filled apart, so the floor line stays
        w=np.zeros(m.shape,np.float32);w[y0:y1]=(m[y0:y1]==0)*1.;w[:,:700]*=.6;w*=(o.mean(2)>60)
        s=(55,55) if y0==0 else (45,14);a=np.stack([cv2.GaussianBlur(o[...,c]*w,(0,0),s[0],sigmaY=s[1]) for c in range(o.shape[2])],-1);b=cv2.GaussianBlur(w,(0,0),s[0],sigmaY=s[1])[...,None]+1e-6
        r[y0:y1]=(a/b)[y0:y1]
    r+=cv2.GaussianBlur(rng.standard_normal(m.shape).astype(np.float32),(0,0),2.5)[...,None]*7
    f=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),4)[...,None]/255.
    return np.clip(o*(1-f)+r*f,0,255).astype(np.uint8)
cv2.imwrite(D+'p010a_9.png',fill(im,m));cv2.imwrite(D+'p010a_9_depth.png',fill(cv2.imread(D+'p010a_2_depth.png',0),m))
im=cv2.imread(D+'p070a_2.png');m[:]=0                                   # the boy and the man had grown mouse tails
for p in([(205,440),(190,441),(150,450),(80,457),(82,472),(150,468),(198,458),(207,448)],[(872,405),(905,415),(970,440),(965,455),(915,440),(860,424)]):cv2.fillPoly(m,[P(p)],255)
cv2.imwrite(D+'p070a_9.png',cv2.inpaint(im,m,5,cv2.INPAINT_TELEA));cv2.imwrite(D+'p070a_9_depth.png',cv2.imread(D+'p070a_2_depth.png',0))
# The approved cast has white heads and hands; these came out skin coloured. Boxes are on a 400x225 thumbnail.
FIX={'p066a_7':[(83,118,118,150),(88,35,121,69),(285,108,345,142),(215,165,265,200)],'p070b_6':[(279,82,335,124)],'p087a_5':[(295,28,345,72),(285,78,350,118)],'p069a_3':[(100,120,170,185)],'p069b_3':[(90,110,170,185)],'p068b_2':[(140,80,215,160)],'p075a_3':[(215,130,290,205)],'p079a_3':[(280,55,320,110)],'p078b_3':[(205,55,265,115)],
 'p080a_3':[(262,70,345,130)],'p082c_3':[(285,50,370,105)],'p085b_3':[(150,45,225,110),(305,120,345,165)],'p088a_3':[(145,50,190,95)],'p088b_3':[(155,60,220,115)],'p086a_2':[(120,60,230,160)],'p072a_2':[(240,85,275,115)]}
for f,bs in FIX.items():
    im=cv2.imread(D+f+'.png');o=im.astype(np.float32);b,g,r=o[...,0],o[...,1],o[...,2];lo=60 if f in('p066a_7','p087a_5') else 120;m=((r>lo)&(r-b>22)&(b>.42*r)&(g>.55*r)&(g<.96*r)&(b<g*1.02)).astype(np.uint8)
    if f=='p086a_2':m=((r>95)&(r-b>30)&(r-g>18)).astype(np.uint8)
    box=np.zeros_like(m)
    for x0,y0,x1,y1 in bs:cv2.rectangle(box,(int(x0*3.2),int(y0*3.2)),(int(x1*3.2),int(y1*3.2)),1,-1)
    m=cv2.morphologyEx(m*box,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));n,_l,st,_=cv2.connectedComponentsWithStats(m)
    for i in range(1,n):
        if st[i,4]<120:m[_l==i]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None]
    top=np.percentile(r[m>0],90);v=np.clip(r/top,0,1)**1.15*250;w=np.stack([v*.985,v*.99,v],-1);cv2.imwrite(D+f[:-1]+'9.png',np.clip(o*(1-a)+w*a,0,255).astype(np.uint8));cv2.imwrite(D+f[:-1]+'9_depth.png',cv2.imread(D+f+'_depth.png',0))
