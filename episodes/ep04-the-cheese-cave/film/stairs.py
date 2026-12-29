# work/images/stairN.png = the ten-candle picture (p018b seed 1) with only the top N alight, and dark air risen over the rest
import cv2,numpy as np
im=cv2.imread('work/images/p018b_1.png');h,w=im.shape[:2];Y,X=np.mgrid[:h,:w].astype(np.float32)
F=[(797,488,538),(320,468,521),(466,385,433),(589,332,361),(755,264,306),(510,211,240),(658,176,208),(582,105,138),(393,90,112),(510,54,81)]  # flames, lowest first
for N in(9,7,6,5):
    f=im.copy();out=F[:10-N]
    m=np.zeros((h,w),np.uint8)
    for x,a,b in out:cv2.ellipse(m,(x,(a+b)//2),(max(11,(b-a)//3),(b-a)//2+3),0,0,360,255,-1)
    f=cv2.inpaint(f,m,7,cv2.INPAINT_TELEA).astype(np.float32)
    for x,a,b in out:                                      # light of that candle gone, thin smoke instead
        r=np.hypot(X-x,(Y-(a+b)/2)*.9);f*=(1-.42*np.exp(-(r/95)**2))[...,None]
        s=np.zeros((h,w),np.float32);p=[(int(x+7*np.sin(i/9)*i/40),b-4-i) for i in range(0,75,3)];cv2.polylines(s,[np.array(p)],False,1,3,cv2.LINE_AA);s=cv2.GaussianBlur(s,(0,0),1.6)*np.clip((Y-(b-85))/70,0,1)*.55;f=f*(1-s[...,None])+s[...,None]*np.array([190,180,170])
    top=(F[9-N][1]+F[9-N][2])/2-10 if N<9 else 560
    k=np.clip((Y-top+14*np.sin(X/140)+8*np.sin(X/53+1))/110,0,1)*(.62 if N<9 else .4);k=cv2.GaussianBlur(k,(0,0),12)[...,None]
    f=f*(1-k)+k*np.array([58,34,20])
    if N<9:                                                # keep the candles that burn bright
        for x,a,b in F[10-N:]:
            r=np.hypot(X-x,Y-(a+b)/2);g=np.exp(-(r/30)**2)[...,None];f=f*(1-g)+im*g
    cv2.imwrite(f'work/images/stair{N}.png',np.clip(f,0,255).astype(np.uint8))
