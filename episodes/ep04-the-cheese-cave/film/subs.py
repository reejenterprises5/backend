import sys;sys.path.insert(0,'film');from edit import *
ts=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}";st=lambda x:f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(x%1*1000):03d}"
L=["[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: D,Inter,54,&H00FFFFFF,&H00100B0B,&H00000000,-1,1,4,0,2,160,160,36\n[Events]\nFormat: Layer,Start,End,Style,Text"];Z=[];k=1
for p in P:
    w=W[p['id']];o=p['text'].split();j=0;cur=[];Q=[]
    for x in o:                                    # script words; words.json splits hyphens, so step through its pieces
        c=x.count('-')+1;cur.append((x,w[j][1],w[j+c-1][2]));j+=c;s=' '.join(z[0] for z in cur)
        if len(s)>30 and x[-1] in ',.?!:' or len(s)>46 or x[-1] in '.?!' and len(cur)>2:Q.append(cur);cur=[]
    if cur:Q.append(cur)
    assert j==len(w),(p['id'],j,len(w))
    for i,c in enumerate(Q):
        a=c[0][1];b=Q[i+1][0][1] if i+1<len(Q) else c[-1][2]+.35;b=min(b,c[-1][2]+.9);s=' '.join(z[0] for z in c);L.append(f"Dialogue: 0,{ts(a)},{ts(b)},D,{s}");Z.append(f"{k}\n{st(a)} --> {st(b)}\n{s}\n");k+=1
open('work/subs.ass','w').write('\n'.join(L));open('work/captions.srt','w').write('\n'.join(Z));print(k-1,'captions')
