# two thumbnail options from finished paintings -> final/thumbnail-a.jpg, -b.jpg (1280x720)
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
D='work/images/'
def text(im,lines):
    d=ImageDraw.Draw(im)
    for s,x,y,z,c in lines:
        f=ImageFont.truetype('film/anton-latin-400-normal.ttf',z);d.text((x+4,y+8),s,font=f,fill=(0,0,0),stroke_width=16,stroke_fill=(0,0,0));d.text((x,y),s,font=f,fill=c,stroke_width=10,stroke_fill=(12,10,14))
    return im
def pop(p):
    a=cv2.imread(p).astype(np.float32);a=(a-128)*1.12+134;m=a.mean(2,keepdims=True);return np.clip(m+(a-m)*1.18,0,255)
Y,W=(255,205,40),(255,255,255)
a=pop(D+'p035a_3.png');ex,ey=412,318                      # eyes looking back out of the hole
for x in(ex-42,ex+42):
    cv2.ellipse(a,(x,ey),(24,31),0,0,360,(245,250,255),-1,cv2.LINE_AA);cv2.ellipse(a,(x+9,ey+3),(10,14),0,0,360,(10,10,10),-1,cv2.LINE_AA)
im=text(Image.fromarray(a[...,::-1].astype(np.uint8)),[('YOU LIVE ALONE.',40,500,150,Y)]);im.save('final/thumbnail-a.jpg',quality=92)
b=pop(D+'p040b_2.png');im=text(Image.fromarray(b[...,::-1].astype(np.uint8)),[('NOT ALONE',40,488,150,Y)]);im.save('final/thumbnail-b.jpg',quality=92)
