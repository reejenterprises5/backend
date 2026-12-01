import sys, json, itertools
sys.path.insert(0,'/home/user/backend/pipeline')
import render_scenes as rs, lib
sc=json.load(open(lib.EP+'/scenes.json')); tim={s['id']:s for s in json.load(open(lib.EP+'/work/timing.json'))['segments']}
for pid in sys.argv[1:]:
    seg=tim[pid]; els=sc[pid]['elements']; words=len(lib.TXT[pid].split())
    timed=[]
    for el in els:
        bb=rs.element_bbox(el)
        if bb is None: continue
        a0=rs.resolve_time(el.get('at'),seg,words); a1=rs.resolve_time(el['until'],seg,words) if 'until' in el else seg['duration']
        timed.append((el,bb,a0,a1))
        if bb[0]<40 or bb[1]<40 or bb[2]>1880 or bb[3]>1040: print(pid,'EDGE',el['type'],[round(v) for v in bb],round(a0,2))
    seen=set()
    for (e1,b1,s1,t1),(e2,b2,s2,t2) in itertools.combinations(timed,2):
        if s1>=t2 or s2>=t1: continue
        if ({e1['type'],e2['type']}-{'box'}) and (e1['type'] in ('text','label','box') or e2['type'] in ('text','label','box')) and rs.overlap(b1,b2):
            if e1['type']=='box' and e2['type']!='box' and rs.inside(b2,b1): continue
            if e2['type']=='box' and e1['type']!='box' and rs.inside(b1,b2): continue
            if {e1['type'],e2['type']}=={'box'}: continue
            k=(e1['type'],e2['type'],tuple(round(v) for v in b1),tuple(round(v) for v in b2))
            if k in seen: continue
            seen.add(k); print(pid,e1['type'],e1.get('text',e1.get('label','')),[round(v) for v in b1],'x',e2['type'],e2.get('text',e2.get('label','')),[round(v) for v in b2],round(max(s1,s2),2))
